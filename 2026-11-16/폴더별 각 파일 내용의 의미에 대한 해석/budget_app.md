# budget_app 폴더의 Python 파일 7개

`budget_app`은 콘솔 가계부 프로그램의 실행 코드가 있는 폴더입니다. 각 파일은 명령 입력, 데이터 검증, 업무 규칙, 파일 저장처럼 서로 다른 일을 맡습니다. [폴더별 해설 목록](./README.md)

| 파일 | 왜 있고, 안에는 무엇이 있나요? | 실제 코드 |
| --- | --- | --- |
| `__init__.py` | `budget_app`을 일반 Python 패키지로 구성합니다. 현재 파일에는 패키지 설명 문자열이 있으며, 거래 처리 함수는 다른 모듈에 있습니다. | [__init__.py](../../budget_app/__init__.py) |
| `__main__.py` | `python -m budget_app`의 시작점입니다. `cli.main()`을 호출하고, 그 결과를 `SystemExit`를 통해 터미널이 읽을 수 있는 종료 코드로 전달합니다. | [__main__.py](../../budget_app/__main__.py#L7) |
| `cli.py` | `add`, `list`, `--limit`처럼 입력한 명령과 옵션을 해석합니다. 질문과 결과를 화면에 표시하고 실제 처리를 서비스에 요청합니다. | [명령 해석](../../budget_app/cli.py#L43) · [명령 실행](../../budget_app/cli.py#L184) |
| `models.py` | `Transaction`으로 거래 한 건의 필드를 정의하고 날짜·금액·태그 등이 유효한지 확인합니다. `AppError`는 오류 이유와 해결 힌트를 보관합니다. | [거래 모델](../../budget_app/models.py#L90) · [오류 객체](../../budget_app/models.py#L20) |
| `service.py` | 가계부 기능과 업무 규칙을 구현합니다. 거래 추가·수정·삭제, 조건 검색, 예산과 카테고리 관리, CSV 가져오기·내보내기, ZIP 백업이 여기 있습니다. 사용 중인 카테고리를 삭제할 수 있는지도 여기서 판단합니다. | [BudgetService](../../budget_app/service.py#L102) |
| `storage.py` | JSONL을 파일에서 한 줄씩 읽고, 데이터를 안전하게 기록합니다. 저장 파일 경로, 동시 실행 잠금, 거래 파일에서 ID 찾기와 파일 재작성도 맡습니다. | [DataStore](../../budget_app/storage.py#L84) · [거래 저장소](../../budget_app/storage.py#L159) |
| `decorators.py` | `@command_boundary`로 명령 실행을 감쌉니다. 예상되는 오류를 안내하고 결과 코드와 실행 시간을 처리합니다. 명령 문법 오류는 CLI가 앞 단계에서 처리합니다. | [데코레이터](../../budget_app/decorators.py#L28) |

## 거래 추가 명령을 입력하면

```text
python -m budget_app add
  → __main__.py가 cli.main() 호출
  → cli.py가 명령을 해석하고 날짜·타입·카테고리·금액 등을 질문
  → models.py의 Transaction.create()가 입력값을 검증하고 새 ID 생성
  → service.py가 실제로 등록된 카테고리인지 확인하고 저장 요청
  → storage.py가 거래를 올바른 정렬 위치에 넣어 파일 교체
  → cli.py가 [저장 완료]와 거래 ID 표시
```

예를 들어 금액이 `0`이면 모델 검증에서 오류가 발생합니다. 등록되지 않은 카테고리는 서비스에서 확인합니다. `decorators.py`는 명령 실행 중 올라온 예상 오류를 받아 화면에 안내합니다.

[함수별 책임과 CRUD 흐름](../코드_역할과_CRUD.md) · [파일별 상세 설명](../Python파일설명/README.md) · [줄 번호가 붙은 전체 코드](../한줄설명/README.md)
