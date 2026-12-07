# 회귀 테스트: 기능과 실패 시 데이터 보존을 함께 확인합니다.
# 모든 저장 작업은 TemporaryDirectory 안에서 하므로 실제 data에는 영향을 주지 않습니다.
# assertEqual은 값 일치, assertRaises는 예상 오류 발생을 검사합니다.
# 타입 힌트 평가를 늦춰 클래스 자신의 타입과 전방 참조를 안전하게 표기합니다.
from __future__ import annotations

# 쉼표·인용·개행을 직접 나누지 않고 표준 CSV 규칙으로 처리합니다.
import csv
# 테스트에서 화면 출력을 파일 대신 메모리 문자열에 수집합니다.
import io
# JSONL의 한 줄을 dict로 읽거나 JSON 문자열로 저장합니다.
import json
# 파일 디스크립터·잠금 플래그·fsync·원자적 파일 교체 같은 운영체제 기능입니다.
import os
# 실제 별도 Python 프로세스로 진입점과 종료 코드를 테스트합니다.
import subprocess
# 오류 출력 스트림과 프로세스 실행 관련 정보를 사용합니다.
import sys
# 임시 파일/폴더를 고유 이름으로 만들고 안전하게 정리합니다.
import tempfile
# 표준 라이브러리 테스트 실행기와 검증 메서드를 사용합니다.
import unittest
# 세 저장 파일의 ZIP 백업을 만들거나 테스트에서 검사합니다.
import zipfile
# 테스트 중 정상 출력과 오류 출력을 각각 수집합니다.
from contextlib import redirect_stderr, redirect_stdout
# 문자열 연결 대신 경로·파일 처리를 담당하는 표준 객체입니다.
from pathlib import Path
# 사용자 입력이나 파일 교체 실패를 테스트에서 통제합니다.
from unittest.mock import patch

# CLI의 main 함수를 모듈 실행 진입점에 연결합니다.
from budget_app.cli import main
# 테스트에서 모델 검증 함수와 예상 오류를 직접 확인합니다.
from budget_app.models import AppError, Transaction, positive, valid_date
# CLI 또는 테스트가 서비스 업무 규칙과 검색 조건 객체를 사용합니다.
from budget_app.service import BudgetService, Filters
# 테스트 데이터 초기화와 손상 시나리오를 구성하는 저장 도우미입니다.
from budget_app.storage import DataStore, read_jsonl, write_jsonl


