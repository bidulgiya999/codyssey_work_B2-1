# budget_app/__main__.py 설명

모듈 실행을 가계부 시작 함수에 연결하는 파일입니다.

[실제 Python 소스](../../../../budget_app/__main__.py) · [전체 파일 설명](../../README.md) · [명령어 모음집](../../../명령어_모음집.md)

## 왜 존재하나요?

사용자가 python -m budget_app 명령으로 패키지를 실행할 수 있도록 실행 진입점을 제공하기 위해 존재합니다. 터미널 사용자가 내부의 cli.py 경로를 직접 알 필요가 없도록 합니다.

## 무슨 기능을 하나요?

from .cli import main으로 CLI의 main 함수를 가져오고, raise SystemExit(main())으로 함수를 실행한 결과를 프로세스 종료 코드에 전달합니다. 인자 문법 오류는 argparse 경로에서 SystemExit(2)로 종료됩니다.

## 다른 파일과 어떻게 연결되나요?

PowerShell의 & $ledgerPython -m budget_app list → 이 파일 → cli.main() → 명령 해석과 실행 순서입니다.

## 정확히 구분할 점

이 파일 자체에는 거래 검증이나 JSONL 저장 로직이 없습니다. python budget_app/cli.py처럼 내부 파일을 직접 실행하는 방식 대신 프로젝트 루트에서 -m budget_app을 사용합니다.
