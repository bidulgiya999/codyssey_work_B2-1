# Python 파일별 설명

GitHub main의 실제 실행 코드 7개와 테스트 파일 2개를 읽고 작성한 안내입니다. 각 파일별 폴더의 README에 존재 이유, 실제 기능, 연결 흐름과 구분할 점을 적었습니다. 기능을 바꾸거나 Python 파일을 이동하지 않고 설명 문서를 추가했습니다.

## 파일별 설명 바로 가기

| 파일 | 역할 |
| --- | --- |
| [budget_app/__init__.py](./budget_app/__init__/README.md) | 패키지의 기본 정보를 두는 파일 |
| [budget_app/__main__.py](./budget_app/__main__/README.md) | 모듈 실행을 가계부 시작 함수에 연결하는 파일 |
| [budget_app/models.py](./budget_app/models/README.md) | 거래 데이터의 형태와 공통 검증 규칙을 정의하는 파일 |
| [budget_app/storage.py](./budget_app/storage/README.md) | JSONL 파일 읽기·쓰기와 저장 보호를 담당하는 파일 |
| [budget_app/service.py](./budget_app/service/README.md) | 가계부 업무 규칙과 기능을 구현하는 파일 |
| [budget_app/cli.py](./budget_app/cli/README.md) | 사용자 명령·질문·출력을 연결하는 파일 |
| [budget_app/decorators.py](./budget_app/decorators/README.md) | 명령 공통 오류 처리와 실행 시간 기록을 담당하는 파일 |
| [tests/__init__.py](./tests/__init__/README.md) | 테스트 폴더를 일반 Python 패키지로 구성하는 파일 |
| [tests/test_budget_app.py](./tests/test_budget_app/README.md) | 가계부의 정상 동작과 실패 시 데이터 보존을 검증하는 파일 |

## 전체 실행 흐름

```text
VS Code PowerShell
  → python -m budget_app
  → budget_app/__main__.py
  → cli.main(): 명령·옵션 해석
  → command_boundary로 감싼 cli.execute(): 입력과 출력 연결
  → service.py: 가계부 업무 규칙
  → storage.py: JSONL 읽기·쓰기
  → data 폴더의 영구 저장 파일
```

models.py는 CLI 입력과 저장 데이터 복원에서 공통 데이터 규칙을 검사합니다. decorators.py는 명령 실행의 예상 오류·취소·시간 기록을 처리합니다. tests 폴더는 이 흐름을 자동 검증합니다. 도움말은 인자 해석 단계에서 출력하고 종료합니다.

## 왜 여러 파일로 나누었나요?

사용자에게 묻고 보여주는 일(cli), 거래의 규칙을 판단하는 일(service), 파일을 실제로 읽고 쓰는 일(storage), 공통 데이터 형식을 검사하는 일(models)을 나누면 어느 기능을 고쳐야 하는지 찾기 쉽고 각각 검증하기도 쉽습니다. 진입점(__main__), 패키지 초기화(__init__), 공통 오류 처리(decorators), 테스트(tests)도 역할에 맞춰 분리했습니다.

## 학습용 사본과 실제 실행 코드

설명의 기준은 저장소 루트의 budget_app과 tests입니다. 2026-11-16/주석코드 아래의 같은 이름 파일은 학습용 사본이며 실행은 프로젝트 루트에서 합니다. 문서의 소스 링크로 현재 코드를 직접 확인할 수 있습니다.

- [VS Code 실행 준비와 명령어 모음집](../명령어_모음집.md)
- [거래 추가 → 조회 → 수정 → 삭제 실습](../명령어_모음집.md#crud-quickstart)
- [함수별 읽는 순서와 CRUD 데이터 흐름](../코드_역할과_CRUD.md)
- [실습 README](../README.md)