# unittest가 test_로 시작하는 30개 메서드를 찾아 각각 독립된 데이터로 검증합니다.
class BudgetTests(unittest.TestCase):
    # 각 테스트 전에 임시 데이터 폴더를 만들고 초기 파일 및 서비스를 준비합니다.
    def setUp(self) -> None:
        # 이 테스트만 사용할 임시 폴더를 생성합니다.
        self.temporary = tempfile.TemporaryDirectory()
        # 테스트 성공·실패와 관계없이 임시 폴더를 정리하도록 등록합니다.
        self.addCleanup(self.temporary.cleanup)
        # 임시 폴더 이름을 Path 객체로 바꿔 테스트 경로의 기준으로 삼습니다.
        self.root = Path(self.temporary.name)
        # 실제 data와 분리된 임시 데이터 폴더용 DataStore를 만듭니다.
        self.store = DataStore(self.root / "data")
        # 저장 세션에 한 번 진입해 테스트에 필요한 초기 파일을 준비합니다.
        with self.store.session():
            # 세션 진입 자체로 초기화되므로 본문에서는 추가 작업을 하지 않습니다.
            pass
        # 임시 저장소를 사용하는 가계부 서비스를 만듭니다.
        self.service = BudgetService(self.store)

    # 테스트에 필요한 유효한 거래를 만드는 공통 도우미입니다.
    def transaction(self, day: str = "2024-01-15", amount: int = 15000,
                    # 시험 거래의 기본 카테고리·타입과 추가 문자열 옵션을 선언하고 Transaction 반환을 표기합니다.
                    category: str = "food", type: str = "expense", **kwargs: str) -> Transaction:
        # 주어진 날짜·금액·카테고리 등으로 검증된 시험 거래를 만들어 반환합니다.
        return Transaction.create(date=day, amount=amount, category=category, type=type, **kwargs)

    # 실제 키보드 대신 입력 목록을 제공하고 종료 코드·표준 출력·오류 출력을 수집합니다.
    def run_cli(self, *args: str, inputs: list[str] | None = None) -> tuple[int, str, str]:
        # 정상 출력과 오류 출력을 각각 수집할 메모리 문자열 스트림을 만듭니다.
        out, err = io.StringIO(), io.StringIO()
        # 출력을 메모리에 모으고 input 호출에 실제 키보드 대신 준비한 답 목록을 제공합니다.
        with redirect_stdout(out), redirect_stderr(err), patch("builtins.input", side_effect=inputs or []):
            # 임시 데이터 경로와 시험 인자로 CLI를 실행해 반환 코드를 받습니다.
            code = main(["--data-dir", str(self.store.directory), *args])
        # 반환 코드와 수집한 정상·오류 출력 문자열을 돌려줍니다.
        return code, out.getvalue(), err.getvalue()

    # 검증할 CSV를 임시 폴더에 만들어 경로를 반환하는 도우미입니다.
    def csv_file(self, rows: list[list[str]], header: tuple[str, ...] = ("date", "type", "category", "amount", "memo", "tags")) -> Path:
        # 임시 폴더 안에 시험 CSV를 만들 경로를 정합니다.
        path = self.root / "input.csv"
        # UTF-8 CSV 쓰기 스트림을 열고 개행 처리를 csv 모듈에 맡깁니다.
        with path.open("w", encoding="utf-8", newline="") as stream:
            # 표준 CSV 규칙으로 값을 쓸 writer를 만듭니다.
            writer = csv.writer(stream)
            # 시험하려는 열 이름들을 CSV 첫 행에 씁니다.
            writer.writerow(header)
            # 시험 데이터 행들을 CSV에 차례대로 씁니다.
            writer.writerows(rows)
        # 생성한 시험 CSV의 경로를 반환합니다.
        return path

    # 초기화가 세 저장 파일과 기본 카테고리를 만드는지 검증합니다.
    def test_initialization_creates_three_files_and_defaults(self) -> None:
        # 초기화되어야 하는 영구 저장 파일 세 개의 이름을 순회합니다.
        for name in self.store.FILES:
            # 필요한 저장 파일이 실제로 생성되었는지 확인합니다.
            self.assertTrue((self.store.directory / name).exists())
        # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.
        self.assertIn("food", self.service.categories())

    # 0바이트 카테고리 파일에 기본 이름이 재생성되는 정책을 확인합니다.
    def test_empty_categories_reinitialized(self) -> None:
        # 기본 카테고리 재생성 조건을 만들기 위해 카테고리 파일을 0바이트로 만듭니다.
        self.store.path("categories").write_text("", encoding="utf-8")
        # 세션에 다시 진입해 빈 카테고리 파일 초기화를 실행합니다.
        with self.store.session():
            # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.
            self.assertIn("salary", self.service.categories())

    # 잘못된 날짜·윤년·금액 범위·bool·과도한 길이 입력을 검증합니다.
    def test_invalid_dates_and_amounts(self) -> None:
        # 없는 날짜·잘못된 자릿수·지원 범위 밖 연월 사례를 하나씩 시험합니다.
        for value in ("2024-02-30", "2024-1-01", "0000-01-01", "2024-13-01"):
            # 실패한 입력을 구분해 보고하고 각 입력에서 AppError가 발생해야 통과하게 합니다.
            with self.subTest(value=value), self.assertRaises(AppError):
                # 잘못된 날짜를 실제 검증 함수에 전달합니다.
                valid_date(value)
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(valid_date("2024-02-29"), "2024-02-29")
        # 0·음수·bool·소수·문자·과도한 길이·상한 초과 입력을 순회합니다.
        for value in (0, -1, True, "1.5", "x", "9" * 5000, 9223372036854775808):
            # 시험 입력 표시를 20글자로 줄이고 각각 양수 검증 오류가 나는지 확인합니다.
            with self.subTest(value=str(value)[:20]), self.assertRaises(AppError):
                # 시험 값을 실제 양수 정수 검증 함수에 전달합니다.
                positive(value)

    # C/R: 추가 후 고유 id, 제너레이터 및 최신순 영구 저장을 확인합니다.
    def test_add_persists_and_streams_in_date_order(self) -> None:
        # 날짜 순서를 섞고 같은 날짜를 포함해 저장 정렬을 시험합니다.
        for day in ("2024-01-15", "2024-02-01", "2024-01-01", "2024-01-15"):
            # 해당 날짜의 새 거래를 임시 저장소에 추가합니다.
            self.service.add(self.transaction(day))
        # 저장된 거래를 순차 조회하는 반복자를 얻습니다.
        iterator = self.service.transactions.iter_all()
        # 같은 이터레이터 객체인지 비교해 반복자가 그대로 사용되는지 검사합니다.
        self.assertIs(iter(iterator), iterator)
        # 시험 거래의 정렬 키를 모아 기대 순서와 비교할 준비를 합니다.
        keys = [t.key for t in iterator]
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(keys, sorted(keys, reverse=True))
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(len({t.id for t in BudgetService(self.store).transactions.iter_all()}), 4)

    # 유효하지 않은 카테고리·타입이 원본 파일을 바꾸지 않는지 확인합니다.
    def test_invalid_category_and_type_do_not_write(self) -> None:
        # 실패 전 원본 바이트를 보관해 나중에 단 한 바이트도 바뀌지 않았는지 비교합니다.
        before = self.store.path("transactions").read_bytes()
        # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.
        with self.assertRaises(AppError):
            # 미등록 카테고리 거래 추가를 시도해 서비스의 거부 경로를 실행합니다.
            self.service.add(self.transaction(category="unknown"))
        # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.
        with self.assertRaises(AppError):
            # 지원하지 않는 거래 타입으로 모델을 만들어 오류를 유도합니다.
            self.transaction(type="other")
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(before, self.store.path("transactions").read_bytes())

    # U: 날짜 변경 시 순서 재배치와 메모·태그 비우기를 확인합니다.
    def test_update_reorders_and_clears_optional_fields(self) -> None:
        # 메모와 태그가 있는 수정 대상 시험 거래를 만듭니다.
        transaction = self.transaction(memo="old", tags="a,b")
        # 수정 전 시험 거래를 저장합니다.
        self.service.add(transaction)
        # 비교할 다른 날짜의 거래를 저장해 수정 후 재정렬을 확인합니다.
        self.service.add(self.transaction("2024-02-01"))
        # 날짜와 금액을 바꾸고 메모·태그를 비우는 수정 요청을 실행합니다.
        self.service.update(transaction.id, {"date": "2024-03-01", "amount": "12", "memo": "", "tags": ""})
        # 정렬 변경 뒤 맨 앞 거래를 읽어 수정 대상이 이동했는지 확인합니다.
        first = next(self.service.transactions.iter_all())
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual((first.id, first.amount, first.memo, first.tags), (transaction.id, 12, "", ()))
        # 동일 거래를 더 오래된 날짜로 옮기는 수정도 실행합니다.
        self.service.update(transaction.id, {"date": "2023-01-01"})
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(list(self.service.transactions.iter_all())[-1].id, transaction.id)

    # D: 삭제 성공 및 없는 id의 삭제·수정 거부를 검증합니다.
    def test_delete_and_missing_id(self) -> None:
        # 삭제할 시험 거래를 만듭니다.
        transaction = self.transaction()
        # 삭제 대상 거래를 임시 저장소에 저장합니다.
        self.service.add(transaction)
        # 저장한 거래의 실제 ID로 삭제를 실행합니다.
        self.service.delete(transaction.id)
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(list(self.service.transactions.iter_all()), [])
        # 없는 ID에 대한 삭제·수정을 각각 실행할 지연 호출 함수를 순회합니다.
        for method in (lambda: self.service.delete("missing"), lambda: self.service.update("missing", {"memo": "x"})):
            # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.
            with self.assertRaisesRegex(AppError, "없는 데이터"):
                # 선택한 없는-ID 작업을 실행해 예상 오류를 유도합니다.
                method()

    # 잘못된 수정 요청 전후 파일 바이트를 비교해 원본 보존을 확인합니다.
    def test_failed_update_preserves_bytes(self) -> None:
        # 실패 전후 파일을 비교할 기준 거래를 만듭니다.
        transaction = self.transaction()
        # 오류 주입 전에 유효한 거래를 저장합니다.
        self.service.add(transaction)
        # 실패 전 원본 바이트를 보관해 나중에 단 한 바이트도 바뀌지 않았는지 비교합니다.
        before = self.store.path("transactions").read_bytes()
        # 잘못된 금액·날짜·카테고리와 수정 필드 없음 사례를 순회합니다.
        for changes in ({"amount": "0"}, {"date": "wrong"}, {"category": "missing"}, {}):
            # 각 실패 사례를 별도 표시하고 AppError가 발생해야 통과하게 합니다.
            with self.subTest(changes=changes), self.assertRaises(AppError):
                # 잘못된 변경 사전으로 실제 수정 메서드를 호출합니다.
                self.service.update(transaction.id, changes)
            # 실제 값과 기대값이 같아야 통과합니다.
            self.assertEqual(before, self.store.path("transactions").read_bytes())

    # 날짜 경계 포함, AND 검색, 태그 중복 제거와 완전 일치를 확인합니다.
    def test_search_combines_all_conditions_inclusively(self) -> None:
        # 대소문자 메모와 중복 태그를 가진 검색 대상 거래를 만듭니다.
        selected = self.transaction(memo="Lunch MEAL", tags="work,meal,work")
        # 검색 조건에 맞아야 하는 거래를 저장합니다.
        self.service.add(selected)
        # 일부 조건만 맞는 다른 거래를 넣어 AND 검색을 확인합니다.
        self.service.add(self.transaction("2024-01-16", memo="meal", tags="meal"))
        # 하루 경계·타입·분류·메모·태그를 모두 지정한 검색 조건을 만듭니다.
        filters = Filters(start="2024-01-15", end="2024-01-15", type="expense", category="food", q="meal", tag="work")
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(list(self.service.search(filters)), [selected])
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(selected.tags, ("work", "meal"))
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(list(self.service.search(Filters(tag="wor"))), [])

    # 역전된 기간·없는 월·월과 범위의 충돌을 거부하는지 확인합니다.
    def test_invalid_filters(self) -> None:
        # 역전 날짜 범위·잘못된 월·충돌 조건·잘못된 타입의 사전을 순회합니다.
        for args in ({"start": "2024-03-01", "end": "2024-01-01"}, {"month": "2024-13"},
                     # 월과 시작 날짜를 함께 지정한 충돌 사례를 반복할 잘못된 조건 목록에 포함합니다.
                     {"month": "2024-01", "start": "2024-01-01"}):
            # 각 잘못된 조건이 AppError를 내는지 독립적으로 검사합니다.
            with self.subTest(args=args), self.assertRaises(AppError):
                # 사전의 키·값을 키워드 인자로 펼쳐 검색 조건 생성 검증을 실행합니다.
                Filters(**args)

    # 해당 월만 합산하고 TOP 제한·예산 사용률·초과 경고가 맞는지 검증합니다.
    def test_summary_budget_and_warning(self) -> None:
        # 요약 합계·카테고리 순위를 시험할 지출·수입 거래들을 순회합니다.
        for transaction in (self.transaction(amount=100), self.transaction(amount=200, category="rent"),
                            # 수입 거래와 다른 월의 거래를 더해 합계·월 필터 검증용 반복 대상을 완성합니다.
                            self.transaction(amount=1000, category="salary", type="income"), self.transaction("2024-02-01")):
            # 요약 검증에 사용할 거래를 하나씩 저장합니다.
            self.service.add(transaction)
        # 지출이 초과하게 될 월 예산 250원을 저장합니다.
        self.service.set_budget("2024-01", "250")
        # 해당 월의 실제 집계 결과를 서비스에서 얻습니다.
        result = self.service.summary("2024-01")
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual((result["income"], result["expense"], result["budget"]), (1000, 300, 250))
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(result["categories"], [("rent", 200), ("food", 100)])
        # 상위 1개 카테고리를 표시하는 월 요약 CLI를 실행해 출력을 받습니다.
        code, out, _ = self.run_cli("summary", "--month", "2024-01", "--top", "1")
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(code, 0)
        # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.
        self.assertIn("120.0%", out)
        # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.
        self.assertIn("예산 초과", out)
        # 출력하면 안 되는 값이나 Traceback이 결과에 없는지 확인합니다.
        self.assertNotIn("2) food", out)

    # 거래 없는 월도 데이터 없음과 설정 예산 0%를 출력하는지 확인합니다.
    def test_empty_summary_still_shows_budget(self) -> None:
        # 거래가 없는 2월에 예산 10원만 설정합니다.
        self.service.set_budget("2024-02", 10)
        # 빈 월의 요약 화면을 실행해 데이터 없음과 예산 표시를 검사할 준비를 합니다.
        code, out, _ = self.run_cli("summary", "--month", "2024-02")
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(code, 0)
        # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.
        self.assertIn("데이터 없음", out)
        # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.
        self.assertIn("0.0%", out)

    # 중복 추가 거부와 사용 중 카테고리 삭제 보호를 확인합니다.
    def test_category_usage_and_duplicate_guard(self) -> None:
        # 시험용 leisure 카테고리를 한 번 등록합니다.
        self.service.category_add("leisure")
        # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.
        with self.assertRaises(AppError):
            # 같은 카테고리를 다시 등록해 중복 거부를 유도합니다.
            self.service.category_add("leisure")
        # 아직 거래가 사용하지 않는 leisure 카테고리를 삭제합니다.
        self.service.category_remove("leisure")
        # food 카테고리를 사용하는 거래를 저장합니다.
        self.service.add(self.transaction())
        # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.
        with self.assertRaisesRegex(AppError, "사용 중"):
            # 거래에서 사용 중인 food 삭제를 시도해 보호 규칙을 확인합니다.
            self.service.category_remove("food")

    # CSV 가져오기→내보내기→재가져오기에서 한글·인용·개행·태그 보존을 확인합니다.
    def test_import_and_export_roundtrip_unicode_quotes_and_tags(self) -> None:
        # 한글·쉼표·큰따옴표·개행·여러 태그가 포함된 CSV를 만듭니다.
        path = self.csv_file([["2024-01-01", "expense", "food", "1200", '한글, "메모"\n두 줄', "a,b"],
                              # 두 번째 CSV 행에 월급 수입을 넣고 시험 CSV 생성 호출을 마칩니다.
                              ["2024-01-31", "income", "salary", "3000", "월급", ""]])
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(self.service.import_csv(path), 2)
        # 왕복 검증에 사용할 내보내기 CSV 경로를 정합니다.
        exported = self.root / "export.csv"
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(self.service.export_csv(exported, Filters(month="2024-01")), 2)
        # 내보낸 CSV를 표준 개행 처리로 다시 엽니다.
        with exported.open(encoding="utf-8", newline="") as stream:
            # 작은 시험 CSV를 행 사전 목록으로 읽어 필드 보존을 비교합니다.
            rows = list(csv.DictReader(stream))
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(rows[1]["memo"], '한글, "메모"\n두 줄')
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(rows[1]["tags"], "a,b")
        # 재가져오기를 검증할 두 번째 독립 데이터 폴더를 준비합니다.
        second = DataStore(self.root / "second")
        # 두 번째 저장소를 초기화하고 그 세션에서 재가져오기를 검증합니다.
        with second.session():
            # 실제 값과 기대값이 같아야 통과합니다.
            self.assertEqual(BudgetService(second).import_csv(exported), 2)

    # 두 번째 행 실패 시 첫 번째 행도 반영되지 않는 전체 취소를 검증합니다.
    def test_import_invalid_later_row_rolls_back_everything(self) -> None:
        # 가져오기 실패 때 보존되어야 할 기존 거래를 저장합니다.
        self.service.add(self.transaction())
        # 실패 전 원본 바이트를 보관해 나중에 단 한 바이트도 바뀌지 않았는지 비교합니다.
        before = self.store.path("transactions").read_bytes()
        # 첫 행은 정상이고 뒤 행의 금액은 0인 실패용 CSV를 만듭니다.
        path = self.csv_file([["2024-01-01", "expense", "food", "10", "valid", ""],
                              # 두 번째 행에 금액 0을 넣어 앞 행 성공 뒤 전체 취소가 필요한 상황을 만듭니다.
                              ["2024-01-02", "expense", "food", "0", "invalid", ""]])
        # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.
        with self.assertRaisesRegex(AppError, "CSV 3행"):
            # 뒤 행에서 오류가 나야 하는 CSV 가져오기를 실행합니다.
            self.service.import_csv(path)
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(before, self.store.path("transactions").read_bytes())
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(list(self.store.directory.glob(".import-*")), [])

    # 중복 헤더·미등록 카테고리·깨진 인코딩을 안전하게 거부하는지 확인합니다.
    def test_import_bad_headers_unknown_category_and_bad_encoding(self) -> None:
        # amount 헤더가 두 번 있는 잘못된 CSV를 만듭니다.
        path = self.csv_file([], header=("date", "type", "category", "amount", "amount"))
        # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.
        with self.assertRaises(AppError):
            # 중복 헤더를 실제 가져오기 함수에 넘겨 검증 오류를 유도합니다.
            self.service.import_csv(path)
        # 등록되지 않은 카테고리를 참조하는 CSV를 만듭니다.
        path = self.csv_file([["2024-01-01", "expense", "missing", "10", "", ""]])
        # 두 값이 달라야 통과합니다. 오류 코드 검사에서는 0과 다름을 확인합니다.
        self.assertNotEqual(self.run_cli("import", "--from", str(path))[0], 0)
        # CSV를 UTF-8로 해석할 수 없는 바이트로 바꿔 인코딩 오류를 재현합니다.
        path.write_bytes(b"\xff\xff")
        # 잘못된 인코딩 CSV를 CLI로 가져오고 종료 코드와 오류 출력을 받습니다.
        code, _, err = self.run_cli("import", "--from", str(path))
        # 두 값이 달라야 통과합니다. 오류 코드 검사에서는 0과 다름을 확인합니다.
        self.assertNotEqual(code, 0)
        # 출력하면 안 되는 값이나 Traceback이 결과에 없는지 확인합니다.
        self.assertNotIn("Traceback", err)

    # 선택 열이 없거나 UTF-8 BOM이 있는 정상 CSV를 허용하는지 확인합니다.
    def test_optional_csv_columns_and_bom(self) -> None:
        # 선택 열인 memo·tags 없이 필수 네 열만 가진 정상 CSV를 만듭니다.
        path = self.csv_file([["2024-01-01", "expense", "food", "1"]], header=("date", "type", "category", "amount"))
        # UTF-8 BOM 바이트를 CSV 앞에 붙여 BOM 허용 여부를 시험합니다.
        path.write_bytes(b"\xef\xbb\xbf" + path.read_bytes())
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(self.service.import_csv(path), 1)

    # 기간 없는 내보내기와 실제 저장 파일 덮어쓰기를 막는지 검증합니다.
    def test_export_requires_period_and_protects_data(self) -> None:
        # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.
        with self.assertRaises(AppError):
            # 기간이 없는 내보내기를 실행해 필수 기간 검사 오류를 유도합니다.
            self.service.export_csv(self.root / "out.csv", Filters())
        # 실제 저장 파일 세 개를 각각 내보내기 대상으로 지정해 봅니다.
        for name in self.store.FILES:
            # 현재 보호 대상 파일의 전체 경로를 만듭니다.
            path = self.store.directory / name
            # 실패 전 원본 바이트를 보관해 나중에 단 한 바이트도 바뀌지 않았는지 비교합니다.
            before = path.read_bytes()
            # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.
            with self.assertRaises(AppError):
                # 저장 파일을 덮어쓸 출력 대상으로 지정해 차단되는지 확인합니다.
                self.service.export_csv(path, Filters(month="2024-01"))
            # 실제 값과 기대값이 같아야 통과합니다.
            self.assertEqual(before, path.read_bytes())

    # 기간 경계를 포함하며 결과 0건이어도 CSV 헤더는 만드는지 확인합니다.
    def test_export_range_and_empty_header(self) -> None:
        # 기간 경계 내보내기 검증에 사용할 기준 거래를 저장합니다.
        self.service.add(self.transaction())
        # 기간 조건을 달리하여 내보낼 시험 CSV 경로를 정합니다.
        path = self.root / "out.csv"
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(self.service.export_csv(path, Filters(start="2024-01-15", end="2024-01-15")), 1)
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(self.service.export_csv(path, Filters(month="2023-01")), 0)
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(len(path.read_text(encoding="utf-8").splitlines()), 1)

    # 쓰기 도중 오류와 os.replace 실패를 주입해 원본·임시 파일 정리를 검증합니다.
    def test_atomic_write_failure_does_not_truncate_original(self) -> None:
        # 쓰기 실패 뒤에도 남아 있어야 할 유효한 거래를 저장합니다.
        self.service.add(self.transaction())
        # 오류 전후 바이트를 비교할 거래 파일 경로를 얻습니다.
        path = self.store.path("transactions")
        # 실패 전 원본 바이트를 보관해 나중에 단 한 바이트도 바뀌지 않았는지 비교합니다.
        before = path.read_bytes()
        # 일부 기록 뒤 고의 오류를 내는 제너레이터로 저장 실패를 재현합니다.
        def records():
            # 쓰기가 일부 진행된 상태를 만들기 위해 레코드 하나를 먼저 제공합니다.
            yield {"partial": True}
            # 다음 레코드를 요청할 때 디스크 실패를 흉내 낸 오류를 발생시킵니다.
            raise OSError("simulated disk failure")
        # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.
        with self.assertRaises(OSError):
            # 중간에 실패하는 레코드 반복자로 JSONL 쓰기를 실제 실행합니다.
            write_jsonl(path, records())
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(path.read_bytes(), before)
        # 실제 사용자 입력/운영체제 기능을 대신하는 조건을 주입해 실패 경로를 재현합니다.
        with patch("budget_app.storage.os.replace", side_effect=PermissionError("simulated replace failure")):
            # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.
            with self.assertRaises(PermissionError):
                # 파일 교체를 실패시키는 mock 아래에서 거래 저장을 실행합니다.
                self.service.add(self.transaction())
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(path.read_bytes(), before)
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(list(self.store.directory.glob(".budget-*.tmp")), [])

    # 파일 뒤쪽 손상을 만났을 때 새 저장으로 손상 원본을 덮어쓰지 않는지 확인합니다.
    def test_corruption_during_rewrite_preserves_original(self) -> None:
        # 뒤쪽 데이터 손상을 시험하기 전에 정상 거래 한 건을 저장합니다.
        self.service.add(self.transaction())
        # 손상 데이터를 덧붙일 임시 거래 파일 경로를 얻습니다.
        path = self.store.path("transactions")
        # 정상 거래를 보존하면서 파일 끝에 내용을 추가하는 모드로 엽니다.
        with path.open("a", encoding="utf-8") as stream:
            # 정상 JSON이 아닌 줄을 추가해 저장 데이터 손상을 재현합니다.
            stream.write("{broken\n")
        # 실패 전 원본 바이트를 보관해 나중에 단 한 바이트도 바뀌지 않았는지 비교합니다.
        before = path.read_bytes()
        # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.
        with self.assertRaises(AppError):
            # 손상 파일을 읽어야 하는 추가 저장을 실행해 원본 보존 경로를 확인합니다.
            self.service.add(self.transaction())
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(before, path.read_bytes())

    # 필드 누락과 정렬 손상이 거래 읽기에서 보고되는지 확인합니다.
    def test_invalid_schema_and_sort_order_are_reported(self) -> None:
        # 스키마와 정렬 손상을 재현할 시험 거래 파일 경로를 얻습니다.
        path = self.store.path("transactions")
        # 필수 필드가 없는 레코드와 오름차순 거래 배열을 차례대로 시험합니다.
        for rows in ([{"id": "bad"}], [self.transaction("2024-01-01").record(), self.transaction("2024-02-01").record()]):
            # 시험할 손상 구조를 JSONL 파일로 기록합니다.
            write_jsonl(path, rows)
            # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.
            with self.assertRaises(AppError):
                # 거래 반복자를 끝까지 소비해 손상 검증이 실제 실행되게 합니다.
                list(self.service.transactions.iter_all())

    # 두 번째 세션을 막고 정상·예외 종료에서 잠금을 정리하는지 검증합니다.
    def test_lock_blocks_second_command_and_cleans_up(self) -> None:
        # 첫 번째 세션으로 데이터 폴더의 잠금을 보유합니다.
        with self.store.session():
            # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.
            with self.assertRaises(AppError):
                # 같은 폴더에 두 번째 세션 진입을 시도해 잠금 충돌을 유도합니다.
                with DataStore(self.store.directory).session():
                    # 두 번째 세션에 진입했다면 잠금이 우회된 것이므로 테스트를 실패시킵니다.
                    self.fail("lock bypass")
        # 정리 후 잠금 파일 등이 남아 있지 않아야 합니다.
        self.assertFalse((self.store.directory / ".budget.lock").exists())
        # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.
        with self.assertRaises(RuntimeError):
            # 예외 종료 때도 잠금이 정리되는지 검사할 세션을 엽니다.
            with self.store.session():
                # 세션 본문에서 고의 오류를 발생시켜 finally의 잠금 정리를 시험합니다.
                raise RuntimeError("test")
        # 정리 후 잠금 파일 등이 남아 있지 않아야 합니다.
        self.assertFalse((self.store.directory / ".budget.lock").exists())

    # 백업 이름 구별 및 ZIP 안의 세 파일 이름·바이트 일치를 확인합니다.
    def test_backup_contains_all_persistent_files(self) -> None:
        # 백업 내용과 비교할 거래를 먼저 저장합니다.
        self.service.add(self.transaction())
        # 실제 ZIP 백업을 만들고 생성된 경로를 받습니다.
        path = self.service.backup()
        # 두 값이 달라야 통과합니다. 오류 코드 검사에서는 0과 다름을 확인합니다.
        self.assertNotEqual(path, self.service.backup())
        # 생성한 ZIP을 열어 내부 파일 목록과 내용을 검사합니다.
        with zipfile.ZipFile(path) as archive:
            # 실제 값과 기대값이 같아야 통과합니다.
            self.assertEqual(set(archive.namelist()), set(self.store.FILES))
            # 영구 저장 파일 세 개를 하나씩 원본 바이트와 비교합니다.
            for name in self.store.FILES:
                # 실제 값과 기대값이 같아야 통과합니다.
                self.assertEqual(archive.read(name), (self.store.directory / name).read_bytes())

    # 대화형 입력 저장과 --limit 1이 한 건만 출력하는지 확인합니다.
    def test_interactive_add_and_list_limit(self) -> None:
        # 대화형 add 질문 순서에 맞춘 모의 답변 여섯 개를 준비합니다.
        inputs = ["2024-01-15", "expense", "food", "15000", "점심", "meal"]
        # 모의 답변으로 add를 실행하고 저장 결과 출력을 받습니다.
        code, out, _ = self.run_cli("add", inputs=inputs)
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(code, 0)
        # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.
        self.assertIn("id=TX-", out)
        # 목록 제한이 실제로 작동하는지 확인하기 위해 거래를 추가합니다.
        self.service.add(self.transaction())
        # 최대 한 건만 출력하도록 list 명령을 실행합니다.
        code, out, _ = self.run_cli("list", "--limit", "1")
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(code, 0)
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(out.count("TX-"), 1)

    # 없는 id와 EOF 취소에서 힌트·종료 코드·스택트레이스 생략을 확인합니다.
    def test_cli_error_and_cancel_have_no_traceback(self) -> None:
        # 없는 ID 삭제를 CLI로 실행해 실패 코드와 안내 문구를 받습니다.
        code, _, err = self.run_cli("delete", "--id", "unknown")
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(code, 1)
        # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.
        self.assertIn("[힌트]", err)
        # 출력하면 안 되는 값이나 Traceback이 결과에 없는지 확인합니다.
        self.assertNotIn("Traceback", err)
        # 실제 사용자 입력/운영체제 기능을 대신하는 조건을 주입해 실패 경로를 재현합니다.
        with patch("builtins.input", side_effect=EOFError), redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()):
            # 실제 값과 기대값이 같아야 통과합니다.
            self.assertEqual(main(["--data-dir", str(self.store.directory), "add"]), 130)

    # 카테고리·예산·검색 명령을 CLI 경로로 검증합니다.
    def test_cli_budget_category_and_search(self) -> None:
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(self.run_cli("category", "add", inputs=["취미"])[0], 0)
        # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.
        self.assertIn("취미", self.run_cli("category", "list")[1])
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(self.run_cli("category", "remove", inputs=["취미"])[0], 0)
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(self.run_cli("budget", "set", "--month", "2024-01", "--amount", "100")[0], 0)
        # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.
        self.assertIn("100원", self.run_cli("budget", "show", "--month", "2024-01")[1])
        # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.
        self.assertIn("데이터 없음", self.run_cli("search", "--q", "none")[1])

    # 여러 CLI 명령을 이어 실행해 거래 변경과 입출력 연결을 검증합니다.
    def test_cli_update_delete_export_import_and_backup(self) -> None:
        # 여러 명령을 연달아 적용할 시험 거래를 만듭니다.
        t = self.transaction()
        # 통합 시나리오의 시작 거래를 저장합니다.
        self.service.add(t)
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(self.run_cli("update", "--id", t.id, "--memo", "new")[0], 0)
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(self.service.transactions.find(t.id).memo, "new")
        # CLI의 --out 인자로 전달할 CSV 경로 문자열을 만듭니다.
        out = str(self.root / "out.csv")
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(self.run_cli("export", "--out", out, "--month", "2024-01")[0], 0)
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(self.run_cli("delete", "--id", t.id)[0], 0)
        # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.
        self.assertIn("imported=1", self.run_cli("import", "--from", out)[1])
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(self.run_cli("backup")[0], 0)

    # 실제 별도 Python 프로세스로 모든 --help와 인자 오류 코드 2를 확인합니다.
    def test_subprocess_entrypoint_exit_codes_and_all_help(self) -> None:
        # 전체·하위 명령 각각의 --help를 시험할 인자 목록들을 준비합니다.
        commands = [[], ["add"], ["list"], ["search"], ["summary"], ["update"], ["delete"],
                    # CSV 입출력·백업과 예산 하위 명령의 도움말 검증 대상을 목록에 추가합니다.
                    ["import"], ["export"], ["backup"], ["budget"], ["budget", "set"], ["budget", "show"],
                    # 카테고리 전체·추가·목록·삭제의 도움말 검증 대상을 추가하고 목록을 닫습니다.
                    ["category"], ["category", "add"], ["category", "list"], ["category", "remove"]]
        # 현재 환경을 복사하고 자식 Python의 표준 입출력 인코딩을 UTF-8로 지정합니다.
        env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
        # 준비한 각 명령 경로에 대해 실제 프로세스 실행을 반복합니다.
        for command in commands:
            # 현재 테스트와 같은 Python으로 가계부 도움말을 실행하고 출력·종료 코드를 수집합니다.
            result = subprocess.run([sys.executable, "-m", "budget_app", *command, "--help"],
                                    # 자식 프로세스 출력을 수집하고 UTF-8로 해석하며 준비한 환경을 전달합니다.
                                    capture_output=True, encoding="utf-8", env=env)
            # 실제 값과 기대값이 같아야 통과합니다.
            self.assertEqual(result.returncode, 0, result.stderr)
        # 필수 --id가 없는 delete를 실제 프로세스로 실행해 문법 오류 코드 2를 검사합니다.
        result = subprocess.run([sys.executable, "-m", "budget_app", "delete"], capture_output=True, encoding="utf-8", env=env)
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(result.returncode, 2)
        # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.
        self.assertIn("[힌트]", result.stderr)
        # 출력하면 안 되는 값이나 Traceback이 결과에 없는지 확인합니다.
        self.assertNotIn("Traceback", result.stderr)

    # 첫 줄 이후 깨진 행을 둬 --limit 1이 불필요한 읽기를 하지 않는지 확인합니다.
    def test_limit_does_not_read_entire_transaction_file(self) -> None:
        # 파일의 첫 줄을 차지할 정상 거래 한 건을 저장합니다.
        self.service.add(self.transaction())
        # 정상 첫 줄 뒤에 손상 데이터를 추가하려고 거래 파일을 엽니다.
        with self.store.path("transactions").open("a", encoding="utf-8") as stream:
            # 조회 제한으로 읽지 않아야 할 손상 JSON 줄을 파일 끝에 추가합니다.
            stream.write("{bad trailing row\n")
        # --limit 1은 두 번째 줄을 파싱하지 않아야 한다.
        code, out, _ = self.run_cli("list", "--limit", "1")
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(code, 0)
        # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.
        self.assertIn("1건", out)
        # 실제 값과 기대값이 같아야 통과합니다.
        self.assertEqual(self.run_cli("list", "--limit", "2")[0], 1)


# 이 테스트 파일을 직접 실행했을 때만 아래 unittest 실행기를 시작합니다.
if __name__ == "__main__":
    # unittest가 테스트 메서드를 찾아 실행하고 결과를 출력하게 합니다.
    unittest.main()
