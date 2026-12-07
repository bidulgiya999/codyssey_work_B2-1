# 2026-11-16 콘솔 가계부 실습 기록

VS Code의 PowerShell 터미널에서 거래 추가부터 전체 자동 테스트까지 실행한 작업 기록입니다. 각 단계의 기능, 입력 명령, 확인 결과와 평가 설명을 정리했습니다. 최종 결과는 **전체 자동 테스트 30개 통과, OK 및 종료 코드 0 확인**입니다.

프로그램 소스는 저장소 루트의 [budget_app](../budget_app)에 있습니다. 아래 명령은 `budget_app`이 있는 프로젝트 루트에서 실행합니다. 이 문서가 있는 `2026-11-16` 폴더 안에서 실행하는 것이 아닙니다. 전체 기능과 저장 구조는 [기존 README](../README.md)를 참고하세요.

## 현재 VS Code 실행 방법

calculator 프로젝트의 기존 터미널을 휴지통 버튼으로 종료하고 **터미널 → 새 터미널 → PowerShell**을 열어 아래 명령을 한 줄씩 입력합니다.

```powershell
cd "C:\Users\1234v\Desktop\calculator"  # calculator 프로젝트 폴더로 이동
$env:Path = 'C:\Users\1234v\AppData\Roaming\uv\python\cpython-3.15-windows-x86_64-none;' + $env:Path  # 현재 터미널이 설치된 Python을 먼저 찾도록 설정
python --version  # 실행되는 Python의 버전 확인
python -m budget_app --help  # 가계부 명령과 옵션 확인
python -m budget_app add  # 새 거래 추가를 시작하고 입력 질문 표시
```

