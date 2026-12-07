# tests/test_budget_app.py — 줄 번호와 # 주석으로 읽는 코드

[전체 목록](./README.md) · [실제 Python 파일](../../tests/test_budget_app.py) · [학습용 사본](../주석코드/tests/test_budget_app.py)

## 줄 번호가 붙은 전체 코드

왼쪽의 `1 |`, `2 |`는 아래 표와 대응하는 실제 파일의 줄 번호입니다. 빈 줄과 `#` 주석도 한 줄로 셉니다. 번호는 문서의 학습용 표시에만 붙였습니다. 실행할 때는 위 링크의 `.py` 파일을 사용하세요.

```text
  1 | # 회귀 테스트: 기능과 실패 시 데이터 보존을 함께 확인합니다.
  2 | # 모든 저장 작업은 TemporaryDirectory 안에서 하므로 실제 data에는 영향을 주지 않습니다.
  3 | # assertEqual은 값 일치, assertRaises는 예상 오류 발생을 검사합니다.
  4 | # 타입 힌트 평가를 늦춰 클래스 자신의 타입과 전방 참조를 안전하게 표기합니다.
  5 | from __future__ import annotations
  6 | 
  7 | # 쉼표·인용·개행을 직접 나누지 않고 표준 CSV 규칙으로 처리합니다.
  8 | import csv
  9 | # 테스트에서 화면 출력을 파일 대신 메모리 문자열에 수집합니다.
 10 | import io
 11 | # JSONL의 한 줄을 dict로 읽거나 JSON 문자열로 저장합니다.
 12 | import json
 13 | # 파일 디스크립터·잠금 플래그·fsync·원자적 파일 교체 같은 운영체제 기능입니다.
 14 | import os
 15 | # 실제 별도 Python 프로세스로 진입점과 종료 코드를 테스트합니다.
 16 | import subprocess
 17 | # 오류 출력 스트림과 프로세스 실행 관련 정보를 사용합니다.
 18 | import sys
 19 | # 임시 파일/폴더를 고유 이름으로 만들고 안전하게 정리합니다.
 20 | import tempfile
 21 | # 표준 라이브러리 테스트 실행기와 검증 메서드를 사용합니다.
 22 | import unittest
 23 | # 세 저장 파일의 ZIP 백업을 만들거나 테스트에서 검사합니다.
 24 | import zipfile
 25 | # 테스트 중 정상 출력과 오류 출력을 각각 수집합니다.
 26 | from contextlib import redirect_stderr, redirect_stdout
 27 | # 문자열 연결 대신 경로·파일 처리를 담당하는 표준 객체입니다.
 28 | from pathlib import Path
 29 | # 사용자 입력이나 파일 교체 실패를 테스트에서 통제합니다.
 30 | from unittest.mock import patch
 31 | 
 32 | # CLI의 main 함수를 모듈 실행 진입점에 연결합니다.
 33 | from budget_app.cli import main
 34 | # 테스트에서 모델 검증 함수와 예상 오류를 직접 확인합니다.
 35 | from budget_app.models import AppError, Transaction, positive, valid_date
 36 | # CLI 또는 테스트가 서비스 업무 규칙과 검색 조건 객체를 사용합니다.
 37 | from budget_app.service import BudgetService, Filters
 38 | # 테스트 데이터 초기화와 손상 시나리오를 구성하는 저장 도우미입니다.
 39 | from budget_app.storage import DataStore, read_jsonl, write_jsonl
 40 | 
 41 | 
 42 | # unittest가 test_로 시작하는 30개 메서드를 찾아 각각 독립된 데이터로 검증합니다.
 43 | class BudgetTests(unittest.TestCase):
 44 |     # 각 테스트 전에 임시 데이터 폴더를 만들고 초기 파일 및 서비스를 준비합니다.
 45 |     def setUp(self) -> None:
 46 |         # 이 테스트만 사용할 임시 폴더를 생성합니다.
 47 |         self.temporary = tempfile.TemporaryDirectory()
 48 |         # 테스트 성공·실패와 관계없이 임시 폴더를 정리하도록 등록합니다.
 49 |         self.addCleanup(self.temporary.cleanup)
 50 |         # 임시 폴더 이름을 Path 객체로 바꿔 테스트 경로의 기준으로 삼습니다.
 51 |         self.root = Path(self.temporary.name)
 52 |         # 실제 data와 분리된 임시 데이터 폴더용 DataStore를 만듭니다.
 53 |         self.store = DataStore(self.root / "data")
 54 |         # 저장 세션에 한 번 진입해 테스트에 필요한 초기 파일을 준비합니다.
 55 |         with self.store.session():
 56 |             # 세션 진입 자체로 초기화되므로 본문에서는 추가 작업을 하지 않습니다.
 57 |             pass
 58 |         # 임시 저장소를 사용하는 가계부 서비스를 만듭니다.
 59 |         self.service = BudgetService(self.store)
 60 | 
 61 |     # 테스트에 필요한 유효한 거래를 만드는 공통 도우미입니다.
 62 |     def transaction(self, day: str = "2024-01-15", amount: int = 15000,
 63 |                     # 시험 거래의 기본 카테고리·타입과 추가 문자열 옵션을 선언하고 Transaction 반환을 표기합니다.
 64 |                     category: str = "food", type: str = "expense", **kwargs: str) -> Transaction:
 65 |         # 주어진 날짜·금액·카테고리 등으로 검증된 시험 거래를 만들어 반환합니다.
 66 |         return Transaction.create(date=day, amount=amount, category=category, type=type, **kwargs)
 67 | 
 68 |     # 실제 키보드 대신 입력 목록을 제공하고 종료 코드·표준 출력·오류 출력을 수집합니다.
 69 |     def run_cli(self, *args: str, inputs: list[str] | None = None) -> tuple[int, str, str]:
 70 |         # 정상 출력과 오류 출력을 각각 수집할 메모리 문자열 스트림을 만듭니다.
 71 |         out, err = io.StringIO(), io.StringIO()
 72 |         # 출력을 메모리에 모으고 input 호출에 실제 키보드 대신 준비한 답 목록을 제공합니다.
 73 |         with redirect_stdout(out), redirect_stderr(err), patch("builtins.input", side_effect=inputs or []):
 74 |             # 임시 데이터 경로와 시험 인자로 CLI를 실행해 반환 코드를 받습니다.
 75 |             code = main(["--data-dir", str(self.store.directory), *args])
 76 |         # 반환 코드와 수집한 정상·오류 출력 문자열을 돌려줍니다.
 77 |         return code, out.getvalue(), err.getvalue()
 78 | 
 79 |     # 검증할 CSV를 임시 폴더에 만들어 경로를 반환하는 도우미입니다.
 80 |     def csv_file(self, rows: list[list[str]], header: tuple[str, ...] = ("date", "type", "category", "amount", "memo", "tags")) -> Path:
 81 |         # 임시 폴더 안에 시험 CSV를 만들 경로를 정합니다.
 82 |         path = self.root / "input.csv"
 83 |         # UTF-8 CSV 쓰기 스트림을 열고 개행 처리를 csv 모듈에 맡깁니다.
 84 |         with path.open("w", encoding="utf-8", newline="") as stream:
 85 |             # 표준 CSV 규칙으로 값을 쓸 writer를 만듭니다.
 86 |             writer = csv.writer(stream)
 87 |             # 시험하려는 열 이름들을 CSV 첫 행에 씁니다.
 88 |             writer.writerow(header)
 89 |             # 시험 데이터 행들을 CSV에 차례대로 씁니다.
 90 |             writer.writerows(rows)
 91 |         # 생성한 시험 CSV의 경로를 반환합니다.
 92 |         return path
 93 | 
 94 |     # 초기화가 세 저장 파일과 기본 카테고리를 만드는지 검증합니다.
 95 |     def test_initialization_creates_three_files_and_defaults(self) -> None:
 96 |         # 초기화되어야 하는 영구 저장 파일 세 개의 이름을 순회합니다.
 97 |         for name in self.store.FILES:
 98 |             # 필요한 저장 파일이 실제로 생성되었는지 확인합니다.
 99 |             self.assertTrue((self.store.directory / name).exists())
100 |         # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.
101 |         self.assertIn("food", self.service.categories())
102 | 
103 |     # 0바이트 카테고리 파일에 기본 이름이 재생성되는 정책을 확인합니다.
104 |     def test_empty_categories_reinitialized(self) -> None:
105 |         # 기본 카테고리 재생성 조건을 만들기 위해 카테고리 파일을 0바이트로 만듭니다.
106 |         self.store.path("categories").write_text("", encoding="utf-8")
107 |         # 세션에 다시 진입해 빈 카테고리 파일 초기화를 실행합니다.
108 |         with self.store.session():
109 |             # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.
110 |             self.assertIn("salary", self.service.categories())
111 | 
112 |     # 잘못된 날짜·윤년·금액 범위·bool·과도한 길이 입력을 검증합니다.
113 |     def test_invalid_dates_and_amounts(self) -> None:
114 |         # 없는 날짜·잘못된 자릿수·지원 범위 밖 연월 사례를 하나씩 시험합니다.
115 |         for value in ("2024-02-30", "2024-1-01", "0000-01-01", "2024-13-01"):
116 |             # 실패한 입력을 구분해 보고하고 각 입력에서 AppError가 발생해야 통과하게 합니다.
117 |             with self.subTest(value=value), self.assertRaises(AppError):
118 |                 # 잘못된 날짜를 실제 검증 함수에 전달합니다.
119 |                 valid_date(value)
120 |         # 실제 값과 기대값이 같아야 통과합니다.
121 |         self.assertEqual(valid_date("2024-02-29"), "2024-02-29")
122 |         # 0·음수·bool·소수·문자·과도한 길이·상한 초과 입력을 순회합니다.
123 |         for value in (0, -1, True, "1.5", "x", "9" * 5000, 9223372036854775808):
124 |             # 시험 입력 표시를 20글자로 줄이고 각각 양수 검증 오류가 나는지 확인합니다.
125 |             with self.subTest(value=str(value)[:20]), self.assertRaises(AppError):
126 |                 # 시험 값을 실제 양수 정수 검증 함수에 전달합니다.
127 |                 positive(value)
128 | 
129 |     # C/R: 추가 후 고유 id, 제너레이터 및 최신순 영구 저장을 확인합니다.
130 |     def test_add_persists_and_streams_in_date_order(self) -> None:
131 |         # 날짜 순서를 섞고 같은 날짜를 포함해 저장 정렬을 시험합니다.
132 |         for day in ("2024-01-15", "2024-02-01", "2024-01-01", "2024-01-15"):
133 |             # 해당 날짜의 새 거래를 임시 저장소에 추가합니다.
134 |             self.service.add(self.transaction(day))
135 |         # 저장된 거래를 순차 조회하는 반복자를 얻습니다.
136 |         iterator = self.service.transactions.iter_all()
137 |         # 같은 이터레이터 객체인지 비교해 반복자가 그대로 사용되는지 검사합니다.
138 |         self.assertIs(iter(iterator), iterator)
139 |         # 시험 거래의 정렬 키를 모아 기대 순서와 비교할 준비를 합니다.
140 |         keys = [t.key for t in iterator]
141 |         # 실제 값과 기대값이 같아야 통과합니다.
142 |         self.assertEqual(keys, sorted(keys, reverse=True))
143 |         # 실제 값과 기대값이 같아야 통과합니다.
144 |         self.assertEqual(len({t.id for t in BudgetService(self.store).transactions.iter_all()}), 4)
145 | 
146 |     # 유효하지 않은 카테고리·타입이 원본 파일을 바꾸지 않는지 확인합니다.
147 |     def test_invalid_category_and_type_do_not_write(self) -> None:
148 |         # 실패 전 원본 바이트를 보관해 나중에 단 한 바이트도 바뀌지 않았는지 비교합니다.
149 |         before = self.store.path("transactions").read_bytes()
150 |         # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.
151 |         with self.assertRaises(AppError):
152 |             # 미등록 카테고리 거래 추가를 시도해 서비스의 거부 경로를 실행합니다.
153 |             self.service.add(self.transaction(category="unknown"))
154 |         # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.
155 |         with self.assertRaises(AppError):
156 |             # 지원하지 않는 거래 타입으로 모델을 만들어 오류를 유도합니다.
157 |             self.transaction(type="other")
158 |         # 실제 값과 기대값이 같아야 통과합니다.
159 |         self.assertEqual(before, self.store.path("transactions").read_bytes())
160 | 
161 |     # U: 날짜 변경 시 순서 재배치와 메모·태그 비우기를 확인합니다.
162 |     def test_update_reorders_and_clears_optional_fields(self) -> None:
163 |         # 메모와 태그가 있는 수정 대상 시험 거래를 만듭니다.
164 |         transaction = self.transaction(memo="old", tags="a,b")
165 |         # 수정 전 시험 거래를 저장합니다.
166 |         self.service.add(transaction)
167 |         # 비교할 다른 날짜의 거래를 저장해 수정 후 재정렬을 확인합니다.
168 |         self.service.add(self.transaction("2024-02-01"))
169 |         # 날짜와 금액을 바꾸고 메모·태그를 비우는 수정 요청을 실행합니다.
170 |         self.service.update(transaction.id, {"date": "2024-03-01", "amount": "12", "memo": "", "tags": ""})
171 |         # 정렬 변경 뒤 맨 앞 거래를 읽어 수정 대상이 이동했는지 확인합니다.
172 |         first = next(self.service.transactions.iter_all())
173 |         # 실제 값과 기대값이 같아야 통과합니다.
174 |         self.assertEqual((first.id, first.amount, first.memo, first.tags), (transaction.id, 12, "", ()))
175 |         # 동일 거래를 더 오래된 날짜로 옮기는 수정도 실행합니다.
176 |         self.service.update(transaction.id, {"date": "2023-01-01"})
177 |         # 실제 값과 기대값이 같아야 통과합니다.
178 |         self.assertEqual(list(self.service.transactions.iter_all())[-1].id, transaction.id)
179 | 
180 |     # D: 삭제 성공 및 없는 id의 삭제·수정 거부를 검증합니다.
181 |     def test_delete_and_missing_id(self) -> None:
182 |         # 삭제할 시험 거래를 만듭니다.
183 |         transaction = self.transaction()
184 |         # 삭제 대상 거래를 임시 저장소에 저장합니다.
185 |         self.service.add(transaction)
186 |         # 저장한 거래의 실제 ID로 삭제를 실행합니다.
187 |         self.service.delete(transaction.id)
188 |         # 실제 값과 기대값이 같아야 통과합니다.
189 |         self.assertEqual(list(self.service.transactions.iter_all()), [])
190 |         # 없는 ID에 대한 삭제·수정을 각각 실행할 지연 호출 함수를 순회합니다.
191 |         for method in (lambda: self.service.delete("missing"), lambda: self.service.update("missing", {"memo": "x"})):
192 |             # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.
193 |             with self.assertRaisesRegex(AppError, "없는 데이터"):
194 |                 # 선택한 없는-ID 작업을 실행해 예상 오류를 유도합니다.
195 |                 method()
196 | 
197 |     # 잘못된 수정 요청 전후 파일 바이트를 비교해 원본 보존을 확인합니다.
198 |     def test_failed_update_preserves_bytes(self) -> None:
199 |         # 실패 전후 파일을 비교할 기준 거래를 만듭니다.
200 |         transaction = self.transaction()
201 |         # 오류 주입 전에 유효한 거래를 저장합니다.
202 |         self.service.add(transaction)
203 |         # 실패 전 원본 바이트를 보관해 나중에 단 한 바이트도 바뀌지 않았는지 비교합니다.
204 |         before = self.store.path("transactions").read_bytes()
205 |         # 잘못된 금액·날짜·카테고리와 수정 필드 없음 사례를 순회합니다.
206 |         for changes in ({"amount": "0"}, {"date": "wrong"}, {"category": "missing"}, {}):
207 |             # 각 실패 사례를 별도 표시하고 AppError가 발생해야 통과하게 합니다.
208 |             with self.subTest(changes=changes), self.assertRaises(AppError):
209 |                 # 잘못된 변경 사전으로 실제 수정 메서드를 호출합니다.
210 |                 self.service.update(transaction.id, changes)
211 |             # 실제 값과 기대값이 같아야 통과합니다.
212 |             self.assertEqual(before, self.store.path("transactions").read_bytes())
213 | 
214 |     # 날짜 경계 포함, AND 검색, 태그 중복 제거와 완전 일치를 확인합니다.
215 |     def test_search_combines_all_conditions_inclusively(self) -> None:
216 |         # 대소문자 메모와 중복 태그를 가진 검색 대상 거래를 만듭니다.
217 |         selected = self.transaction(memo="Lunch MEAL", tags="work,meal,work")
218 |         # 검색 조건에 맞아야 하는 거래를 저장합니다.
219 |         self.service.add(selected)
220 |         # 일부 조건만 맞는 다른 거래를 넣어 AND 검색을 확인합니다.
221 |         self.service.add(self.transaction("2024-01-16", memo="meal", tags="meal"))
222 |         # 하루 경계·타입·분류·메모·태그를 모두 지정한 검색 조건을 만듭니다.
223 |         filters = Filters(start="2024-01-15", end="2024-01-15", type="expense", category="food", q="meal", tag="work")
224 |         # 실제 값과 기대값이 같아야 통과합니다.
225 |         self.assertEqual(list(self.service.search(filters)), [selected])
226 |         # 실제 값과 기대값이 같아야 통과합니다.
227 |         self.assertEqual(selected.tags, ("work", "meal"))
228 |         # 실제 값과 기대값이 같아야 통과합니다.
229 |         self.assertEqual(list(self.service.search(Filters(tag="wor"))), [])
230 | 
231 |     # 역전된 기간·없는 월·월과 범위의 충돌을 거부하는지 확인합니다.
232 |     def test_invalid_filters(self) -> None:
233 |         # 역전 날짜 범위·잘못된 월·충돌 조건·잘못된 타입의 사전을 순회합니다.
234 |         for args in ({"start": "2024-03-01", "end": "2024-01-01"}, {"month": "2024-13"},
235 |                      # 월과 시작 날짜를 함께 지정한 충돌 사례를 반복할 잘못된 조건 목록에 포함합니다.
236 |                      {"month": "2024-01", "start": "2024-01-01"}):
237 |             # 각 잘못된 조건이 AppError를 내는지 독립적으로 검사합니다.
238 |             with self.subTest(args=args), self.assertRaises(AppError):
239 |                 # 사전의 키·값을 키워드 인자로 펼쳐 검색 조건 생성 검증을 실행합니다.
240 |                 Filters(**args)
241 | 
242 |     # 해당 월만 합산하고 TOP 제한·예산 사용률·초과 경고가 맞는지 검증합니다.
243 |     def test_summary_budget_and_warning(self) -> None:
244 |         # 요약 합계·카테고리 순위를 시험할 지출·수입 거래들을 순회합니다.
245 |         for transaction in (self.transaction(amount=100), self.transaction(amount=200, category="rent"),
246 |                             # 수입 거래와 다른 월의 거래를 더해 합계·월 필터 검증용 반복 대상을 완성합니다.
247 |                             self.transaction(amount=1000, category="salary", type="income"), self.transaction("2024-02-01")):
248 |             # 요약 검증에 사용할 거래를 하나씩 저장합니다.
249 |             self.service.add(transaction)
250 |         # 지출이 초과하게 될 월 예산 250원을 저장합니다.
251 |         self.service.set_budget("2024-01", "250")
252 |         # 해당 월의 실제 집계 결과를 서비스에서 얻습니다.
253 |         result = self.service.summary("2024-01")
254 |         # 실제 값과 기대값이 같아야 통과합니다.
255 |         self.assertEqual((result["income"], result["expense"], result["budget"]), (1000, 300, 250))
256 |         # 실제 값과 기대값이 같아야 통과합니다.
257 |         self.assertEqual(result["categories"], [("rent", 200), ("food", 100)])
258 |         # 상위 1개 카테고리를 표시하는 월 요약 CLI를 실행해 출력을 받습니다.
259 |         code, out, _ = self.run_cli("summary", "--month", "2024-01", "--top", "1")
260 |         # 실제 값과 기대값이 같아야 통과합니다.
261 |         self.assertEqual(code, 0)
262 |         # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.
263 |         self.assertIn("120.0%", out)
264 |         # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.
265 |         self.assertIn("예산 초과", out)
266 |         # 출력하면 안 되는 값이나 Traceback이 결과에 없는지 확인합니다.
267 |         self.assertNotIn("2) food", out)
268 | 
269 |     # 거래 없는 월도 데이터 없음과 설정 예산 0%를 출력하는지 확인합니다.
270 |     def test_empty_summary_still_shows_budget(self) -> None:
271 |         # 거래가 없는 2월에 예산 10원만 설정합니다.
272 |         self.service.set_budget("2024-02", 10)
273 |         # 빈 월의 요약 화면을 실행해 데이터 없음과 예산 표시를 검사할 준비를 합니다.
274 |         code, out, _ = self.run_cli("summary", "--month", "2024-02")
275 |         # 실제 값과 기대값이 같아야 통과합니다.
276 |         self.assertEqual(code, 0)
277 |         # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.
278 |         self.assertIn("데이터 없음", out)
279 |         # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.
280 |         self.assertIn("0.0%", out)
281 | 
282 |     # 중복 추가 거부와 사용 중 카테고리 삭제 보호를 확인합니다.
283 |     def test_category_usage_and_duplicate_guard(self) -> None:
284 |         # 시험용 leisure 카테고리를 한 번 등록합니다.
285 |         self.service.category_add("leisure")
286 |         # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.
287 |         with self.assertRaises(AppError):
288 |             # 같은 카테고리를 다시 등록해 중복 거부를 유도합니다.
289 |             self.service.category_add("leisure")
290 |         # 아직 거래가 사용하지 않는 leisure 카테고리를 삭제합니다.
291 |         self.service.category_remove("leisure")
292 |         # food 카테고리를 사용하는 거래를 저장합니다.
293 |         self.service.add(self.transaction())
294 |         # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.
295 |         with self.assertRaisesRegex(AppError, "사용 중"):
296 |             # 거래에서 사용 중인 food 삭제를 시도해 보호 규칙을 확인합니다.
297 |             self.service.category_remove("food")
298 | 
299 |     # CSV 가져오기→내보내기→재가져오기에서 한글·인용·개행·태그 보존을 확인합니다.
300 |     def test_import_and_export_roundtrip_unicode_quotes_and_tags(self) -> None:
301 |         # 한글·쉼표·큰따옴표·개행·여러 태그가 포함된 CSV를 만듭니다.
302 |         path = self.csv_file([["2024-01-01", "expense", "food", "1200", '한글, "메모"\n두 줄', "a,b"],
303 |                               # 두 번째 CSV 행에 월급 수입을 넣고 시험 CSV 생성 호출을 마칩니다.
304 |                               ["2024-01-31", "income", "salary", "3000", "월급", ""]])
305 |         # 실제 값과 기대값이 같아야 통과합니다.
306 |         self.assertEqual(self.service.import_csv(path), 2)
307 |         # 왕복 검증에 사용할 내보내기 CSV 경로를 정합니다.
308 |         exported = self.root / "export.csv"
309 |         # 실제 값과 기대값이 같아야 통과합니다.
310 |         self.assertEqual(self.service.export_csv(exported, Filters(month="2024-01")), 2)
311 |         # 내보낸 CSV를 표준 개행 처리로 다시 엽니다.
312 |         with exported.open(encoding="utf-8", newline="") as stream:
313 |             # 작은 시험 CSV를 행 사전 목록으로 읽어 필드 보존을 비교합니다.
314 |             rows = list(csv.DictReader(stream))
315 |         # 실제 값과 기대값이 같아야 통과합니다.
316 |         self.assertEqual(rows[1]["memo"], '한글, "메모"\n두 줄')
317 |         # 실제 값과 기대값이 같아야 통과합니다.
318 |         self.assertEqual(rows[1]["tags"], "a,b")
319 |         # 재가져오기를 검증할 두 번째 독립 데이터 폴더를 준비합니다.
320 |         second = DataStore(self.root / "second")
321 |         # 두 번째 저장소를 초기화하고 그 세션에서 재가져오기를 검증합니다.
322 |         with second.session():
323 |             # 실제 값과 기대값이 같아야 통과합니다.
324 |             self.assertEqual(BudgetService(second).import_csv(exported), 2)
325 | 
326 |     # 두 번째 행 실패 시 첫 번째 행도 반영되지 않는 전체 취소를 검증합니다.
327 |     def test_import_invalid_later_row_rolls_back_everything(self) -> None:
328 |         # 가져오기 실패 때 보존되어야 할 기존 거래를 저장합니다.
329 |         self.service.add(self.transaction())
330 |         # 실패 전 원본 바이트를 보관해 나중에 단 한 바이트도 바뀌지 않았는지 비교합니다.
331 |         before = self.store.path("transactions").read_bytes()
332 |         # 첫 행은 정상이고 뒤 행의 금액은 0인 실패용 CSV를 만듭니다.
333 |         path = self.csv_file([["2024-01-01", "expense", "food", "10", "valid", ""],
334 |                               # 두 번째 행에 금액 0을 넣어 앞 행 성공 뒤 전체 취소가 필요한 상황을 만듭니다.
335 |                               ["2024-01-02", "expense", "food", "0", "invalid", ""]])
336 |         # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.
337 |         with self.assertRaisesRegex(AppError, "CSV 3행"):
338 |             # 뒤 행에서 오류가 나야 하는 CSV 가져오기를 실행합니다.
339 |             self.service.import_csv(path)
340 |         # 실제 값과 기대값이 같아야 통과합니다.
341 |         self.assertEqual(before, self.store.path("transactions").read_bytes())
342 |         # 실제 값과 기대값이 같아야 통과합니다.
343 |         self.assertEqual(list(self.store.directory.glob(".import-*")), [])
344 | 
345 |     # 중복 헤더·미등록 카테고리·깨진 인코딩을 안전하게 거부하는지 확인합니다.
346 |     def test_import_bad_headers_unknown_category_and_bad_encoding(self) -> None:
347 |         # amount 헤더가 두 번 있는 잘못된 CSV를 만듭니다.
348 |         path = self.csv_file([], header=("date", "type", "category", "amount", "amount"))
349 |         # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.
350 |         with self.assertRaises(AppError):
351 |             # 중복 헤더를 실제 가져오기 함수에 넘겨 검증 오류를 유도합니다.
352 |             self.service.import_csv(path)
353 |         # 등록되지 않은 카테고리를 참조하는 CSV를 만듭니다.
354 |         path = self.csv_file([["2024-01-01", "expense", "missing", "10", "", ""]])
355 |         # 두 값이 달라야 통과합니다. 오류 코드 검사에서는 0과 다름을 확인합니다.
356 |         self.assertNotEqual(self.run_cli("import", "--from", str(path))[0], 0)
357 |         # CSV를 UTF-8로 해석할 수 없는 바이트로 바꿔 인코딩 오류를 재현합니다.
358 |         path.write_bytes(b"\xff\xff")
359 |         # 잘못된 인코딩 CSV를 CLI로 가져오고 종료 코드와 오류 출력을 받습니다.
360 |         code, _, err = self.run_cli("import", "--from", str(path))
361 |         # 두 값이 달라야 통과합니다. 오류 코드 검사에서는 0과 다름을 확인합니다.
362 |         self.assertNotEqual(code, 0)
363 |         # 출력하면 안 되는 값이나 Traceback이 결과에 없는지 확인합니다.
364 |         self.assertNotIn("Traceback", err)
365 | 
366 |     # 선택 열이 없거나 UTF-8 BOM이 있는 정상 CSV를 허용하는지 확인합니다.
367 |     def test_optional_csv_columns_and_bom(self) -> None:
368 |         # 선택 열인 memo·tags 없이 필수 네 열만 가진 정상 CSV를 만듭니다.
369 |         path = self.csv_file([["2024-01-01", "expense", "food", "1"]], header=("date", "type", "category", "amount"))
370 |         # UTF-8 BOM 바이트를 CSV 앞에 붙여 BOM 허용 여부를 시험합니다.
371 |         path.write_bytes(b"\xef\xbb\xbf" + path.read_bytes())
372 |         # 실제 값과 기대값이 같아야 통과합니다.
373 |         self.assertEqual(self.service.import_csv(path), 1)
374 | 
375 |     # 기간 없는 내보내기와 실제 저장 파일 덮어쓰기를 막는지 검증합니다.
376 |     def test_export_requires_period_and_protects_data(self) -> None:
377 |         # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.
378 |         with self.assertRaises(AppError):
379 |             # 기간이 없는 내보내기를 실행해 필수 기간 검사 오류를 유도합니다.
380 |             self.service.export_csv(self.root / "out.csv", Filters())
381 |         # 실제 저장 파일 세 개를 각각 내보내기 대상으로 지정해 봅니다.
382 |         for name in self.store.FILES:
383 |             # 현재 보호 대상 파일의 전체 경로를 만듭니다.
384 |             path = self.store.directory / name
385 |             # 실패 전 원본 바이트를 보관해 나중에 단 한 바이트도 바뀌지 않았는지 비교합니다.
386 |             before = path.read_bytes()
387 |             # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.
388 |             with self.assertRaises(AppError):
389 |                 # 저장 파일을 덮어쓸 출력 대상으로 지정해 차단되는지 확인합니다.
390 |                 self.service.export_csv(path, Filters(month="2024-01"))
391 |             # 실제 값과 기대값이 같아야 통과합니다.
392 |             self.assertEqual(before, path.read_bytes())
393 | 
394 |     # 기간 경계를 포함하며 결과 0건이어도 CSV 헤더는 만드는지 확인합니다.
395 |     def test_export_range_and_empty_header(self) -> None:
396 |         # 기간 경계 내보내기 검증에 사용할 기준 거래를 저장합니다.
397 |         self.service.add(self.transaction())
398 |         # 기간 조건을 달리하여 내보낼 시험 CSV 경로를 정합니다.
399 |         path = self.root / "out.csv"
400 |         # 실제 값과 기대값이 같아야 통과합니다.
401 |         self.assertEqual(self.service.export_csv(path, Filters(start="2024-01-15", end="2024-01-15")), 1)
402 |         # 실제 값과 기대값이 같아야 통과합니다.
403 |         self.assertEqual(self.service.export_csv(path, Filters(month="2023-01")), 0)
404 |         # 실제 값과 기대값이 같아야 통과합니다.
405 |         self.assertEqual(len(path.read_text(encoding="utf-8").splitlines()), 1)
406 | 
407 |     # 쓰기 도중 오류와 os.replace 실패를 주입해 원본·임시 파일 정리를 검증합니다.
408 |     def test_atomic_write_failure_does_not_truncate_original(self) -> None:
409 |         # 쓰기 실패 뒤에도 남아 있어야 할 유효한 거래를 저장합니다.
410 |         self.service.add(self.transaction())
411 |         # 오류 전후 바이트를 비교할 거래 파일 경로를 얻습니다.
412 |         path = self.store.path("transactions")
413 |         # 실패 전 원본 바이트를 보관해 나중에 단 한 바이트도 바뀌지 않았는지 비교합니다.
414 |         before = path.read_bytes()
415 |         # 일부 기록 뒤 고의 오류를 내는 제너레이터로 저장 실패를 재현합니다.
416 |         def records():
417 |             # 쓰기가 일부 진행된 상태를 만들기 위해 레코드 하나를 먼저 제공합니다.
418 |             yield {"partial": True}
419 |             # 다음 레코드를 요청할 때 디스크 실패를 흉내 낸 오류를 발생시킵니다.
420 |             raise OSError("simulated disk failure")
421 |         # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.
422 |         with self.assertRaises(OSError):
423 |             # 중간에 실패하는 레코드 반복자로 JSONL 쓰기를 실제 실행합니다.
424 |             write_jsonl(path, records())
425 |         # 실제 값과 기대값이 같아야 통과합니다.
426 |         self.assertEqual(path.read_bytes(), before)
427 |         # 실제 사용자 입력/운영체제 기능을 대신하는 조건을 주입해 실패 경로를 재현합니다.
428 |         with patch("budget_app.storage.os.replace", side_effect=PermissionError("simulated replace failure")):
429 |             # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.
430 |             with self.assertRaises(PermissionError):
431 |                 # 파일 교체를 실패시키는 mock 아래에서 거래 저장을 실행합니다.
432 |                 self.service.add(self.transaction())
433 |         # 실제 값과 기대값이 같아야 통과합니다.
434 |         self.assertEqual(path.read_bytes(), before)
435 |         # 실제 값과 기대값이 같아야 통과합니다.
436 |         self.assertEqual(list(self.store.directory.glob(".budget-*.tmp")), [])
437 | 
438 |     # 파일 뒤쪽 손상을 만났을 때 새 저장으로 손상 원본을 덮어쓰지 않는지 확인합니다.
439 |     def test_corruption_during_rewrite_preserves_original(self) -> None:
440 |         # 뒤쪽 데이터 손상을 시험하기 전에 정상 거래 한 건을 저장합니다.
441 |         self.service.add(self.transaction())
442 |         # 손상 데이터를 덧붙일 임시 거래 파일 경로를 얻습니다.
443 |         path = self.store.path("transactions")
444 |         # 정상 거래를 보존하면서 파일 끝에 내용을 추가하는 모드로 엽니다.
445 |         with path.open("a", encoding="utf-8") as stream:
446 |             # 정상 JSON이 아닌 줄을 추가해 저장 데이터 손상을 재현합니다.
447 |             stream.write("{broken\n")
448 |         # 실패 전 원본 바이트를 보관해 나중에 단 한 바이트도 바뀌지 않았는지 비교합니다.
449 |         before = path.read_bytes()
450 |         # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.
451 |         with self.assertRaises(AppError):
452 |             # 손상 파일을 읽어야 하는 추가 저장을 실행해 원본 보존 경로를 확인합니다.
453 |             self.service.add(self.transaction())
454 |         # 실제 값과 기대값이 같아야 통과합니다.
455 |         self.assertEqual(before, path.read_bytes())
456 | 
457 |     # 필드 누락과 정렬 손상이 거래 읽기에서 보고되는지 확인합니다.
458 |     def test_invalid_schema_and_sort_order_are_reported(self) -> None:
459 |         # 스키마와 정렬 손상을 재현할 시험 거래 파일 경로를 얻습니다.
460 |         path = self.store.path("transactions")
461 |         # 필수 필드가 없는 레코드와 오름차순 거래 배열을 차례대로 시험합니다.
462 |         for rows in ([{"id": "bad"}], [self.transaction("2024-01-01").record(), self.transaction("2024-02-01").record()]):
463 |             # 시험할 손상 구조를 JSONL 파일로 기록합니다.
464 |             write_jsonl(path, rows)
465 |             # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.
466 |             with self.assertRaises(AppError):
467 |                 # 거래 반복자를 끝까지 소비해 손상 검증이 실제 실행되게 합니다.
468 |                 list(self.service.transactions.iter_all())
469 | 
470 |     # 두 번째 세션을 막고 정상·예외 종료에서 잠금을 정리하는지 검증합니다.
471 |     def test_lock_blocks_second_command_and_cleans_up(self) -> None:
472 |         # 첫 번째 세션으로 데이터 폴더의 잠금을 보유합니다.
473 |         with self.store.session():
474 |             # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.
475 |             with self.assertRaises(AppError):
476 |                 # 같은 폴더에 두 번째 세션 진입을 시도해 잠금 충돌을 유도합니다.
477 |                 with DataStore(self.store.directory).session():
478 |                     # 두 번째 세션에 진입했다면 잠금이 우회된 것이므로 테스트를 실패시킵니다.
479 |                     self.fail("lock bypass")
480 |         # 정리 후 잠금 파일 등이 남아 있지 않아야 합니다.
481 |         self.assertFalse((self.store.directory / ".budget.lock").exists())
482 |         # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.
483 |         with self.assertRaises(RuntimeError):
484 |             # 예외 종료 때도 잠금이 정리되는지 검사할 세션을 엽니다.
485 |             with self.store.session():
486 |                 # 세션 본문에서 고의 오류를 발생시켜 finally의 잠금 정리를 시험합니다.
487 |                 raise RuntimeError("test")
488 |         # 정리 후 잠금 파일 등이 남아 있지 않아야 합니다.
489 |         self.assertFalse((self.store.directory / ".budget.lock").exists())
490 | 
491 |     # 백업 이름 구별 및 ZIP 안의 세 파일 이름·바이트 일치를 확인합니다.
492 |     def test_backup_contains_all_persistent_files(self) -> None:
493 |         # 백업 내용과 비교할 거래를 먼저 저장합니다.
494 |         self.service.add(self.transaction())
495 |         # 실제 ZIP 백업을 만들고 생성된 경로를 받습니다.
496 |         path = self.service.backup()
497 |         # 두 값이 달라야 통과합니다. 오류 코드 검사에서는 0과 다름을 확인합니다.
498 |         self.assertNotEqual(path, self.service.backup())
499 |         # 생성한 ZIP을 열어 내부 파일 목록과 내용을 검사합니다.
500 |         with zipfile.ZipFile(path) as archive:
501 |             # 실제 값과 기대값이 같아야 통과합니다.
502 |             self.assertEqual(set(archive.namelist()), set(self.store.FILES))
503 |             # 영구 저장 파일 세 개를 하나씩 원본 바이트와 비교합니다.
504 |             for name in self.store.FILES:
505 |                 # 실제 값과 기대값이 같아야 통과합니다.
506 |                 self.assertEqual(archive.read(name), (self.store.directory / name).read_bytes())
507 | 
508 |     # 대화형 입력 저장과 --limit 1이 한 건만 출력하는지 확인합니다.
509 |     def test_interactive_add_and_list_limit(self) -> None:
510 |         # 대화형 add 질문 순서에 맞춘 모의 답변 여섯 개를 준비합니다.
511 |         inputs = ["2024-01-15", "expense", "food", "15000", "점심", "meal"]
512 |         # 모의 답변으로 add를 실행하고 저장 결과 출력을 받습니다.
513 |         code, out, _ = self.run_cli("add", inputs=inputs)
514 |         # 실제 값과 기대값이 같아야 통과합니다.
515 |         self.assertEqual(code, 0)
516 |         # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.
517 |         self.assertIn("id=TX-", out)
518 |         # 목록 제한이 실제로 작동하는지 확인하기 위해 거래를 추가합니다.
519 |         self.service.add(self.transaction())
520 |         # 최대 한 건만 출력하도록 list 명령을 실행합니다.
521 |         code, out, _ = self.run_cli("list", "--limit", "1")
522 |         # 실제 값과 기대값이 같아야 통과합니다.
523 |         self.assertEqual(code, 0)
524 |         # 실제 값과 기대값이 같아야 통과합니다.
525 |         self.assertEqual(out.count("TX-"), 1)
526 | 
527 |     # 없는 id와 EOF 취소에서 힌트·종료 코드·스택트레이스 생략을 확인합니다.
528 |     def test_cli_error_and_cancel_have_no_traceback(self) -> None:
529 |         # 없는 ID 삭제를 CLI로 실행해 실패 코드와 안내 문구를 받습니다.
530 |         code, _, err = self.run_cli("delete", "--id", "unknown")
531 |         # 실제 값과 기대값이 같아야 통과합니다.
532 |         self.assertEqual(code, 1)
533 |         # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.
534 |         self.assertIn("[힌트]", err)
535 |         # 출력하면 안 되는 값이나 Traceback이 결과에 없는지 확인합니다.
536 |         self.assertNotIn("Traceback", err)
537 |         # 실제 사용자 입력/운영체제 기능을 대신하는 조건을 주입해 실패 경로를 재현합니다.
538 |         with patch("builtins.input", side_effect=EOFError), redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()):
539 |             # 실제 값과 기대값이 같아야 통과합니다.
540 |             self.assertEqual(main(["--data-dir", str(self.store.directory), "add"]), 130)
541 | 
542 |     # 카테고리·예산·검색 명령을 CLI 경로로 검증합니다.
543 |     def test_cli_budget_category_and_search(self) -> None:
544 |         # 실제 값과 기대값이 같아야 통과합니다.
545 |         self.assertEqual(self.run_cli("category", "add", inputs=["취미"])[0], 0)
546 |         # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.
547 |         self.assertIn("취미", self.run_cli("category", "list")[1])
548 |         # 실제 값과 기대값이 같아야 통과합니다.
549 |         self.assertEqual(self.run_cli("category", "remove", inputs=["취미"])[0], 0)
550 |         # 실제 값과 기대값이 같아야 통과합니다.
551 |         self.assertEqual(self.run_cli("budget", "set", "--month", "2024-01", "--amount", "100")[0], 0)
552 |         # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.
553 |         self.assertIn("100원", self.run_cli("budget", "show", "--month", "2024-01")[1])
554 |         # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.
555 |         self.assertIn("데이터 없음", self.run_cli("search", "--q", "none")[1])
556 | 
557 |     # 여러 CLI 명령을 이어 실행해 거래 변경과 입출력 연결을 검증합니다.
558 |     def test_cli_update_delete_export_import_and_backup(self) -> None:
559 |         # 여러 명령을 연달아 적용할 시험 거래를 만듭니다.
560 |         t = self.transaction()
561 |         # 통합 시나리오의 시작 거래를 저장합니다.
562 |         self.service.add(t)
563 |         # 실제 값과 기대값이 같아야 통과합니다.
564 |         self.assertEqual(self.run_cli("update", "--id", t.id, "--memo", "new")[0], 0)
565 |         # 실제 값과 기대값이 같아야 통과합니다.
566 |         self.assertEqual(self.service.transactions.find(t.id).memo, "new")
567 |         # CLI의 --out 인자로 전달할 CSV 경로 문자열을 만듭니다.
568 |         out = str(self.root / "out.csv")
569 |         # 실제 값과 기대값이 같아야 통과합니다.
570 |         self.assertEqual(self.run_cli("export", "--out", out, "--month", "2024-01")[0], 0)
571 |         # 실제 값과 기대값이 같아야 통과합니다.
572 |         self.assertEqual(self.run_cli("delete", "--id", t.id)[0], 0)
573 |         # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.
574 |         self.assertIn("imported=1", self.run_cli("import", "--from", out)[1])
575 |         # 실제 값과 기대값이 같아야 통과합니다.
576 |         self.assertEqual(self.run_cli("backup")[0], 0)
577 | 
578 |     # 실제 별도 Python 프로세스로 모든 --help와 인자 오류 코드 2를 확인합니다.
579 |     def test_subprocess_entrypoint_exit_codes_and_all_help(self) -> None:
580 |         # 전체·하위 명령 각각의 --help를 시험할 인자 목록들을 준비합니다.
581 |         commands = [[], ["add"], ["list"], ["search"], ["summary"], ["update"], ["delete"],
582 |                     # CSV 입출력·백업과 예산 하위 명령의 도움말 검증 대상을 목록에 추가합니다.
583 |                     ["import"], ["export"], ["backup"], ["budget"], ["budget", "set"], ["budget", "show"],
584 |                     # 카테고리 전체·추가·목록·삭제의 도움말 검증 대상을 추가하고 목록을 닫습니다.
585 |                     ["category"], ["category", "add"], ["category", "list"], ["category", "remove"]]
586 |         # 현재 환경을 복사하고 자식 Python의 표준 입출력 인코딩을 UTF-8로 지정합니다.
587 |         env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
588 |         # 준비한 각 명령 경로에 대해 실제 프로세스 실행을 반복합니다.
589 |         for command in commands:
590 |             # 현재 테스트와 같은 Python으로 가계부 도움말을 실행하고 출력·종료 코드를 수집합니다.
591 |             result = subprocess.run([sys.executable, "-m", "budget_app", *command, "--help"],
592 |                                     # 자식 프로세스 출력을 수집하고 UTF-8로 해석하며 준비한 환경을 전달합니다.
593 |                                     capture_output=True, encoding="utf-8", env=env)
594 |             # 실제 값과 기대값이 같아야 통과합니다.
595 |             self.assertEqual(result.returncode, 0, result.stderr)
596 |         # 필수 --id가 없는 delete를 실제 프로세스로 실행해 문법 오류 코드 2를 검사합니다.
597 |         result = subprocess.run([sys.executable, "-m", "budget_app", "delete"], capture_output=True, encoding="utf-8", env=env)
598 |         # 실제 값과 기대값이 같아야 통과합니다.
599 |         self.assertEqual(result.returncode, 2)
600 |         # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.
601 |         self.assertIn("[힌트]", result.stderr)
602 |         # 출력하면 안 되는 값이나 Traceback이 결과에 없는지 확인합니다.
603 |         self.assertNotIn("Traceback", result.stderr)
604 | 
605 |     # 첫 줄 이후 깨진 행을 둬 --limit 1이 불필요한 읽기를 하지 않는지 확인합니다.
606 |     def test_limit_does_not_read_entire_transaction_file(self) -> None:
607 |         # 파일의 첫 줄을 차지할 정상 거래 한 건을 저장합니다.
608 |         self.service.add(self.transaction())
609 |         # 정상 첫 줄 뒤에 손상 데이터를 추가하려고 거래 파일을 엽니다.
610 |         with self.store.path("transactions").open("a", encoding="utf-8") as stream:
611 |             # 조회 제한으로 읽지 않아야 할 손상 JSON 줄을 파일 끝에 추가합니다.
612 |             stream.write("{bad trailing row\n")
613 |         # --limit 1은 두 번째 줄을 파싱하지 않아야 한다.
614 |         code, out, _ = self.run_cli("list", "--limit", "1")
615 |         # 실제 값과 기대값이 같아야 통과합니다.
616 |         self.assertEqual(code, 0)
617 |         # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.
618 |         self.assertIn("1건", out)
619 |         # 실제 값과 기대값이 같아야 통과합니다.
620 |         self.assertEqual(self.run_cli("list", "--limit", "2")[0], 1)
621 | 
622 | 
623 | # 이 테스트 파일을 직접 실행했을 때만 아래 unittest 실행기를 시작합니다.
624 | if __name__ == "__main__":
625 |     # unittest가 테스트 메서드를 찾아 실행하고 결과를 출력하게 합니다.
626 |     unittest.main()
```

