# tests 폴더의 Python 파일

`tests`에는 가계부의 동작을 자동으로 확인하는 코드가 있습니다. [폴더별 해설 목록](./README.md)

| 파일 | 하는 일 |
| --- | --- |
| [`__init__.py`](../../tests/__init__.py) | `tests`를 일반 Python 패키지로 구성합니다. 현재 파일에는 이 역할을 설명하는 주석만 있습니다. |
| [`test_budget_app.py`](../../tests/test_budget_app.py#L43) | `BudgetTests` 클래스에서 거래 추가·수정·삭제, 검색, 예산, CSV, 저장 오류, 잠금, ZIP 백업, CLI 종료 코드 등을 검사합니다. |

`test_budget_app.py`의 `setUp()`은 각 테스트에 사용할 임시 데이터 폴더와 저장소를 준비합니다. 테스트는 그곳에 예제 거래나 CSV를 만든 뒤 기대값과 실제 결과를 비교합니다. 예를 들어 금액이 잘못된 CSV를 가져오면 기존 거래 파일이 유지되는지, ZIP을 만들면 저장 파일 세 개가 들어 있는지 확인합니다. [테스트 준비 코드](../../tests/test_budget_app.py#L43)

```powershell
python -m unittest discover -s tests -v
$LASTEXITCODE
```

`unittest`가 `tests` 폴더에서 테스트를 찾고 `-v`는 테스트별 실행 결과를 표시합니다. 현재 코드 기준 `Ran 30 tests`, `OK`, 종료 코드 `0`이 나오면 전체 테스트가 통과한 것입니다. 이 명령에는 `--data-dir $practiceData`가 필요하지 않습니다.
