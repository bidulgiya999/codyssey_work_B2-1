# data 폴더의 저장 파일과 백업

기본 명령은 프로젝트 루트에서 실행할 때 `./data`를 사용합니다. `--data-dir $practiceData`를 지정한 12월 실습은 `$practiceData` 폴더에 별도의 거래와 예산을 저장합니다. 일반 가계부 명령이 처음 저장 세션을 열 때 해당 폴더와 없는 저장 파일이 만들어집니다. [저장 세션 코드](../../budget_app/storage.py#L98)

| 파일 또는 폴더 | 내용 | 어떤 명령이 사용하나요? |
| --- | --- | --- |
| `transactions.jsonl` | 거래 한 건씩 저장합니다. ID, 수입·지출 구분, 날짜, 금액, 카테고리, 메모, 태그가 들어갑니다. | `add`, `update`, `delete`, `import`가 변경하고, `list`, `search`, `summary` 등이 읽습니다. |
| `categories.jsonl` | 분류 이름을 한 줄에 하나씩 저장합니다. 카테고리 파일이 비어 있으면 `food`, `transport`, `rent`, `salary`, `etc`가 기본으로 들어갑니다. | `category add`와 `category remove`가 변경하고, `category list`와 거래 검증이 읽습니다. |
| `budgets.jsonl` | 월과 설정한 예산 금액을 한 줄에 하나씩 저장합니다. | `budget set`이 변경하고, `budget show`와 `summary`가 읽습니다. |
| `.budget.lock` | 명령 실행 중 같은 데이터 폴더에서 다른 가계부 명령의 동시 진입을 막는 임시 파일입니다. | 가계부가 파일을 쓰거나 읽는 세션을 시작할 때 만들고, 정상 종료나 처리된 오류로 세션이 끝나면 정리합니다. |
| `backups/backup-….zip` | 백업 시점의 거래·카테고리·예산 JSONL 세 개를 담습니다. | `backup`을 실행할 때 폴더와 ZIP을 만듭니다. |

예를 들어 `budgets.jsonl`에 `{"month":"2026-12","amount":10000}`이 있으면, `summary --month 2026-12`는 해당 월 지출을 10,000원 예산과 비교합니다. `transactions.jsonl`의 `amount`는 숫자, `tags`는 배열입니다. [JSONL의 구조와 예시](../용어집/데이터_형식.md#jsonl)

## 백업 ZIP의 생성 위치

기본 폴더로 실행하면 `data/backups`에, 실습 폴더를 지정하면 `$practiceData/backups`에 ZIP이 생성됩니다. 파일 이름에는 생성 날짜와 시각 등이 들어 있어 여러 시점의 백업을 구분할 수 있습니다. [ZIP 백업 코드](../../budget_app/service.py#L372)

```powershell
python -m budget_app --data-dir $practiceData backup
Get-ChildItem -LiteralPath (Join-Path $practiceData 'backups') -Filter '*.zip'
```

루트의 `data/`는 `.gitignore`에 등록되어 있습니다. 그래서 일반 가계부 거래 파일과 기본 위치의 백업 ZIP은 로컬에서 볼 수 있고, 저장소에는 저장 규칙을 구현한 코드와 예제 파일이 있습니다. [저장소의 .gitignore](../../.gitignore) · [폴더별 해설 목록](./README.md)
