# 폴더별 각 파일 내용의 의미에 대한 해석

이 가계부는 Python 코드로 명령을 처리하고, 거래는 JSONL에 저장하며, 다른 프로그램과 거래를 주고받을 때 CSV를 사용합니다. 아래에서 폴더를 열면 각 파일에 어떤 내용이 있고 언제 쓰이는지 확인할 수 있습니다.

| 폴더 | 무엇이 들어 있나요? | 파일 해설 |
| --- | --- | --- |
| `budget_app/` | 실행 진입점, 명령줄 처리, 거래 모델, 가계부 규칙, 파일 읽기·쓰기, 공통 오류 처리를 담은 Python 코드 7개 | [budget_app 실행 코드](./budget_app.md) |
| `data/` | 실행 중 만들어지는 거래·분류·예산 JSONL 파일과 ZIP 백업 | [data 저장 파일과 백업](./data.md) |
| `examples/` | CSV 가져오기에 사용할 거래 세 건이 담긴 예제 파일 | [examples의 import.csv](./examples.md) |
| `tests/` | 가계부 기능과 오류 처리를 검증하는 Python 파일 | [tests 자동 테스트](./tests.md) |

예를 들어 `python -m budget_app add`를 실행하면 `budget_app`의 코드가 입력을 받아 거래를 검증한 뒤, 선택한 데이터 폴더의 `transactions.jsonl`에 저장합니다. `import` 명령은 `examples/import.csv`의 예제 거래를 읽어 같은 저장 흐름으로 등록하고, `backup` 명령은 현재 저장 파일들을 ZIP으로 묶습니다. `tests`의 코드는 이 동작들을 임시 폴더에서 검사합니다.

- [2026-11-16 실습 README와 12월 따라 하기](../README.md)
- [Python 파일별 상세 해설](../Python파일설명/README.md)
- [Python 코드 줄별 해설](../한줄설명/README.md)
- [가계부 프로젝트 용어집](../용어집/README.md)