이제 이 컴퓨터의 calculator 프로젝트에서는 `python` 명령을 사용합니다. 추가 명령 뒤에는 프로그램 질문에 답하며, 저장 완료 메시지가 나오면 data 폴더에 자동 저장됩니다. [현재 명령어 모음집](./명령어_모음집.md)과 [# 주석 전체 코드](./한줄설명/README.md)를 참고하세요.

새로 실습할 때는 [2026년 12월 처음부터 다시 실습하기](#2026년-12월-처음부터-다시-실습하기)를 참고하세요.

아래쪽의 기존 11월 실습 예시도 현재 사용하는 python 형식으로 표시합니다. 출력은 기존 실습 결과이며, 당시 입력·출력 원문은 별도 vscode-terminal-log.txt에 보존되어 있습니다.

## VS Code 명령어와 JSONL·CSV 학습 자료

- [폴더별 각 파일 내용의 의미에 대한 해석](./%ED%8F%B4%EB%8D%94%EB%B3%84%20%EA%B0%81%20%ED%8C%8C%EC%9D%BC%20%EB%82%B4%EC%9A%A9%EC%9D%98%20%EC%9D%98%EB%AF%B8%EC%97%90%20%EB%8C%80%ED%95%9C%20%ED%95%B4%EC%84%9D/README.md): budget_app 실행 코드, data 저장 파일·백업, examples의 CSV, tests의 Python 파일
- [가계부 프로젝트 용어집](./용어집/README.md): CSV·JSON·JSONL의 구조와 장단점, 이터레이터·제너레이터 코드 예제

- [명령어 모음집](./명령어_모음집.md): VS Code 폴더 열기부터 PowerShell 실행 준비, 각 명령의 기능·사용 상황·옵션과 실제 입력 방법
- [처음 따라 하기: 거래 추가 → 조회 → 수정 → 삭제](./명령어_모음집.md#crud-quickstart): 질문별 입력 예시, 실제 거래 ID 지정, 수정·삭제 결과 확인
- [python 명령과 -m의 의미](./명령어_모음집.md#2-왜-python-대신-앞에-기호와-변수를-붙이나요): Python 경로 변수, 호출 연산자, 모듈 실행의 의미
- [JSONL과 CSV란](./JSONL과%20CSV란/README.md): 내부 세 저장 파일과 교환 CSV의 구조·차이·장단점·선택 이유
- [구조 학습용 예시 파일](./JSONL과%20CSV란/예시): 거래·카테고리·예산 JSONL 및 거래 CSV

자료는 VS Code의 PowerShell 터미널과 기존 calculator 루트 실행을 기준으로 합니다. 2026-11-16 실습 자료 폴더에 이어 추가한 안내이며, 이전 실습의 실제 실행 원문은 그대로 보존합니다.

## Python 파일별 설명 폴더

[Python 파일 설명 전체 목록](./Python파일설명/README.md)에서 실행 코드 7개와 테스트 파일 2개의 상세 README를 볼 수 있습니다. 각 Python 파일별로 폴더를 나누고 **왜 존재하는지, 무슨 기능을 하는지, 다른 파일과 어떻게 연결되는지**를 실제 소스 기준으로 설명했습니다.

- [budget_app/__init__.py 설명](./Python파일설명/budget_app/__init__/README.md): 패키지의 기본 정보를 두는 파일
- [budget_app/__main__.py 설명](./Python파일설명/budget_app/__main__/README.md): 모듈 실행을 가계부 시작 함수에 연결하는 파일
- [budget_app/models.py 설명](./Python파일설명/budget_app/models/README.md): 거래 데이터의 형태와 공통 검증 규칙을 정의하는 파일
- [budget_app/storage.py 설명](./Python파일설명/budget_app/storage/README.md): JSONL 파일 읽기·쓰기와 저장 보호를 담당하는 파일
- [budget_app/service.py 설명](./Python파일설명/budget_app/service/README.md): 가계부 업무 규칙과 기능을 구현하는 파일
- [budget_app/cli.py 설명](./Python파일설명/budget_app/cli/README.md): 사용자 명령·질문·출력을 연결하는 파일
- [budget_app/decorators.py 설명](./Python파일설명/budget_app/decorators/README.md): 명령 공통 오류 처리와 실행 시간 기록을 담당하는 파일
- [tests/__init__.py 설명](./Python파일설명/tests/__init__/README.md): 테스트 폴더를 일반 Python 패키지로 구성하는 파일
- [tests/test_budget_app.py 설명](./Python파일설명/tests/test_budget_app/README.md): 가계부의 정상 동작과 실패 시 데이터 보존을 검증하는 파일

입력·출력은 cli.py, 업무 규칙은 service.py, JSONL 파일 처리는 storage.py, 공통 데이터 검증은 models.py가 담당합니다. __main__.py는 실행 진입점이고 decorators.py는 명령의 공통 오류 처리와 시간 기록을 맡습니다.

## Python 주석 코드와 한 줄 설명 바로 보기

- [주석이 달린 Python 파일 9개](./주석코드/README.md): 이 날짜 폴더 안에서 실제 코드를 열 수 있습니다.
- [파일별 한 줄 설명](./한줄설명/README.md): 코드·주석·빈 줄 총 1,863줄의 번호별 설명입니다. 줄 번호를 누르면 대응하는 사본 코드로 이동합니다.
- [CRUD 쉽게 이해하기](./CRUD_쉽게_이해하기.md): 생성·조회·수정·삭제의 뜻, id가 필요한 이유와 명령·서비스 연결입니다.

코드는 학습용 사본이며 기존 프로젝트 루트의 코드 9개와 바이트 단위로 같습니다. 실행은 계속 기존 calculator 루트에서 진행합니다. 이후 원본이 변경되면 날짜별 사본과 줄별 설명도 함께 갱신해야 합니다.

## 과제가 요구하는 내용과 평가 자료

이번 과제는 **표준 라이브러리 기반 콘솔 가계부를 구현하고, 예외 상황에서도 데이터를 보호하는 구조를 설명하는 것**입니다. 단순한 거래 저장뿐 아니라 CRUD, 검색·요약, 예산, 카테고리, CSV 입출력, 세 파일 영구 저장과 오류 처리까지 요구합니다. 설계 조건은 dataclass·두 개 이상의 클래스·세 개 이상의 모듈·제너레이터·데코레이터·타입 힌트입니다.

- [답변: 실제 평가 질문 16개에 대한 설명·확인 명령·코드 근거](./답변.md)
- [코드 역할과 CRUD: 각 Python 파일·함수 지도와 C/R/U/D 흐름](./코드_역할과_CRUD.md)
- [전체 과제 요구 및 실행 방법](../README.md)

### CRUD 요약

| 구분 | 의미 | 명령 |
| --- | --- | --- |
| C | Create, 거래 생성 | add / 일괄 생성 import |
| R | Read, 조회·검색·집계 | list / search / summary |
| U | Update, 거래 수정 | update --id ... |
| D | Delete, 거래 삭제 | delete --id ... |

### 코드 주석 보강 및 재검증

9개 Python 파일에 파일 역할·클래스·함수·주요 문장·테스트 검증 목적의 한국어 주석을 추가했습니다. 저장·조회 동작을 바꾸지 않았는지 AST를 비교해 동일함을 확인했고, 보강한 로컬 코드로 **30개 테스트를 다시 실행해 모두 통과**했습니다. 이번 재검증은 `Ran 30 tests in 4.019s`, `OK`, 프로세스 종료 코드 `0`입니다. 앞선 사용자 터미널 원문의 `3.204s`와는 별도 실행입니다.

## 실제 VS Code 실행 결과 자료

사용자가 제공한 VS Code PowerShell 터미널 기록을 기준으로 각 작업에 **실제 출력과 결과 해설**을 추가했습니다. 전체 입력·출력은 [VS Code 터미널 원문](./vscode-terminal-log.txt)에서 확인할 수 있습니다. 아래 powershell 블록과 text 블록의 명령 표기는 현재 python 형식으로 통일했습니다. text 블록의 출력·질문은 기존 실습 기록이며 입력할 명령이 아닙니다. 실제 id, 백업 이름과 실행 시간은 이번 실행의 값이며 재실행 시 달라질 수 있습니다.

## 1. VS Code 실행 준비

이 컴퓨터의 작업 폴더는 `C:\Users\1234v\Desktop\calculator`입니다. VS Code의 **파일 → 폴더 열기**로 해당 폴더를 열고 **터미널 → 새 터미널 → PowerShell**을 선택합니다.

```powershell
cd "C:\Users\1234v\Desktop\calculator"
$env:Path = 'C:\Users\1234v\AppData\Roaming\uv\python\cpython-3.15-windows-x86_64-none;' + $env:Path
python -m budget_app --help
```

- 이 컴퓨터에서는 calculator 프로젝트의 새 VS Code 터미널에서 python 명령으로 설치된 Python을 실행합니다.
- 다른 컴퓨터에서도 Python을 설치하고 PATH를 설정한 후 python 명령으로 실행합니다.
- `PS C:\...>`는 터미널이 자동 표시하는 현재 위치입니다. 직접 입력하지 않습니다.
- 폴더로 이동할 때는 경로만 입력하지 않고 `cd "경로"`를 사용합니다.
- 명령 끝에 `\`를 붙이지 않습니다. 명령을 한 줄씩 실행합니다.
- 명령은 `PS C:\...>`에서 입력하고, `날짜:` 등 질문이 나오면 답만 입력합니다.

**확인 결과:** 도움말에 `add`, `list`, `search`, `summary`, `budget`, `category`, `update` 등의 명령이 표시되었습니다.

**설명 멘트:**
> Python 표준 라이브러리로 만든 콘솔 가계부입니다. 도움말로 명령을 확인할 수 있고, 데이터는 기본 data 폴더에 저장됩니다.

### 실제 VS Code 실행 출력

```text
명령: python -m budget_app --help
usage: python.exe -m budget_app [-h] [--data-dir DATA_DIR]
                                [--verbose]
                                {add,list,search,summary,update,delete,budget,category,import,export,backup} ...

데이터를 안전하게 저장하는 콘솔 가계부

positional arguments:
  {add,list,search,summary,update,delete,budget,category,import,export,backup}
    add                 대화형 거래 추가
    list                날짜 최신순 목록
    search              조건을 모두 만족하는 거래 검색
    summary             월별 요약과 지출 TOP N
    update              옵션 방식으로 거래 수정
    delete              거래 삭제
    budget              월 예산 설정/조회
    category            카테고리 관리
    import              UTF-8 CSV 일괄 등록 (실패 시 전체 취소)
    export              기간 조건을 지정해 CSV 내보내기
    backup              타임스탬프 ZIP 백업 생성

options:
  -h, --help            show this help message and exit
  --data-dir DATA_DIR   저장 폴더 (기본: ./data), 명령 앞에 지정
  --verbose             명령 실행 시간/종료 코드 로그 출력
```

**결과 해설:** 모듈 진입점이 정상 실행되어 사용 가능한 명령과 전역 옵션을 출력했습니다. Python 실행 경로와 작업 폴더가 올바르게 연결된 것을 확인할 수 있습니다.

## 2. 수입 거래 추가

### 기능과 작업

대화형 입력으로 2026년 11월 월급을 등록했습니다. `add` 명령은 한 번만 실행하고, 이후에는 각 질문에 해당하는 값만 입력합니다.

```powershell
python -m budget_app add
```

| 질문 | 입력한 값 |
| --- | --- |
| 날짜 | `2026-11-16` |
| 타입 | `income` |
| 카테고리 | `salary` |
| 금액 | `3000000` |
| 메모 | `이번달 월급` |
| 태그 | `기타` |

**확인 결과:** 저장 완료 메시지와 고유 거래 id가 출력되었습니다.

**설명 멘트:**
> 거래 추가는 날짜, 타입, 카테고리와 금액 등을 대화형으로 입력받습니다. 입력을 검증한 후 저장하고 거래마다 고유 id를 부여합니다.

### 실습 중 발생한 오류와 해결

처음에는 날짜 질문에 실행 명령을 입력해 날짜 형식 오류가 발생했습니다. 해당 거래는 저장되지 않았습니다. 다시 `add`를 실행하고 날짜 질문에 `2026-11-16`만 입력해 해결했습니다.

PowerShell의 명령 입력 줄에 `2026-11-16`만 입력하면 뺄셈으로 계산되어 `1999`가 나옵니다. 날짜는 반드시 프로그램이 `날짜(YYYY-MM-DD):`를 물어볼 때 입력합니다.

### 실제 VS Code 실행 출력

```text
명령: python -m budget_app add
등록된 카테고리: food, transport, rent, salary, etc
날짜(YYYY-MM-DD): 2026-11-16
타입(income/expense): income
카테고리: salary
금액(양수 정수): 3000000
메모(선택): 이번달 월급
태그(쉼표 구분, 선택): 기타
[저장 완료] id=TX-abb2b71e8a52460bb617fecc6f345a2e
```

**결과 해설:** 올바른 날짜를 입력한 후 월급 3,000,000원이 고유 id와 함께 저장되었습니다. 앞선 날짜 오류 요청과 달리 실제 저장에 성공한 출력입니다.

## 3. 거래 목록 조회

### 명령

```powershell
python -m budget_app list --limit 5
```

### 기능과 확인 결과

거래 날짜 최신순으로 최대 5건을 표시합니다. 저장한 월급 거래와 조회 건수가 정상적으로 출력되는 것을 확인했습니다. 같은 날짜의 거래는 id 내림차순이며 입력 시각 순서를 뜻하지 않습니다.

**설명 멘트:**
> 저장된 거래를 날짜 최신순으로 조회합니다. limit은 최대 출력 건수이며, 제너레이터로 한 건씩 읽어 필요한 건수에서 중단합니다.

### 실제 VS Code 실행 출력

```text
명령: python -m budget_app list --limit 5
ID | 날짜 | 타입 | 카테고리 | 금액 | 메모 | 태그
TX-abb2b71e8a52460bb617fecc6f345a2e | 2026-11-16 | income  | salary       |  3,000,000 | 이번달 월급 | 기타
[조회] 1건
```

**결과 해설:** 저장한 월급이 금액 구분 기호와 함께 표시되고 조회 건수는 1건입니다. 이 시점의 거래 목록에는 수입 한 건만 있습니다.

## 4. 조건 검색

### 기간·카테고리·타입 검색

```powershell
python -m budget_app search --from 2026-11-01 --to 2026-11-30 --category salary --type income
```

2026년 11월에 속하며 카테고리가 salary, 타입이 income인 거래를 검색합니다. 시작일과 종료일을 모두 포함합니다.

### 메모·태그 검색

```powershell
python -m budget_app search --q 월급 --tag 기타
```

메모에 월급이 포함되고 태그가 기타인 거래를 검색합니다.

**확인 결과:** 두 검색 모두 저장한 월급 거래가 정상적으로 출력되었습니다.

**설명 멘트:**
> 여러 검색 조건은 AND로 결합합니다. 메모는 대소문자를 무시한 부분 일치이며, 태그는 완전 일치입니다.

### 실제 VS Code 실행 출력

```text
명령: python -m budget_app search --from 2026-11-01 --to 2026-11-30 --category salary --type income
ID | 날짜 | 타입 | 카테고리 | 금액 | 메모 | 태그
TX-abb2b71e8a52460bb617fecc6f345a2e | 2026-11-16 | income  | salary       |  3,000,000 | 이번달 월급 | 기타
[조회] 1건

명령: python -m budget_app search --q 월급 --tag 기타
ID | 날짜 | 타입 | 카테고리 | 금액 | 메모 | 태그
TX-abb2b71e8a52460bb617fecc6f345a2e | 2026-11-16 | income  | salary       |  3,000,000 | 이번달 월급 | 기타
[조회] 1건
```

**결과 해설:** 기간·카테고리·타입 조건 검색과 메모·태그 검색 모두 월급 한 건을 반환했습니다. 서로 다른 조건 조합이 동일한 거래를 찾는 것을 실제 출력으로 확인했습니다.

## 5. 지출 거래 추가

```powershell
python -m budget_app add
```

| 질문 | 입력한 값 |
| --- | --- |
| 날짜 | `2026-11-16` |
| 타입 | `expense` |
| 카테고리 | `food` |
| 금액 | `15000` |
| 메모 | `점심` |
| 태그 | `meal,work` |

**확인 결과:** 지출이 저장되었으며 목록에 수입·지출 총 2건이 출력되었습니다.

**설명 멘트:**
> income은 수입, expense는 지출입니다. 금액은 양수로 입력하고 거래 타입으로 수입과 지출을 구분합니다. 태그는 쉼표로 여러 개를 입력할 수 있습니다.

### 실제 VS Code 실행 출력

```text
명령: python -m budget_app add
등록된 카테고리: food, transport, rent, salary, etc
날짜(YYYY-MM-DD): 2026-11-16
타입(income/expense): expense
카테고리: food
금액(양수 정수): 15000
메모(선택): 점심
태그(쉼표 구분, 선택): meal,work
[저장 완료] id=TX-699cbe9e3570482c8f9c48ab35060b9c
```

**결과 해설:** food 지출 15,000원과 두 태그가 저장되었습니다. 수입 거래와 다른 id가 발급되었습니다.

## 6. 예산 설정과 월별 요약

### 명령

```powershell
python -m budget_app budget set --month 2026-11 --amount 10000
python -m budget_app summary --month 2026-11 --top 3
```

### 기능과 확인 결과

11월 예산을 10,000원으로 저장하고 요약을 실행했습니다. 월급과 점심 거래를 각각 한 건씩 저장한 시점의 결과는 다음과 같습니다.

| 항목 | 결과 |
| --- | ---: |
| 총수입 | 3,000,000원 |
| 총지출 | 15,000원 |
| 잔액 | 2,985,000원 |
| 월 예산 | 10,000원 |
| 사용률 | 150.0% |
| 초과액 | 5,000원 |

예산 초과 경고가 정상적으로 출력되는 것을 확인했습니다. `--top 3`은 지출 합계가 큰 카테고리를 최대 3개 표시합니다.

**설명 멘트:**
> 월별 수입, 지출과 잔액을 계산하고 카테고리별 지출 순위를 보여줍니다. 월 예산이 있으면 지출 기준 사용률을 표시하고 예산을 넘으면 경고합니다.

### 실제 VS Code 실행 출력

```text
명령: python -m budget_app budget set --month 2026-11 --amount 10000
[저장 완료] 2026-11 예산 10,000원

명령: python -m budget_app summary --month 2026-11 --top 3
총 수입: 3,000,000원
총 지출: 15,000원
잔액: 2,985,000원
예산: 10,000원 (사용률 150.0%)
[경고] 예산 초과: 5,000원
지출 TOP 3
1) food 15,000원
```

**결과 해설:** 수입 3,000,000원에서 지출 15,000원을 뺀 잔액은 2,985,000원입니다. 예산 10,000원 대비 지출 비율은 150.0%이며 초과액은 5,000원입니다. 경고는 프로그램 실패가 아니라 예산 초과 상태를 알리는 정상 기능입니다.

## 7. 거래 수정

### 거래 id 확인과 변수 설정

```powershell
python -m budget_app list --limit 5
$expenseId = 'TX-699cbe9e3570482c8f9c48ab35060b9c'
```

위 id는 이번 실습에서 생성된 food 지출의 실제 id입니다. 새로 거래를 등록하거나 다른 데이터를 사용한다면 목록에서 해당 지출의 id를 확인해 바꿉니다. 월급 거래 id와 혼동하지 않습니다.

### 수정 및 확인

```powershell
python -m budget_app update --id $expenseId --amount 12000 --memo 저녁
python -m budget_app list --limit 5
```

**확인 결과:** 지출 금액이 15,000원에서 12,000원으로, 메모가 점심에서 저녁으로 변경되었습니다. 날짜, 타입, 카테고리와 태그는 유지되었습니다.

**설명 멘트:**
> 수정은 옵션 방식입니다. 거래 id를 기준으로 지정한 필드만 바꾸고, 지정하지 않은 정보는 유지합니다.

### 없는 id 오류 확인

처음에는 안내용 문구 `여기에_지출_id_붙여넣기`를 그대로 변수에 넣어 없는 데이터 오류가 발생했습니다. 실제 거래 id로 변수를 다시 설정한 후 수정에 성공했습니다. 안내용 문구는 실제 id가 아닙니다.

### 실제 VS Code 실행 출력

```text
명령: $expenseId = 'TX-699cbe9e3570482c8f9c48ab35060b9c'


명령: python -m budget_app update --id $expenseId --amount 12000 --memo 저녁
[수정 완료] id=TX-699cbe9e3570482c8f9c48ab35060b9c

명령: python -m budget_app list --limit 5
ID | 날짜 | 타입 | 카테고리 | 금액 | 메모 | 태그
TX-abb2b71e8a52460bb617fecc6f345a2e | 2026-11-16 | income  | salary       |  3,000,000 | 이번달 월급 | 기타
TX-699cbe9e3570482c8f9c48ab35060b9c | 2026-11-16 | expense | food         |     12,000 | 저녁 | meal,work
[조회] 2건
```

**결과 해설:** 실제 지출 id로 요청한 뒤 금액은 12,000원, 메모는 저녁으로 바뀌었습니다. 기존 월급과 지출의 다른 필드는 유지되고 건수도 2건으로 동일합니다.

## 8. 잘못된 입력과 종료 코드 확인

### 명령

```powershell
python -m budget_app update --id $expenseId --amount 0
$LASTEXITCODE
python -m budget_app list --limit 5
```

### 확인 결과

- 금액 0을 거부하고 양수 정수 입력 안내와 힌트를 표시했습니다.
- 오류 직후 `$LASTEXITCODE`를 실행했을 때 `1`이 출력되었습니다.
- 목록에서 기존 금액 12,000원과 메모 저녁이 유지되는 것을 확인했습니다.

`$LASTEXITCODE`는 Python 명령이 종료한 직후 확인합니다. 이후 다른 Python 명령을 실행하면 해당 명령의 종료 코드로 바뀝니다.

**설명 멘트:**
> 금액 0은 유효하지 않으므로 오류 종료합니다. 스택트레이스 대신 원인과 해결 힌트를 출력하고, 실패한 수정은 기존 거래를 변경하지 않습니다.

### 실제 VS Code 실행 출력

```text
명령: python -m budget_app update --id $expenseId --amount 0
[오류] 금액/개수는 양수 정수여야 합니다.
[힌트] 1~9223372036854775807 범위의 정수를 입력하세요.

명령: $LASTEXITCODE
1

명령: python -m budget_app list --limit 5
ID | 날짜 | 타입 | 카테고리 | 금액 | 메모 | 태그
TX-abb2b71e8a52460bb617fecc6f345a2e | 2026-11-16 | income  | salary       |  3,000,000 | 이번달 월급 | 기타
TX-699cbe9e3570482c8f9c48ab35060b9c | 2026-11-16 | expense | food         |     12,000 | 저녁 | meal,work
[조회] 2건
```

**결과 해설:** 올바른 id를 대상으로 금액 0을 거부하고 종료 코드 1을 반환했습니다. 이후 목록에도 지출 금액이 12,000원으로 남아 있으므로 실패한 수정이 기존 데이터를 바꾸지 않았음을 확인합니다.

## 9. 카테고리 추가·조회·삭제

### 추가

```powershell
python -m budget_app category add
```

`카테고리명:` 질문에 `hobby`를 입력하고 Enter를 누릅니다.

### 조회

```powershell
python -m budget_app category list
```

목록에 hobby가 추가된 것을 확인합니다.

### 사용하지 않는 카테고리 삭제

```powershell
python -m budget_app category remove
```

`삭제할 카테고리명:` 질문에 `hobby`를 입력합니다. 삭제 후 `category list`로 목록에서 제외되었는지 확인합니다. 현재 저장된 카테고리 목록에는 hobby가 남아 있지 않습니다.

**설명 멘트:**
> 카테고리는 추가, 조회, 삭제가 가능합니다. 거래를 등록할 때는 이 목록에 존재하는 카테고리만 사용할 수 있습니다.

### 실제 VS Code 실행 출력

```text
명령: python -m budget_app category add
카테고리명: hobby
[저장 완료] category=hobby

명령: python -m budget_app category list
- etc
- food
- hobby
- rent
- salary
- transport

명령: python -m budget_app category remove
삭제할 카테고리명: hobby
[삭제 완료] category=hobby

명령: python -m budget_app category list
- etc
- food
- rent
- salary
- transport
```

**결과 해설:** hobby는 추가 후 목록에 나타났고, 삭제 후에는 목록에서 사라졌습니다. 거래가 참조하지 않는 카테고리는 정상 삭제됩니다.

## 10. 사용 중인 카테고리 삭제 차단

### 명령과 입력

```powershell
python -m budget_app category remove
```

삭제할 이름에 `food`를 입력했습니다.

### 실제 확인한 결과

```text
삭제할 카테고리명: food
[오류] 사용 중인 카테고리는 삭제할 수 없습니다.
[힌트] 해당 거래를 수정하거나 삭제한 뒤 다시 시도하세요.
```

위 내용은 첨부된 실제 터미널 기록에서도 확인됩니다. food는 당시 지출 거래가 참조하고 있으므로 삭제를 차단하는 것이 정상 동작입니다. 이번 요청은 실패했으며 food 카테고리와 연결된 거래는 유지됩니다.

**설명 멘트:**
> 거래에서 사용 중인 카테고리는 삭제할 수 없도록 보호했습니다. 해당 거래를 다른 카테고리로 수정하거나 삭제한 뒤에만 카테고리를 삭제할 수 있습니다.

## 11. CSV 내보내기

### 실행 명령

```powershell
python -m budget_app export --out evaluation.csv --month 2026-11
```

### 기능과 확인 결과

2026년 11월 거래를 프로젝트 루트의 `evaluation.csv`로 내보냈습니다. 실제 터미널 기록에서 `2 records`를 확인했으며, 사용자는 VS Code에서 연 CSV 내용도 정상임을 확인했습니다.

CSV에는 `date,type,category,amount,memo,tags` 헤더와 조건에 맞는 거래를 UTF-8로 기록합니다. `--month`는 내보낼 월을 지정하며, 날짜 최신순으로 출력합니다. CSV에는 거래 id를 포함하지 않습니다. 쉼표가 포함된 태그 등의 값은 CSV 인용 규칙에 따라 저장합니다.

### VS Code에서 결과 확인

왼쪽 탐색기에서 `evaluation.csv`를 열어 헤더와 거래 내용을 확인합니다. 파일이 바로 보이지 않으면 탐색기를 새로고침합니다. 동일 경로로 다시 내보내면 성공 시 기존 CSV가 교체됩니다.

**설명 멘트:**
> 지정한 월의 거래를 UTF-8 CSV 파일로 내보냅니다. 날짜, 타입, 카테고리, 금액, 메모와 태그를 헤더와 함께 저장하며, 처리한 건수를 출력합니다.

### 실제 VS Code 실행 출력

```text
명령: python -m budget_app export --out evaluation.csv --month 2026-11
[완료] evaluation.csv (2 records)
```

**결과 해설:** 해당 월의 월급과 수정된 지출 두 건이 CSV로 출력되었습니다. 내보내기는 저장 거래를 추가하거나 삭제하지 않습니다. 파일 내용 확인은 앞선 사용자 확인 사항이며 첨부 터미널에는 완료 건수가 기록되어 있습니다.

### 이어서 진행한 작업

CSV 내보내기 후 예제 CSV 가져오기를 진행했습니다. 실행과 확인 결과는 다음 절에 기록했습니다.

## 12. CSV 가져오기

### 실행 명령

```powershell
python -m budget_app import --from examples/import.csv
```

### 기능과 확인 결과

예제 CSV의 거래 세 건을 일괄 등록했습니다. 사용자가 가져오기 완료와 세 거래가 정상적으로 조회되는 것을 확인했습니다. 정상 처리 메시지는 다음 형식입니다.

```text
[완료] imported=3, skipped=0
```

입력은 UTF-8(선택적으로 BOM 포함) CSV이며 헤더를 포함합니다. `date`, `type`, `category`, `amount`는 필수이고 `memo`, `tags`는 선택입니다. 날짜, 양수 정수 금액, 등록된 카테고리 등 각 행을 검증합니다. 한 행이라도 잘못되면 전체 가져오기를 취소하도록 구현되어 있습니다. 이번 실습에서는 정상 입력의 등록과 조회를 확인했습니다.

### 가져온 거래 확인

예제의 거래 날짜는 2024년 1월이므로 아래 기간으로 검색했습니다.

```powershell
python -m budget_app search --from 2024-01-01 --to 2024-01-31
```

| 날짜 | 타입 | 카테고리 | 금액 | 메모 |
| --- | --- | --- | ---: | --- |
| 2024-01-15 | expense | food | 15,000원 | 점심 |
| 2024-01-10 | expense | transport | 20,000원 | 교통카드 |
| 2024-01-01 | income | salary | 3,000,000원 | 월급 |

기존 2026년 11월 거래는 유지됩니다. 가져온 거래에는 새 id가 부여되므로 같은 CSV를 다시 가져오면 새 거래로 중복 등록됩니다.

**설명 멘트:**
> CSV 파일의 거래를 일괄 등록합니다. 날짜, 금액, 카테고리 등을 검증하고, 한 행이라도 잘못되면 이번 가져오기 전체를 취소합니다. 성공하면 처리 건수를 출력합니다.

### 실제 VS Code 실행 출력

```text
명령: python -m budget_app import --from examples/import.csv
[완료] imported=3, skipped=0

명령: python -m budget_app search --from 2024-01-01 --to 2024-01-31
ID | 날짜 | 타입 | 카테고리 | 금액 | 메모 | 태그
TX-1f599062ce0842c8afe6888ed9eca328 | 2024-01-15 | expense | food         |     15,000 | 점심 | meal,work
TX-f3ca1e5f7fa34ff48d6328c00fbd54ed | 2024-01-10 | expense | transport    |     20,000 | 교통카드 | commute
TX-4a553dba74074b46b3806c18af7b0df1 | 2024-01-01 | income  | salary       |  3,000,000 | 월급 | salary
[조회] 3건
```

**결과 해설:** 예제 CSV 세 건을 등록하고 2024년 1월 범위로 조회했을 때 세 건이 날짜 최신순으로 나옵니다. 기존 거래와 구별되는 새 id가 발급되었습니다.

### 이어서 진행한 작업

가져온 거래를 확인한 후 기존 2026년 11월 지출 거래의 삭제와 재삭제 오류를 확인했습니다. 결과는 다음 절에 기록했습니다.

## 13. 거래 삭제와 없는 id 오류 처리

### 삭제 대상과 실행 명령

2026년 11월에 등록한 food 지출(수정 후 12,000원, 메모 저녁)을 삭제했습니다.

```powershell
python -m budget_app list --limit 10
$expenseId = 'TX-699cbe9e3570482c8f9c48ab35060b9c'
python -m budget_app delete --id $expenseId
python -m budget_app list --limit 10
```

위 id는 이번 실습의 실제 지출 id입니다. 새 데이터로 실습하는 경우 목록에서 삭제할 거래의 id를 확인해 바꿉니다.

### 확인 결과

사용자가 거래 삭제 완료를 확인했습니다. 삭제는 id가 일치하는 거래를 대상으로 합니다. 다른 거래는 유지하며, 임시 파일에 나머지 거래를 기록한 후 원자적으로 교체하는 방식입니다.

### 같은 id로 재삭제 및 종료 코드 확인

```powershell
python -m budget_app delete --id $expenseId
$LASTEXITCODE
```

사용자가 같은 id로 다시 삭제했을 때 없는 데이터 오류와 해결 힌트가 출력되고, 직후 확인한 종료 코드가 `1`임을 확인했습니다. 이미 삭제된 거래이므로 두 번째 요청을 거부하는 것이 정상입니다.

**설명 멘트:**
> 거래 id로 특정 거래를 삭제합니다. 이미 삭제된 id를 다시 요청하면 없는 데이터로 안내하고 오류 종료합니다. 삭제는 임시 파일에 기록한 뒤 원자적으로 교체하는 방식입니다.

### 실제 VS Code 실행 출력

```text
명령: python -m budget_app delete --id $expenseId
[삭제 완료] id=TX-699cbe9e3570482c8f9c48ab35060b9c

명령: python -m budget_app list --limit 10
ID | 날짜 | 타입 | 카테고리 | 금액 | 메모 | 태그
TX-abb2b71e8a52460bb617fecc6f345a2e | 2026-11-16 | income  | salary       |  3,000,000 | 이번달 월급 | 기타
TX-1f599062ce0842c8afe6888ed9eca328 | 2024-01-15 | expense | food         |     15,000 | 점심 | meal,work
TX-f3ca1e5f7fa34ff48d6328c00fbd54ed | 2024-01-10 | expense | transport    |     20,000 | 교통카드 | commute
TX-4a553dba74074b46b3806c18af7b0df1 | 2024-01-01 | income  | salary       |  3,000,000 | 월급 | salary
[조회] 4건

명령: python -m budget_app delete --id $expenseId
[오류] 없는 데이터: TX-699cbe9e3570482c8f9c48ab35060b9c
[힌트] list 또는 search로 거래 id를 확인하세요.
```

**결과 해설:** 목록의 거래 수는 삭제 전 5건에서 삭제 후 4건으로 줄었습니다. 삭제한 2026년 11월 지출만 빠지고 월급과 가져온 세 거래가 유지됩니다. 같은 id로 재요청하면 없는 데이터 오류를 출력합니다. 재삭제 직후 종료 코드 1은 앞선 대화에서 사용자가 확인한 사항이며, 이번 첨부 로그에는 그 시점의 $LASTEXITCODE 출력이 포함되어 있지 않습니다.

### 이어서 진행한 작업

거래 삭제 확인 후 백업을 실행하고 ZIP 안의 세 저장 파일을 확인했습니다. 결과는 다음 절에 기록했습니다.

## 14. 백업 생성과 ZIP 구성 확인

### 실행 명령

```powershell
python -m budget_app backup
Get-ChildItem .\data\backups
explorer.exe ".\data\backups"
```

### 기능과 확인 결과

사용자가 백업 완료 메시지와 생성된 ZIP 안의 세 저장 파일을 확인했습니다. 백업은 프로젝트 루트의 `data/backups`에 생성되며 파일 이름은 `backup-날짜-시각-고유값.zip` 형식입니다. 실제 이름은 실행 시점마다 달라집니다.

```text
transactions.jsonl
categories.jsonl
budgets.jsonl
```

ZIP은 파일 탐색기에서 열어 내용만 확인했습니다. 이번 단계는 백업 생성 및 구성 확인이며, 복구를 위해 기존 파일에 덮어쓰는 작업은 포함하지 않습니다.

**설명 멘트:**
> 거래, 카테고리, 예산 저장 파일을 하나의 ZIP으로 백업합니다. 파일 이름에 날짜와 시각, 고유값을 넣어 기존 백업과 구분합니다.

### 실제 VS Code 실행 출력

```text
명령: python -m budget_app backup
[백업 완료] C:\Users\1234v\Desktop\calculator\data\backups\backup-20261116-184529-828882-57c6b64b.zip

명령: Get-ChildItem .\data\backups
디렉터리: C:\Users\1234v\Desktop\calculator\data\backups


Mode                 LastWriteTime         Length Name           
----                 -------------         ------ ----           
-a----      2026-11-16   오후 6:45            769 backup-20261116
                                                  -184529-828882-
                                                  57c6b64b.zip
```

**결과 해설:** 실제 ZIP 파일은 backup-20261116-184529-828882-57c6b64b.zip이며 디렉터리 조회에서도 생성된 파일(769바이트)을 확인했습니다. 목록에서 이름이 여러 줄로 보이는 것은 터미널 폭에 따른 줄바꿈입니다. ZIP 내부 세 파일은 앞선 대화에서 사용자가 별도로 확인한 내용이며, 이번 터미널 원문에는 내부 목록을 출력한 명령이 없습니다.

### 이어서 진행한 작업

백업 확인 후 전체 자동 테스트를 실행했습니다. 최종 결과는 다음 절에 기록했습니다.

## 15. 전체 자동 테스트 — 최종 확인

### 실행 명령

```powershell
python -m unittest discover -s tests -v
$LASTEXITCODE
```

### 실제 확인 결과

사용자가 제공한 실제 VS Code PowerShell 기록에서 30개 테스트가 각각 `ok`로 끝났고, 전체 실행 시간은 `3.204초`, 마지막 상태는 `OK`, 종료 코드는 `0`임을 확인했습니다.

```text
Ran 30 tests in 3.204s

OK
```

위 `3.204s`는 이번 실제 실행의 시간입니다. 다시 실행하면 시간은 달라질 수 있습니다. 전체 30개 테스트 이름과 개별 `ok` 출력은 [터미널 원문](./vscode-terminal-log.txt)에 있습니다.

실제 종료 코드 확인:

```text
명령: $LASTEXITCODE
0
```

| 항목 | 최종 결과 |
| --- | --- |
| 전체 테스트 | 30개 통과 |
| unittest 최종 표시 | OK |
| 실제 실행 시간 | 3.204초 |
| Python 프로세스 종료 코드 | 0 (정상 종료) |

테스트는 거래 CRUD, 입력 검증, 검색·요약, 예산·카테고리, CSV 입출력, 잘못된 가져오기의 전체 취소, 파일 쓰기·교체 실패 시 원본 보존, 잠금, 백업과 스트리밍 조기 중단 등을 확인합니다. 임시 폴더를 사용하므로 평가용 `data`를 변경하지 않습니다. 이번 결과는 사용자가 로컬 VS Code에서 실행한 첨부 원문을 기준으로 한 결과이며, 이번 문서 갱신을 위해 테스트를 다시 실행한 것은 아닙니다.

**설명 멘트:**
> 전체 30개 자동 테스트로 주요 기능과 오류 처리를 검증했고, 모두 통과했습니다. 잘못된 CSV 가져오기의 전체 취소, 파일 쓰기 실패 시 원본 보존, 잠금과 스트리밍 처리도 테스트에 포함했습니다.

## 실제 실행 중 발생한 오류와 해결 과정

가계부가 의도적으로 거부한 입력과 PowerShell 자체의 입력 오류를 구분합니다. PowerShell 오류는 Python 가계부에 진입하기 전 발생하므로 가계부의 오류 메시지 형식과 다를 수 있습니다.

| 실제 입력 상황 | 출력 또는 현상 | 원인과 해결 방법 |
| --- | --- | --- |
| 폴더 경로만 명령으로 입력 | CommandNotFoundException | 폴더 이동은 `cd "C:\Users\1234v\Desktop\calculator"`로 실행합니다. |
| `PS C:\...>` 안내까지 입력 | Get-Process 관련 오류 | PS와 경로는 화면의 프롬프트입니다. 실행 명령만 입력합니다. |
| 날짜 질문에 add 명령 입력 | 날짜 형식 오류와 힌트 | add는 한 번 실행하고 날짜 질문에는 `2026-11-16`만 입력합니다. 이 요청은 저장되지 않았습니다. |
| PowerShell 명령 줄에 날짜만 입력 | `1999` 출력 | `2026-11-16`을 뺄셈으로 해석한 결과입니다. 날짜는 프로그램의 질문에 답합니다. |
| 실제 id 대신 안내용 문구 사용 | 없는 데이터 오류 | list에서 실제 지출 id를 확인해 변수에 넣습니다. 이 상태에서는 금액 0을 요청해도 id 조회가 먼저 실패합니다. |
| 실제 id로 금액 0 수정 | 양수 정수 오류, 종료 코드 1 | 금액 검증에 의한 정상적인 거부이며 기존 12,000원은 유지됩니다. |
| 사용 중인 food 삭제 | 사용 중인 카테고리 오류 | 연결된 거래가 있는 동안 삭제를 막는 정상 보호 동작입니다. |
| 삭제한 거래 id로 다시 삭제 | 없는 데이터 오류 | 이미 삭제되어 두 번째 요청을 거부합니다. |
| 백업 완료 출력 예시를 명령으로 입력 | PowerShell ParserError | `[백업 완료] ...`는 실행 명령이 아닌 결과 예시입니다. 실제 backup은 이미 성공했고 뒤의 Get-ChildItem으로 파일 존재를 확인했습니다. |

### 백업 출력 예시를 잘못 입력한 경우

원문에는 실제 백업 성공 후 출력 예시를 명령으로 붙여넣어 생긴 다음 오류가 있습니다.

```text
입력한 내용: [백업 완료] ...\data\backups\backup-날짜-시각-고유값.zip
특성 또는 형식 리터럴 끝에 ]가 없습니다.
식 또는 문에서 예기치 않은 '완료]' 토큰입니다.
```

이는 백업 파일 생성 실패가 아닙니다. 이후 디렉터리 조회에 실제 ZIP이 표시되었으며 자동 테스트도 30개 모두 통과했습니다.

**평가 설명:**
> 터미널 사용 중에는 경로나 출력 예시를 명령으로 입력한 오류도 있었습니다. 이를 명령과 프로그램 입력의 차이로 구분해 해결했습니다. 프로그램은 잘못된 날짜, 없는 id, 금액 0과 사용 중인 카테고리 삭제를 안내 메시지로 거부했고 정상 데이터는 유지했습니다.

## 평가 핵심 개념과 설명 멘트

설명 순서: “무엇인지 → 우리 코드에서 어떻게 쓰는지 → 왜 쓰는지”

### 1. 모듈 분리: 역할별로 파일 나누기

쉽게 이해하기:
가게에서 주문을 받는 사람과 요리하는 사람의 역할을 나누듯, 프로그램도 역할별로 파일을 나눈 것입니다.

우리 코드의 역할:
- cli.py: 사용자 명령과 입력을 받고 결과를 출력합니다.
- models.py: Transaction dataclass와 날짜·금액 등 입력 검증을 정의합니다.
- service.py: 거래 관리, 검색, 요약, 예산과 카테고리의 업무 규칙을 처리합니다.
- storage.py: 파일 읽기, 잠금과 안전한 저장을 담당합니다.
- decorators.py: 공통 오류 처리와 실행 시간 측정을 담당합니다.

**평가 멘트:**
> “입출력, 업무 규칙, 파일 저장과 데이터 모델을 역할별로 분리했습니다. 기능을 수정할 때 관련 부분을 쉽게 찾을 수 있고 유지보수하기 좋습니다.”

추가 질문에 답하기:
화면 문구는 주로 cli.py, 저장 방식은 storage.py에서 확인합니다. 거래 추가는 CLI 입력 → 모델 생성·검증 → 서비스의 카테고리 확인 → 저장소 기록 순서로 진행됩니다.

### 2. 제너레이터: 필요한 데이터를 한 건씩 전달하기

쉽게 이해하기:
책 전체를 복사해 놓고 읽는 대신 한 페이지씩 읽는 방식입니다.

우리 코드에서 사용하는 방법:
storage.py의 read_jsonl()이 파일을 줄 단위로 읽고 yield로 한 건씩 전달합니다.
TransactionRepository.iter_all()이 거래 모델로 변환하고, service.py의 search()가 조건에 맞는 거래를 다시 yield합니다.
cli.py는 islice로 목록의 최대 출력 건수를 제한합니다.

**평가 멘트:**
> “거래 파일 전체를 메모리에 올리지 않고 제너레이터로 한 건씩 읽습니다. 목록에서 limit을 지정하면 필요한 건수까지만 처리할 수 있어 메모리 사용을 줄입니다.”

추가 질문에 답하기:
yield는 값을 하나 전달한 뒤 잠시 멈추고, 다음 값을 요청받으면 이어서 실행합니다.
제너레이터 자체가 최신순 정렬을 해주는 것은 아닙니다. 저장할 때부터 거래를 날짜 내림차순으로 유지해 조회 시 전체 정렬을 피합니다.
검색이나 요약처럼 필요한 조건에 따라 파일 끝까지 읽을 수 있지만, 거래 전체를 한꺼번에 메모리에 쌓지는 않습니다.

### 3. 데코레이터: 공통 처리를 함수에 붙이기

쉽게 이해하기:
각 기능에 오류 처리와 시간 측정을 반복해서 적는 대신 공통 처리로 감싸는 방법입니다.

우리 코드에서 사용하는 방법:
decorators.py에서 command_boundary를 정의하고, cli.py의 execute 함수 위에 @command_boundary를 붙였습니다.
명령 실행을 감싸서 오류 메시지와 힌트 출력, 종료 코드 처리, 실행 시간 로그를 담당합니다.
실행 시간 로그는 --verbose 옵션을 지정했을 때 표시합니다.

**평가 멘트:**
> “여러 명령에 공통으로 필요한 오류 처리와 실행 시간 측정을 데코레이터로 분리했습니다. 각 기능에서는 업무 로직에 집중하고 공통 처리를 반복해서 작성하지 않도록 했습니다.”

추가 질문에 답하기:
금액 0이 잘못된 값이라는 판단은 모델의 검증 함수가 합니다.
데코레이터는 그 오류를 받아 안내 메시지와 힌트를 출력하고 종료 코드 1로 처리합니다.
즉, 입력 검증 자체와 공통 오류 처리는 역할이 다릅니다.

### 4. 원자적 파일 교체: 새 파일을 완성한 후 바꾸기

쉽게 이해하기:
원본 문서를 바로 지우면서 고치는 대신 수정본을 먼저 완성하고 원본과 교체하는 방식입니다.

우리 코드에서 사용하는 방법:
storage.py의 atomic_text()에서 다음 순서로 처리합니다.
1) 원본과 같은 폴더에 임시 파일을 만듭니다.
2) 변경된 내용을 임시 파일에 끝까지 기록합니다.
3) flush()로 Python의 출력 버퍼를 비우고 fsync()로 파일 기록을 운영체제에 요청합니다.
4) 파일을 닫은 뒤 os.replace()로 원본 파일을 교체합니다.

**평가 멘트:**
> “수정이나 삭제할 때 원본 파일을 바로 덮어쓰지 않습니다. 임시 파일에 내용을 모두 기록한 뒤 원자적으로 교체합니다. 교체 전에 오류가 발생하면 기존 파일을 유지해 데이터 손상을 줄입니다.”

추가 질문에 답하기:
원자적 교체는 교체 중간 상태 대신 교체 전 파일 또는 교체 후 파일을 보도록 하는 것입니다.
동시 실행으로 인한 덮어쓰기는 별도의 잠금 파일로 방지합니다. 원자적 교체만으로 동시 쓰기 문제까지 해결되는 것은 아닙니다.
이 보장은 단일 파일 교체 단위입니다. 모든 저장장치 장애까지 막는 것은 아니므로 ZIP 백업 기능도 제공합니다.

### 5. 네 가지를 연결한 최종 설명

> “역할별로 모듈을 나누고, 조회는 제너레이터로 한 건씩 처리했습니다. 공통 오류 처리는 데코레이터로 분리했으며, 저장은 임시 파일을 완성한 뒤 원자적으로 교체해 기존 데이터를 보호했습니다.”

### 6. VS Code에서 코드 보여주는 순서

1) 탐색기에서 budget_app 폴더를 펼쳐 역할별 파일을 보여줍니다.
2) storage.py에서 read_jsonl과 iter_all의 yield를 보여줍니다.
3) decorators.py의 command_boundary와 cli.py의 @command_boundary 적용 부분을 보여줍니다.
4) storage.py의 atomic_text에서 flush, fsync, os.replace를 보여줍니다.

구현과 테스트 실행은 이미 완료한 상태이며, 이 자료는 평가 때 구조와 설계 이유를 설명하기 위한 참고용입니다.

## 평가 준비 상태

과제 프로그램 구현, 단계별 기능 시연, 오류 처리 확인, 백업 생성, 전체 자동 테스트 및 이번 작업 기록 작성을 완료했습니다. 기존 루트 README에는 실행 방법, 세 저장 파일의 위치와 형식, 명령 예시와 CSV 스키마가 정리되어 있습니다.

평가 때는 VS Code에서 프로젝트 루트를 열고 이 문서의 순서로 시연하면 됩니다. 이미 등록된 데이터를 기준으로 다시 실행하면 합계와 거래 id가 달라질 수 있습니다. 같은 CSV를 다시 가져오면 중복 거래가 생성되므로 유의합니다. 새 터미널에서는 python --version으로 실행 환경을 확인하고, 수정·삭제 대상은 그때의 목록에서 확인합니다.

구조 설명은 다음 네 가지를 준비합니다.

- CLI / 서비스 / 저장소 / 모델을 나눈 이유와 각 책임
- `yield` 제너레이터로 파일을 한 건씩 읽는 방식
- 공통 오류 처리와 시간 로그에 데코레이터를 적용한 이유
- 타입 힌트 및 임시 파일 기록 후 원자적 교체로 얻는 효과

이 문서는 실행과 확인 결과를 기록한 자료이며 평가자의 최종 점수나 별도 제출 절차의 완료를 의미하지는 않습니다.

## 현재 시점의 정리

- 실행 확인 범위: 도움말 → 수입 추가 → 목록 → 검색 → 지출 추가 → 예산/요약 → 수정 → 잘못된 입력과 종료 코드 → 카테고리 관리와 삭제 보호 → CSV 내보내기 → CSV 가져오기 → 거래 삭제와 재삭제 오류 처리 → 백업 생성과 ZIP 구성 확인 → 전체 자동 테스트 30개 통과.
- 2026년 11월의 12,000원 지출을 삭제했습니다. 추가 입력이 없다면 해당 월은 수입 3,000,000원, 지출 0원, 잔액 3,000,000원이며 예산 사용률은 0%입니다. 이는 현재 거래에 따른 예상 요약으로, 삭제 후 summary를 별도로 실행한 결과는 아닙니다. CSV 예제는 2024년 1월 거래이므로 2026년 11월 요약에 합산되지 않습니다. 첨부 로그의 삭제 후 목록에서 월급 1건과 가져온 3건, 총 4건을 직접 확인했습니다.
- 저장 파일은 프로젝트 루트의 `data/transactions.jsonl`, `data/categories.jsonl`, `data/budgets.jsonl`입니다.
- 이 날짜 폴더는 실행 방법과 실습 결과를 기록합니다. 프로그램 소스와 실제 실행 데이터는 별도이며, 이 문서를 실행하거나 업로드하는 것만으로 거래가 추가되지는 않습니다.
- 백업 생성과 ZIP 안의 세 파일 구성을 확인했으며, 전체 자동 테스트 30개 통과와 OK, 종료 코드 0으로 마지막 실행 검증을 완료했습니다.

## 관련 코드

| 파일 | 담당 기능 |
| --- | --- |
| [cli.py](../budget_app/cli.py) | 명령 해석, 질문 입력, 결과 출력 |
| [models.py](../budget_app/models.py) | 거래 dataclass, 날짜·금액 검증 |
| [service.py](../budget_app/service.py) | 거래·예산·카테고리 업무 규칙 |
| [storage.py](../budget_app/storage.py) | JSONL 스트리밍, 잠금, 임시 파일과 원자적 교체 |
| [decorators.py](../budget_app/decorators.py) | 공통 오류 처리, 종료 코드, 실행 시간 로그 |

## 2026년 12월 처음부터 다시 실습하기

아래 1~15단계를 VS Code의 **같은 PowerShell 터미널**에서 진행합니다. 1단계에서 새 실습 폴더를 만들고 이후 가계부 명령은 모두 그 폴더를 사용합니다. 새로 처음부터 실습할 때만 1단계를 다시 실행하세요.

코드 상자의 명령을 한 줄씩 입력합니다. 화면에 표시되는 `PS C:\...>`와 `>>`는 입력하지 않으며 명령 끝에 `\`를 붙이지 않습니다. `add` 같은 대화형 명령을 실행한 뒤에는 질문마다 답을 하나씩 입력합니다.

### 12월 실습 1. VS Code에서 실행 준비

VS Code에서 `calculator` 폴더를 열고 **터미널 → 새 터미널 → PowerShell**을 선택합니다.

```powershell
cd "C:\Users\1234v\Desktop\calculator"  # 프로젝트 폴더로 이동
$env:Path = 'C:\Users\1234v\AppData\Roaming\uv\python\cpython-3.15-windows-x86_64-none;' + $env:Path  # 설치된 Python을 먼저 찾도록 설정
$practiceData = Join-Path $env:TEMP ("calculator-practice-" + [guid]::NewGuid())  # 이번 실습 전용 경로
python --version
python -m budget_app --help
```

이 컴퓨터에서는 `Python 3.15.0`이 표시됩니다. 실습 폴더는 처음으로 데이터를 사용하는 명령에서 만들어지며, 실제 가계부의 `data` 폴더와 별도로 사용합니다.

### 12월 실습 2. 월급 추가

```powershell
python -m budget_app --data-dir $practiceData add
```

| 질문 | 입력할 값 |
| --- | --- |
| 날짜 | `2026-12-08` |
| 타입 | `income` |
| 카테고리 | `salary` |
| 금액 | `3000000` |
| 메모 | `12월 월급` |
| 태그 | `기타` |

`[저장 완료]`가 나오면 월급이 저장된 것입니다. 월별 요약은 **입력한 거래 날짜**를 기준으로 계산하므로 연도도 `2026`으로 입력하세요.

### 12월 실습 3. 거래 목록 조회

```powershell
python -m budget_app --data-dir $practiceData list --limit 5
```

월급 3,000,000원 한 건과 거래 날짜 `2026-12-08`이 표시되는지 확인합니다.

### 12월 실습 4. 조건 검색

```powershell
python -m budget_app --data-dir $practiceData search --from 2026-12-01 --to 2026-12-31 --category salary --type income
python -m budget_app --data-dir $practiceData search --q 월급 --tag 기타
```

첫 줄은 12월의 월급 수입을 찾고, 둘째 줄은 메모에 `월급`이 들어가고 태그가 `기타`인 거래를 찾습니다. 두 명령에서 월급 한 건씩 표시됩니다.

### 12월 실습 5. 지출 두 건 추가

```powershell
python -m budget_app --data-dir $practiceData add
```

먼저 표의 **첫 번째 입력** 열에 있는 값을 넣습니다. `[저장 완료]`가 나오면 같은 `add` 명령을 다시 실행하고 **두 번째 입력** 열의 값을 넣습니다.

| 질문 | 첫 번째 입력 | 두 번째 입력 |
| --- | --- | --- |
| 날짜 | `2026-12-07` | `2026-12-08` |
| 타입 | `expense` | `expense` |
| 카테고리 | `food` | `food` |
| 금액 | `13000` | `15000` |
| 메모 | `점심` | `점심` |
| 태그 | `기타` | `점심식사` |

두 번째 거래는 7단계에서 수정하고 13단계에서 삭제합니다. 목록에서 거래마다 부여된 ID와 입력값을 확인할 수 있습니다.

```powershell
python -m budget_app --data-dir $practiceData list --limit 5
```

### 12월 실습 6. 예산 설정과 월별 요약

```powershell
python -m budget_app --data-dir $practiceData budget set --month 2026-12 --amount 10000
python -m budget_app --data-dir $practiceData summary --month 2026-12 --top 3
```

수정 전 기준으로 총수입 **3,000,000원**, 총지출 **28,000원**, 잔액 **2,972,000원**이 표시됩니다. 예산 10,000원의 사용률은 **280.0%**, 초과액은 **18,000원**입니다.

### 12월 실습 7. 12월 8일 점심 거래 수정

첫 줄은 이번 실습에서 입력한 날짜와 태그에 맞는 지출 ID를 가져옵니다. 두 번째 줄에서 `TX-`로 시작하는 ID가 한 개 출력되는지 확인하고 다음 명령을 입력합니다.

```powershell
$expenseId = Get-Content -LiteralPath (Join-Path $practiceData 'transactions.jsonl') -Encoding UTF8 | ForEach-Object { ConvertFrom-Json $_ } | Where-Object { $_.date -eq '2026-12-08' -and $_.type -eq 'expense' -and $_.tags -contains '점심식사' } | Select-Object -ExpandProperty id
$expenseId
python -m budget_app --data-dir $practiceData update --id $expenseId --amount 12000 --memo "저녁"
python -m budget_app --data-dir $practiceData summary --month 2026-12 --top 3
```

수정 후 총지출은 **25,000원**, 잔액은 **2,975,000원**, 예산 사용률은 **250.0%**, 초과액은 **15,000원**입니다. ID는 실습을 새로 할 때마다 달라지므로 같은 터미널의 `$expenseId`를 이후 단계에서도 사용합니다.

### 12월 실습 8. 잘못된 금액과 종료 코드 확인

```powershell
python -m budget_app --data-dir $practiceData update --id $expenseId --amount 0
$LASTEXITCODE
python -m budget_app --data-dir $practiceData search --from 2026-12-08 --to 2026-12-08 --type expense
```

금액 오류와 종료 코드 `1`이 나오고, 마지막 조회에서 저녁 **12,000원**이 표시됩니다. 종료 코드는 확인할 Python 명령 바로 다음 줄에서 읽습니다.

### 12월 실습 9. 카테고리 추가·조회·삭제

```powershell
python -m budget_app --data-dir $practiceData category add
```

`카테고리명:`에 `hobby`를 입력하고 아래 두 줄을 실행합니다.

```powershell
python -m budget_app --data-dir $practiceData category list
python -m budget_app --data-dir $practiceData category remove
```

`삭제할 카테고리명:`에 `hobby`를 입력하고 다시 조회합니다.

```powershell
python -m budget_app --data-dir $practiceData category list
```

### 12월 실습 10. 사용 중인 카테고리 삭제 보호

```powershell
python -m budget_app --data-dir $practiceData category remove
```

`삭제할 카테고리명:`에 `food`를 입력합니다. 저장된 지출이 이 카테고리를 사용하므로 삭제할 수 없다는 오류가 나옵니다.

### 12월 실습 11. CSV 내보내기

```powershell
$exportFile = Join-Path $practiceData 'evaluation.csv'
python -m budget_app --data-dir $practiceData export --out $exportFile --month 2026-12
Get-Content -LiteralPath $exportFile -Encoding UTF8
```

CSV에 헤더와 12월 거래 세 건이 표시됩니다. 이 시점에는 월급, 점심, 수정된 저녁 거래가 들어 있습니다.

### 12월 실습 12. 예제 CSV 가져오기

같은 CSV를 여러 번 가져오면 거래가 중복되므로 첫 줄은 이번 실습에서 한 번만 실행합니다.

```powershell
python -m budget_app --data-dir $practiceData import --from .\examples\import.csv
python -m budget_app --data-dir $practiceData search --from 2024-01-01 --to 2024-01-31
```

`imported=3`과 `[조회] 3건`이 나옵니다. 예제 파일의 거래일은 2024년 1월입니다.

### 12월 실습 13. 저녁 거래 삭제와 재삭제 오류 확인

7단계에서 저장한 ID가 12월 8일 저녁 거래의 ID와 맞는지 확인합니다.

```powershell
python -m budget_app --data-dir $practiceData search --from 2026-12-08 --to 2026-12-08 --type expense
$expenseId
```

ID가 일치하면 다음을 실행합니다. 마지막 조회에는 12월 7일 점심 **13,000원 한 건**이 남습니다.

```powershell
python -m budget_app --data-dir $practiceData delete --id $expenseId
python -m budget_app --data-dir $practiceData search --from 2026-12-01 --to 2026-12-31 --type expense
python -m budget_app --data-dir $practiceData delete --id $expenseId
$LASTEXITCODE
```

같은 ID를 다시 삭제하므로 마지막 삭제에서 `없는 데이터` 오류와 종료 코드 `1`이 나옵니다.

### 12월 실습 14. 백업 생성과 ZIP 구성 확인

```powershell
python -m budget_app --data-dir $practiceData backup
$backupZip = Get-ChildItem -LiteralPath (Join-Path $practiceData 'backups') -Filter '*.zip' | Sort-Object LastWriteTime -Descending | Select-Object -First 1
python -m zipfile -l "$($backupZip.FullName)"
```

ZIP 안에 거래, 카테고리, 예산을 담은 `transactions.jsonl`, `categories.jsonl`, `budgets.jsonl`이 있는지 확인합니다.

### 12월 실습 15. 전체 자동 테스트

```powershell
python -m unittest discover -s tests -v
$LASTEXITCODE
```

테스트가 자체 임시 폴더를 사용하므로 이 명령에는 `--data-dir` 옵션을 붙이지 않습니다. `Ran 30 tests`, `OK`, 종료 코드 `0`이 나오면 실습이 끝납니다.