## 주요 이름과 값의 뜻

| 이름 | 이 파일에서의 의미 |
| --- | --- |
| `args` | *args는 위치 인자를 순서대로 모은 tuple입니다. |
| `kwargs` | **kwargs는 이름을 붙인 인자들을 모은 dict입니다. |
| `self` | 현재 메서드를 호출한 인스턴스 자신을 가리킵니다. |
| `changes` | 사용자가 지정한 수정 필드와 새 값을 담은 사전입니다. |
| `transaction` | 거래 한 건을 나타내는 Transaction 객체입니다. |
| `filters` | 검색·내보내기에 적용할 조건을 묶은 Filters 객체입니다. |

## 줄 번호별 설명

주석·빈 줄을 포함해 총 626줄입니다. 예를 들어 코드 왼쪽의 1번은 표의 1번과 같은 줄입니다. VS Code에서는 Ctrl+G로 실제 줄 번호를 입력할 수 있습니다.

| 줄 | 실제 코드 | 이 줄의 역할 | 코드 문법·값 해석 |
| ---: | --- | --- | --- |
| [1](../주석코드/tests/test_budget_app.py#L1) | <code># 회귀 테스트: 기능과 실패 시 데이터 보존을 함께 확인합니다.</code> | 회귀 테스트: 기능과 실패 시 데이터 보존을 함께 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [2](../주석코드/tests/test_budget_app.py#L2) | <code># 모든 저장 작업은 TemporaryDirectory 안에서 하므로 실제 data에는 영향을 주지 않습니다.</code> | 모든 저장 작업은 TemporaryDirectory 안에서 하므로 실제 data에는 영향을 주지 않습니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [3](../주석코드/tests/test_budget_app.py#L3) | <code># assertEqual은 값 일치, assertRaises는 예상 오류 발생을 검사합니다.</code> | assertEqual은 값 일치, assertRaises는 예상 오류 발생을 검사합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [4](../주석코드/tests/test_budget_app.py#L4) | <code># 타입 힌트 평가를 늦춰 클래스 자신의 타입과 전방 참조를 안전하게 표기합니다.</code> | 타입 힌트 평가를 늦춰 클래스 자신의 타입과 전방 참조를 안전하게 표기합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [5](../주석코드/tests/test_budget_app.py#L5) | <code>from __future__ import annotations</code> | 타입 힌트 평가를 늦춰 클래스 자신의 타입과 전방 참조를 안전하게 표기합니다. | annotations 향후 동작을 활성화하는 컴파일 지시입니다. 타입 힌트 평가를 늦춰 전방 참조를 표현할 수 있게 합니다. |
| [6](../주석코드/tests/test_budget_app.py#L6) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [7](../주석코드/tests/test_budget_app.py#L7) | <code># 쉼표·인용·개행을 직접 나누지 않고 표준 CSV 규칙으로 처리합니다.</code> | 쉼표·인용·개행을 직접 나누지 않고 표준 CSV 규칙으로 처리합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [8](../주석코드/tests/test_budget_app.py#L8) | <code>import csv</code> | 쉼표·인용·개행을 직접 나누지 않고 표준 CSV 규칙으로 처리합니다. | csv 모듈을 가져와 코드에서 사용할 수 있게 합니다. |
| [9](../주석코드/tests/test_budget_app.py#L9) | <code># 테스트에서 화면 출력을 파일 대신 메모리 문자열에 수집합니다.</code> | 테스트에서 화면 출력을 파일 대신 메모리 문자열에 수집합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [10](../주석코드/tests/test_budget_app.py#L10) | <code>import io</code> | 테스트에서 화면 출력을 파일 대신 메모리 문자열에 수집합니다. | io 모듈을 가져와 코드에서 사용할 수 있게 합니다. |
| [11](../주석코드/tests/test_budget_app.py#L11) | <code># JSONL의 한 줄을 dict로 읽거나 JSON 문자열로 저장합니다.</code> | JSONL의 한 줄을 dict로 읽거나 JSON 문자열로 저장합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [12](../주석코드/tests/test_budget_app.py#L12) | <code>import json</code> | JSONL의 한 줄을 dict로 읽거나 JSON 문자열로 저장합니다. | json 모듈을 가져와 코드에서 사용할 수 있게 합니다. |
| [13](../주석코드/tests/test_budget_app.py#L13) | <code># 파일 디스크립터·잠금 플래그·fsync·원자적 파일 교체 같은 운영체제 기능입니다.</code> | 파일 디스크립터·잠금 플래그·fsync·원자적 파일 교체 같은 운영체제 기능입니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [14](../주석코드/tests/test_budget_app.py#L14) | <code>import os</code> | 파일 디스크립터·잠금 플래그·fsync·원자적 파일 교체 같은 운영체제 기능입니다. | os 모듈을 가져와 코드에서 사용할 수 있게 합니다. |
| [15](../주석코드/tests/test_budget_app.py#L15) | <code># 실제 별도 Python 프로세스로 진입점과 종료 코드를 테스트합니다.</code> | 실제 별도 Python 프로세스로 진입점과 종료 코드를 테스트합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [16](../주석코드/tests/test_budget_app.py#L16) | <code>import subprocess</code> | 실제 별도 Python 프로세스로 진입점과 종료 코드를 테스트합니다. | subprocess 모듈을 가져와 코드에서 사용할 수 있게 합니다. |
| [17](../주석코드/tests/test_budget_app.py#L17) | <code># 오류 출력 스트림과 프로세스 실행 관련 정보를 사용합니다.</code> | 오류 출력 스트림과 프로세스 실행 관련 정보를 사용합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [18](../주석코드/tests/test_budget_app.py#L18) | <code>import sys</code> | 오류 출력 스트림과 프로세스 실행 관련 정보를 사용합니다. | sys 모듈을 가져와 코드에서 사용할 수 있게 합니다. |
| [19](../주석코드/tests/test_budget_app.py#L19) | <code># 임시 파일/폴더를 고유 이름으로 만들고 안전하게 정리합니다.</code> | 임시 파일/폴더를 고유 이름으로 만들고 안전하게 정리합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [20](../주석코드/tests/test_budget_app.py#L20) | <code>import tempfile</code> | 임시 파일/폴더를 고유 이름으로 만들고 안전하게 정리합니다. | tempfile 모듈을 가져와 코드에서 사용할 수 있게 합니다. |
| [21](../주석코드/tests/test_budget_app.py#L21) | <code># 표준 라이브러리 테스트 실행기와 검증 메서드를 사용합니다.</code> | 표준 라이브러리 테스트 실행기와 검증 메서드를 사용합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [22](../주석코드/tests/test_budget_app.py#L22) | <code>import unittest</code> | 표준 라이브러리 테스트 실행기와 검증 메서드를 사용합니다. | unittest 모듈을 가져와 코드에서 사용할 수 있게 합니다. |
| [23](../주석코드/tests/test_budget_app.py#L23) | <code># 세 저장 파일의 ZIP 백업을 만들거나 테스트에서 검사합니다.</code> | 세 저장 파일의 ZIP 백업을 만들거나 테스트에서 검사합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [24](../주석코드/tests/test_budget_app.py#L24) | <code>import zipfile</code> | 세 저장 파일의 ZIP 백업을 만들거나 테스트에서 검사합니다. | zipfile 모듈을 가져와 코드에서 사용할 수 있게 합니다. |
| [25](../주석코드/tests/test_budget_app.py#L25) | <code># 테스트 중 정상 출력과 오류 출력을 각각 수집합니다.</code> | 테스트 중 정상 출력과 오류 출력을 각각 수집합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [26](../주석코드/tests/test_budget_app.py#L26) | <code>from contextlib import redirect_stderr, redirect_stdout</code> | 테스트 중 정상 출력과 오류 출력을 각각 수집합니다. | contextlib에서 redirect_stderr, redirect_stdout 이름을 가져옵니다. |
| [27](../주석코드/tests/test_budget_app.py#L27) | <code># 문자열 연결 대신 경로·파일 처리를 담당하는 표준 객체입니다.</code> | 문자열 연결 대신 경로·파일 처리를 담당하는 표준 객체입니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [28](../주석코드/tests/test_budget_app.py#L28) | <code>from pathlib import Path</code> | 문자열 연결 대신 경로·파일 처리를 담당하는 표준 객체입니다. | pathlib에서 Path 이름을 가져옵니다. |
| [29](../주석코드/tests/test_budget_app.py#L29) | <code># 사용자 입력이나 파일 교체 실패를 테스트에서 통제합니다.</code> | 사용자 입력이나 파일 교체 실패를 테스트에서 통제합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [30](../주석코드/tests/test_budget_app.py#L30) | <code>from unittest.mock import patch</code> | 사용자 입력이나 파일 교체 실패를 테스트에서 통제합니다. | unittest.mock에서 patch 이름을 가져옵니다. |
| [31](../주석코드/tests/test_budget_app.py#L31) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [32](../주석코드/tests/test_budget_app.py#L32) | <code># CLI의 main 함수를 모듈 실행 진입점에 연결합니다.</code> | CLI의 main 함수를 모듈 실행 진입점에 연결합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [33](../주석코드/tests/test_budget_app.py#L33) | <code>from budget_app.cli import main</code> | CLI의 main 함수를 모듈 실행 진입점에 연결합니다. | budget_app.cli에서 main 이름을 가져옵니다. |
| [34](../주석코드/tests/test_budget_app.py#L34) | <code># 테스트에서 모델 검증 함수와 예상 오류를 직접 확인합니다.</code> | 테스트에서 모델 검증 함수와 예상 오류를 직접 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [35](../주석코드/tests/test_budget_app.py#L35) | <code>from budget_app.models import AppError, Transaction, positive, valid_date</code> | 테스트에서 모델 검증 함수와 예상 오류를 직접 확인합니다. | budget_app.models에서 AppError, Transaction, positive, valid_date 이름을 가져옵니다. |
| [36](../주석코드/tests/test_budget_app.py#L36) | <code># CLI 또는 테스트가 서비스 업무 규칙과 검색 조건 객체를 사용합니다.</code> | CLI 또는 테스트가 서비스 업무 규칙과 검색 조건 객체를 사용합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [37](../주석코드/tests/test_budget_app.py#L37) | <code>from budget_app.service import BudgetService, Filters</code> | CLI 또는 테스트가 서비스 업무 규칙과 검색 조건 객체를 사용합니다. | budget_app.service에서 BudgetService, Filters 이름을 가져옵니다. |
| [38](../주석코드/tests/test_budget_app.py#L38) | <code># 테스트 데이터 초기화와 손상 시나리오를 구성하는 저장 도우미입니다.</code> | 테스트 데이터 초기화와 손상 시나리오를 구성하는 저장 도우미입니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [39](../주석코드/tests/test_budget_app.py#L39) | <code>from budget_app.storage import DataStore, read_jsonl, write_jsonl</code> | 테스트 데이터 초기화와 손상 시나리오를 구성하는 저장 도우미입니다. | budget_app.storage에서 DataStore, read_jsonl, write_jsonl 이름을 가져옵니다. |
| [40](../주석코드/tests/test_budget_app.py#L40) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [41](../주석코드/tests/test_budget_app.py#L41) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [42](../주석코드/tests/test_budget_app.py#L42) | <code># unittest가 test_로 시작하는 30개 메서드를 찾아 각각 독립된 데이터로 검증합니다.</code> | unittest가 test_로 시작하는 30개 메서드를 찾아 각각 독립된 데이터로 검증합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [43](../주석코드/tests/test_budget_app.py#L43) | <code>class BudgetTests(unittest.TestCase):</code> | unittest가 test_로 시작하는 30개 메서드를 찾아 각각 독립된 데이터로 검증합니다. | BudgetTests 클래스를 정의합니다. 상속 대상: unittest.TestCase. |
| [44](../주석코드/tests/test_budget_app.py#L44) | <code>    # 각 테스트 전에 임시 데이터 폴더를 만들고 초기 파일 및 서비스를 준비합니다.</code> | 각 테스트 전에 임시 데이터 폴더를 만들고 초기 파일 및 서비스를 준비합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [45](../주석코드/tests/test_budget_app.py#L45) | <code>    def setUp(self) -&gt; None:</code> | 각 테스트 전에 임시 데이터 폴더를 만들고 초기 파일 및 서비스를 준비합니다. | setUp 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [46](../주석코드/tests/test_budget_app.py#L46) | <code>        # 이 테스트만 사용할 임시 폴더를 생성합니다.</code> | 이 테스트만 사용할 임시 폴더를 생성합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [47](../주석코드/tests/test_budget_app.py#L47) | <code>        self.temporary = tempfile.TemporaryDirectory()</code> | 이 테스트만 사용할 임시 폴더를 생성합니다. | tempfile.TemporaryDirectory 함수·메서드를 호출합니다. 반환값을 self.temporary에 저장합니다. |
| [48](../주석코드/tests/test_budget_app.py#L48) | <code>        # 테스트 성공·실패와 관계없이 임시 폴더를 정리하도록 등록합니다.</code> | 테스트 성공·실패와 관계없이 임시 폴더를 정리하도록 등록합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [49](../주석코드/tests/test_budget_app.py#L49) | <code>        self.addCleanup(self.temporary.cleanup)</code> | 테스트 성공·실패와 관계없이 임시 폴더를 정리하도록 등록합니다. | 테스트가 끝날 때 정리 함수를 실행하도록 등록합니다. |
| [50](../주석코드/tests/test_budget_app.py#L50) | <code>        # 임시 폴더 이름을 Path 객체로 바꿔 테스트 경로의 기준으로 삼습니다.</code> | 임시 폴더 이름을 Path 객체로 바꿔 테스트 경로의 기준으로 삼습니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [51](../주석코드/tests/test_budget_app.py#L51) | <code>        self.root = Path(self.temporary.name)</code> | 임시 폴더 이름을 Path 객체로 바꿔 테스트 경로의 기준으로 삼습니다. | Path 함수·메서드를 호출합니다. 반환값을 self.root에 저장합니다. |
| [52](../주석코드/tests/test_budget_app.py#L52) | <code>        # 실제 data와 분리된 임시 데이터 폴더용 DataStore를 만듭니다.</code> | 실제 data와 분리된 임시 데이터 폴더용 DataStore를 만듭니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [53](../주석코드/tests/test_budget_app.py#L53) | <code>        self.store = DataStore(self.root / &quot;data&quot;)</code> | 실제 data와 분리된 임시 데이터 폴더용 DataStore를 만듭니다. | DataStore 함수·메서드를 호출합니다. 반환값을 self.store에 저장합니다. |
| [54](../주석코드/tests/test_budget_app.py#L54) | <code>        # 저장 세션에 한 번 진입해 테스트에 필요한 초기 파일을 준비합니다.</code> | 저장 세션에 한 번 진입해 테스트에 필요한 초기 파일을 준비합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [55](../주석코드/tests/test_budget_app.py#L55) | <code>        with self.store.session():</code> | 저장 세션에 한 번 진입해 테스트에 필요한 초기 파일을 준비합니다. | with의 자원을 열거나 컨텍스트에 진입합니다. 본문이 끝나거나 예외가 나면 해당 컨텍스트의 종료 처리가 실행됩니다. |
| [56](../주석코드/tests/test_budget_app.py#L56) | <code>            # 세션 진입 자체로 초기화되므로 본문에서는 추가 작업을 하지 않습니다.</code> | 세션 진입 자체로 초기화되므로 본문에서는 추가 작업을 하지 않습니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [57](../주석코드/tests/test_budget_app.py#L57) | <code>            pass</code> | 세션 진입 자체로 초기화되므로 본문에서는 추가 작업을 하지 않습니다. | 문법상 본문 자리를 채웁니다. 이 문장 자체는 작업을 수행하지 않습니다. |
| [58](../주석코드/tests/test_budget_app.py#L58) | <code>        # 임시 저장소를 사용하는 가계부 서비스를 만듭니다.</code> | 임시 저장소를 사용하는 가계부 서비스를 만듭니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [59](../주석코드/tests/test_budget_app.py#L59) | <code>        self.service = BudgetService(self.store)</code> | 임시 저장소를 사용하는 가계부 서비스를 만듭니다. | BudgetService 함수·메서드를 호출합니다. 반환값을 self.service에 저장합니다. |
| [60](../주석코드/tests/test_budget_app.py#L60) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [61](../주석코드/tests/test_budget_app.py#L61) | <code>    # 테스트에 필요한 유효한 거래를 만드는 공통 도우미입니다.</code> | 테스트에 필요한 유효한 거래를 만드는 공통 도우미입니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [62](../주석코드/tests/test_budget_app.py#L62) | <code>    def transaction(self, day: str = &quot;2024-01-15&quot;, amount: int = 15000,</code> | 테스트에 필요한 유효한 거래를 만드는 공통 도우미입니다. | transaction 함수를 정의합니다. 인자: self, day, amount, category, type, **kwargs. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [63](../주석코드/tests/test_budget_app.py#L63) | <code>                    # 시험 거래의 기본 카테고리·타입과 추가 문자열 옵션을 선언하고 Transaction 반환을 표기합니다.</code> | 시험 거래의 기본 카테고리·타입과 추가 문자열 옵션을 선언하고 Transaction 반환을 표기합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [64](../주석코드/tests/test_budget_app.py#L64) | <code>                    category: str = &quot;food&quot;, type: str = &quot;expense&quot;, **kwargs: str) -&gt; Transaction:</code> | 시험 거래의 기본 카테고리·타입과 추가 문자열 옵션을 선언하고 Transaction 반환을 표기합니다. | 앞에서 시작한 괄호 안의 식·인자·조건을 이어 쓰는 줄입니다. 시험 거래의 기본 카테고리·타입과 추가 문자열 옵션을 선언하고 Transaction 반환을 표기합니다. |
| [65](../주석코드/tests/test_budget_app.py#L65) | <code>        # 주어진 날짜·금액·카테고리 등으로 검증된 시험 거래를 만들어 반환합니다.</code> | 주어진 날짜·금액·카테고리 등으로 검증된 시험 거래를 만들어 반환합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [66](../주석코드/tests/test_budget_app.py#L66) | <code>        return Transaction.create(date=day, amount=amount, category=category, type=type, **kwargs)</code> | 주어진 날짜·금액·카테고리 등으로 검증된 시험 거래를 만들어 반환합니다. | 검증한 입력과 새 고유 ID로 거래 객체를 만듭니다. 이름을 지정한 인자: date, amount, category, type. **사전을 키워드 인자로 펼쳐 전달합니다. 그 반환값을 호출자에게 돌려줍니다. |
| [67](../주석코드/tests/test_budget_app.py#L67) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [68](../주석코드/tests/test_budget_app.py#L68) | <code>    # 실제 키보드 대신 입력 목록을 제공하고 종료 코드·표준 출력·오류 출력을 수집합니다.</code> | 실제 키보드 대신 입력 목록을 제공하고 종료 코드·표준 출력·오류 출력을 수집합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [69](../주석코드/tests/test_budget_app.py#L69) | <code>    def run_cli(self, *args: str, inputs: list[str] &#124; None = None) -&gt; tuple[int, str, str]:</code> | 실제 키보드 대신 입력 목록을 제공하고 종료 코드·표준 출력·오류 출력을 수집합니다. | run_cli 함수를 정의합니다. 인자: self, *args, inputs. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [70](../주석코드/tests/test_budget_app.py#L70) | <code>        # 정상 출력과 오류 출력을 각각 수집할 메모리 문자열 스트림을 만듭니다.</code> | 정상 출력과 오류 출력을 각각 수집할 메모리 문자열 스트림을 만듭니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [71](../주석코드/tests/test_budget_app.py#L71) | <code>        out, err = io.StringIO(), io.StringIO()</code> | 정상 출력과 오류 출력을 각각 수집할 메모리 문자열 스트림을 만듭니다. | 오른쪽 식 (io.StringIO(), io.StringIO())의 값을 (out, err)에 대입합니다. |
| [72](../주석코드/tests/test_budget_app.py#L72) | <code>        # 출력을 메모리에 모으고 input 호출에 실제 키보드 대신 준비한 답 목록을 제공합니다.</code> | 출력을 메모리에 모으고 input 호출에 실제 키보드 대신 준비한 답 목록을 제공합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [73](../주석코드/tests/test_budget_app.py#L73) | <code>        with redirect_stdout(out), redirect_stderr(err), patch(&quot;builtins.input&quot;, side_effect=inputs or []):</code> | 출력을 메모리에 모으고 input 호출에 실제 키보드 대신 준비한 답 목록을 제공합니다. | with의 자원을 열거나 컨텍스트에 진입합니다. 본문이 끝나거나 예외가 나면 해당 컨텍스트의 종료 처리가 실행됩니다. |
| [74](../주석코드/tests/test_budget_app.py#L74) | <code>            # 임시 데이터 경로와 시험 인자로 CLI를 실행해 반환 코드를 받습니다.</code> | 임시 데이터 경로와 시험 인자로 CLI를 실행해 반환 코드를 받습니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [75](../주석코드/tests/test_budget_app.py#L75) | <code>            code = main([&quot;--data-dir&quot;, str(self.store.directory), *args])</code> | 임시 데이터 경로와 시험 인자로 CLI를 실행해 반환 코드를 받습니다. | CLI 인자를 해석하고 명령을 실행해 종료 코드를 받습니다. 반환값을 code에 저장합니다. |
| [76](../주석코드/tests/test_budget_app.py#L76) | <code>        # 반환 코드와 수집한 정상·오류 출력 문자열을 돌려줍니다.</code> | 반환 코드와 수집한 정상·오류 출력 문자열을 돌려줍니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [77](../주석코드/tests/test_budget_app.py#L77) | <code>        return code, out.getvalue(), err.getvalue()</code> | 반환 코드와 수집한 정상·오류 출력 문자열을 돌려줍니다. | (code, out.getvalue(), err.getvalue()) 식을 계산한 값을 호출자에게 반환하고 함수를 끝냅니다. |
| [78](../주석코드/tests/test_budget_app.py#L78) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [79](../주석코드/tests/test_budget_app.py#L79) | <code>    # 검증할 CSV를 임시 폴더에 만들어 경로를 반환하는 도우미입니다.</code> | 검증할 CSV를 임시 폴더에 만들어 경로를 반환하는 도우미입니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [80](../주석코드/tests/test_budget_app.py#L80) | <code>    def csv_file(self, rows: list[list[str]], header: tuple[str, ...] = (&quot;date&quot;, &quot;type&quot;, &quot;category&quot;, &quot;amount&quot;, &quot;memo&quot;, &quot;tags&quot;)) -&gt; Path:</code> | 검증할 CSV를 임시 폴더에 만들어 경로를 반환하는 도우미입니다. | csv_file 함수를 정의합니다. 인자: self, rows, header. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [81](../주석코드/tests/test_budget_app.py#L81) | <code>        # 임시 폴더 안에 시험 CSV를 만들 경로를 정합니다.</code> | 임시 폴더 안에 시험 CSV를 만들 경로를 정합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [82](../주석코드/tests/test_budget_app.py#L82) | <code>        path = self.root / &quot;input.csv&quot;</code> | 임시 폴더 안에 시험 CSV를 만들 경로를 정합니다. | 오른쪽 식 self.root / &#x27;input.csv&#x27;의 값을 path에 대입합니다. |
| [83](../주석코드/tests/test_budget_app.py#L83) | <code>        # UTF-8 CSV 쓰기 스트림을 열고 개행 처리를 csv 모듈에 맡깁니다.</code> | UTF-8 CSV 쓰기 스트림을 열고 개행 처리를 csv 모듈에 맡깁니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [84](../주석코드/tests/test_budget_app.py#L84) | <code>        with path.open(&quot;w&quot;, encoding=&quot;utf-8&quot;, newline=&quot;&quot;) as stream:</code> | UTF-8 CSV 쓰기 스트림을 열고 개행 처리를 csv 모듈에 맡깁니다. | with의 자원을 열거나 컨텍스트에 진입합니다. 본문이 끝나거나 예외가 나면 해당 컨텍스트의 종료 처리가 실행됩니다. |
| [85](../주석코드/tests/test_budget_app.py#L85) | <code>            # 표준 CSV 규칙으로 값을 쓸 writer를 만듭니다.</code> | 표준 CSV 규칙으로 값을 쓸 writer를 만듭니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [86](../주석코드/tests/test_budget_app.py#L86) | <code>            writer = csv.writer(stream)</code> | 표준 CSV 규칙으로 값을 쓸 writer를 만듭니다. | csv.writer 함수·메서드를 호출합니다. 반환값을 writer에 저장합니다. |
| [87](../주석코드/tests/test_budget_app.py#L87) | <code>            # 시험하려는 열 이름들을 CSV 첫 행에 씁니다.</code> | 시험하려는 열 이름들을 CSV 첫 행에 씁니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [88](../주석코드/tests/test_budget_app.py#L88) | <code>            writer.writerow(header)</code> | 시험하려는 열 이름들을 CSV 첫 행에 씁니다. | writer.writerow 함수·메서드를 호출합니다. |
| [89](../주석코드/tests/test_budget_app.py#L89) | <code>            # 시험 데이터 행들을 CSV에 차례대로 씁니다.</code> | 시험 데이터 행들을 CSV에 차례대로 씁니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [90](../주석코드/tests/test_budget_app.py#L90) | <code>            writer.writerows(rows)</code> | 시험 데이터 행들을 CSV에 차례대로 씁니다. | writer.writerows 함수·메서드를 호출합니다. |
| [91](../주석코드/tests/test_budget_app.py#L91) | <code>        # 생성한 시험 CSV의 경로를 반환합니다.</code> | 생성한 시험 CSV의 경로를 반환합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [92](../주석코드/tests/test_budget_app.py#L92) | <code>        return path</code> | 생성한 시험 CSV의 경로를 반환합니다. | path 식을 계산한 값을 호출자에게 반환하고 함수를 끝냅니다. |
| [93](../주석코드/tests/test_budget_app.py#L93) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [94](../주석코드/tests/test_budget_app.py#L94) | <code>    # 초기화가 세 저장 파일과 기본 카테고리를 만드는지 검증합니다.</code> | 초기화가 세 저장 파일과 기본 카테고리를 만드는지 검증합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [95](../주석코드/tests/test_budget_app.py#L95) | <code>    def test_initialization_creates_three_files_and_defaults(self) -&gt; None:</code> | 초기화가 세 저장 파일과 기본 카테고리를 만드는지 검증합니다. | test_initialization_creates_three_files_and_defaults 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [96](../주석코드/tests/test_budget_app.py#L96) | <code>        # 초기화되어야 하는 영구 저장 파일 세 개의 이름을 순회합니다.</code> | 초기화되어야 하는 영구 저장 파일 세 개의 이름을 순회합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [97](../주석코드/tests/test_budget_app.py#L97) | <code>        for name in self.store.FILES:</code> | 초기화되어야 하는 영구 저장 파일 세 개의 이름을 순회합니다. | self.store.FILES를 순회하며 각 항목을 name에 넣고 본문을 실행합니다. |
| [98](../주석코드/tests/test_budget_app.py#L98) | <code>            # 필요한 저장 파일이 실제로 생성되었는지 확인합니다.</code> | 필요한 저장 파일이 실제로 생성되었는지 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [99](../주석코드/tests/test_budget_app.py#L99) | <code>            self.assertTrue((self.store.directory / name).exists())</code> | 필요한 저장 파일이 실제로 생성되었는지 확인합니다. | 검사값이 참으로 평가되어야 테스트가 통과합니다. |
| [100](../주석코드/tests/test_budget_app.py#L100) | <code>        # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.</code> | 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [101](../주석코드/tests/test_budget_app.py#L101) | <code>        self.assertIn(&quot;food&quot;, self.service.categories())</code> | 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다. | 첫 번째 값이 두 번째 값에 포함되어야 테스트가 통과합니다. |
| [102](../주석코드/tests/test_budget_app.py#L102) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [103](../주석코드/tests/test_budget_app.py#L103) | <code>    # 0바이트 카테고리 파일에 기본 이름이 재생성되는 정책을 확인합니다.</code> | 0바이트 카테고리 파일에 기본 이름이 재생성되는 정책을 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [104](../주석코드/tests/test_budget_app.py#L104) | <code>    def test_empty_categories_reinitialized(self) -&gt; None:</code> | 0바이트 카테고리 파일에 기본 이름이 재생성되는 정책을 확인합니다. | test_empty_categories_reinitialized 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [105](../주석코드/tests/test_budget_app.py#L105) | <code>        # 기본 카테고리 재생성 조건을 만들기 위해 카테고리 파일을 0바이트로 만듭니다.</code> | 기본 카테고리 재생성 조건을 만들기 위해 카테고리 파일을 0바이트로 만듭니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [106](../주석코드/tests/test_budget_app.py#L106) | <code>        self.store.path(&quot;categories&quot;).write_text(&quot;&quot;, encoding=&quot;utf-8&quot;)</code> | 기본 카테고리 재생성 조건을 만들기 위해 카테고리 파일을 0바이트로 만듭니다. | self.store.path(&#x27;categories&#x27;).write_text 함수·메서드를 호출합니다. 이름을 지정한 인자: encoding. |
| [107](../주석코드/tests/test_budget_app.py#L107) | <code>        # 세션에 다시 진입해 빈 카테고리 파일 초기화를 실행합니다.</code> | 세션에 다시 진입해 빈 카테고리 파일 초기화를 실행합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [108](../주석코드/tests/test_budget_app.py#L108) | <code>        with self.store.session():</code> | 세션에 다시 진입해 빈 카테고리 파일 초기화를 실행합니다. | with의 자원을 열거나 컨텍스트에 진입합니다. 본문이 끝나거나 예외가 나면 해당 컨텍스트의 종료 처리가 실행됩니다. |
| [109](../주석코드/tests/test_budget_app.py#L109) | <code>            # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.</code> | 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [110](../주석코드/tests/test_budget_app.py#L110) | <code>            self.assertIn(&quot;salary&quot;, self.service.categories())</code> | 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다. | 첫 번째 값이 두 번째 값에 포함되어야 테스트가 통과합니다. |
| [111](../주석코드/tests/test_budget_app.py#L111) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [112](../주석코드/tests/test_budget_app.py#L112) | <code>    # 잘못된 날짜·윤년·금액 범위·bool·과도한 길이 입력을 검증합니다.</code> | 잘못된 날짜·윤년·금액 범위·bool·과도한 길이 입력을 검증합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [113](../주석코드/tests/test_budget_app.py#L113) | <code>    def test_invalid_dates_and_amounts(self) -&gt; None:</code> | 잘못된 날짜·윤년·금액 범위·bool·과도한 길이 입력을 검증합니다. | test_invalid_dates_and_amounts 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [114](../주석코드/tests/test_budget_app.py#L114) | <code>        # 없는 날짜·잘못된 자릿수·지원 범위 밖 연월 사례를 하나씩 시험합니다.</code> | 없는 날짜·잘못된 자릿수·지원 범위 밖 연월 사례를 하나씩 시험합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [115](../주석코드/tests/test_budget_app.py#L115) | <code>        for value in (&quot;2024-02-30&quot;, &quot;2024-1-01&quot;, &quot;0000-01-01&quot;, &quot;2024-13-01&quot;):</code> | 없는 날짜·잘못된 자릿수·지원 범위 밖 연월 사례를 하나씩 시험합니다. | (&#x27;2024-02-30&#x27;, &#x27;2024-1-01&#x27;, &#x27;0000-01-01&#x27;, &#x27;2024-13-01&#x27;)를 순회하며 각 항목을 value에 넣고 본문을 실행합니다. |
| [116](../주석코드/tests/test_budget_app.py#L116) | <code>            # 실패한 입력을 구분해 보고하고 각 입력에서 AppError가 발생해야 통과하게 합니다.</code> | 실패한 입력을 구분해 보고하고 각 입력에서 AppError가 발생해야 통과하게 합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [117](../주석코드/tests/test_budget_app.py#L117) | <code>            with self.subTest(value=value), self.assertRaises(AppError):</code> | 실패한 입력을 구분해 보고하고 각 입력에서 AppError가 발생해야 통과하게 합니다. | with의 자원을 열거나 컨텍스트에 진입합니다. 본문이 끝나거나 예외가 나면 해당 컨텍스트의 종료 처리가 실행됩니다. |
| [118](../주석코드/tests/test_budget_app.py#L118) | <code>                # 잘못된 날짜를 실제 검증 함수에 전달합니다.</code> | 잘못된 날짜를 실제 검증 함수에 전달합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [119](../주석코드/tests/test_budget_app.py#L119) | <code>                valid_date(value)</code> | 잘못된 날짜를 실제 검증 함수에 전달합니다. | 날짜 형식과 실제 달력 날짜를 검사합니다. |
| [120](../주석코드/tests/test_budget_app.py#L120) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [121](../주석코드/tests/test_budget_app.py#L121) | <code>        self.assertEqual(valid_date(&quot;2024-02-29&quot;), &quot;2024-02-29&quot;)</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [122](../주석코드/tests/test_budget_app.py#L122) | <code>        # 0·음수·bool·소수·문자·과도한 길이·상한 초과 입력을 순회합니다.</code> | 0·음수·bool·소수·문자·과도한 길이·상한 초과 입력을 순회합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [123](../주석코드/tests/test_budget_app.py#L123) | <code>        for value in (0, -1, True, &quot;1.5&quot;, &quot;x&quot;, &quot;9&quot; * 5000, 9223372036854775808):</code> | 0·음수·bool·소수·문자·과도한 길이·상한 초과 입력을 순회합니다. | (0, -1, True, &#x27;1.5&#x27;, &#x27;x&#x27;, &#x27;9&#x27; * 5000, 9223372036854775808)를 순회하며 각 항목을 value에 넣고 본문을 실행합니다. |
| [124](../주석코드/tests/test_budget_app.py#L124) | <code>            # 시험 입력 표시를 20글자로 줄이고 각각 양수 검증 오류가 나는지 확인합니다.</code> | 시험 입력 표시를 20글자로 줄이고 각각 양수 검증 오류가 나는지 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [125](../주석코드/tests/test_budget_app.py#L125) | <code>            with self.subTest(value=str(value)[:20]), self.assertRaises(AppError):</code> | 시험 입력 표시를 20글자로 줄이고 각각 양수 검증 오류가 나는지 확인합니다. | with의 자원을 열거나 컨텍스트에 진입합니다. 본문이 끝나거나 예외가 나면 해당 컨텍스트의 종료 처리가 실행됩니다. |
| [126](../주석코드/tests/test_budget_app.py#L126) | <code>                # 시험 값을 실제 양수 정수 검증 함수에 전달합니다.</code> | 시험 값을 실제 양수 정수 검증 함수에 전달합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [127](../주석코드/tests/test_budget_app.py#L127) | <code>                positive(value)</code> | 시험 값을 실제 양수 정수 검증 함수에 전달합니다. | 입력값을 허용 범위의 양수 정수로 검증·변환합니다. |
| [128](../주석코드/tests/test_budget_app.py#L128) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [129](../주석코드/tests/test_budget_app.py#L129) | <code>    # C/R: 추가 후 고유 id, 제너레이터 및 최신순 영구 저장을 확인합니다.</code> | C/R: 추가 후 고유 id, 제너레이터 및 최신순 영구 저장을 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [130](../주석코드/tests/test_budget_app.py#L130) | <code>    def test_add_persists_and_streams_in_date_order(self) -&gt; None:</code> | C/R: 추가 후 고유 id, 제너레이터 및 최신순 영구 저장을 확인합니다. | test_add_persists_and_streams_in_date_order 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [131](../주석코드/tests/test_budget_app.py#L131) | <code>        # 날짜 순서를 섞고 같은 날짜를 포함해 저장 정렬을 시험합니다.</code> | 날짜 순서를 섞고 같은 날짜를 포함해 저장 정렬을 시험합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [132](../주석코드/tests/test_budget_app.py#L132) | <code>        for day in (&quot;2024-01-15&quot;, &quot;2024-02-01&quot;, &quot;2024-01-01&quot;, &quot;2024-01-15&quot;):</code> | 날짜 순서를 섞고 같은 날짜를 포함해 저장 정렬을 시험합니다. | (&#x27;2024-01-15&#x27;, &#x27;2024-02-01&#x27;, &#x27;2024-01-01&#x27;, &#x27;2024-01-15&#x27;)를 순회하며 각 항목을 day에 넣고 본문을 실행합니다. |
| [133](../주석코드/tests/test_budget_app.py#L133) | <code>            # 해당 날짜의 새 거래를 임시 저장소에 추가합니다.</code> | 해당 날짜의 새 거래를 임시 저장소에 추가합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [134](../주석코드/tests/test_budget_app.py#L134) | <code>            self.service.add(self.transaction(day))</code> | 해당 날짜의 새 거래를 임시 저장소에 추가합니다. | self.service.add 함수·메서드를 호출합니다. |
| [135](../주석코드/tests/test_budget_app.py#L135) | <code>        # 저장된 거래를 순차 조회하는 반복자를 얻습니다.</code> | 저장된 거래를 순차 조회하는 반복자를 얻습니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [136](../주석코드/tests/test_budget_app.py#L136) | <code>        iterator = self.service.transactions.iter_all()</code> | 저장된 거래를 순차 조회하는 반복자를 얻습니다. | self.service.transactions.iter_all 함수·메서드를 호출합니다. 반환값을 iterator에 저장합니다. |
| [137](../주석코드/tests/test_budget_app.py#L137) | <code>        # 같은 이터레이터 객체인지 비교해 반복자가 그대로 사용되는지 검사합니다.</code> | 같은 이터레이터 객체인지 비교해 반복자가 그대로 사용되는지 검사합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [138](../주석코드/tests/test_budget_app.py#L138) | <code>        self.assertIs(iter(iterator), iterator)</code> | 같은 이터레이터 객체인지 비교해 반복자가 그대로 사용되는지 검사합니다. | 두 참조가 같은 객체를 가리켜야 테스트가 통과합니다. |
| [139](../주석코드/tests/test_budget_app.py#L139) | <code>        # 시험 거래의 정렬 키를 모아 기대 순서와 비교할 준비를 합니다.</code> | 시험 거래의 정렬 키를 모아 기대 순서와 비교할 준비를 합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [140](../주석코드/tests/test_budget_app.py#L140) | <code>        keys = [t.key for t in iterator]</code> | 시험 거래의 정렬 키를 모아 기대 순서와 비교할 준비를 합니다. | 오른쪽 식 [t.key for t in iterator]의 값을 keys에 대입합니다. |
| [141](../주석코드/tests/test_budget_app.py#L141) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [142](../주석코드/tests/test_budget_app.py#L142) | <code>        self.assertEqual(keys, sorted(keys, reverse=True))</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [143](../주석코드/tests/test_budget_app.py#L143) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [144](../주석코드/tests/test_budget_app.py#L144) | <code>        self.assertEqual(len({t.id for t in BudgetService(self.store).transactions.iter_all()}), 4)</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [145](../주석코드/tests/test_budget_app.py#L145) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [146](../주석코드/tests/test_budget_app.py#L146) | <code>    # 유효하지 않은 카테고리·타입이 원본 파일을 바꾸지 않는지 확인합니다.</code> | 유효하지 않은 카테고리·타입이 원본 파일을 바꾸지 않는지 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [147](../주석코드/tests/test_budget_app.py#L147) | <code>    def test_invalid_category_and_type_do_not_write(self) -&gt; None:</code> | 유효하지 않은 카테고리·타입이 원본 파일을 바꾸지 않는지 확인합니다. | test_invalid_category_and_type_do_not_write 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [148](../주석코드/tests/test_budget_app.py#L148) | <code>        # 실패 전 원본 바이트를 보관해 나중에 단 한 바이트도 바뀌지 않았는지 비교합니다.</code> | 실패 전 원본 바이트를 보관해 나중에 단 한 바이트도 바뀌지 않았는지 비교합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [149](../주석코드/tests/test_budget_app.py#L149) | <code>        before = self.store.path(&quot;transactions&quot;).read_bytes()</code> | 실패 전 원본 바이트를 보관해 나중에 단 한 바이트도 바뀌지 않았는지 비교합니다. | self.store.path(&#x27;transactions&#x27;).read_bytes 함수·메서드를 호출합니다. 반환값을 before에 저장합니다. |
| [150](../주석코드/tests/test_budget_app.py#L150) | <code>        # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.</code> | 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [151](../주석코드/tests/test_budget_app.py#L151) | <code>        with self.assertRaises(AppError):</code> | 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다. | with의 자원을 열거나 컨텍스트에 진입합니다. 본문이 끝나거나 예외가 나면 해당 컨텍스트의 종료 처리가 실행됩니다. |
| [152](../주석코드/tests/test_budget_app.py#L152) | <code>            # 미등록 카테고리 거래 추가를 시도해 서비스의 거부 경로를 실행합니다.</code> | 미등록 카테고리 거래 추가를 시도해 서비스의 거부 경로를 실행합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [153](../주석코드/tests/test_budget_app.py#L153) | <code>            self.service.add(self.transaction(category=&quot;unknown&quot;))</code> | 미등록 카테고리 거래 추가를 시도해 서비스의 거부 경로를 실행합니다. | self.service.add 함수·메서드를 호출합니다. |
| [154](../주석코드/tests/test_budget_app.py#L154) | <code>        # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.</code> | 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [155](../주석코드/tests/test_budget_app.py#L155) | <code>        with self.assertRaises(AppError):</code> | 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다. | with의 자원을 열거나 컨텍스트에 진입합니다. 본문이 끝나거나 예외가 나면 해당 컨텍스트의 종료 처리가 실행됩니다. |
| [156](../주석코드/tests/test_budget_app.py#L156) | <code>            # 지원하지 않는 거래 타입으로 모델을 만들어 오류를 유도합니다.</code> | 지원하지 않는 거래 타입으로 모델을 만들어 오류를 유도합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [157](../주석코드/tests/test_budget_app.py#L157) | <code>            self.transaction(type=&quot;other&quot;)</code> | 지원하지 않는 거래 타입으로 모델을 만들어 오류를 유도합니다. | self.transaction 함수·메서드를 호출합니다. 이름을 지정한 인자: type. |
| [158](../주석코드/tests/test_budget_app.py#L158) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [159](../주석코드/tests/test_budget_app.py#L159) | <code>        self.assertEqual(before, self.store.path(&quot;transactions&quot;).read_bytes())</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [160](../주석코드/tests/test_budget_app.py#L160) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [161](../주석코드/tests/test_budget_app.py#L161) | <code>    # U: 날짜 변경 시 순서 재배치와 메모·태그 비우기를 확인합니다.</code> | U: 날짜 변경 시 순서 재배치와 메모·태그 비우기를 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [162](../주석코드/tests/test_budget_app.py#L162) | <code>    def test_update_reorders_and_clears_optional_fields(self) -&gt; None:</code> | U: 날짜 변경 시 순서 재배치와 메모·태그 비우기를 확인합니다. | test_update_reorders_and_clears_optional_fields 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [163](../주석코드/tests/test_budget_app.py#L163) | <code>        # 메모와 태그가 있는 수정 대상 시험 거래를 만듭니다.</code> | 메모와 태그가 있는 수정 대상 시험 거래를 만듭니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [164](../주석코드/tests/test_budget_app.py#L164) | <code>        transaction = self.transaction(memo=&quot;old&quot;, tags=&quot;a,b&quot;)</code> | 메모와 태그가 있는 수정 대상 시험 거래를 만듭니다. | self.transaction 함수·메서드를 호출합니다. 이름을 지정한 인자: memo, tags. 반환값을 transaction에 저장합니다. |
| [165](../주석코드/tests/test_budget_app.py#L165) | <code>        # 수정 전 시험 거래를 저장합니다.</code> | 수정 전 시험 거래를 저장합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [166](../주석코드/tests/test_budget_app.py#L166) | <code>        self.service.add(transaction)</code> | 수정 전 시험 거래를 저장합니다. | self.service.add 함수·메서드를 호출합니다. |
| [167](../주석코드/tests/test_budget_app.py#L167) | <code>        # 비교할 다른 날짜의 거래를 저장해 수정 후 재정렬을 확인합니다.</code> | 비교할 다른 날짜의 거래를 저장해 수정 후 재정렬을 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [168](../주석코드/tests/test_budget_app.py#L168) | <code>        self.service.add(self.transaction(&quot;2024-02-01&quot;))</code> | 비교할 다른 날짜의 거래를 저장해 수정 후 재정렬을 확인합니다. | self.service.add 함수·메서드를 호출합니다. |
| [169](../주석코드/tests/test_budget_app.py#L169) | <code>        # 날짜와 금액을 바꾸고 메모·태그를 비우는 수정 요청을 실행합니다.</code> | 날짜와 금액을 바꾸고 메모·태그를 비우는 수정 요청을 실행합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [170](../주석코드/tests/test_budget_app.py#L170) | <code>        self.service.update(transaction.id, {&quot;date&quot;: &quot;2024-03-01&quot;, &quot;amount&quot;: &quot;12&quot;, &quot;memo&quot;: &quot;&quot;, &quot;tags&quot;: &quot;&quot;})</code> | 날짜와 금액을 바꾸고 메모·태그를 비우는 수정 요청을 실행합니다. | self.service.update 함수·메서드를 호출합니다. |
| [171](../주석코드/tests/test_budget_app.py#L171) | <code>        # 정렬 변경 뒤 맨 앞 거래를 읽어 수정 대상이 이동했는지 확인합니다.</code> | 정렬 변경 뒤 맨 앞 거래를 읽어 수정 대상이 이동했는지 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [172](../주석코드/tests/test_budget_app.py#L172) | <code>        first = next(self.service.transactions.iter_all())</code> | 정렬 변경 뒤 맨 앞 거래를 읽어 수정 대상이 이동했는지 확인합니다. | 반복자의 다음 항목 한 개를 꺼냅니다. 반환값을 first에 저장합니다. |
| [173](../주석코드/tests/test_budget_app.py#L173) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [174](../주석코드/tests/test_budget_app.py#L174) | <code>        self.assertEqual((first.id, first.amount, first.memo, first.tags), (transaction.id, 12, &quot;&quot;, ()))</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [175](../주석코드/tests/test_budget_app.py#L175) | <code>        # 동일 거래를 더 오래된 날짜로 옮기는 수정도 실행합니다.</code> | 동일 거래를 더 오래된 날짜로 옮기는 수정도 실행합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [176](../주석코드/tests/test_budget_app.py#L176) | <code>        self.service.update(transaction.id, {&quot;date&quot;: &quot;2023-01-01&quot;})</code> | 동일 거래를 더 오래된 날짜로 옮기는 수정도 실행합니다. | self.service.update 함수·메서드를 호출합니다. |
| [177](../주석코드/tests/test_budget_app.py#L177) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [178](../주석코드/tests/test_budget_app.py#L178) | <code>        self.assertEqual(list(self.service.transactions.iter_all())[-1].id, transaction.id)</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [179](../주석코드/tests/test_budget_app.py#L179) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [180](../주석코드/tests/test_budget_app.py#L180) | <code>    # D: 삭제 성공 및 없는 id의 삭제·수정 거부를 검증합니다.</code> | D: 삭제 성공 및 없는 id의 삭제·수정 거부를 검증합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [181](../주석코드/tests/test_budget_app.py#L181) | <code>    def test_delete_and_missing_id(self) -&gt; None:</code> | D: 삭제 성공 및 없는 id의 삭제·수정 거부를 검증합니다. | test_delete_and_missing_id 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [182](../주석코드/tests/test_budget_app.py#L182) | <code>        # 삭제할 시험 거래를 만듭니다.</code> | 삭제할 시험 거래를 만듭니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [183](../주석코드/tests/test_budget_app.py#L183) | <code>        transaction = self.transaction()</code> | 삭제할 시험 거래를 만듭니다. | self.transaction 함수·메서드를 호출합니다. 반환값을 transaction에 저장합니다. |
| [184](../주석코드/tests/test_budget_app.py#L184) | <code>        # 삭제 대상 거래를 임시 저장소에 저장합니다.</code> | 삭제 대상 거래를 임시 저장소에 저장합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [185](../주석코드/tests/test_budget_app.py#L185) | <code>        self.service.add(transaction)</code> | 삭제 대상 거래를 임시 저장소에 저장합니다. | self.service.add 함수·메서드를 호출합니다. |
| [186](../주석코드/tests/test_budget_app.py#L186) | <code>        # 저장한 거래의 실제 ID로 삭제를 실행합니다.</code> | 저장한 거래의 실제 ID로 삭제를 실행합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [187](../주석코드/tests/test_budget_app.py#L187) | <code>        self.service.delete(transaction.id)</code> | 저장한 거래의 실제 ID로 삭제를 실행합니다. | self.service.delete 함수·메서드를 호출합니다. |
| [188](../주석코드/tests/test_budget_app.py#L188) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [189](../주석코드/tests/test_budget_app.py#L189) | <code>        self.assertEqual(list(self.service.transactions.iter_all()), [])</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [190](../주석코드/tests/test_budget_app.py#L190) | <code>        # 없는 ID에 대한 삭제·수정을 각각 실행할 지연 호출 함수를 순회합니다.</code> | 없는 ID에 대한 삭제·수정을 각각 실행할 지연 호출 함수를 순회합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [191](../주석코드/tests/test_budget_app.py#L191) | <code>        for method in (lambda: self.service.delete(&quot;missing&quot;), lambda: self.service.update(&quot;missing&quot;, {&quot;memo&quot;: &quot;x&quot;})):</code> | 없는 ID에 대한 삭제·수정을 각각 실행할 지연 호출 함수를 순회합니다. | (lambda: self.service.delete(&#x27;missing&#x27;), lambda: self.service.update(&#x27;missing&#x27;, {&#x27;memo&#x27;: &#x27;x&#x27;}))를 순회하며 각 항목을 method에 넣고 본문을 실행합니다. |
| [192](../주석코드/tests/test_budget_app.py#L192) | <code>            # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.</code> | 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [193](../주석코드/tests/test_budget_app.py#L193) | <code>            with self.assertRaisesRegex(AppError, &quot;없는 데이터&quot;):</code> | 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다. | with의 자원을 열거나 컨텍스트에 진입합니다. 본문이 끝나거나 예외가 나면 해당 컨텍스트의 종료 처리가 실행됩니다. |
| [194](../주석코드/tests/test_budget_app.py#L194) | <code>                # 선택한 없는-ID 작업을 실행해 예상 오류를 유도합니다.</code> | 선택한 없는-ID 작업을 실행해 예상 오류를 유도합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [195](../주석코드/tests/test_budget_app.py#L195) | <code>                method()</code> | 선택한 없는-ID 작업을 실행해 예상 오류를 유도합니다. | method 함수·메서드를 호출합니다. |
| [196](../주석코드/tests/test_budget_app.py#L196) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [197](../주석코드/tests/test_budget_app.py#L197) | <code>    # 잘못된 수정 요청 전후 파일 바이트를 비교해 원본 보존을 확인합니다.</code> | 잘못된 수정 요청 전후 파일 바이트를 비교해 원본 보존을 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [198](../주석코드/tests/test_budget_app.py#L198) | <code>    def test_failed_update_preserves_bytes(self) -&gt; None:</code> | 잘못된 수정 요청 전후 파일 바이트를 비교해 원본 보존을 확인합니다. | test_failed_update_preserves_bytes 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [199](../주석코드/tests/test_budget_app.py#L199) | <code>        # 실패 전후 파일을 비교할 기준 거래를 만듭니다.</code> | 실패 전후 파일을 비교할 기준 거래를 만듭니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [200](../주석코드/tests/test_budget_app.py#L200) | <code>        transaction = self.transaction()</code> | 실패 전후 파일을 비교할 기준 거래를 만듭니다. | self.transaction 함수·메서드를 호출합니다. 반환값을 transaction에 저장합니다. |
| [201](../주석코드/tests/test_budget_app.py#L201) | <code>        # 오류 주입 전에 유효한 거래를 저장합니다.</code> | 오류 주입 전에 유효한 거래를 저장합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [202](../주석코드/tests/test_budget_app.py#L202) | <code>        self.service.add(transaction)</code> | 오류 주입 전에 유효한 거래를 저장합니다. | self.service.add 함수·메서드를 호출합니다. |
| [203](../주석코드/tests/test_budget_app.py#L203) | <code>        # 실패 전 원본 바이트를 보관해 나중에 단 한 바이트도 바뀌지 않았는지 비교합니다.</code> | 실패 전 원본 바이트를 보관해 나중에 단 한 바이트도 바뀌지 않았는지 비교합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [204](../주석코드/tests/test_budget_app.py#L204) | <code>        before = self.store.path(&quot;transactions&quot;).read_bytes()</code> | 실패 전 원본 바이트를 보관해 나중에 단 한 바이트도 바뀌지 않았는지 비교합니다. | self.store.path(&#x27;transactions&#x27;).read_bytes 함수·메서드를 호출합니다. 반환값을 before에 저장합니다. |
| [205](../주석코드/tests/test_budget_app.py#L205) | <code>        # 잘못된 금액·날짜·카테고리와 수정 필드 없음 사례를 순회합니다.</code> | 잘못된 금액·날짜·카테고리와 수정 필드 없음 사례를 순회합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [206](../주석코드/tests/test_budget_app.py#L206) | <code>        for changes in ({&quot;amount&quot;: &quot;0&quot;}, {&quot;date&quot;: &quot;wrong&quot;}, {&quot;category&quot;: &quot;missing&quot;}, {}):</code> | 잘못된 금액·날짜·카테고리와 수정 필드 없음 사례를 순회합니다. | ({&#x27;amount&#x27;: &#x27;0&#x27;}, {&#x27;date&#x27;: &#x27;wrong&#x27;}, {&#x27;category&#x27;: &#x27;missing&#x27;}, {})를 순회하며 각 항목을 changes에 넣고 본문을 실행합니다. |
| [207](../주석코드/tests/test_budget_app.py#L207) | <code>            # 각 실패 사례를 별도 표시하고 AppError가 발생해야 통과하게 합니다.</code> | 각 실패 사례를 별도 표시하고 AppError가 발생해야 통과하게 합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [208](../주석코드/tests/test_budget_app.py#L208) | <code>            with self.subTest(changes=changes), self.assertRaises(AppError):</code> | 각 실패 사례를 별도 표시하고 AppError가 발생해야 통과하게 합니다. | with의 자원을 열거나 컨텍스트에 진입합니다. 본문이 끝나거나 예외가 나면 해당 컨텍스트의 종료 처리가 실행됩니다. |
| [209](../주석코드/tests/test_budget_app.py#L209) | <code>                # 잘못된 변경 사전으로 실제 수정 메서드를 호출합니다.</code> | 잘못된 변경 사전으로 실제 수정 메서드를 호출합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [210](../주석코드/tests/test_budget_app.py#L210) | <code>                self.service.update(transaction.id, changes)</code> | 잘못된 변경 사전으로 실제 수정 메서드를 호출합니다. | self.service.update 함수·메서드를 호출합니다. |
| [211](../주석코드/tests/test_budget_app.py#L211) | <code>            # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [212](../주석코드/tests/test_budget_app.py#L212) | <code>            self.assertEqual(before, self.store.path(&quot;transactions&quot;).read_bytes())</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [213](../주석코드/tests/test_budget_app.py#L213) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [214](../주석코드/tests/test_budget_app.py#L214) | <code>    # 날짜 경계 포함, AND 검색, 태그 중복 제거와 완전 일치를 확인합니다.</code> | 날짜 경계 포함, AND 검색, 태그 중복 제거와 완전 일치를 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [215](../주석코드/tests/test_budget_app.py#L215) | <code>    def test_search_combines_all_conditions_inclusively(self) -&gt; None:</code> | 날짜 경계 포함, AND 검색, 태그 중복 제거와 완전 일치를 확인합니다. | test_search_combines_all_conditions_inclusively 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [216](../주석코드/tests/test_budget_app.py#L216) | <code>        # 대소문자 메모와 중복 태그를 가진 검색 대상 거래를 만듭니다.</code> | 대소문자 메모와 중복 태그를 가진 검색 대상 거래를 만듭니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [217](../주석코드/tests/test_budget_app.py#L217) | <code>        selected = self.transaction(memo=&quot;Lunch MEAL&quot;, tags=&quot;work,meal,work&quot;)</code> | 대소문자 메모와 중복 태그를 가진 검색 대상 거래를 만듭니다. | self.transaction 함수·메서드를 호출합니다. 이름을 지정한 인자: memo, tags. 반환값을 selected에 저장합니다. |
| [218](../주석코드/tests/test_budget_app.py#L218) | <code>        # 검색 조건에 맞아야 하는 거래를 저장합니다.</code> | 검색 조건에 맞아야 하는 거래를 저장합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [219](../주석코드/tests/test_budget_app.py#L219) | <code>        self.service.add(selected)</code> | 검색 조건에 맞아야 하는 거래를 저장합니다. | self.service.add 함수·메서드를 호출합니다. |
| [220](../주석코드/tests/test_budget_app.py#L220) | <code>        # 일부 조건만 맞는 다른 거래를 넣어 AND 검색을 확인합니다.</code> | 일부 조건만 맞는 다른 거래를 넣어 AND 검색을 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [221](../주석코드/tests/test_budget_app.py#L221) | <code>        self.service.add(self.transaction(&quot;2024-01-16&quot;, memo=&quot;meal&quot;, tags=&quot;meal&quot;))</code> | 일부 조건만 맞는 다른 거래를 넣어 AND 검색을 확인합니다. | self.service.add 함수·메서드를 호출합니다. |
| [222](../주석코드/tests/test_budget_app.py#L222) | <code>        # 하루 경계·타입·분류·메모·태그를 모두 지정한 검색 조건을 만듭니다.</code> | 하루 경계·타입·분류·메모·태그를 모두 지정한 검색 조건을 만듭니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [223](../주석코드/tests/test_budget_app.py#L223) | <code>        filters = Filters(start=&quot;2024-01-15&quot;, end=&quot;2024-01-15&quot;, type=&quot;expense&quot;, category=&quot;food&quot;, q=&quot;meal&quot;, tag=&quot;work&quot;)</code> | 하루 경계·타입·분류·메모·태그를 모두 지정한 검색 조건을 만듭니다. | Filters 함수·메서드를 호출합니다. 이름을 지정한 인자: start, end, type, category, q, tag. 반환값을 filters에 저장합니다. |
| [224](../주석코드/tests/test_budget_app.py#L224) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [225](../주석코드/tests/test_budget_app.py#L225) | <code>        self.assertEqual(list(self.service.search(filters)), [selected])</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [226](../주석코드/tests/test_budget_app.py#L226) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [227](../주석코드/tests/test_budget_app.py#L227) | <code>        self.assertEqual(selected.tags, (&quot;work&quot;, &quot;meal&quot;))</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [228](../주석코드/tests/test_budget_app.py#L228) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [229](../주석코드/tests/test_budget_app.py#L229) | <code>        self.assertEqual(list(self.service.search(Filters(tag=&quot;wor&quot;))), [])</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [230](../주석코드/tests/test_budget_app.py#L230) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [231](../주석코드/tests/test_budget_app.py#L231) | <code>    # 역전된 기간·없는 월·월과 범위의 충돌을 거부하는지 확인합니다.</code> | 역전된 기간·없는 월·월과 범위의 충돌을 거부하는지 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [232](../주석코드/tests/test_budget_app.py#L232) | <code>    def test_invalid_filters(self) -&gt; None:</code> | 역전된 기간·없는 월·월과 범위의 충돌을 거부하는지 확인합니다. | test_invalid_filters 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [233](../주석코드/tests/test_budget_app.py#L233) | <code>        # 역전 날짜 범위·잘못된 월·충돌 조건·잘못된 타입의 사전을 순회합니다.</code> | 역전 날짜 범위·잘못된 월·충돌 조건·잘못된 타입의 사전을 순회합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [234](../주석코드/tests/test_budget_app.py#L234) | <code>        for args in ({&quot;start&quot;: &quot;2024-03-01&quot;, &quot;end&quot;: &quot;2024-01-01&quot;}, {&quot;month&quot;: &quot;2024-13&quot;},</code> | 역전 날짜 범위·잘못된 월·충돌 조건·잘못된 타입의 사전을 순회합니다. | ({&#x27;start&#x27;: &#x27;2024-03-01&#x27;, &#x27;end&#x27;: &#x27;2024-01-01&#x27;}, {&#x27;month&#x27;: &#x27;2024-13&#x27;}, {&#x27;month&#x27;: &#x27;2024-01&#x27;, &#x27;start&#x27;: &#x27;2024-01-01&#x27;})를 순회하며 각 항목을 args에 넣고 본문을 실행합니다. |
| [235](../주석코드/tests/test_budget_app.py#L235) | <code>                     # 월과 시작 날짜를 함께 지정한 충돌 사례를 반복할 잘못된 조건 목록에 포함합니다.</code> | 월과 시작 날짜를 함께 지정한 충돌 사례를 반복할 잘못된 조건 목록에 포함합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [236](../주석코드/tests/test_budget_app.py#L236) | <code>                     {&quot;month&quot;: &quot;2024-01&quot;, &quot;start&quot;: &quot;2024-01-01&quot;}):</code> | 월과 시작 날짜를 함께 지정한 충돌 사례를 반복할 잘못된 조건 목록에 포함합니다. | 앞에서 시작한 괄호 안의 식·인자·조건을 이어 쓰는 줄입니다. 월과 시작 날짜를 함께 지정한 충돌 사례를 반복할 잘못된 조건 목록에 포함합니다. |
| [237](../주석코드/tests/test_budget_app.py#L237) | <code>            # 각 잘못된 조건이 AppError를 내는지 독립적으로 검사합니다.</code> | 각 잘못된 조건이 AppError를 내는지 독립적으로 검사합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [238](../주석코드/tests/test_budget_app.py#L238) | <code>            with self.subTest(args=args), self.assertRaises(AppError):</code> | 각 잘못된 조건이 AppError를 내는지 독립적으로 검사합니다. | with의 자원을 열거나 컨텍스트에 진입합니다. 본문이 끝나거나 예외가 나면 해당 컨텍스트의 종료 처리가 실행됩니다. |
| [239](../주석코드/tests/test_budget_app.py#L239) | <code>                # 사전의 키·값을 키워드 인자로 펼쳐 검색 조건 생성 검증을 실행합니다.</code> | 사전의 키·값을 키워드 인자로 펼쳐 검색 조건 생성 검증을 실행합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [240](../주석코드/tests/test_budget_app.py#L240) | <code>                Filters(**args)</code> | 사전의 키·값을 키워드 인자로 펼쳐 검색 조건 생성 검증을 실행합니다. | Filters 함수·메서드를 호출합니다. **사전을 키워드 인자로 펼쳐 전달합니다. |
| [241](../주석코드/tests/test_budget_app.py#L241) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [242](../주석코드/tests/test_budget_app.py#L242) | <code>    # 해당 월만 합산하고 TOP 제한·예산 사용률·초과 경고가 맞는지 검증합니다.</code> | 해당 월만 합산하고 TOP 제한·예산 사용률·초과 경고가 맞는지 검증합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [243](../주석코드/tests/test_budget_app.py#L243) | <code>    def test_summary_budget_and_warning(self) -&gt; None:</code> | 해당 월만 합산하고 TOP 제한·예산 사용률·초과 경고가 맞는지 검증합니다. | test_summary_budget_and_warning 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [244](../주석코드/tests/test_budget_app.py#L244) | <code>        # 요약 합계·카테고리 순위를 시험할 지출·수입 거래들을 순회합니다.</code> | 요약 합계·카테고리 순위를 시험할 지출·수입 거래들을 순회합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [245](../주석코드/tests/test_budget_app.py#L245) | <code>        for transaction in (self.transaction(amount=100), self.transaction(amount=200, category=&quot;rent&quot;),</code> | 요약 합계·카테고리 순위를 시험할 지출·수입 거래들을 순회합니다. | (self.transaction(amount=100), self.transaction(amount=200, category=&#x27;rent&#x27;), self.transaction(amount=1000, category=&#x27;salary&#x27;, type=&#x27;income&#x27;), self.transaction(&#x27;2024-02-01&#x27;))를 순회하며 각 항목을 transaction에 넣고 본문을 실행합니다. |
| [246](../주석코드/tests/test_budget_app.py#L246) | <code>                            # 수입 거래와 다른 월의 거래를 더해 합계·월 필터 검증용 반복 대상을 완성합니다.</code> | 수입 거래와 다른 월의 거래를 더해 합계·월 필터 검증용 반복 대상을 완성합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [247](../주석코드/tests/test_budget_app.py#L247) | <code>                            self.transaction(amount=1000, category=&quot;salary&quot;, type=&quot;income&quot;), self.transaction(&quot;2024-02-01&quot;)):</code> | 수입 거래와 다른 월의 거래를 더해 합계·월 필터 검증용 반복 대상을 완성합니다. | 앞에서 시작한 괄호 안의 식·인자·조건을 이어 쓰는 줄입니다. 수입 거래와 다른 월의 거래를 더해 합계·월 필터 검증용 반복 대상을 완성합니다. |
| [248](../주석코드/tests/test_budget_app.py#L248) | <code>            # 요약 검증에 사용할 거래를 하나씩 저장합니다.</code> | 요약 검증에 사용할 거래를 하나씩 저장합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [249](../주석코드/tests/test_budget_app.py#L249) | <code>            self.service.add(transaction)</code> | 요약 검증에 사용할 거래를 하나씩 저장합니다. | self.service.add 함수·메서드를 호출합니다. |
| [250](../주석코드/tests/test_budget_app.py#L250) | <code>        # 지출이 초과하게 될 월 예산 250원을 저장합니다.</code> | 지출이 초과하게 될 월 예산 250원을 저장합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [251](../주석코드/tests/test_budget_app.py#L251) | <code>        self.service.set_budget(&quot;2024-01&quot;, &quot;250&quot;)</code> | 지출이 초과하게 될 월 예산 250원을 저장합니다. | self.service.set_budget 함수·메서드를 호출합니다. |
| [252](../주석코드/tests/test_budget_app.py#L252) | <code>        # 해당 월의 실제 집계 결과를 서비스에서 얻습니다.</code> | 해당 월의 실제 집계 결과를 서비스에서 얻습니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [253](../주석코드/tests/test_budget_app.py#L253) | <code>        result = self.service.summary(&quot;2024-01&quot;)</code> | 해당 월의 실제 집계 결과를 서비스에서 얻습니다. | self.service.summary 함수·메서드를 호출합니다. 반환값을 result에 저장합니다. |
| [254](../주석코드/tests/test_budget_app.py#L254) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [255](../주석코드/tests/test_budget_app.py#L255) | <code>        self.assertEqual((result[&quot;income&quot;], result[&quot;expense&quot;], result[&quot;budget&quot;]), (1000, 300, 250))</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [256](../주석코드/tests/test_budget_app.py#L256) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [257](../주석코드/tests/test_budget_app.py#L257) | <code>        self.assertEqual(result[&quot;categories&quot;], [(&quot;rent&quot;, 200), (&quot;food&quot;, 100)])</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [258](../주석코드/tests/test_budget_app.py#L258) | <code>        # 상위 1개 카테고리를 표시하는 월 요약 CLI를 실행해 출력을 받습니다.</code> | 상위 1개 카테고리를 표시하는 월 요약 CLI를 실행해 출력을 받습니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [259](../주석코드/tests/test_budget_app.py#L259) | <code>        code, out, _ = self.run_cli(&quot;summary&quot;, &quot;--month&quot;, &quot;2024-01&quot;, &quot;--top&quot;, &quot;1&quot;)</code> | 상위 1개 카테고리를 표시하는 월 요약 CLI를 실행해 출력을 받습니다. | self.run_cli 함수·메서드를 호출합니다. 반환값을 (code, out, _)에 저장합니다. |
| [260](../주석코드/tests/test_budget_app.py#L260) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [261](../주석코드/tests/test_budget_app.py#L261) | <code>        self.assertEqual(code, 0)</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [262](../주석코드/tests/test_budget_app.py#L262) | <code>        # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.</code> | 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [263](../주석코드/tests/test_budget_app.py#L263) | <code>        self.assertIn(&quot;120.0%&quot;, out)</code> | 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다. | 첫 번째 값이 두 번째 값에 포함되어야 테스트가 통과합니다. |
| [264](../주석코드/tests/test_budget_app.py#L264) | <code>        # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.</code> | 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [265](../주석코드/tests/test_budget_app.py#L265) | <code>        self.assertIn(&quot;예산 초과&quot;, out)</code> | 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다. | 첫 번째 값이 두 번째 값에 포함되어야 테스트가 통과합니다. |
| [266](../주석코드/tests/test_budget_app.py#L266) | <code>        # 출력하면 안 되는 값이나 Traceback이 결과에 없는지 확인합니다.</code> | 출력하면 안 되는 값이나 Traceback이 결과에 없는지 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [267](../주석코드/tests/test_budget_app.py#L267) | <code>        self.assertNotIn(&quot;2) food&quot;, out)</code> | 출력하면 안 되는 값이나 Traceback이 결과에 없는지 확인합니다. | 첫 번째 값이 두 번째 값에 포함되지 않아야 통과합니다. |
| [268](../주석코드/tests/test_budget_app.py#L268) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [269](../주석코드/tests/test_budget_app.py#L269) | <code>    # 거래 없는 월도 데이터 없음과 설정 예산 0%를 출력하는지 확인합니다.</code> | 거래 없는 월도 데이터 없음과 설정 예산 0%를 출력하는지 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [270](../주석코드/tests/test_budget_app.py#L270) | <code>    def test_empty_summary_still_shows_budget(self) -&gt; None:</code> | 거래 없는 월도 데이터 없음과 설정 예산 0%를 출력하는지 확인합니다. | test_empty_summary_still_shows_budget 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [271](../주석코드/tests/test_budget_app.py#L271) | <code>        # 거래가 없는 2월에 예산 10원만 설정합니다.</code> | 거래가 없는 2월에 예산 10원만 설정합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [272](../주석코드/tests/test_budget_app.py#L272) | <code>        self.service.set_budget(&quot;2024-02&quot;, 10)</code> | 거래가 없는 2월에 예산 10원만 설정합니다. | self.service.set_budget 함수·메서드를 호출합니다. |
| [273](../주석코드/tests/test_budget_app.py#L273) | <code>        # 빈 월의 요약 화면을 실행해 데이터 없음과 예산 표시를 검사할 준비를 합니다.</code> | 빈 월의 요약 화면을 실행해 데이터 없음과 예산 표시를 검사할 준비를 합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [274](../주석코드/tests/test_budget_app.py#L274) | <code>        code, out, _ = self.run_cli(&quot;summary&quot;, &quot;--month&quot;, &quot;2024-02&quot;)</code> | 빈 월의 요약 화면을 실행해 데이터 없음과 예산 표시를 검사할 준비를 합니다. | self.run_cli 함수·메서드를 호출합니다. 반환값을 (code, out, _)에 저장합니다. |
| [275](../주석코드/tests/test_budget_app.py#L275) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [276](../주석코드/tests/test_budget_app.py#L276) | <code>        self.assertEqual(code, 0)</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [277](../주석코드/tests/test_budget_app.py#L277) | <code>        # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.</code> | 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [278](../주석코드/tests/test_budget_app.py#L278) | <code>        self.assertIn(&quot;데이터 없음&quot;, out)</code> | 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다. | 첫 번째 값이 두 번째 값에 포함되어야 테스트가 통과합니다. |
| [279](../주석코드/tests/test_budget_app.py#L279) | <code>        # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.</code> | 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [280](../주석코드/tests/test_budget_app.py#L280) | <code>        self.assertIn(&quot;0.0%&quot;, out)</code> | 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다. | 첫 번째 값이 두 번째 값에 포함되어야 테스트가 통과합니다. |
| [281](../주석코드/tests/test_budget_app.py#L281) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [282](../주석코드/tests/test_budget_app.py#L282) | <code>    # 중복 추가 거부와 사용 중 카테고리 삭제 보호를 확인합니다.</code> | 중복 추가 거부와 사용 중 카테고리 삭제 보호를 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [283](../주석코드/tests/test_budget_app.py#L283) | <code>    def test_category_usage_and_duplicate_guard(self) -&gt; None:</code> | 중복 추가 거부와 사용 중 카테고리 삭제 보호를 확인합니다. | test_category_usage_and_duplicate_guard 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [284](../주석코드/tests/test_budget_app.py#L284) | <code>        # 시험용 leisure 카테고리를 한 번 등록합니다.</code> | 시험용 leisure 카테고리를 한 번 등록합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [285](../주석코드/tests/test_budget_app.py#L285) | <code>        self.service.category_add(&quot;leisure&quot;)</code> | 시험용 leisure 카테고리를 한 번 등록합니다. | self.service.category_add 함수·메서드를 호출합니다. |
| [286](../주석코드/tests/test_budget_app.py#L286) | <code>        # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.</code> | 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [287](../주석코드/tests/test_budget_app.py#L287) | <code>        with self.assertRaises(AppError):</code> | 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다. | with의 자원을 열거나 컨텍스트에 진입합니다. 본문이 끝나거나 예외가 나면 해당 컨텍스트의 종료 처리가 실행됩니다. |
| [288](../주석코드/tests/test_budget_app.py#L288) | <code>            # 같은 카테고리를 다시 등록해 중복 거부를 유도합니다.</code> | 같은 카테고리를 다시 등록해 중복 거부를 유도합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [289](../주석코드/tests/test_budget_app.py#L289) | <code>            self.service.category_add(&quot;leisure&quot;)</code> | 같은 카테고리를 다시 등록해 중복 거부를 유도합니다. | self.service.category_add 함수·메서드를 호출합니다. |
| [290](../주석코드/tests/test_budget_app.py#L290) | <code>        # 아직 거래가 사용하지 않는 leisure 카테고리를 삭제합니다.</code> | 아직 거래가 사용하지 않는 leisure 카테고리를 삭제합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [291](../주석코드/tests/test_budget_app.py#L291) | <code>        self.service.category_remove(&quot;leisure&quot;)</code> | 아직 거래가 사용하지 않는 leisure 카테고리를 삭제합니다. | self.service.category_remove 함수·메서드를 호출합니다. |
| [292](../주석코드/tests/test_budget_app.py#L292) | <code>        # food 카테고리를 사용하는 거래를 저장합니다.</code> | food 카테고리를 사용하는 거래를 저장합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [293](../주석코드/tests/test_budget_app.py#L293) | <code>        self.service.add(self.transaction())</code> | food 카테고리를 사용하는 거래를 저장합니다. | self.service.add 함수·메서드를 호출합니다. |
| [294](../주석코드/tests/test_budget_app.py#L294) | <code>        # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.</code> | 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [295](../주석코드/tests/test_budget_app.py#L295) | <code>        with self.assertRaisesRegex(AppError, &quot;사용 중&quot;):</code> | 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다. | with의 자원을 열거나 컨텍스트에 진입합니다. 본문이 끝나거나 예외가 나면 해당 컨텍스트의 종료 처리가 실행됩니다. |
| [296](../주석코드/tests/test_budget_app.py#L296) | <code>            # 거래에서 사용 중인 food 삭제를 시도해 보호 규칙을 확인합니다.</code> | 거래에서 사용 중인 food 삭제를 시도해 보호 규칙을 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [297](../주석코드/tests/test_budget_app.py#L297) | <code>            self.service.category_remove(&quot;food&quot;)</code> | 거래에서 사용 중인 food 삭제를 시도해 보호 규칙을 확인합니다. | self.service.category_remove 함수·메서드를 호출합니다. |
| [298](../주석코드/tests/test_budget_app.py#L298) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [299](../주석코드/tests/test_budget_app.py#L299) | <code>    # CSV 가져오기→내보내기→재가져오기에서 한글·인용·개행·태그 보존을 확인합니다.</code> | CSV 가져오기→내보내기→재가져오기에서 한글·인용·개행·태그 보존을 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [300](../주석코드/tests/test_budget_app.py#L300) | <code>    def test_import_and_export_roundtrip_unicode_quotes_and_tags(self) -&gt; None:</code> | CSV 가져오기→내보내기→재가져오기에서 한글·인용·개행·태그 보존을 확인합니다. | test_import_and_export_roundtrip_unicode_quotes_and_tags 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [301](../주석코드/tests/test_budget_app.py#L301) | <code>        # 한글·쉼표·큰따옴표·개행·여러 태그가 포함된 CSV를 만듭니다.</code> | 한글·쉼표·큰따옴표·개행·여러 태그가 포함된 CSV를 만듭니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [302](../주석코드/tests/test_budget_app.py#L302) | <code>        path = self.csv_file([[&quot;2024-01-01&quot;, &quot;expense&quot;, &quot;food&quot;, &quot;1200&quot;, &#x27;한글, &quot;메모&quot;\n두 줄&#x27;, &quot;a,b&quot;],</code> | 한글·쉼표·큰따옴표·개행·여러 태그가 포함된 CSV를 만듭니다. | self.csv_file 함수·메서드를 호출합니다. 반환값을 path에 저장합니다. |
| [303](../주석코드/tests/test_budget_app.py#L303) | <code>                              # 두 번째 CSV 행에 월급 수입을 넣고 시험 CSV 생성 호출을 마칩니다.</code> | 두 번째 CSV 행에 월급 수입을 넣고 시험 CSV 생성 호출을 마칩니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [304](../주석코드/tests/test_budget_app.py#L304) | <code>                              [&quot;2024-01-31&quot;, &quot;income&quot;, &quot;salary&quot;, &quot;3000&quot;, &quot;월급&quot;, &quot;&quot;]])</code> | 두 번째 CSV 행에 월급 수입을 넣고 시험 CSV 생성 호출을 마칩니다. | 앞에서 시작한 괄호 안의 식·인자·조건을 이어 쓰는 줄입니다. 두 번째 CSV 행에 월급 수입을 넣고 시험 CSV 생성 호출을 마칩니다. |
| [305](../주석코드/tests/test_budget_app.py#L305) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [306](../주석코드/tests/test_budget_app.py#L306) | <code>        self.assertEqual(self.service.import_csv(path), 2)</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [307](../주석코드/tests/test_budget_app.py#L307) | <code>        # 왕복 검증에 사용할 내보내기 CSV 경로를 정합니다.</code> | 왕복 검증에 사용할 내보내기 CSV 경로를 정합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [308](../주석코드/tests/test_budget_app.py#L308) | <code>        exported = self.root / &quot;export.csv&quot;</code> | 왕복 검증에 사용할 내보내기 CSV 경로를 정합니다. | 오른쪽 식 self.root / &#x27;export.csv&#x27;의 값을 exported에 대입합니다. |
| [309](../주석코드/tests/test_budget_app.py#L309) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [310](../주석코드/tests/test_budget_app.py#L310) | <code>        self.assertEqual(self.service.export_csv(exported, Filters(month=&quot;2024-01&quot;)), 2)</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [311](../주석코드/tests/test_budget_app.py#L311) | <code>        # 내보낸 CSV를 표준 개행 처리로 다시 엽니다.</code> | 내보낸 CSV를 표준 개행 처리로 다시 엽니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [312](../주석코드/tests/test_budget_app.py#L312) | <code>        with exported.open(encoding=&quot;utf-8&quot;, newline=&quot;&quot;) as stream:</code> | 내보낸 CSV를 표준 개행 처리로 다시 엽니다. | with의 자원을 열거나 컨텍스트에 진입합니다. 본문이 끝나거나 예외가 나면 해당 컨텍스트의 종료 처리가 실행됩니다. |
| [313](../주석코드/tests/test_budget_app.py#L313) | <code>            # 작은 시험 CSV를 행 사전 목록으로 읽어 필드 보존을 비교합니다.</code> | 작은 시험 CSV를 행 사전 목록으로 읽어 필드 보존을 비교합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [314](../주석코드/tests/test_budget_app.py#L314) | <code>            rows = list(csv.DictReader(stream))</code> | 작은 시험 CSV를 행 사전 목록으로 읽어 필드 보존을 비교합니다. | 반복 항목을 모두 소비해 목록으로 만듭니다. 반환값을 rows에 저장합니다. |
| [315](../주석코드/tests/test_budget_app.py#L315) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [316](../주석코드/tests/test_budget_app.py#L316) | <code>        self.assertEqual(rows[1][&quot;memo&quot;], &#x27;한글, &quot;메모&quot;\n두 줄&#x27;)</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [317](../주석코드/tests/test_budget_app.py#L317) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [318](../주석코드/tests/test_budget_app.py#L318) | <code>        self.assertEqual(rows[1][&quot;tags&quot;], &quot;a,b&quot;)</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [319](../주석코드/tests/test_budget_app.py#L319) | <code>        # 재가져오기를 검증할 두 번째 독립 데이터 폴더를 준비합니다.</code> | 재가져오기를 검증할 두 번째 독립 데이터 폴더를 준비합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [320](../주석코드/tests/test_budget_app.py#L320) | <code>        second = DataStore(self.root / &quot;second&quot;)</code> | 재가져오기를 검증할 두 번째 독립 데이터 폴더를 준비합니다. | DataStore 함수·메서드를 호출합니다. 반환값을 second에 저장합니다. |
| [321](../주석코드/tests/test_budget_app.py#L321) | <code>        # 두 번째 저장소를 초기화하고 그 세션에서 재가져오기를 검증합니다.</code> | 두 번째 저장소를 초기화하고 그 세션에서 재가져오기를 검증합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [322](../주석코드/tests/test_budget_app.py#L322) | <code>        with second.session():</code> | 두 번째 저장소를 초기화하고 그 세션에서 재가져오기를 검증합니다. | with의 자원을 열거나 컨텍스트에 진입합니다. 본문이 끝나거나 예외가 나면 해당 컨텍스트의 종료 처리가 실행됩니다. |
| [323](../주석코드/tests/test_budget_app.py#L323) | <code>            # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [324](../주석코드/tests/test_budget_app.py#L324) | <code>            self.assertEqual(BudgetService(second).import_csv(exported), 2)</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [325](../주석코드/tests/test_budget_app.py#L325) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [326](../주석코드/tests/test_budget_app.py#L326) | <code>    # 두 번째 행 실패 시 첫 번째 행도 반영되지 않는 전체 취소를 검증합니다.</code> | 두 번째 행 실패 시 첫 번째 행도 반영되지 않는 전체 취소를 검증합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [327](../주석코드/tests/test_budget_app.py#L327) | <code>    def test_import_invalid_later_row_rolls_back_everything(self) -&gt; None:</code> | 두 번째 행 실패 시 첫 번째 행도 반영되지 않는 전체 취소를 검증합니다. | test_import_invalid_later_row_rolls_back_everything 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [328](../주석코드/tests/test_budget_app.py#L328) | <code>        # 가져오기 실패 때 보존되어야 할 기존 거래를 저장합니다.</code> | 가져오기 실패 때 보존되어야 할 기존 거래를 저장합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [329](../주석코드/tests/test_budget_app.py#L329) | <code>        self.service.add(self.transaction())</code> | 가져오기 실패 때 보존되어야 할 기존 거래를 저장합니다. | self.service.add 함수·메서드를 호출합니다. |
| [330](../주석코드/tests/test_budget_app.py#L330) | <code>        # 실패 전 원본 바이트를 보관해 나중에 단 한 바이트도 바뀌지 않았는지 비교합니다.</code> | 실패 전 원본 바이트를 보관해 나중에 단 한 바이트도 바뀌지 않았는지 비교합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [331](../주석코드/tests/test_budget_app.py#L331) | <code>        before = self.store.path(&quot;transactions&quot;).read_bytes()</code> | 실패 전 원본 바이트를 보관해 나중에 단 한 바이트도 바뀌지 않았는지 비교합니다. | self.store.path(&#x27;transactions&#x27;).read_bytes 함수·메서드를 호출합니다. 반환값을 before에 저장합니다. |
| [332](../주석코드/tests/test_budget_app.py#L332) | <code>        # 첫 행은 정상이고 뒤 행의 금액은 0인 실패용 CSV를 만듭니다.</code> | 첫 행은 정상이고 뒤 행의 금액은 0인 실패용 CSV를 만듭니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [333](../주석코드/tests/test_budget_app.py#L333) | <code>        path = self.csv_file([[&quot;2024-01-01&quot;, &quot;expense&quot;, &quot;food&quot;, &quot;10&quot;, &quot;valid&quot;, &quot;&quot;],</code> | 첫 행은 정상이고 뒤 행의 금액은 0인 실패용 CSV를 만듭니다. | self.csv_file 함수·메서드를 호출합니다. 반환값을 path에 저장합니다. |
| [334](../주석코드/tests/test_budget_app.py#L334) | <code>                              # 두 번째 행에 금액 0을 넣어 앞 행 성공 뒤 전체 취소가 필요한 상황을 만듭니다.</code> | 두 번째 행에 금액 0을 넣어 앞 행 성공 뒤 전체 취소가 필요한 상황을 만듭니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [335](../주석코드/tests/test_budget_app.py#L335) | <code>                              [&quot;2024-01-02&quot;, &quot;expense&quot;, &quot;food&quot;, &quot;0&quot;, &quot;invalid&quot;, &quot;&quot;]])</code> | 두 번째 행에 금액 0을 넣어 앞 행 성공 뒤 전체 취소가 필요한 상황을 만듭니다. | 앞에서 시작한 괄호 안의 식·인자·조건을 이어 쓰는 줄입니다. 두 번째 행에 금액 0을 넣어 앞 행 성공 뒤 전체 취소가 필요한 상황을 만듭니다. |
| [336](../주석코드/tests/test_budget_app.py#L336) | <code>        # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.</code> | 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [337](../주석코드/tests/test_budget_app.py#L337) | <code>        with self.assertRaisesRegex(AppError, &quot;CSV 3행&quot;):</code> | 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다. | with의 자원을 열거나 컨텍스트에 진입합니다. 본문이 끝나거나 예외가 나면 해당 컨텍스트의 종료 처리가 실행됩니다. |
| [338](../주석코드/tests/test_budget_app.py#L338) | <code>            # 뒤 행에서 오류가 나야 하는 CSV 가져오기를 실행합니다.</code> | 뒤 행에서 오류가 나야 하는 CSV 가져오기를 실행합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [339](../주석코드/tests/test_budget_app.py#L339) | <code>            self.service.import_csv(path)</code> | 뒤 행에서 오류가 나야 하는 CSV 가져오기를 실행합니다. | self.service.import_csv 함수·메서드를 호출합니다. |
| [340](../주석코드/tests/test_budget_app.py#L340) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [341](../주석코드/tests/test_budget_app.py#L341) | <code>        self.assertEqual(before, self.store.path(&quot;transactions&quot;).read_bytes())</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [342](../주석코드/tests/test_budget_app.py#L342) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [343](../주석코드/tests/test_budget_app.py#L343) | <code>        self.assertEqual(list(self.store.directory.glob(&quot;.import-*&quot;)), [])</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [344](../주석코드/tests/test_budget_app.py#L344) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [345](../주석코드/tests/test_budget_app.py#L345) | <code>    # 중복 헤더·미등록 카테고리·깨진 인코딩을 안전하게 거부하는지 확인합니다.</code> | 중복 헤더·미등록 카테고리·깨진 인코딩을 안전하게 거부하는지 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [346](../주석코드/tests/test_budget_app.py#L346) | <code>    def test_import_bad_headers_unknown_category_and_bad_encoding(self) -&gt; None:</code> | 중복 헤더·미등록 카테고리·깨진 인코딩을 안전하게 거부하는지 확인합니다. | test_import_bad_headers_unknown_category_and_bad_encoding 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [347](../주석코드/tests/test_budget_app.py#L347) | <code>        # amount 헤더가 두 번 있는 잘못된 CSV를 만듭니다.</code> | amount 헤더가 두 번 있는 잘못된 CSV를 만듭니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [348](../주석코드/tests/test_budget_app.py#L348) | <code>        path = self.csv_file([], header=(&quot;date&quot;, &quot;type&quot;, &quot;category&quot;, &quot;amount&quot;, &quot;amount&quot;))</code> | amount 헤더가 두 번 있는 잘못된 CSV를 만듭니다. | self.csv_file 함수·메서드를 호출합니다. 이름을 지정한 인자: header. 반환값을 path에 저장합니다. |
| [349](../주석코드/tests/test_budget_app.py#L349) | <code>        # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.</code> | 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [350](../주석코드/tests/test_budget_app.py#L350) | <code>        with self.assertRaises(AppError):</code> | 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다. | with의 자원을 열거나 컨텍스트에 진입합니다. 본문이 끝나거나 예외가 나면 해당 컨텍스트의 종료 처리가 실행됩니다. |
| [351](../주석코드/tests/test_budget_app.py#L351) | <code>            # 중복 헤더를 실제 가져오기 함수에 넘겨 검증 오류를 유도합니다.</code> | 중복 헤더를 실제 가져오기 함수에 넘겨 검증 오류를 유도합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [352](../주석코드/tests/test_budget_app.py#L352) | <code>            self.service.import_csv(path)</code> | 중복 헤더를 실제 가져오기 함수에 넘겨 검증 오류를 유도합니다. | self.service.import_csv 함수·메서드를 호출합니다. |
| [353](../주석코드/tests/test_budget_app.py#L353) | <code>        # 등록되지 않은 카테고리를 참조하는 CSV를 만듭니다.</code> | 등록되지 않은 카테고리를 참조하는 CSV를 만듭니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [354](../주석코드/tests/test_budget_app.py#L354) | <code>        path = self.csv_file([[&quot;2024-01-01&quot;, &quot;expense&quot;, &quot;missing&quot;, &quot;10&quot;, &quot;&quot;, &quot;&quot;]])</code> | 등록되지 않은 카테고리를 참조하는 CSV를 만듭니다. | self.csv_file 함수·메서드를 호출합니다. 반환값을 path에 저장합니다. |
| [355](../주석코드/tests/test_budget_app.py#L355) | <code>        # 두 값이 달라야 통과합니다. 오류 코드 검사에서는 0과 다름을 확인합니다.</code> | 두 값이 달라야 통과합니다. 오류 코드 검사에서는 0과 다름을 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [356](../주석코드/tests/test_budget_app.py#L356) | <code>        self.assertNotEqual(self.run_cli(&quot;import&quot;, &quot;--from&quot;, str(path))[0], 0)</code> | 두 값이 달라야 통과합니다. 오류 코드 검사에서는 0과 다름을 확인합니다. | 두 값이 달라야 테스트가 통과합니다. |
| [357](../주석코드/tests/test_budget_app.py#L357) | <code>        # CSV를 UTF-8로 해석할 수 없는 바이트로 바꿔 인코딩 오류를 재현합니다.</code> | CSV를 UTF-8로 해석할 수 없는 바이트로 바꿔 인코딩 오류를 재현합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [358](../주석코드/tests/test_budget_app.py#L358) | <code>        path.write_bytes(b&quot;\xff\xff&quot;)</code> | CSV를 UTF-8로 해석할 수 없는 바이트로 바꿔 인코딩 오류를 재현합니다. | path.write_bytes 함수·메서드를 호출합니다. |
| [359](../주석코드/tests/test_budget_app.py#L359) | <code>        # 잘못된 인코딩 CSV를 CLI로 가져오고 종료 코드와 오류 출력을 받습니다.</code> | 잘못된 인코딩 CSV를 CLI로 가져오고 종료 코드와 오류 출력을 받습니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [360](../주석코드/tests/test_budget_app.py#L360) | <code>        code, _, err = self.run_cli(&quot;import&quot;, &quot;--from&quot;, str(path))</code> | 잘못된 인코딩 CSV를 CLI로 가져오고 종료 코드와 오류 출력을 받습니다. | self.run_cli 함수·메서드를 호출합니다. 반환값을 (code, _, err)에 저장합니다. |
| [361](../주석코드/tests/test_budget_app.py#L361) | <code>        # 두 값이 달라야 통과합니다. 오류 코드 검사에서는 0과 다름을 확인합니다.</code> | 두 값이 달라야 통과합니다. 오류 코드 검사에서는 0과 다름을 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [362](../주석코드/tests/test_budget_app.py#L362) | <code>        self.assertNotEqual(code, 0)</code> | 두 값이 달라야 통과합니다. 오류 코드 검사에서는 0과 다름을 확인합니다. | 두 값이 달라야 테스트가 통과합니다. |
| [363](../주석코드/tests/test_budget_app.py#L363) | <code>        # 출력하면 안 되는 값이나 Traceback이 결과에 없는지 확인합니다.</code> | 출력하면 안 되는 값이나 Traceback이 결과에 없는지 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [364](../주석코드/tests/test_budget_app.py#L364) | <code>        self.assertNotIn(&quot;Traceback&quot;, err)</code> | 출력하면 안 되는 값이나 Traceback이 결과에 없는지 확인합니다. | 첫 번째 값이 두 번째 값에 포함되지 않아야 통과합니다. |
| [365](../주석코드/tests/test_budget_app.py#L365) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [366](../주석코드/tests/test_budget_app.py#L366) | <code>    # 선택 열이 없거나 UTF-8 BOM이 있는 정상 CSV를 허용하는지 확인합니다.</code> | 선택 열이 없거나 UTF-8 BOM이 있는 정상 CSV를 허용하는지 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [367](../주석코드/tests/test_budget_app.py#L367) | <code>    def test_optional_csv_columns_and_bom(self) -&gt; None:</code> | 선택 열이 없거나 UTF-8 BOM이 있는 정상 CSV를 허용하는지 확인합니다. | test_optional_csv_columns_and_bom 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [368](../주석코드/tests/test_budget_app.py#L368) | <code>        # 선택 열인 memo·tags 없이 필수 네 열만 가진 정상 CSV를 만듭니다.</code> | 선택 열인 memo·tags 없이 필수 네 열만 가진 정상 CSV를 만듭니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [369](../주석코드/tests/test_budget_app.py#L369) | <code>        path = self.csv_file([[&quot;2024-01-01&quot;, &quot;expense&quot;, &quot;food&quot;, &quot;1&quot;]], header=(&quot;date&quot;, &quot;type&quot;, &quot;category&quot;, &quot;amount&quot;))</code> | 선택 열인 memo·tags 없이 필수 네 열만 가진 정상 CSV를 만듭니다. | self.csv_file 함수·메서드를 호출합니다. 이름을 지정한 인자: header. 반환값을 path에 저장합니다. |
| [370](../주석코드/tests/test_budget_app.py#L370) | <code>        # UTF-8 BOM 바이트를 CSV 앞에 붙여 BOM 허용 여부를 시험합니다.</code> | UTF-8 BOM 바이트를 CSV 앞에 붙여 BOM 허용 여부를 시험합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [371](../주석코드/tests/test_budget_app.py#L371) | <code>        path.write_bytes(b&quot;\xef\xbb\xbf&quot; + path.read_bytes())</code> | UTF-8 BOM 바이트를 CSV 앞에 붙여 BOM 허용 여부를 시험합니다. | path.write_bytes 함수·메서드를 호출합니다. |
| [372](../주석코드/tests/test_budget_app.py#L372) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [373](../주석코드/tests/test_budget_app.py#L373) | <code>        self.assertEqual(self.service.import_csv(path), 1)</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [374](../주석코드/tests/test_budget_app.py#L374) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [375](../주석코드/tests/test_budget_app.py#L375) | <code>    # 기간 없는 내보내기와 실제 저장 파일 덮어쓰기를 막는지 검증합니다.</code> | 기간 없는 내보내기와 실제 저장 파일 덮어쓰기를 막는지 검증합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [376](../주석코드/tests/test_budget_app.py#L376) | <code>    def test_export_requires_period_and_protects_data(self) -&gt; None:</code> | 기간 없는 내보내기와 실제 저장 파일 덮어쓰기를 막는지 검증합니다. | test_export_requires_period_and_protects_data 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [377](../주석코드/tests/test_budget_app.py#L377) | <code>        # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.</code> | 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [378](../주석코드/tests/test_budget_app.py#L378) | <code>        with self.assertRaises(AppError):</code> | 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다. | with의 자원을 열거나 컨텍스트에 진입합니다. 본문이 끝나거나 예외가 나면 해당 컨텍스트의 종료 처리가 실행됩니다. |
| [379](../주석코드/tests/test_budget_app.py#L379) | <code>            # 기간이 없는 내보내기를 실행해 필수 기간 검사 오류를 유도합니다.</code> | 기간이 없는 내보내기를 실행해 필수 기간 검사 오류를 유도합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [380](../주석코드/tests/test_budget_app.py#L380) | <code>            self.service.export_csv(self.root / &quot;out.csv&quot;, Filters())</code> | 기간이 없는 내보내기를 실행해 필수 기간 검사 오류를 유도합니다. | self.service.export_csv 함수·메서드를 호출합니다. |
| [381](../주석코드/tests/test_budget_app.py#L381) | <code>        # 실제 저장 파일 세 개를 각각 내보내기 대상으로 지정해 봅니다.</code> | 실제 저장 파일 세 개를 각각 내보내기 대상으로 지정해 봅니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [382](../주석코드/tests/test_budget_app.py#L382) | <code>        for name in self.store.FILES:</code> | 실제 저장 파일 세 개를 각각 내보내기 대상으로 지정해 봅니다. | self.store.FILES를 순회하며 각 항목을 name에 넣고 본문을 실행합니다. |
| [383](../주석코드/tests/test_budget_app.py#L383) | <code>            # 현재 보호 대상 파일의 전체 경로를 만듭니다.</code> | 현재 보호 대상 파일의 전체 경로를 만듭니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [384](../주석코드/tests/test_budget_app.py#L384) | <code>            path = self.store.directory / name</code> | 현재 보호 대상 파일의 전체 경로를 만듭니다. | 오른쪽 식 self.store.directory / name의 값을 path에 대입합니다. |
| [385](../주석코드/tests/test_budget_app.py#L385) | <code>            # 실패 전 원본 바이트를 보관해 나중에 단 한 바이트도 바뀌지 않았는지 비교합니다.</code> | 실패 전 원본 바이트를 보관해 나중에 단 한 바이트도 바뀌지 않았는지 비교합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [386](../주석코드/tests/test_budget_app.py#L386) | <code>            before = path.read_bytes()</code> | 실패 전 원본 바이트를 보관해 나중에 단 한 바이트도 바뀌지 않았는지 비교합니다. | path.read_bytes 함수·메서드를 호출합니다. 반환값을 before에 저장합니다. |
| [387](../주석코드/tests/test_budget_app.py#L387) | <code>            # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.</code> | 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [388](../주석코드/tests/test_budget_app.py#L388) | <code>            with self.assertRaises(AppError):</code> | 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다. | with의 자원을 열거나 컨텍스트에 진입합니다. 본문이 끝나거나 예외가 나면 해당 컨텍스트의 종료 처리가 실행됩니다. |
| [389](../주석코드/tests/test_budget_app.py#L389) | <code>                # 저장 파일을 덮어쓸 출력 대상으로 지정해 차단되는지 확인합니다.</code> | 저장 파일을 덮어쓸 출력 대상으로 지정해 차단되는지 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [390](../주석코드/tests/test_budget_app.py#L390) | <code>                self.service.export_csv(path, Filters(month=&quot;2024-01&quot;))</code> | 저장 파일을 덮어쓸 출력 대상으로 지정해 차단되는지 확인합니다. | self.service.export_csv 함수·메서드를 호출합니다. |
| [391](../주석코드/tests/test_budget_app.py#L391) | <code>            # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [392](../주석코드/tests/test_budget_app.py#L392) | <code>            self.assertEqual(before, path.read_bytes())</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [393](../주석코드/tests/test_budget_app.py#L393) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [394](../주석코드/tests/test_budget_app.py#L394) | <code>    # 기간 경계를 포함하며 결과 0건이어도 CSV 헤더는 만드는지 확인합니다.</code> | 기간 경계를 포함하며 결과 0건이어도 CSV 헤더는 만드는지 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [395](../주석코드/tests/test_budget_app.py#L395) | <code>    def test_export_range_and_empty_header(self) -&gt; None:</code> | 기간 경계를 포함하며 결과 0건이어도 CSV 헤더는 만드는지 확인합니다. | test_export_range_and_empty_header 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [396](../주석코드/tests/test_budget_app.py#L396) | <code>        # 기간 경계 내보내기 검증에 사용할 기준 거래를 저장합니다.</code> | 기간 경계 내보내기 검증에 사용할 기준 거래를 저장합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [397](../주석코드/tests/test_budget_app.py#L397) | <code>        self.service.add(self.transaction())</code> | 기간 경계 내보내기 검증에 사용할 기준 거래를 저장합니다. | self.service.add 함수·메서드를 호출합니다. |
| [398](../주석코드/tests/test_budget_app.py#L398) | <code>        # 기간 조건을 달리하여 내보낼 시험 CSV 경로를 정합니다.</code> | 기간 조건을 달리하여 내보낼 시험 CSV 경로를 정합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [399](../주석코드/tests/test_budget_app.py#L399) | <code>        path = self.root / &quot;out.csv&quot;</code> | 기간 조건을 달리하여 내보낼 시험 CSV 경로를 정합니다. | 오른쪽 식 self.root / &#x27;out.csv&#x27;의 값을 path에 대입합니다. |
| [400](../주석코드/tests/test_budget_app.py#L400) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [401](../주석코드/tests/test_budget_app.py#L401) | <code>        self.assertEqual(self.service.export_csv(path, Filters(start=&quot;2024-01-15&quot;, end=&quot;2024-01-15&quot;)), 1)</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [402](../주석코드/tests/test_budget_app.py#L402) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [403](../주석코드/tests/test_budget_app.py#L403) | <code>        self.assertEqual(self.service.export_csv(path, Filters(month=&quot;2023-01&quot;)), 0)</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [404](../주석코드/tests/test_budget_app.py#L404) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [405](../주석코드/tests/test_budget_app.py#L405) | <code>        self.assertEqual(len(path.read_text(encoding=&quot;utf-8&quot;).splitlines()), 1)</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [406](../주석코드/tests/test_budget_app.py#L406) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [407](../주석코드/tests/test_budget_app.py#L407) | <code>    # 쓰기 도중 오류와 os.replace 실패를 주입해 원본·임시 파일 정리를 검증합니다.</code> | 쓰기 도중 오류와 os.replace 실패를 주입해 원본·임시 파일 정리를 검증합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [408](../주석코드/tests/test_budget_app.py#L408) | <code>    def test_atomic_write_failure_does_not_truncate_original(self) -&gt; None:</code> | 쓰기 도중 오류와 os.replace 실패를 주입해 원본·임시 파일 정리를 검증합니다. | test_atomic_write_failure_does_not_truncate_original 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [409](../주석코드/tests/test_budget_app.py#L409) | <code>        # 쓰기 실패 뒤에도 남아 있어야 할 유효한 거래를 저장합니다.</code> | 쓰기 실패 뒤에도 남아 있어야 할 유효한 거래를 저장합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [410](../주석코드/tests/test_budget_app.py#L410) | <code>        self.service.add(self.transaction())</code> | 쓰기 실패 뒤에도 남아 있어야 할 유효한 거래를 저장합니다. | self.service.add 함수·메서드를 호출합니다. |
| [411](../주석코드/tests/test_budget_app.py#L411) | <code>        # 오류 전후 바이트를 비교할 거래 파일 경로를 얻습니다.</code> | 오류 전후 바이트를 비교할 거래 파일 경로를 얻습니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [412](../주석코드/tests/test_budget_app.py#L412) | <code>        path = self.store.path(&quot;transactions&quot;)</code> | 오류 전후 바이트를 비교할 거래 파일 경로를 얻습니다. | self.store.path 함수·메서드를 호출합니다. 반환값을 path에 저장합니다. |
| [413](../주석코드/tests/test_budget_app.py#L413) | <code>        # 실패 전 원본 바이트를 보관해 나중에 단 한 바이트도 바뀌지 않았는지 비교합니다.</code> | 실패 전 원본 바이트를 보관해 나중에 단 한 바이트도 바뀌지 않았는지 비교합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [414](../주석코드/tests/test_budget_app.py#L414) | <code>        before = path.read_bytes()</code> | 실패 전 원본 바이트를 보관해 나중에 단 한 바이트도 바뀌지 않았는지 비교합니다. | path.read_bytes 함수·메서드를 호출합니다. 반환값을 before에 저장합니다. |
| [415](../주석코드/tests/test_budget_app.py#L415) | <code>        # 일부 기록 뒤 고의 오류를 내는 제너레이터로 저장 실패를 재현합니다.</code> | 일부 기록 뒤 고의 오류를 내는 제너레이터로 저장 실패를 재현합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [416](../주석코드/tests/test_budget_app.py#L416) | <code>        def records():</code> | 일부 기록 뒤 고의 오류를 내는 제너레이터로 저장 실패를 재현합니다. | records 함수를 정의합니다. 인자: 없음. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [417](../주석코드/tests/test_budget_app.py#L417) | <code>            # 쓰기가 일부 진행된 상태를 만들기 위해 레코드 하나를 먼저 제공합니다.</code> | 쓰기가 일부 진행된 상태를 만들기 위해 레코드 하나를 먼저 제공합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [418](../주석코드/tests/test_budget_app.py#L418) | <code>            yield {&quot;partial&quot;: True}</code> | 쓰기가 일부 진행된 상태를 만들기 위해 레코드 하나를 먼저 제공합니다. | 값을 호출자에게 전달하고 다음 요청까지 실행을 멈춥니다. 반복자나 컨텍스트 관리자의 재개 시 이 다음에서 이어집니다. |
| [419](../주석코드/tests/test_budget_app.py#L419) | <code>            # 다음 레코드를 요청할 때 디스크 실패를 흉내 낸 오류를 발생시킵니다.</code> | 다음 레코드를 요청할 때 디스크 실패를 흉내 낸 오류를 발생시킵니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [420](../주석코드/tests/test_budget_app.py#L420) | <code>            raise OSError(&quot;simulated disk failure&quot;)</code> | 다음 레코드를 요청할 때 디스크 실패를 흉내 낸 오류를 발생시킵니다. | OSError(&#x27;simulated disk failure&#x27;) 예외를 발생시켜 현재 정상 처리 흐름을 중단합니다. |
| [421](../주석코드/tests/test_budget_app.py#L421) | <code>        # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.</code> | 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [422](../주석코드/tests/test_budget_app.py#L422) | <code>        with self.assertRaises(OSError):</code> | 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다. | with의 자원을 열거나 컨텍스트에 진입합니다. 본문이 끝나거나 예외가 나면 해당 컨텍스트의 종료 처리가 실행됩니다. |
| [423](../주석코드/tests/test_budget_app.py#L423) | <code>            # 중간에 실패하는 레코드 반복자로 JSONL 쓰기를 실제 실행합니다.</code> | 중간에 실패하는 레코드 반복자로 JSONL 쓰기를 실제 실행합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [424](../주석코드/tests/test_budget_app.py#L424) | <code>            write_jsonl(path, records())</code> | 중간에 실패하는 레코드 반복자로 JSONL 쓰기를 실제 실행합니다. | 레코드를 JSONL로 안전하게 기록합니다. |
| [425](../주석코드/tests/test_budget_app.py#L425) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [426](../주석코드/tests/test_budget_app.py#L426) | <code>        self.assertEqual(path.read_bytes(), before)</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [427](../주석코드/tests/test_budget_app.py#L427) | <code>        # 실제 사용자 입력/운영체제 기능을 대신하는 조건을 주입해 실패 경로를 재현합니다.</code> | 실제 사용자 입력/운영체제 기능을 대신하는 조건을 주입해 실패 경로를 재현합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [428](../주석코드/tests/test_budget_app.py#L428) | <code>        with patch(&quot;budget_app.storage.os.replace&quot;, side_effect=PermissionError(&quot;simulated replace failure&quot;)):</code> | 실제 사용자 입력/운영체제 기능을 대신하는 조건을 주입해 실패 경로를 재현합니다. | with의 자원을 열거나 컨텍스트에 진입합니다. 본문이 끝나거나 예외가 나면 해당 컨텍스트의 종료 처리가 실행됩니다. |
| [429](../주석코드/tests/test_budget_app.py#L429) | <code>            # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.</code> | 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [430](../주석코드/tests/test_budget_app.py#L430) | <code>            with self.assertRaises(PermissionError):</code> | 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다. | with의 자원을 열거나 컨텍스트에 진입합니다. 본문이 끝나거나 예외가 나면 해당 컨텍스트의 종료 처리가 실행됩니다. |
| [431](../주석코드/tests/test_budget_app.py#L431) | <code>                # 파일 교체를 실패시키는 mock 아래에서 거래 저장을 실행합니다.</code> | 파일 교체를 실패시키는 mock 아래에서 거래 저장을 실행합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [432](../주석코드/tests/test_budget_app.py#L432) | <code>                self.service.add(self.transaction())</code> | 파일 교체를 실패시키는 mock 아래에서 거래 저장을 실행합니다. | self.service.add 함수·메서드를 호출합니다. |
| [433](../주석코드/tests/test_budget_app.py#L433) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [434](../주석코드/tests/test_budget_app.py#L434) | <code>        self.assertEqual(path.read_bytes(), before)</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [435](../주석코드/tests/test_budget_app.py#L435) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [436](../주석코드/tests/test_budget_app.py#L436) | <code>        self.assertEqual(list(self.store.directory.glob(&quot;.budget-*.tmp&quot;)), [])</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [437](../주석코드/tests/test_budget_app.py#L437) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [438](../주석코드/tests/test_budget_app.py#L438) | <code>    # 파일 뒤쪽 손상을 만났을 때 새 저장으로 손상 원본을 덮어쓰지 않는지 확인합니다.</code> | 파일 뒤쪽 손상을 만났을 때 새 저장으로 손상 원본을 덮어쓰지 않는지 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [439](../주석코드/tests/test_budget_app.py#L439) | <code>    def test_corruption_during_rewrite_preserves_original(self) -&gt; None:</code> | 파일 뒤쪽 손상을 만났을 때 새 저장으로 손상 원본을 덮어쓰지 않는지 확인합니다. | test_corruption_during_rewrite_preserves_original 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [440](../주석코드/tests/test_budget_app.py#L440) | <code>        # 뒤쪽 데이터 손상을 시험하기 전에 정상 거래 한 건을 저장합니다.</code> | 뒤쪽 데이터 손상을 시험하기 전에 정상 거래 한 건을 저장합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [441](../주석코드/tests/test_budget_app.py#L441) | <code>        self.service.add(self.transaction())</code> | 뒤쪽 데이터 손상을 시험하기 전에 정상 거래 한 건을 저장합니다. | self.service.add 함수·메서드를 호출합니다. |
| [442](../주석코드/tests/test_budget_app.py#L442) | <code>        # 손상 데이터를 덧붙일 임시 거래 파일 경로를 얻습니다.</code> | 손상 데이터를 덧붙일 임시 거래 파일 경로를 얻습니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [443](../주석코드/tests/test_budget_app.py#L443) | <code>        path = self.store.path(&quot;transactions&quot;)</code> | 손상 데이터를 덧붙일 임시 거래 파일 경로를 얻습니다. | self.store.path 함수·메서드를 호출합니다. 반환값을 path에 저장합니다. |
| [444](../주석코드/tests/test_budget_app.py#L444) | <code>        # 정상 거래를 보존하면서 파일 끝에 내용을 추가하는 모드로 엽니다.</code> | 정상 거래를 보존하면서 파일 끝에 내용을 추가하는 모드로 엽니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [445](../주석코드/tests/test_budget_app.py#L445) | <code>        with path.open(&quot;a&quot;, encoding=&quot;utf-8&quot;) as stream:</code> | 정상 거래를 보존하면서 파일 끝에 내용을 추가하는 모드로 엽니다. | with의 자원을 열거나 컨텍스트에 진입합니다. 본문이 끝나거나 예외가 나면 해당 컨텍스트의 종료 처리가 실행됩니다. |
| [446](../주석코드/tests/test_budget_app.py#L446) | <code>            # 정상 JSON이 아닌 줄을 추가해 저장 데이터 손상을 재현합니다.</code> | 정상 JSON이 아닌 줄을 추가해 저장 데이터 손상을 재현합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [447](../주석코드/tests/test_budget_app.py#L447) | <code>            stream.write(&quot;{broken\n&quot;)</code> | 정상 JSON이 아닌 줄을 추가해 저장 데이터 손상을 재현합니다. | stream.write 함수·메서드를 호출합니다. |
| [448](../주석코드/tests/test_budget_app.py#L448) | <code>        # 실패 전 원본 바이트를 보관해 나중에 단 한 바이트도 바뀌지 않았는지 비교합니다.</code> | 실패 전 원본 바이트를 보관해 나중에 단 한 바이트도 바뀌지 않았는지 비교합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [449](../주석코드/tests/test_budget_app.py#L449) | <code>        before = path.read_bytes()</code> | 실패 전 원본 바이트를 보관해 나중에 단 한 바이트도 바뀌지 않았는지 비교합니다. | path.read_bytes 함수·메서드를 호출합니다. 반환값을 before에 저장합니다. |
| [450](../주석코드/tests/test_budget_app.py#L450) | <code>        # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.</code> | 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [451](../주석코드/tests/test_budget_app.py#L451) | <code>        with self.assertRaises(AppError):</code> | 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다. | with의 자원을 열거나 컨텍스트에 진입합니다. 본문이 끝나거나 예외가 나면 해당 컨텍스트의 종료 처리가 실행됩니다. |
| [452](../주석코드/tests/test_budget_app.py#L452) | <code>            # 손상 파일을 읽어야 하는 추가 저장을 실행해 원본 보존 경로를 확인합니다.</code> | 손상 파일을 읽어야 하는 추가 저장을 실행해 원본 보존 경로를 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [453](../주석코드/tests/test_budget_app.py#L453) | <code>            self.service.add(self.transaction())</code> | 손상 파일을 읽어야 하는 추가 저장을 실행해 원본 보존 경로를 확인합니다. | self.service.add 함수·메서드를 호출합니다. |
| [454](../주석코드/tests/test_budget_app.py#L454) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [455](../주석코드/tests/test_budget_app.py#L455) | <code>        self.assertEqual(before, path.read_bytes())</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [456](../주석코드/tests/test_budget_app.py#L456) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [457](../주석코드/tests/test_budget_app.py#L457) | <code>    # 필드 누락과 정렬 손상이 거래 읽기에서 보고되는지 확인합니다.</code> | 필드 누락과 정렬 손상이 거래 읽기에서 보고되는지 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [458](../주석코드/tests/test_budget_app.py#L458) | <code>    def test_invalid_schema_and_sort_order_are_reported(self) -&gt; None:</code> | 필드 누락과 정렬 손상이 거래 읽기에서 보고되는지 확인합니다. | test_invalid_schema_and_sort_order_are_reported 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [459](../주석코드/tests/test_budget_app.py#L459) | <code>        # 스키마와 정렬 손상을 재현할 시험 거래 파일 경로를 얻습니다.</code> | 스키마와 정렬 손상을 재현할 시험 거래 파일 경로를 얻습니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [460](../주석코드/tests/test_budget_app.py#L460) | <code>        path = self.store.path(&quot;transactions&quot;)</code> | 스키마와 정렬 손상을 재현할 시험 거래 파일 경로를 얻습니다. | self.store.path 함수·메서드를 호출합니다. 반환값을 path에 저장합니다. |
| [461](../주석코드/tests/test_budget_app.py#L461) | <code>        # 필수 필드가 없는 레코드와 오름차순 거래 배열을 차례대로 시험합니다.</code> | 필수 필드가 없는 레코드와 오름차순 거래 배열을 차례대로 시험합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [462](../주석코드/tests/test_budget_app.py#L462) | <code>        for rows in ([{&quot;id&quot;: &quot;bad&quot;}], [self.transaction(&quot;2024-01-01&quot;).record(), self.transaction(&quot;2024-02-01&quot;).record()]):</code> | 필수 필드가 없는 레코드와 오름차순 거래 배열을 차례대로 시험합니다. | ([{&#x27;id&#x27;: &#x27;bad&#x27;}], [self.transaction(&#x27;2024-01-01&#x27;).record(), self.transaction(&#x27;2024-02-01&#x27;).record()])를 순회하며 각 항목을 rows에 넣고 본문을 실행합니다. |
| [463](../주석코드/tests/test_budget_app.py#L463) | <code>            # 시험할 손상 구조를 JSONL 파일로 기록합니다.</code> | 시험할 손상 구조를 JSONL 파일로 기록합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [464](../주석코드/tests/test_budget_app.py#L464) | <code>            write_jsonl(path, rows)</code> | 시험할 손상 구조를 JSONL 파일로 기록합니다. | 레코드를 JSONL로 안전하게 기록합니다. |
| [465](../주석코드/tests/test_budget_app.py#L465) | <code>            # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.</code> | 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [466](../주석코드/tests/test_budget_app.py#L466) | <code>            with self.assertRaises(AppError):</code> | 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다. | with의 자원을 열거나 컨텍스트에 진입합니다. 본문이 끝나거나 예외가 나면 해당 컨텍스트의 종료 처리가 실행됩니다. |
| [467](../주석코드/tests/test_budget_app.py#L467) | <code>                # 거래 반복자를 끝까지 소비해 손상 검증이 실제 실행되게 합니다.</code> | 거래 반복자를 끝까지 소비해 손상 검증이 실제 실행되게 합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [468](../주석코드/tests/test_budget_app.py#L468) | <code>                list(self.service.transactions.iter_all())</code> | 거래 반복자를 끝까지 소비해 손상 검증이 실제 실행되게 합니다. | 반복 항목을 모두 소비해 목록으로 만듭니다. |
| [469](../주석코드/tests/test_budget_app.py#L469) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [470](../주석코드/tests/test_budget_app.py#L470) | <code>    # 두 번째 세션을 막고 정상·예외 종료에서 잠금을 정리하는지 검증합니다.</code> | 두 번째 세션을 막고 정상·예외 종료에서 잠금을 정리하는지 검증합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [471](../주석코드/tests/test_budget_app.py#L471) | <code>    def test_lock_blocks_second_command_and_cleans_up(self) -&gt; None:</code> | 두 번째 세션을 막고 정상·예외 종료에서 잠금을 정리하는지 검증합니다. | test_lock_blocks_second_command_and_cleans_up 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [472](../주석코드/tests/test_budget_app.py#L472) | <code>        # 첫 번째 세션으로 데이터 폴더의 잠금을 보유합니다.</code> | 첫 번째 세션으로 데이터 폴더의 잠금을 보유합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [473](../주석코드/tests/test_budget_app.py#L473) | <code>        with self.store.session():</code> | 첫 번째 세션으로 데이터 폴더의 잠금을 보유합니다. | with의 자원을 열거나 컨텍스트에 진입합니다. 본문이 끝나거나 예외가 나면 해당 컨텍스트의 종료 처리가 실행됩니다. |
| [474](../주석코드/tests/test_budget_app.py#L474) | <code>            # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.</code> | 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [475](../주석코드/tests/test_budget_app.py#L475) | <code>            with self.assertRaises(AppError):</code> | 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다. | with의 자원을 열거나 컨텍스트에 진입합니다. 본문이 끝나거나 예외가 나면 해당 컨텍스트의 종료 처리가 실행됩니다. |
| [476](../주석코드/tests/test_budget_app.py#L476) | <code>                # 같은 폴더에 두 번째 세션 진입을 시도해 잠금 충돌을 유도합니다.</code> | 같은 폴더에 두 번째 세션 진입을 시도해 잠금 충돌을 유도합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [477](../주석코드/tests/test_budget_app.py#L477) | <code>                with DataStore(self.store.directory).session():</code> | 같은 폴더에 두 번째 세션 진입을 시도해 잠금 충돌을 유도합니다. | with의 자원을 열거나 컨텍스트에 진입합니다. 본문이 끝나거나 예외가 나면 해당 컨텍스트의 종료 처리가 실행됩니다. |
| [478](../주석코드/tests/test_budget_app.py#L478) | <code>                    # 두 번째 세션에 진입했다면 잠금이 우회된 것이므로 테스트를 실패시킵니다.</code> | 두 번째 세션에 진입했다면 잠금이 우회된 것이므로 테스트를 실패시킵니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [479](../주석코드/tests/test_budget_app.py#L479) | <code>                    self.fail(&quot;lock bypass&quot;)</code> | 두 번째 세션에 진입했다면 잠금이 우회된 것이므로 테스트를 실패시킵니다. | 이 코드에 도달한 경우 테스트를 즉시 실패시킵니다. |
| [480](../주석코드/tests/test_budget_app.py#L480) | <code>        # 정리 후 잠금 파일 등이 남아 있지 않아야 합니다.</code> | 정리 후 잠금 파일 등이 남아 있지 않아야 합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [481](../주석코드/tests/test_budget_app.py#L481) | <code>        self.assertFalse((self.store.directory / &quot;.budget.lock&quot;).exists())</code> | 정리 후 잠금 파일 등이 남아 있지 않아야 합니다. | 검사값이 거짓으로 평가되어야 테스트가 통과합니다. |
| [482](../주석코드/tests/test_budget_app.py#L482) | <code>        # 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다.</code> | 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [483](../주석코드/tests/test_budget_app.py#L483) | <code>        with self.assertRaises(RuntimeError):</code> | 오류가 발생해야 통과하는 검증입니다. 오류가 없으면 테스트 실패입니다. | with의 자원을 열거나 컨텍스트에 진입합니다. 본문이 끝나거나 예외가 나면 해당 컨텍스트의 종료 처리가 실행됩니다. |
| [484](../주석코드/tests/test_budget_app.py#L484) | <code>            # 예외 종료 때도 잠금이 정리되는지 검사할 세션을 엽니다.</code> | 예외 종료 때도 잠금이 정리되는지 검사할 세션을 엽니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [485](../주석코드/tests/test_budget_app.py#L485) | <code>            with self.store.session():</code> | 예외 종료 때도 잠금이 정리되는지 검사할 세션을 엽니다. | with의 자원을 열거나 컨텍스트에 진입합니다. 본문이 끝나거나 예외가 나면 해당 컨텍스트의 종료 처리가 실행됩니다. |
| [486](../주석코드/tests/test_budget_app.py#L486) | <code>                # 세션 본문에서 고의 오류를 발생시켜 finally의 잠금 정리를 시험합니다.</code> | 세션 본문에서 고의 오류를 발생시켜 finally의 잠금 정리를 시험합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [487](../주석코드/tests/test_budget_app.py#L487) | <code>                raise RuntimeError(&quot;test&quot;)</code> | 세션 본문에서 고의 오류를 발생시켜 finally의 잠금 정리를 시험합니다. | RuntimeError(&#x27;test&#x27;) 예외를 발생시켜 현재 정상 처리 흐름을 중단합니다. |
| [488](../주석코드/tests/test_budget_app.py#L488) | <code>        # 정리 후 잠금 파일 등이 남아 있지 않아야 합니다.</code> | 정리 후 잠금 파일 등이 남아 있지 않아야 합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [489](../주석코드/tests/test_budget_app.py#L489) | <code>        self.assertFalse((self.store.directory / &quot;.budget.lock&quot;).exists())</code> | 정리 후 잠금 파일 등이 남아 있지 않아야 합니다. | 검사값이 거짓으로 평가되어야 테스트가 통과합니다. |
| [490](../주석코드/tests/test_budget_app.py#L490) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [491](../주석코드/tests/test_budget_app.py#L491) | <code>    # 백업 이름 구별 및 ZIP 안의 세 파일 이름·바이트 일치를 확인합니다.</code> | 백업 이름 구별 및 ZIP 안의 세 파일 이름·바이트 일치를 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [492](../주석코드/tests/test_budget_app.py#L492) | <code>    def test_backup_contains_all_persistent_files(self) -&gt; None:</code> | 백업 이름 구별 및 ZIP 안의 세 파일 이름·바이트 일치를 확인합니다. | test_backup_contains_all_persistent_files 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [493](../주석코드/tests/test_budget_app.py#L493) | <code>        # 백업 내용과 비교할 거래를 먼저 저장합니다.</code> | 백업 내용과 비교할 거래를 먼저 저장합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [494](../주석코드/tests/test_budget_app.py#L494) | <code>        self.service.add(self.transaction())</code> | 백업 내용과 비교할 거래를 먼저 저장합니다. | self.service.add 함수·메서드를 호출합니다. |
| [495](../주석코드/tests/test_budget_app.py#L495) | <code>        # 실제 ZIP 백업을 만들고 생성된 경로를 받습니다.</code> | 실제 ZIP 백업을 만들고 생성된 경로를 받습니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [496](../주석코드/tests/test_budget_app.py#L496) | <code>        path = self.service.backup()</code> | 실제 ZIP 백업을 만들고 생성된 경로를 받습니다. | self.service.backup 함수·메서드를 호출합니다. 반환값을 path에 저장합니다. |
| [497](../주석코드/tests/test_budget_app.py#L497) | <code>        # 두 값이 달라야 통과합니다. 오류 코드 검사에서는 0과 다름을 확인합니다.</code> | 두 값이 달라야 통과합니다. 오류 코드 검사에서는 0과 다름을 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [498](../주석코드/tests/test_budget_app.py#L498) | <code>        self.assertNotEqual(path, self.service.backup())</code> | 두 값이 달라야 통과합니다. 오류 코드 검사에서는 0과 다름을 확인합니다. | 두 값이 달라야 테스트가 통과합니다. |
| [499](../주석코드/tests/test_budget_app.py#L499) | <code>        # 생성한 ZIP을 열어 내부 파일 목록과 내용을 검사합니다.</code> | 생성한 ZIP을 열어 내부 파일 목록과 내용을 검사합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [500](../주석코드/tests/test_budget_app.py#L500) | <code>        with zipfile.ZipFile(path) as archive:</code> | 생성한 ZIP을 열어 내부 파일 목록과 내용을 검사합니다. | with의 자원을 열거나 컨텍스트에 진입합니다. 본문이 끝나거나 예외가 나면 해당 컨텍스트의 종료 처리가 실행됩니다. |
| [501](../주석코드/tests/test_budget_app.py#L501) | <code>            # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [502](../주석코드/tests/test_budget_app.py#L502) | <code>            self.assertEqual(set(archive.namelist()), set(self.store.FILES))</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [503](../주석코드/tests/test_budget_app.py#L503) | <code>            # 영구 저장 파일 세 개를 하나씩 원본 바이트와 비교합니다.</code> | 영구 저장 파일 세 개를 하나씩 원본 바이트와 비교합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [504](../주석코드/tests/test_budget_app.py#L504) | <code>            for name in self.store.FILES:</code> | 영구 저장 파일 세 개를 하나씩 원본 바이트와 비교합니다. | self.store.FILES를 순회하며 각 항목을 name에 넣고 본문을 실행합니다. |
| [505](../주석코드/tests/test_budget_app.py#L505) | <code>                # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [506](../주석코드/tests/test_budget_app.py#L506) | <code>                self.assertEqual(archive.read(name), (self.store.directory / name).read_bytes())</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [507](../주석코드/tests/test_budget_app.py#L507) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [508](../주석코드/tests/test_budget_app.py#L508) | <code>    # 대화형 입력 저장과 --limit 1이 한 건만 출력하는지 확인합니다.</code> | 대화형 입력 저장과 --limit 1이 한 건만 출력하는지 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [509](../주석코드/tests/test_budget_app.py#L509) | <code>    def test_interactive_add_and_list_limit(self) -&gt; None:</code> | 대화형 입력 저장과 --limit 1이 한 건만 출력하는지 확인합니다. | test_interactive_add_and_list_limit 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [510](../주석코드/tests/test_budget_app.py#L510) | <code>        # 대화형 add 질문 순서에 맞춘 모의 답변 여섯 개를 준비합니다.</code> | 대화형 add 질문 순서에 맞춘 모의 답변 여섯 개를 준비합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [511](../주석코드/tests/test_budget_app.py#L511) | <code>        inputs = [&quot;2024-01-15&quot;, &quot;expense&quot;, &quot;food&quot;, &quot;15000&quot;, &quot;점심&quot;, &quot;meal&quot;]</code> | 대화형 add 질문 순서에 맞춘 모의 답변 여섯 개를 준비합니다. | 오른쪽 식 [&#x27;2024-01-15&#x27;, &#x27;expense&#x27;, &#x27;food&#x27;, &#x27;15000&#x27;, &#x27;점심&#x27;, &#x27;meal&#x27;]의 값을 inputs에 대입합니다. |
| [512](../주석코드/tests/test_budget_app.py#L512) | <code>        # 모의 답변으로 add를 실행하고 저장 결과 출력을 받습니다.</code> | 모의 답변으로 add를 실행하고 저장 결과 출력을 받습니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [513](../주석코드/tests/test_budget_app.py#L513) | <code>        code, out, _ = self.run_cli(&quot;add&quot;, inputs=inputs)</code> | 모의 답변으로 add를 실행하고 저장 결과 출력을 받습니다. | self.run_cli 함수·메서드를 호출합니다. 이름을 지정한 인자: inputs. 반환값을 (code, out, _)에 저장합니다. |
| [514](../주석코드/tests/test_budget_app.py#L514) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [515](../주석코드/tests/test_budget_app.py#L515) | <code>        self.assertEqual(code, 0)</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [516](../주석코드/tests/test_budget_app.py#L516) | <code>        # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.</code> | 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [517](../주석코드/tests/test_budget_app.py#L517) | <code>        self.assertIn(&quot;id=TX-&quot;, out)</code> | 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다. | 첫 번째 값이 두 번째 값에 포함되어야 테스트가 통과합니다. |
| [518](../주석코드/tests/test_budget_app.py#L518) | <code>        # 목록 제한이 실제로 작동하는지 확인하기 위해 거래를 추가합니다.</code> | 목록 제한이 실제로 작동하는지 확인하기 위해 거래를 추가합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [519](../주석코드/tests/test_budget_app.py#L519) | <code>        self.service.add(self.transaction())</code> | 목록 제한이 실제로 작동하는지 확인하기 위해 거래를 추가합니다. | self.service.add 함수·메서드를 호출합니다. |
| [520](../주석코드/tests/test_budget_app.py#L520) | <code>        # 최대 한 건만 출력하도록 list 명령을 실행합니다.</code> | 최대 한 건만 출력하도록 list 명령을 실행합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [521](../주석코드/tests/test_budget_app.py#L521) | <code>        code, out, _ = self.run_cli(&quot;list&quot;, &quot;--limit&quot;, &quot;1&quot;)</code> | 최대 한 건만 출력하도록 list 명령을 실행합니다. | self.run_cli 함수·메서드를 호출합니다. 반환값을 (code, out, _)에 저장합니다. |
| [522](../주석코드/tests/test_budget_app.py#L522) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [523](../주석코드/tests/test_budget_app.py#L523) | <code>        self.assertEqual(code, 0)</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [524](../주석코드/tests/test_budget_app.py#L524) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [525](../주석코드/tests/test_budget_app.py#L525) | <code>        self.assertEqual(out.count(&quot;TX-&quot;), 1)</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [526](../주석코드/tests/test_budget_app.py#L526) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [527](../주석코드/tests/test_budget_app.py#L527) | <code>    # 없는 id와 EOF 취소에서 힌트·종료 코드·스택트레이스 생략을 확인합니다.</code> | 없는 id와 EOF 취소에서 힌트·종료 코드·스택트레이스 생략을 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [528](../주석코드/tests/test_budget_app.py#L528) | <code>    def test_cli_error_and_cancel_have_no_traceback(self) -&gt; None:</code> | 없는 id와 EOF 취소에서 힌트·종료 코드·스택트레이스 생략을 확인합니다. | test_cli_error_and_cancel_have_no_traceback 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [529](../주석코드/tests/test_budget_app.py#L529) | <code>        # 없는 ID 삭제를 CLI로 실행해 실패 코드와 안내 문구를 받습니다.</code> | 없는 ID 삭제를 CLI로 실행해 실패 코드와 안내 문구를 받습니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [530](../주석코드/tests/test_budget_app.py#L530) | <code>        code, _, err = self.run_cli(&quot;delete&quot;, &quot;--id&quot;, &quot;unknown&quot;)</code> | 없는 ID 삭제를 CLI로 실행해 실패 코드와 안내 문구를 받습니다. | self.run_cli 함수·메서드를 호출합니다. 반환값을 (code, _, err)에 저장합니다. |
| [531](../주석코드/tests/test_budget_app.py#L531) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [532](../주석코드/tests/test_budget_app.py#L532) | <code>        self.assertEqual(code, 1)</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [533](../주석코드/tests/test_budget_app.py#L533) | <code>        # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.</code> | 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [534](../주석코드/tests/test_budget_app.py#L534) | <code>        self.assertIn(&quot;[힌트]&quot;, err)</code> | 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다. | 첫 번째 값이 두 번째 값에 포함되어야 테스트가 통과합니다. |
| [535](../주석코드/tests/test_budget_app.py#L535) | <code>        # 출력하면 안 되는 값이나 Traceback이 결과에 없는지 확인합니다.</code> | 출력하면 안 되는 값이나 Traceback이 결과에 없는지 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [536](../주석코드/tests/test_budget_app.py#L536) | <code>        self.assertNotIn(&quot;Traceback&quot;, err)</code> | 출력하면 안 되는 값이나 Traceback이 결과에 없는지 확인합니다. | 첫 번째 값이 두 번째 값에 포함되지 않아야 통과합니다. |
| [537](../주석코드/tests/test_budget_app.py#L537) | <code>        # 실제 사용자 입력/운영체제 기능을 대신하는 조건을 주입해 실패 경로를 재현합니다.</code> | 실제 사용자 입력/운영체제 기능을 대신하는 조건을 주입해 실패 경로를 재현합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [538](../주석코드/tests/test_budget_app.py#L538) | <code>        with patch(&quot;builtins.input&quot;, side_effect=EOFError), redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()):</code> | 실제 사용자 입력/운영체제 기능을 대신하는 조건을 주입해 실패 경로를 재현합니다. | with의 자원을 열거나 컨텍스트에 진입합니다. 본문이 끝나거나 예외가 나면 해당 컨텍스트의 종료 처리가 실행됩니다. |
| [539](../주석코드/tests/test_budget_app.py#L539) | <code>            # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [540](../주석코드/tests/test_budget_app.py#L540) | <code>            self.assertEqual(main([&quot;--data-dir&quot;, str(self.store.directory), &quot;add&quot;]), 130)</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [541](../주석코드/tests/test_budget_app.py#L541) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [542](../주석코드/tests/test_budget_app.py#L542) | <code>    # 카테고리·예산·검색 명령을 CLI 경로로 검증합니다.</code> | 카테고리·예산·검색 명령을 CLI 경로로 검증합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [543](../주석코드/tests/test_budget_app.py#L543) | <code>    def test_cli_budget_category_and_search(self) -&gt; None:</code> | 카테고리·예산·검색 명령을 CLI 경로로 검증합니다. | test_cli_budget_category_and_search 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [544](../주석코드/tests/test_budget_app.py#L544) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [545](../주석코드/tests/test_budget_app.py#L545) | <code>        self.assertEqual(self.run_cli(&quot;category&quot;, &quot;add&quot;, inputs=[&quot;취미&quot;])[0], 0)</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [546](../주석코드/tests/test_budget_app.py#L546) | <code>        # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.</code> | 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [547](../주석코드/tests/test_budget_app.py#L547) | <code>        self.assertIn(&quot;취미&quot;, self.run_cli(&quot;category&quot;, &quot;list&quot;)[1])</code> | 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다. | 첫 번째 값이 두 번째 값에 포함되어야 테스트가 통과합니다. |
| [548](../주석코드/tests/test_budget_app.py#L548) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [549](../주석코드/tests/test_budget_app.py#L549) | <code>        self.assertEqual(self.run_cli(&quot;category&quot;, &quot;remove&quot;, inputs=[&quot;취미&quot;])[0], 0)</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [550](../주석코드/tests/test_budget_app.py#L550) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [551](../주석코드/tests/test_budget_app.py#L551) | <code>        self.assertEqual(self.run_cli(&quot;budget&quot;, &quot;set&quot;, &quot;--month&quot;, &quot;2024-01&quot;, &quot;--amount&quot;, &quot;100&quot;)[0], 0)</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [552](../주석코드/tests/test_budget_app.py#L552) | <code>        # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.</code> | 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [553](../주석코드/tests/test_budget_app.py#L553) | <code>        self.assertIn(&quot;100원&quot;, self.run_cli(&quot;budget&quot;, &quot;show&quot;, &quot;--month&quot;, &quot;2024-01&quot;)[1])</code> | 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다. | 첫 번째 값이 두 번째 값에 포함되어야 테스트가 통과합니다. |
| [554](../주석코드/tests/test_budget_app.py#L554) | <code>        # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.</code> | 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [555](../주석코드/tests/test_budget_app.py#L555) | <code>        self.assertIn(&quot;데이터 없음&quot;, self.run_cli(&quot;search&quot;, &quot;--q&quot;, &quot;none&quot;)[1])</code> | 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다. | 첫 번째 값이 두 번째 값에 포함되어야 테스트가 통과합니다. |
| [556](../주석코드/tests/test_budget_app.py#L556) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [557](../주석코드/tests/test_budget_app.py#L557) | <code>    # 여러 CLI 명령을 이어 실행해 거래 변경과 입출력 연결을 검증합니다.</code> | 여러 CLI 명령을 이어 실행해 거래 변경과 입출력 연결을 검증합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [558](../주석코드/tests/test_budget_app.py#L558) | <code>    def test_cli_update_delete_export_import_and_backup(self) -&gt; None:</code> | 여러 CLI 명령을 이어 실행해 거래 변경과 입출력 연결을 검증합니다. | test_cli_update_delete_export_import_and_backup 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [559](../주석코드/tests/test_budget_app.py#L559) | <code>        # 여러 명령을 연달아 적용할 시험 거래를 만듭니다.</code> | 여러 명령을 연달아 적용할 시험 거래를 만듭니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [560](../주석코드/tests/test_budget_app.py#L560) | <code>        t = self.transaction()</code> | 여러 명령을 연달아 적용할 시험 거래를 만듭니다. | self.transaction 함수·메서드를 호출합니다. 반환값을 t에 저장합니다. |
| [561](../주석코드/tests/test_budget_app.py#L561) | <code>        # 통합 시나리오의 시작 거래를 저장합니다.</code> | 통합 시나리오의 시작 거래를 저장합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [562](../주석코드/tests/test_budget_app.py#L562) | <code>        self.service.add(t)</code> | 통합 시나리오의 시작 거래를 저장합니다. | self.service.add 함수·메서드를 호출합니다. |
| [563](../주석코드/tests/test_budget_app.py#L563) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [564](../주석코드/tests/test_budget_app.py#L564) | <code>        self.assertEqual(self.run_cli(&quot;update&quot;, &quot;--id&quot;, t.id, &quot;--memo&quot;, &quot;new&quot;)[0], 0)</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [565](../주석코드/tests/test_budget_app.py#L565) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [566](../주석코드/tests/test_budget_app.py#L566) | <code>        self.assertEqual(self.service.transactions.find(t.id).memo, &quot;new&quot;)</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [567](../주석코드/tests/test_budget_app.py#L567) | <code>        # CLI의 --out 인자로 전달할 CSV 경로 문자열을 만듭니다.</code> | CLI의 --out 인자로 전달할 CSV 경로 문자열을 만듭니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [568](../주석코드/tests/test_budget_app.py#L568) | <code>        out = str(self.root / &quot;out.csv&quot;)</code> | CLI의 --out 인자로 전달할 CSV 경로 문자열을 만듭니다. | 값의 문자열 표현을 만듭니다. 반환값을 out에 저장합니다. |
| [569](../주석코드/tests/test_budget_app.py#L569) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [570](../주석코드/tests/test_budget_app.py#L570) | <code>        self.assertEqual(self.run_cli(&quot;export&quot;, &quot;--out&quot;, out, &quot;--month&quot;, &quot;2024-01&quot;)[0], 0)</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [571](../주석코드/tests/test_budget_app.py#L571) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [572](../주석코드/tests/test_budget_app.py#L572) | <code>        self.assertEqual(self.run_cli(&quot;delete&quot;, &quot;--id&quot;, t.id)[0], 0)</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [573](../주석코드/tests/test_budget_app.py#L573) | <code>        # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.</code> | 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [574](../주석코드/tests/test_budget_app.py#L574) | <code>        self.assertIn(&quot;imported=1&quot;, self.run_cli(&quot;import&quot;, &quot;--from&quot;, out)[1])</code> | 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다. | 첫 번째 값이 두 번째 값에 포함되어야 테스트가 통과합니다. |
| [575](../주석코드/tests/test_budget_app.py#L575) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [576](../주석코드/tests/test_budget_app.py#L576) | <code>        self.assertEqual(self.run_cli(&quot;backup&quot;)[0], 0)</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [577](../주석코드/tests/test_budget_app.py#L577) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [578](../주석코드/tests/test_budget_app.py#L578) | <code>    # 실제 별도 Python 프로세스로 모든 --help와 인자 오류 코드 2를 확인합니다.</code> | 실제 별도 Python 프로세스로 모든 --help와 인자 오류 코드 2를 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [579](../주석코드/tests/test_budget_app.py#L579) | <code>    def test_subprocess_entrypoint_exit_codes_and_all_help(self) -&gt; None:</code> | 실제 별도 Python 프로세스로 모든 --help와 인자 오류 코드 2를 확인합니다. | test_subprocess_entrypoint_exit_codes_and_all_help 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [580](../주석코드/tests/test_budget_app.py#L580) | <code>        # 전체·하위 명령 각각의 --help를 시험할 인자 목록들을 준비합니다.</code> | 전체·하위 명령 각각의 --help를 시험할 인자 목록들을 준비합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [581](../주석코드/tests/test_budget_app.py#L581) | <code>        commands = [[], [&quot;add&quot;], [&quot;list&quot;], [&quot;search&quot;], [&quot;summary&quot;], [&quot;update&quot;], [&quot;delete&quot;],</code> | 전체·하위 명령 각각의 --help를 시험할 인자 목록들을 준비합니다. | 오른쪽 식 [[], [&#x27;add&#x27;], [&#x27;list&#x27;], [&#x27;search&#x27;], [&#x27;summary&#x27;], [&#x27;update&#x27;], [&#x27;delete&#x27;], [&#x27;import&#x27;], [&#x27;export&#x27;], [&#x27;backup&#x27;], [&#x27;budget&#x27;], [&#x27;budget&#x27;, &#x27;set&#x27;], [&#x27;budget&#x27;, &#x27;show&#x27;], [&#x27;category&#x27;], [&#x27;category&#x27;, &#x27;add&#x27;], [&#x27;category&#x27;, &#x27;list&#x27;], [&#x27;category&#x27;, &#x27;remove&#x27;]]의 값을 commands에 대입합니다. |
| [582](../주석코드/tests/test_budget_app.py#L582) | <code>                    # CSV 입출력·백업과 예산 하위 명령의 도움말 검증 대상을 목록에 추가합니다.</code> | CSV 입출력·백업과 예산 하위 명령의 도움말 검증 대상을 목록에 추가합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [583](../주석코드/tests/test_budget_app.py#L583) | <code>                    [&quot;import&quot;], [&quot;export&quot;], [&quot;backup&quot;], [&quot;budget&quot;], [&quot;budget&quot;, &quot;set&quot;], [&quot;budget&quot;, &quot;show&quot;],</code> | CSV 입출력·백업과 예산 하위 명령의 도움말 검증 대상을 목록에 추가합니다. | 앞에서 시작한 괄호 안의 식·인자·조건을 이어 쓰는 줄입니다. CSV 입출력·백업과 예산 하위 명령의 도움말 검증 대상을 목록에 추가합니다. |
| [584](../주석코드/tests/test_budget_app.py#L584) | <code>                    # 카테고리 전체·추가·목록·삭제의 도움말 검증 대상을 추가하고 목록을 닫습니다.</code> | 카테고리 전체·추가·목록·삭제의 도움말 검증 대상을 추가하고 목록을 닫습니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [585](../주석코드/tests/test_budget_app.py#L585) | <code>                    [&quot;category&quot;], [&quot;category&quot;, &quot;add&quot;], [&quot;category&quot;, &quot;list&quot;], [&quot;category&quot;, &quot;remove&quot;]]</code> | 카테고리 전체·추가·목록·삭제의 도움말 검증 대상을 추가하고 목록을 닫습니다. | 앞에서 시작한 괄호 안의 식·인자·조건을 이어 쓰는 줄입니다. 카테고리 전체·추가·목록·삭제의 도움말 검증 대상을 추가하고 목록을 닫습니다. |
| [586](../주석코드/tests/test_budget_app.py#L586) | <code>        # 현재 환경을 복사하고 자식 Python의 표준 입출력 인코딩을 UTF-8로 지정합니다.</code> | 현재 환경을 복사하고 자식 Python의 표준 입출력 인코딩을 UTF-8로 지정합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [587](../주석코드/tests/test_budget_app.py#L587) | <code>        env = {**os.environ, &quot;PYTHONIOENCODING&quot;: &quot;utf-8&quot;}</code> | 현재 환경을 복사하고 자식 Python의 표준 입출력 인코딩을 UTF-8로 지정합니다. | 오른쪽 식 {**os.environ, &#x27;PYTHONIOENCODING&#x27;: &#x27;utf-8&#x27;}의 값을 env에 대입합니다. |
| [588](../주석코드/tests/test_budget_app.py#L588) | <code>        # 준비한 각 명령 경로에 대해 실제 프로세스 실행을 반복합니다.</code> | 준비한 각 명령 경로에 대해 실제 프로세스 실행을 반복합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [589](../주석코드/tests/test_budget_app.py#L589) | <code>        for command in commands:</code> | 준비한 각 명령 경로에 대해 실제 프로세스 실행을 반복합니다. | commands를 순회하며 각 항목을 command에 넣고 본문을 실행합니다. |
| [590](../주석코드/tests/test_budget_app.py#L590) | <code>            # 현재 테스트와 같은 Python으로 가계부 도움말을 실행하고 출력·종료 코드를 수집합니다.</code> | 현재 테스트와 같은 Python으로 가계부 도움말을 실행하고 출력·종료 코드를 수집합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [591](../주석코드/tests/test_budget_app.py#L591) | <code>            result = subprocess.run([sys.executable, &quot;-m&quot;, &quot;budget_app&quot;, *command, &quot;--help&quot;],</code> | 현재 테스트와 같은 Python으로 가계부 도움말을 실행하고 출력·종료 코드를 수집합니다. | 별도의 프로세스를 실행하고 완료 결과를 받습니다. 이름을 지정한 인자: capture_output, encoding, env. 반환값을 result에 저장합니다. |
| [592](../주석코드/tests/test_budget_app.py#L592) | <code>                                    # 자식 프로세스 출력을 수집하고 UTF-8로 해석하며 준비한 환경을 전달합니다.</code> | 자식 프로세스 출력을 수집하고 UTF-8로 해석하며 준비한 환경을 전달합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [593](../주석코드/tests/test_budget_app.py#L593) | <code>                                    capture_output=True, encoding=&quot;utf-8&quot;, env=env)</code> | 자식 프로세스 출력을 수집하고 UTF-8로 해석하며 준비한 환경을 전달합니다. | 앞에서 시작한 괄호 안의 식·인자·조건을 이어 쓰는 줄입니다. 자식 프로세스 출력을 수집하고 UTF-8로 해석하며 준비한 환경을 전달합니다. |
| [594](../주석코드/tests/test_budget_app.py#L594) | <code>            # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [595](../주석코드/tests/test_budget_app.py#L595) | <code>            self.assertEqual(result.returncode, 0, result.stderr)</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [596](../주석코드/tests/test_budget_app.py#L596) | <code>        # 필수 --id가 없는 delete를 실제 프로세스로 실행해 문법 오류 코드 2를 검사합니다.</code> | 필수 --id가 없는 delete를 실제 프로세스로 실행해 문법 오류 코드 2를 검사합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [597](../주석코드/tests/test_budget_app.py#L597) | <code>        result = subprocess.run([sys.executable, &quot;-m&quot;, &quot;budget_app&quot;, &quot;delete&quot;], capture_output=True, encoding=&quot;utf-8&quot;, env=env)</code> | 필수 --id가 없는 delete를 실제 프로세스로 실행해 문법 오류 코드 2를 검사합니다. | 별도의 프로세스를 실행하고 완료 결과를 받습니다. 이름을 지정한 인자: capture_output, encoding, env. 반환값을 result에 저장합니다. |
| [598](../주석코드/tests/test_budget_app.py#L598) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [599](../주석코드/tests/test_budget_app.py#L599) | <code>        self.assertEqual(result.returncode, 2)</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [600](../주석코드/tests/test_budget_app.py#L600) | <code>        # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.</code> | 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [601](../주석코드/tests/test_budget_app.py#L601) | <code>        self.assertIn(&quot;[힌트]&quot;, result.stderr)</code> | 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다. | 첫 번째 값이 두 번째 값에 포함되어야 테스트가 통과합니다. |
| [602](../주석코드/tests/test_budget_app.py#L602) | <code>        # 출력하면 안 되는 값이나 Traceback이 결과에 없는지 확인합니다.</code> | 출력하면 안 되는 값이나 Traceback이 결과에 없는지 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [603](../주석코드/tests/test_budget_app.py#L603) | <code>        self.assertNotIn(&quot;Traceback&quot;, result.stderr)</code> | 출력하면 안 되는 값이나 Traceback이 결과에 없는지 확인합니다. | 첫 번째 값이 두 번째 값에 포함되지 않아야 통과합니다. |
| [604](../주석코드/tests/test_budget_app.py#L604) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [605](../주석코드/tests/test_budget_app.py#L605) | <code>    # 첫 줄 이후 깨진 행을 둬 --limit 1이 불필요한 읽기를 하지 않는지 확인합니다.</code> | 첫 줄 이후 깨진 행을 둬 --limit 1이 불필요한 읽기를 하지 않는지 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [606](../주석코드/tests/test_budget_app.py#L606) | <code>    def test_limit_does_not_read_entire_transaction_file(self) -&gt; None:</code> | 첫 줄 이후 깨진 행을 둬 --limit 1이 불필요한 읽기를 하지 않는지 확인합니다. | test_limit_does_not_read_entire_transaction_file 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [607](../주석코드/tests/test_budget_app.py#L607) | <code>        # 파일의 첫 줄을 차지할 정상 거래 한 건을 저장합니다.</code> | 파일의 첫 줄을 차지할 정상 거래 한 건을 저장합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [608](../주석코드/tests/test_budget_app.py#L608) | <code>        self.service.add(self.transaction())</code> | 파일의 첫 줄을 차지할 정상 거래 한 건을 저장합니다. | self.service.add 함수·메서드를 호출합니다. |
| [609](../주석코드/tests/test_budget_app.py#L609) | <code>        # 정상 첫 줄 뒤에 손상 데이터를 추가하려고 거래 파일을 엽니다.</code> | 정상 첫 줄 뒤에 손상 데이터를 추가하려고 거래 파일을 엽니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [610](../주석코드/tests/test_budget_app.py#L610) | <code>        with self.store.path(&quot;transactions&quot;).open(&quot;a&quot;, encoding=&quot;utf-8&quot;) as stream:</code> | 정상 첫 줄 뒤에 손상 데이터를 추가하려고 거래 파일을 엽니다. | with의 자원을 열거나 컨텍스트에 진입합니다. 본문이 끝나거나 예외가 나면 해당 컨텍스트의 종료 처리가 실행됩니다. |
| [611](../주석코드/tests/test_budget_app.py#L611) | <code>            # 조회 제한으로 읽지 않아야 할 손상 JSON 줄을 파일 끝에 추가합니다.</code> | 조회 제한으로 읽지 않아야 할 손상 JSON 줄을 파일 끝에 추가합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [612](../주석코드/tests/test_budget_app.py#L612) | <code>            stream.write(&quot;{bad trailing row\n&quot;)</code> | 조회 제한으로 읽지 않아야 할 손상 JSON 줄을 파일 끝에 추가합니다. | stream.write 함수·메서드를 호출합니다. |
| [613](../주석코드/tests/test_budget_app.py#L613) | <code>        # --limit 1은 두 번째 줄을 파싱하지 않아야 한다.</code> | --limit 1은 두 번째 줄을 파싱하지 않아야 한다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [614](../주석코드/tests/test_budget_app.py#L614) | <code>        code, out, _ = self.run_cli(&quot;list&quot;, &quot;--limit&quot;, &quot;1&quot;)</code> | --limit 1은 두 번째 줄을 파싱하지 않아야 한다. | self.run_cli 함수·메서드를 호출합니다. 반환값을 (code, out, _)에 저장합니다. |
| [615](../주석코드/tests/test_budget_app.py#L615) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [616](../주석코드/tests/test_budget_app.py#L616) | <code>        self.assertEqual(code, 0)</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [617](../주석코드/tests/test_budget_app.py#L617) | <code>        # 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다.</code> | 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [618](../주석코드/tests/test_budget_app.py#L618) | <code>        self.assertIn(&quot;1건&quot;, out)</code> | 기대한 이름·메시지·필드가 결과 안에 포함되어야 합니다. | 첫 번째 값이 두 번째 값에 포함되어야 테스트가 통과합니다. |
| [619](../주석코드/tests/test_budget_app.py#L619) | <code>        # 실제 값과 기대값이 같아야 통과합니다.</code> | 실제 값과 기대값이 같아야 통과합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [620](../주석코드/tests/test_budget_app.py#L620) | <code>        self.assertEqual(self.run_cli(&quot;list&quot;, &quot;--limit&quot;, &quot;2&quot;)[0], 1)</code> | 실제 값과 기대값이 같아야 통과합니다. | 두 값이 같아야 테스트가 통과합니다. |
| [621](../주석코드/tests/test_budget_app.py#L621) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [622](../주석코드/tests/test_budget_app.py#L622) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [623](../주석코드/tests/test_budget_app.py#L623) | <code># 이 테스트 파일을 직접 실행했을 때만 아래 unittest 실행기를 시작합니다.</code> | 이 테스트 파일을 직접 실행했을 때만 아래 unittest 실행기를 시작합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [624](../주석코드/tests/test_budget_app.py#L624) | <code>if __name__ == &quot;__main__&quot;:</code> | 이 테스트 파일을 직접 실행했을 때만 아래 unittest 실행기를 시작합니다. | 조건 __name__ == &#x27;__main__&#x27;가 참이면 들여쓴 본문을 실행합니다. |
| [625](../주석코드/tests/test_budget_app.py#L625) | <code>    # unittest가 테스트 메서드를 찾아 실행하고 결과를 출력하게 합니다.</code> | unittest가 테스트 메서드를 찾아 실행하고 결과를 출력하게 합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [626](../주석코드/tests/test_budget_app.py#L626) | <code>    unittest.main()</code> | unittest가 테스트 메서드를 찾아 실행하고 결과를 출력하게 합니다. | 테스트를 찾아 실행하고 결과를 출력합니다. |
