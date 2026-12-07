# examples 폴더의 import.csv

`examples/import.csv`는 CSV 가져오기를 연습하도록 프로젝트에 미리 넣어 둔 입력 파일입니다. 현재 저장소에는 2024년 1월의 점심, 월급, 교통카드 거래 세 건이 들어 있습니다. [실제 import.csv](../../examples/import.csv)

| CSV 열 | 가계부에서의 의미 |
| --- | --- |
| `date` | 거래일입니다. 예를 들어 `2024-01-15`입니다. |
| `type` | `income`은 수입, `expense`는 지출입니다. |
| `category` | 등록된 분류 이름입니다. 예제는 `food`, `salary`, `transport`를 사용합니다. |
| `amount` | 원 단위 금액입니다. 가져올 때 양수 정수로 검증합니다. |
| `memo` | 거래 설명입니다. 선택 열입니다. |
| `tags` | 검색에 사용할 표시입니다. `"meal,work"`처럼 쉼표가 들어 있는 한 셀은 큰따옴표로 감쌉니다. 선택 열입니다. |

`import`를 실행하면 프로그램이 헤더와 각 행을 읽고 검증한 다음, 거래마다 새 ID를 생성해 선택한 데이터 폴더의 `transactions.jsonl`에 반영합니다. 예제 CSV 자체는 입력으로 읽습니다. 같은 예제 파일을 다시 가져오면 새 ID를 가진 거래가 추가되므로 연습에서는 한 번만 실행합니다. [CSV 가져오기 코드](../../budget_app/service.py#L282)

```powershell
python -m budget_app --data-dir $practiceData import --from ./examples/import.csv
python -m budget_app --data-dir $practiceData search --from 2024-01-01 --to 2024-01-31
```

12월 실습의 `evaluation.csv`는 `export`로 거래를 **내보낸 결과**입니다. `import.csv`는 거래를 **가져오는 입력**입니다. [CSV와 JSONL 형식 비교](../용어집/데이터_형식.md) · [폴더별 해설 목록](./README.md)
