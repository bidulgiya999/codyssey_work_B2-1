# budget_app/cli.py 설명

사용자 명령·질문·출력을 연결하는 파일입니다.

[실제 Python 소스](../../../../budget_app/cli.py) · [전체 파일 설명](../../README.md) · [명령어 모음집](../../../명령어_모음집.md)

## 왜 존재하나요?

PowerShell에서 입력한 명령과 옵션을 Python 함수 호출로 바꾸고 결과를 사용자에게 보여주기 위해 존재합니다. CLI는 Command Line Interface, 즉 명령줄 인터페이스입니다.

## 무슨 기능을 하나요?

Parser.error()는 인자 문법 오류에 사용법·힌트를 출력하고 코드 2로 종료합니다. parser()와 add_filters()는 명령·옵션·도움말을 등록합니다. filters_from()은 해석된 옵션을 Filters로 바꿉니다.

display()는 제어 문자를 표시용 문자열로 바꾸고 pad()는 한글 등의 표시 폭을 고려해 공백을 붙입니다. print_transactions()는 거래 표와 조회 건수를 출력합니다.

execute()는 DataStore.session()을 열고 명령별로 대화형 입력, Transaction 생성, BudgetService 호출과 결과 출력을 연결합니다. list/search에는 islice로 출력 건수 제한을 적용합니다. summary 분기에서 잔액·예산 사용률·초과 경고를 출력합니다. main()은 인자를 해석하고 --verbose일 때 로그를 설정한 뒤 execute()의 결과 코드를 반환합니다.

## 다른 파일과 어떻게 연결되나요?

__main__.py → cli.main() → parser().parse_args() → @command_boundary로 감싼 execute() → 서비스와 저장소 → 화면 출력 순서입니다. --help는 argparse가 도움말을 출력하고 종료하므로 execute()의 저장 세션까지 진행하지 않습니다.

## 정확히 구분할 점

add와 category add/remove는 실행 후 질문에 답하는 방식입니다. update/delete는 옵션으로 ID와 변경값을 전달합니다. 거래의 정책 판단과 파일 저장 구현은 각각 service.py와 storage.py에 맡깁니다.
