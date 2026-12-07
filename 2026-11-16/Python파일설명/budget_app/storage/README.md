# budget_app/storage.py 설명

JSONL 파일 읽기·쓰기와 저장 보호를 담당하는 파일입니다.

[실제 Python 소스](../../../../budget_app/storage.py) · [전체 파일 설명](../../README.md) · [명령어 모음집](../../../명령어_모음집.md)

## 왜 존재하나요?

업무 규칙과 운영체제 파일 처리를 분리하고, 여러 기능이 동일한 저장 방식을 사용하도록 하기 위해 존재합니다. 잘못된 쓰기로 기존 거래 파일이 중간 상태가 되는 일을 줄이는 처리가 이곳에 모여 있습니다.

## 무슨 기능을 하나요?

read_jsonl()은 파일을 한 줄씩 JSON 객체로 읽어 yield하고, 손상된 줄은 위치와 함께 오류로 알립니다. write_jsonl()은 받은 레코드를 한 건씩 JSONL로 씁니다. atomic_text()는 대상과 같은 폴더의 임시 파일에 기록한 뒤 flush → fsync → 닫기 → os.replace 순서로 파일을 교체하고 남은 임시 파일을 정리합니다.

DataStore는 데이터 폴더와 transactions.jsonl, categories.jsonl, budgets.jsonl의 경로를 관리합니다. session()은 .budget.lock을 배타적으로 생성하고 없는 저장 파일을 초기화하며 정상·예외 종료 시 잠금을 정리합니다. categories.jsonl이 0바이트이면 기본 카테고리를 생성합니다. protect_output()은 CSV 출력이 실제 저장 파일이나 잠금 파일을 덮어쓰는 것을 막습니다.

TransactionRepository.iter_all()은 거래 복원과 (date, id) 내림차순 검사를, find()는 ID 조회를 담당합니다. replace()는 기존 거래를 순회하며 새 거래 삽입·기존 거래 교체·대상 제외를 수행하고 정렬된 파일을 다시 씁니다.

## 다른 파일과 어떻게 연결되나요?

service.py가 저장 요청을 전달하면 TransactionRepository 또는 read_jsonl/write_jsonl이 처리합니다. CLI는 with store.session() 안에서 명령을 수행해 같은 데이터 폴더의 동시 명령 진입을 막습니다.

## 정확히 구분할 점

수정·삭제는 파일의 특정 줄만 직접 고치는 방식이 아니라 전체 파일을 스트리밍으로 재작성하는 방식입니다. 원자적 교체 보장은 단일 파일 교체 단위이며, 세 파일을 한꺼번에 커밋하는 데이터베이스 트랜잭션은 아닙니다. list --limit은 읽기를 일찍 멈추므로 뒤쪽 손상을 모두 검사하지 않을 수 있습니다.
