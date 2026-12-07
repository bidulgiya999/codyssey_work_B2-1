# budget_app/decorators.py 설명

명령 공통 오류 처리와 실행 시간 기록을 담당하는 파일입니다.

[실제 Python 소스](../../../../budget_app/decorators.py) · [전체 파일 설명](../../README.md) · [명령어 모음집](../../../명령어_모음집.md)

## 왜 존재하나요?

각 명령에 똑같은 try/except와 시간 측정을 반복하지 않도록 공통 처리를 분리하기 위해 존재합니다. 데코레이터는 기존 함수를 감싸 실행 전후의 공통 동작을 붙이는 방식입니다.

## 무슨 기능을 하나요?

command_boundary()가 받은 함수를 wrapped()로 감쌉니다. 정상 완료는 0, AppError 및 OSError/UnicodeError/csv.Error는 1, EOFError/KeyboardInterrupt 입력 취소는 130을 반환합니다. AppError의 원인과 hint, 파일 오류의 해결 안내를 표준 오류에 출력합니다. finally에서는 함수 이름·종료 코드·경과 시간을 budget_app 로거에 INFO로 기록합니다. functools.wraps는 감싼 함수의 이름 등 메타데이터를 유지합니다.

## 다른 파일과 어떻게 연결되나요?

cli.py의 execute()에 @command_boundary가 실제 적용되어 있습니다. 반환된 코드는 main()과 __main__.py의 SystemExit를 거쳐 PowerShell의 $LASTEXITCODE로 전달됩니다. --verbose는 cli.main()에서 INFO 로그 표시를 설정합니다.

## 정확히 구분할 점

모든 종류의 예외를 무조건 숨기는 코드는 아닙니다. 코드에 나열된 예상 오류와 입력 취소를 처리합니다. argparse의 인자 오류 코드 2와 --help 종료는 execute() 호출 전 단계에서 처리됩니다.
