# budget_app/models.py 설명

거래 데이터의 형태와 공통 검증 규칙을 정의하는 파일입니다.

[실제 Python 소스](../../../../budget_app/models.py) · [전체 파일 설명](../../README.md) · [명령어 모음집](../../../명령어_모음집.md)

## 왜 존재하나요?

새로 입력한 거래와 저장 파일에서 복원한 거래가 같은 데이터 규칙을 따르도록 하기 위해 존재합니다. 날짜·금액 검증을 명령마다 따로 작성하면 서로 다른 기준을 적용하기 쉬워 공통 모델로 모았습니다.

## 무슨 기능을 하나요?

AppError는 오류 메시지와 해결 힌트를 담습니다. valid_date는 YYYY-MM-DD 모양과 실제 달력 날짜를, valid_month는 월을 검사합니다. positive는 금액·limit·top 등에 사용하는 1~9223372036854775807 범위의 양수 정수를 검사합니다. valid_name은 카테고리명 공백 정리와 빈 이름·제어 문자 검사를, parse_tags는 쉼표로 구분한 태그의 공백·빈 항목·중복 정리를 맡습니다.

Transaction은 id, type, date, amount, category, memo, tags를 갖는 frozen dataclass입니다. __post_init__에서 데이터 계약을 검사합니다. create()는 TX-와 UUID를 조합한 ID를 생성하고 입력을 정리합니다. key는 (date, id) 정렬 기준이며 record()는 저장용 dict를, from_record()는 저장 dict에서 모델을 복원합니다.

## 다른 파일과 어떻게 연결되나요?

cli.py의 add가 Transaction.create()를 호출합니다. storage.py도 저장된 거래를 Transaction.from_record()로 복원해 검사합니다. service.py의 수정은 dataclasses.replace()로 새 Transaction을 만들면서 모델 검증을 다시 거칩니다.

## 정확히 구분할 점

카테고리 이름의 형식은 이 파일에서 검사하지만, 그 카테고리가 실제 등록되어 있는지는 service.py에서 검사합니다. frozen은 객체 필드 재대입을 막는 설정이며 수정 기능 자체를 막는 것은 아닙니다.
