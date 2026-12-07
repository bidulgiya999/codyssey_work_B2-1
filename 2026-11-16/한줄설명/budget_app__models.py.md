# budget_app/models.py — 줄 번호와 # 주석으로 읽는 코드

[전체 목록](./README.md) · [실제 Python 파일](../../budget_app/models.py) · [학습용 사본](../주석코드/budget_app/models.py)

## 줄 번호가 붙은 전체 코드

왼쪽의 `1 |`, `2 |`는 아래 표와 대응하는 실제 파일의 줄 번호입니다. 빈 줄과 `#` 주석도 한 줄로 셉니다. 번호는 문서의 학습용 표시에만 붙였습니다. 실행할 때는 위 링크의 `.py` 파일을 사용하세요.

```text
  1 | # 모델 계층: 거래의 형태와 입력 값의 유효성을 정의합니다.
  2 | # 파일 저장과 화면 출력은 하지 않고, 잘못된 값은 AppError로 알립니다.
  3 | """입력 계약과 영구 저장 모델."""
  4 | # 타입 힌트 평가를 늦춰 클래스 자신의 타입과 전방 참조를 안전하게 표기합니다.
  5 | from __future__ import annotations
  6 | 
  7 | # 정규식으로 날짜와 양수 숫자 문자열의 형식을 검사합니다.
  8 | import re
  9 | # dataclass 생성자·비교 기능과 저장용 dict 변환을 사용합니다.
 10 | from dataclasses import asdict, dataclass
 11 | # 실제 달력 날짜와 윤년을 검증합니다.
 12 | from datetime import date
 13 | # 검증 전 입력처럼 여러 자료형을 받을 수 있는 값을 표시합니다.
 14 | from typing import Any
 15 | # 외부 카운터 파일 없이 충돌 가능성이 매우 낮은 무작위 거래 id를 만듭니다.
 16 | from uuid import uuid4
 17 | 
 18 | 
 19 | # 사용자에게 보여줄 원인(message)과 해결 방법(hint)을 함께 보관하는 예외입니다.
 20 | class AppError(Exception):
 21 |     # Exception에 원인을 저장하고 별도 hint 속성으로 해결 안내를 전달합니다.
 22 |     def __init__(self, message: str, hint: str = "--help에서 사용 방법을 확인하세요.") -> None:
 23 |         # 예외의 기본 문자열은 원인 메시지입니다. 데코레이터가 str(exc)로 출력합니다.
 24 |         super().__init__(message)
 25 |         # 원인과 해결 방법을 분리해 CLI에서 각각 안내할 수 있게 합니다.
 26 |         self.hint = hint
 27 | 
 28 | 
 29 | # 문자열 모양과 실제 달력 날짜를 모두 검증하고 원래 날짜 문자열을 반환합니다.
 30 | def valid_date(value: str) -> str:
 31 |     # 정규식 전체 일치로 YYYY-MM-DD의 자리 수와 하이픈 위치를 강제합니다.
 32 |     if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
 33 |         # 날짜 문자열의 모양이 맞지 않으므로 원인과 올바른 형식을 담은 오류를 발생시킵니다.
 34 |         raise AppError("날짜 형식 오류", "YYYY-MM-DD 형식으로 입력하세요. 예: 2024-01-15")
 35 |     # 달력 날짜 해석에서 발생하는 ValueError를 사용자용 오류로 바꾸기 위한 구간입니다.
 36 |     try:
 37 |         # 문자 모양뿐 아니라 2월 30일처럼 달력에 없는 날짜까지 거부합니다.
 38 |         date.fromisoformat(value)
 39 |     # 날짜 문자열을 달력 날짜로 해석할 수 없을 때의 예외를 처리합니다.
 40 |     except ValueError:
 41 |         # from None은 원래 예외 연결 표시를 생략합니다. 최종 화면 안내는 데코레이터가 담당합니다.
 42 |         raise AppError("존재하지 않는 날짜", "달력에 있는 날짜를 입력하세요.") from None
 43 |     # 형식과 달력 검사를 통과한 원래 날짜 문자열을 반환합니다.
 44 |     return value
 45 | 
 46 | 
 47 | # YYYY-MM에 -01을 붙여 날짜 검증을 재사용하고 유효한 월 문자열을 반환합니다.
 48 | def valid_month(value: str) -> str:
 49 |     # 매월 1일을 붙이면 월 검증에 날짜 검증 로직을 재사용할 수 있습니다.
 50 |     valid_date(value + "-01")
 51 |     # 날짜 검사로 유효성이 확인된 YYYY-MM 문자열을 반환합니다.
 52 |     return value
 53 | 
 54 | 
 55 | # 입력 문자열/정수를 허용 범위의 양수 int로 바꿉니다. 금액·limit·top에 재사용합니다.
 56 | def positive(value: Any) -> int:
 57 |     # 문자열로 통일해 입력 길이·숫자 형식을 먼저 검사합니다.
 58 |     text = str(value)
 59 |     # bool은 int의 하위 타입이므로 별도로 거부합니다. 길이 제한은 거대한 정수 변환도 막습니다.
 60 |     if (isinstance(value, bool) or len(text) > 19 or not re.fullmatch(r"[0-9]+", text)
 61 |             # 조건식의 뒷부분에서 변환한 정수가 1부터 상한까지인지 확인합니다.
 62 |             or not 0 < int(text) <= 9223372036854775807):
 63 |         # 양수 정수 조건을 통과하지 못한 입력을 허용 범위 안내와 함께 거부합니다.
 64 |         raise AppError("금액/개수는 양수 정수여야 합니다.", "1~9223372036854775807 범위의 정수를 입력하세요.")
 65 |     # 모든 검사를 통과한 값만 정수로 바꿔 호출자에게 전달합니다.
 66 |     return int(value)
 67 | 
 68 | 
 69 | # 앞뒤 공백을 정리하고 빈 이름·제어 문자가 없는 카테고리명을 반환합니다.
 70 | def valid_name(value: str) -> str:
 71 |     # 카테고리 입력 앞뒤의 불필요한 공백을 제거합니다.
 72 |     value = value.strip()
 73 |     # 빈 이름과 줄바꿈·탭 등 제어 문자는 카테고리로 저장하지 않습니다.
 74 |     if not value or any(ord(c) < 32 for c in value):
 75 |         # 빈 이름이나 제어 문자가 포함된 카테고리 이름을 오류로 거부합니다.
 76 |         raise AppError("카테고리명은 비어 있거나 제어 문자를 포함할 수 없습니다.")
 77 |     # 앞뒤 공백을 제거하고 검증한 카테고리 이름을 반환합니다.
 78 |     return value
 79 | 
 80 | 
 81 | # 쉼표 분리 → 공백 정리 → 빈 태그 제외 → 순서를 유지한 중복 제거 → tuple 반환.
 82 | def parse_tags(value: str) -> tuple[str, ...]:
 83 |     # dict의 삽입 순서를 이용해 원래 순서를 유지하면서 태그 중복을 제거합니다.
 84 |     return tuple(dict.fromkeys(tag.strip() for tag in value.split(",") if tag.strip()))
 85 | 
 86 | 
 87 | # 필드로 생성자·비교 등을 만들고 필드 재대입을 금지하는 dataclass를 적용합니다.
 88 | @dataclass(frozen=True)
 89 | # 한 거래의 계약입니다. dataclass가 생성자를 만들고 frozen=True가 직접 변경을 막습니다.
 90 | class Transaction:
 91 |     # 고유 거래 식별자입니다. 수정·삭제에서 이 값을 사용합니다.
 92 |     id: str
 93 |     # 거래 종류: income(수입) 또는 expense(지출).
 94 |     type: str
 95 |     # 검증된 YYYY-MM-DD 문자열은 날짜 순서와 사전식 비교 순서가 같습니다.
 96 |     date: str
 97 |     # 양수 원 단위 금액입니다. 지출 여부는 부호 대신 type으로 구분합니다.
 98 |     amount: int
 99 |     # 카테고리명 자체의 형식은 모델에서, 등록 여부는 서비스에서 검사합니다.
100 |     category: str
101 |     # 선택 메모의 기본값은 빈 문자열입니다.
102 |     memo: str = ""
103 |     # 불변 tuple을 사용해 frozen 거래 안의 태그도 임의 변경을 피합니다.
104 |     tags: tuple[str, ...] = ()
105 | 
106 |     # 생성자 실행 직후 호출되어 객체 자체가 유효한 거래인지 검증합니다.
107 |     def __post_init__(self) -> None:
108 |         # 저장 파일을 복원할 때도 id가 유효한 문자열이어야 합니다.
109 |         if not isinstance(self.id, str) or not self.id.strip():
110 |             # 비어 있거나 유효한 문자열이 아닌 거래 ID를 거부합니다.
111 |             raise AppError("거래 id가 비어 있습니다.")
112 |         # 정해진 두 종류만 받아 수입·지출 집계의 기준을 고정합니다.
113 |         if self.type not in ("income", "expense"):
114 |             # income·expense 이외의 거래 종류를 오류로 거부합니다.
115 |             raise AppError("type은 income 또는 expense여야 합니다.")
116 |         # 객체를 직접 만들 때도 날짜 검증을 건너뛸 수 없습니다.
117 |         valid_date(self.date)
118 |         # 저장 모델에서는 문자열 숫자와 bool을 허용하지 않고 정확한 int만 허용합니다.
119 |         if type(self.amount) is not int:
120 |             # 저장 모델의 금액이 정확히 int가 아니면 오류를 발생시킵니다.
121 |             raise AppError("저장된 금액은 정수여야 합니다.")
122 |         # 정수여도 0이나 음수면 거래로 사용할 수 없습니다.
123 |         positive(self.amount)
124 |         # 정리되지 않은 공백이 파일에 남아 이름 비교를 방해하는 것을 막습니다.
125 |         if valid_name(self.category) != self.category:
126 |             # 카테고리 앞뒤에 정리되지 않은 공백이 있으면 오류를 발생시킵니다.
127 |             raise AppError("카테고리 앞뒤 공백을 제거하세요.")
128 |         # 메모·태그의 실제 자료형도 검사합니다. 타입 힌트만으로 실행 중 검증되지는 않습니다.
129 |         if not isinstance(self.memo, str) or not isinstance(self.tags, tuple):
130 |             # 메모는 문자열, 태그 묶음은 tuple이어야 한다는 자료형 계약을 적용합니다.
131 |             raise AppError("메모/태그 자료형이 올바르지 않습니다.")
132 |         # 태그 하나마다 문자열·빈 값·쉼표 포함 여부를 확인합니다.
133 |         if any(not isinstance(t, str) or not t.strip() or "," in t for t in self.tags):
134 |             # 문자열이 아니거나 비어 있거나 쉼표가 포함된 태그를 거부합니다.
135 |             raise AppError("태그는 쉼표가 없는 비어 있지 않은 문자열이어야 합니다.")
136 | 
137 |     # key 메서드를 transaction.key처럼 괄호 없이 읽는 계산 속성으로 만듭니다.
138 |     @property
139 |     # 정렬 기준을 (날짜, id) 튜플로 반환합니다. 같은 날짜는 id로 순서를 정합니다.
140 |     def key(self) -> tuple[str, str]:
141 |         # 날짜가 같으면 id를 비교하는 튜플 정렬 기준입니다.
142 |         return self.date, self.id
143 | 
144 |     # 저장을 위해 dataclass를 dict로 바꿉니다. tuple 태그는 JSON 직렬화 시 배열이 됩니다.
145 |     def record(self) -> dict[str, Any]:
146 |         # dataclass의 필드 이름과 값을 저장 가능한 사전으로 복사합니다.
147 |         return asdict(self)
148 | 
149 |     # from_record를 객체 생성 없이 Transaction.from_record로 호출하는 클래스 메서드로 만듭니다.
150 |     @classmethod
151 |     # 파일에서 읽은 dict를 거래 객체로 복원합니다. 저장 태그 배열은 tuple로 변환합니다.
152 |     def from_record(cls, row: dict[str, Any]) -> Transaction:
153 |         # 저장 레코드 복원 중 발생하는 구조·형식 예외를 사용자용 스키마 오류로 변환합니다.
154 |         try:
155 |             # 원본 dict를 바꾸지 않도록 필드 사본을 만듭니다.
156 |             fields = dict(row)
157 |             # 저장 파일의 선택 필드 tags가 생략되면 빈 배열로 처리합니다.
158 |             tags = fields.get("tags", [])
159 |             # JSON 스키마에서 tags는 문자열 하나가 아니라 배열이어야 합니다.
160 |             if not isinstance(tags, list):
161 |                 # 저장 JSON의 tags가 배열이 아니면 복원하지 않고 오류를 알립니다.
162 |                 raise AppError("저장된 tags는 배열이어야 합니다.")
163 |             # JSON 배열(list)을 거래 모델이 요구하는 tuple로 복원합니다.
164 |             fields["tags"] = tuple(tags)
165 |             # **로 사전의 필드들을 생성자 인자로 펼칩니다. 누락·알 수 없는 필드는 오류가 됩니다.
166 |             return cls(**fields)
167 |         # 저장 dict의 키·값 구조나 변환이 잘못된 경우의 예외를 잡습니다.
168 |         except (TypeError, ValueError, AttributeError) as exc:
169 |             # 복원 실패 원인을 거래 스키마 오류로 감싸고 원래 예외의 연결 표시를 생략합니다.
170 |             raise AppError(f"거래 스키마 오류: {exc}") from None
171 | 
172 |     # create를 Transaction.create로 호출하며 cls로 해당 클래스를 받게 합니다.
173 |     @classmethod
174 |     # C(Create)의 모델 생성 단계입니다. 새 UUID id와 정리·검증된 필드로 거래를 만듭니다.
175 |     def create(cls, *, date: str, type: str, category: str, amount: Any,
176 |                # 선택 메모의 기본값은 빈 문자열입니다.
177 |                memo: str = "", tags: str = "") -> Transaction:
178 |         # uuid4로 새 id를 만들고 금액·카테고리·태그를 정리한 뒤 최종 모델 검증을 거칩니다.
179 |         return cls("TX-" + uuid4().hex, type, date, positive(amount),
180 |                    # 정리한 카테고리·원래 메모·변환한 태그를 생성자에 전달하고 거래 객체를 반환합니다.
181 |                    valid_name(category), memo, parse_tags(tags))
```

## 주요 이름과 값의 뜻

| 이름 | 이 파일에서의 의미 |
| --- | --- |
| `self` | 현재 메서드를 호출한 인스턴스 자신을 가리킵니다. |
| `cls` | 클래스 메서드가 받은 클래스 자체입니다. 이 클래스로 객체를 생성할 수 있습니다. |

## 줄 번호별 설명

주석·빈 줄을 포함해 총 181줄입니다. 예를 들어 코드 왼쪽의 1번은 표의 1번과 같은 줄입니다. VS Code에서는 Ctrl+G로 실제 줄 번호를 입력할 수 있습니다.

| 줄 | 실제 코드 | 이 줄의 역할 | 코드 문법·값 해석 |
| ---: | --- | --- | --- |
| [1](../주석코드/budget_app/models.py#L1) | <code># 모델 계층: 거래의 형태와 입력 값의 유효성을 정의합니다.</code> | 모델 계층: 거래의 형태와 입력 값의 유효성을 정의합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [2](../주석코드/budget_app/models.py#L2) | <code># 파일 저장과 화면 출력은 하지 않고, 잘못된 값은 AppError로 알립니다.</code> | 파일 저장과 화면 출력은 하지 않고, 잘못된 값은 AppError로 알립니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [3](../주석코드/budget_app/models.py#L3) | <code>&quot;&quot;&quot;입력 계약과 영구 저장 모델.&quot;&quot;&quot;</code> | 파일·함수의 목적을 설명하는 문서 문자열입니다. | 단순 # 주석과 달리 __doc__ 속성 등으로 확인할 수 있는 문자열입니다. |
| [4](../주석코드/budget_app/models.py#L4) | <code># 타입 힌트 평가를 늦춰 클래스 자신의 타입과 전방 참조를 안전하게 표기합니다.</code> | 타입 힌트 평가를 늦춰 클래스 자신의 타입과 전방 참조를 안전하게 표기합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [5](../주석코드/budget_app/models.py#L5) | <code>from __future__ import annotations</code> | 타입 힌트 평가를 늦춰 클래스 자신의 타입과 전방 참조를 안전하게 표기합니다. | annotations 향후 동작을 활성화하는 컴파일 지시입니다. 타입 힌트 평가를 늦춰 전방 참조를 표현할 수 있게 합니다. |
| [6](../주석코드/budget_app/models.py#L6) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [7](../주석코드/budget_app/models.py#L7) | <code># 정규식으로 날짜와 양수 숫자 문자열의 형식을 검사합니다.</code> | 정규식으로 날짜와 양수 숫자 문자열의 형식을 검사합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [8](../주석코드/budget_app/models.py#L8) | <code>import re</code> | 정규식으로 날짜와 양수 숫자 문자열의 형식을 검사합니다. | re 모듈을 가져와 코드에서 사용할 수 있게 합니다. |
| [9](../주석코드/budget_app/models.py#L9) | <code># dataclass 생성자·비교 기능과 저장용 dict 변환을 사용합니다.</code> | dataclass 생성자·비교 기능과 저장용 dict 변환을 사용합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [10](../주석코드/budget_app/models.py#L10) | <code>from dataclasses import asdict, dataclass</code> | dataclass 생성자·비교 기능과 저장용 dict 변환을 사용합니다. | dataclasses에서 asdict, dataclass 이름을 가져옵니다. |
| [11](../주석코드/budget_app/models.py#L11) | <code># 실제 달력 날짜와 윤년을 검증합니다.</code> | 실제 달력 날짜와 윤년을 검증합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [12](../주석코드/budget_app/models.py#L12) | <code>from datetime import date</code> | 실제 달력 날짜와 윤년을 검증합니다. | datetime에서 date 이름을 가져옵니다. |
| [13](../주석코드/budget_app/models.py#L13) | <code># 검증 전 입력처럼 여러 자료형을 받을 수 있는 값을 표시합니다.</code> | 검증 전 입력처럼 여러 자료형을 받을 수 있는 값을 표시합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [14](../주석코드/budget_app/models.py#L14) | <code>from typing import Any</code> | 검증 전 입력처럼 여러 자료형을 받을 수 있는 값을 표시합니다. | typing에서 Any 이름을 가져옵니다. |
| [15](../주석코드/budget_app/models.py#L15) | <code># 외부 카운터 파일 없이 충돌 가능성이 매우 낮은 무작위 거래 id를 만듭니다.</code> | 외부 카운터 파일 없이 충돌 가능성이 매우 낮은 무작위 거래 id를 만듭니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [16](../주석코드/budget_app/models.py#L16) | <code>from uuid import uuid4</code> | 외부 카운터 파일 없이 충돌 가능성이 매우 낮은 무작위 거래 id를 만듭니다. | uuid에서 uuid4 이름을 가져옵니다. |
| [17](../주석코드/budget_app/models.py#L17) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [18](../주석코드/budget_app/models.py#L18) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [19](../주석코드/budget_app/models.py#L19) | <code># 사용자에게 보여줄 원인(message)과 해결 방법(hint)을 함께 보관하는 예외입니다.</code> | 사용자에게 보여줄 원인(message)과 해결 방법(hint)을 함께 보관하는 예외입니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [20](../주석코드/budget_app/models.py#L20) | <code>class AppError(Exception):</code> | 사용자에게 보여줄 원인(message)과 해결 방법(hint)을 함께 보관하는 예외입니다. | AppError 클래스를 정의합니다. 상속 대상: Exception. |
| [21](../주석코드/budget_app/models.py#L21) | <code>    # Exception에 원인을 저장하고 별도 hint 속성으로 해결 안내를 전달합니다.</code> | Exception에 원인을 저장하고 별도 hint 속성으로 해결 안내를 전달합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [22](../주석코드/budget_app/models.py#L22) | <code>    def __init__(self, message: str, hint: str = &quot;--help에서 사용 방법을 확인하세요.&quot;) -&gt; None:</code> | Exception에 원인을 저장하고 별도 hint 속성으로 해결 안내를 전달합니다. | __init__ 함수를 정의합니다. 인자: self, message, hint. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [23](../주석코드/budget_app/models.py#L23) | <code>        # 예외의 기본 문자열은 원인 메시지입니다. 데코레이터가 str(exc)로 출력합니다.</code> | 예외의 기본 문자열은 원인 메시지입니다. 데코레이터가 str(exc)로 출력합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [24](../주석코드/budget_app/models.py#L24) | <code>        super().__init__(message)</code> | 예외의 기본 문자열은 원인 메시지입니다. 데코레이터가 str(exc)로 출력합니다. | 상위 예외 클래스의 초기화 함수를 실행합니다. |
| [25](../주석코드/budget_app/models.py#L25) | <code>        # 원인과 해결 방법을 분리해 CLI에서 각각 안내할 수 있게 합니다.</code> | 원인과 해결 방법을 분리해 CLI에서 각각 안내할 수 있게 합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [26](../주석코드/budget_app/models.py#L26) | <code>        self.hint = hint</code> | 원인과 해결 방법을 분리해 CLI에서 각각 안내할 수 있게 합니다. | 오른쪽 식 hint의 값을 self.hint에 대입합니다. |
| [27](../주석코드/budget_app/models.py#L27) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [28](../주석코드/budget_app/models.py#L28) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [29](../주석코드/budget_app/models.py#L29) | <code># 문자열 모양과 실제 달력 날짜를 모두 검증하고 원래 날짜 문자열을 반환합니다.</code> | 문자열 모양과 실제 달력 날짜를 모두 검증하고 원래 날짜 문자열을 반환합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [30](../주석코드/budget_app/models.py#L30) | <code>def valid_date(value: str) -&gt; str:</code> | 문자열 모양과 실제 달력 날짜를 모두 검증하고 원래 날짜 문자열을 반환합니다. | valid_date 함수를 정의합니다. 인자: value. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [31](../주석코드/budget_app/models.py#L31) | <code>    # 정규식 전체 일치로 YYYY-MM-DD의 자리 수와 하이픈 위치를 강제합니다.</code> | 정규식 전체 일치로 YYYY-MM-DD의 자리 수와 하이픈 위치를 강제합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [32](../주석코드/budget_app/models.py#L32) | <code>    if not re.fullmatch(r&quot;[0-9]{4}-[0-9]{2}-[0-9]{2}&quot;, value):</code> | 정규식 전체 일치로 YYYY-MM-DD의 자리 수와 하이픈 위치를 강제합니다. | 조건 not re.fullmatch(&#x27;[0-9]{4}-[0-9]{2}-[0-9]{2}&#x27;, value)가 참이면 들여쓴 본문을 실행합니다. |
| [33](../주석코드/budget_app/models.py#L33) | <code>        # 날짜 문자열의 모양이 맞지 않으므로 원인과 올바른 형식을 담은 오류를 발생시킵니다.</code> | 날짜 문자열의 모양이 맞지 않으므로 원인과 올바른 형식을 담은 오류를 발생시킵니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [34](../주석코드/budget_app/models.py#L34) | <code>        raise AppError(&quot;날짜 형식 오류&quot;, &quot;YYYY-MM-DD 형식으로 입력하세요. 예: 2024-01-15&quot;)</code> | 날짜 문자열의 모양이 맞지 않으므로 원인과 올바른 형식을 담은 오류를 발생시킵니다. | AppError(&#x27;날짜 형식 오류&#x27;, &#x27;YYYY-MM-DD 형식으로 입력하세요. 예: 2024-01-15&#x27;) 예외를 발생시켜 현재 정상 처리 흐름을 중단합니다. |
| [35](../주석코드/budget_app/models.py#L35) | <code>    # 달력 날짜 해석에서 발생하는 ValueError를 사용자용 오류로 바꾸기 위한 구간입니다.</code> | 달력 날짜 해석에서 발생하는 ValueError를 사용자용 오류로 바꾸기 위한 구간입니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [36](../주석코드/budget_app/models.py#L36) | <code>    try:</code> | 달력 날짜 해석에서 발생하는 ValueError를 사용자용 오류로 바꾸기 위한 구간입니다. | 예외가 발생할 수 있는 구간을 시작합니다. 아래 except·finally와 연결됩니다. |
| [37](../주석코드/budget_app/models.py#L37) | <code>        # 문자 모양뿐 아니라 2월 30일처럼 달력에 없는 날짜까지 거부합니다.</code> | 문자 모양뿐 아니라 2월 30일처럼 달력에 없는 날짜까지 거부합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [38](../주석코드/budget_app/models.py#L38) | <code>        date.fromisoformat(value)</code> | 문자 모양뿐 아니라 2월 30일처럼 달력에 없는 날짜까지 거부합니다. | 날짜 문자열을 달력 날짜로 해석합니다. 불가능한 날짜는 ValueError가 납니다. |
| [39](../주석코드/budget_app/models.py#L39) | <code>    # 날짜 문자열을 달력 날짜로 해석할 수 없을 때의 예외를 처리합니다.</code> | 날짜 문자열을 달력 날짜로 해석할 수 없을 때의 예외를 처리합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [40](../주석코드/budget_app/models.py#L40) | <code>    except ValueError:</code> | 날짜 문자열을 달력 날짜로 해석할 수 없을 때의 예외를 처리합니다. | 해당 종류의 예외가 발생하면 이 처리 구간으로 이동합니다. |
| [41](../주석코드/budget_app/models.py#L41) | <code>        # from None은 원래 예외 연결 표시를 생략합니다. 최종 화면 안내는 데코레이터가 담당합니다.</code> | from None은 원래 예외 연결 표시를 생략합니다. 최종 화면 안내는 데코레이터가 담당합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [42](../주석코드/budget_app/models.py#L42) | <code>        raise AppError(&quot;존재하지 않는 날짜&quot;, &quot;달력에 있는 날짜를 입력하세요.&quot;) from None</code> | from None은 원래 예외 연결 표시를 생략합니다. 최종 화면 안내는 데코레이터가 담당합니다. | AppError(&#x27;존재하지 않는 날짜&#x27;, &#x27;달력에 있는 날짜를 입력하세요.&#x27;) 예외를 발생시켜 현재 정상 처리 흐름을 중단합니다. |
| [43](../주석코드/budget_app/models.py#L43) | <code>    # 형식과 달력 검사를 통과한 원래 날짜 문자열을 반환합니다.</code> | 형식과 달력 검사를 통과한 원래 날짜 문자열을 반환합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [44](../주석코드/budget_app/models.py#L44) | <code>    return value</code> | 형식과 달력 검사를 통과한 원래 날짜 문자열을 반환합니다. | value 식을 계산한 값을 호출자에게 반환하고 함수를 끝냅니다. |
| [45](../주석코드/budget_app/models.py#L45) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [46](../주석코드/budget_app/models.py#L46) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [47](../주석코드/budget_app/models.py#L47) | <code># YYYY-MM에 -01을 붙여 날짜 검증을 재사용하고 유효한 월 문자열을 반환합니다.</code> | YYYY-MM에 -01을 붙여 날짜 검증을 재사용하고 유효한 월 문자열을 반환합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [48](../주석코드/budget_app/models.py#L48) | <code>def valid_month(value: str) -&gt; str:</code> | YYYY-MM에 -01을 붙여 날짜 검증을 재사용하고 유효한 월 문자열을 반환합니다. | valid_month 함수를 정의합니다. 인자: value. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [49](../주석코드/budget_app/models.py#L49) | <code>    # 매월 1일을 붙이면 월 검증에 날짜 검증 로직을 재사용할 수 있습니다.</code> | 매월 1일을 붙이면 월 검증에 날짜 검증 로직을 재사용할 수 있습니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [50](../주석코드/budget_app/models.py#L50) | <code>    valid_date(value + &quot;-01&quot;)</code> | 매월 1일을 붙이면 월 검증에 날짜 검증 로직을 재사용할 수 있습니다. | 날짜 형식과 실제 달력 날짜를 검사합니다. |
| [51](../주석코드/budget_app/models.py#L51) | <code>    # 날짜 검사로 유효성이 확인된 YYYY-MM 문자열을 반환합니다.</code> | 날짜 검사로 유효성이 확인된 YYYY-MM 문자열을 반환합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [52](../주석코드/budget_app/models.py#L52) | <code>    return value</code> | 날짜 검사로 유효성이 확인된 YYYY-MM 문자열을 반환합니다. | value 식을 계산한 값을 호출자에게 반환하고 함수를 끝냅니다. |
| [53](../주석코드/budget_app/models.py#L53) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [54](../주석코드/budget_app/models.py#L54) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [55](../주석코드/budget_app/models.py#L55) | <code># 입력 문자열/정수를 허용 범위의 양수 int로 바꿉니다. 금액·limit·top에 재사용합니다.</code> | 입력 문자열/정수를 허용 범위의 양수 int로 바꿉니다. 금액·limit·top에 재사용합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [56](../주석코드/budget_app/models.py#L56) | <code>def positive(value: Any) -&gt; int:</code> | 입력 문자열/정수를 허용 범위의 양수 int로 바꿉니다. 금액·limit·top에 재사용합니다. | positive 함수를 정의합니다. 인자: value. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [57](../주석코드/budget_app/models.py#L57) | <code>    # 문자열로 통일해 입력 길이·숫자 형식을 먼저 검사합니다.</code> | 문자열로 통일해 입력 길이·숫자 형식을 먼저 검사합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [58](../주석코드/budget_app/models.py#L58) | <code>    text = str(value)</code> | 문자열로 통일해 입력 길이·숫자 형식을 먼저 검사합니다. | 값의 문자열 표현을 만듭니다. 반환값을 text에 저장합니다. |
| [59](../주석코드/budget_app/models.py#L59) | <code>    # bool은 int의 하위 타입이므로 별도로 거부합니다. 길이 제한은 거대한 정수 변환도 막습니다.</code> | bool은 int의 하위 타입이므로 별도로 거부합니다. 길이 제한은 거대한 정수 변환도 막습니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [60](../주석코드/budget_app/models.py#L60) | <code>    if (isinstance(value, bool) or len(text) &gt; 19 or not re.fullmatch(r&quot;[0-9]+&quot;, text)</code> | bool은 int의 하위 타입이므로 별도로 거부합니다. 길이 제한은 거대한 정수 변환도 막습니다. | 조건 isinstance(value, bool) or len(text) &gt; 19 or (not re.fullmatch(&#x27;[0-9]+&#x27;, text)) or (not 0 &lt; int(text) &lt;= 9223372036854775807)가 참이면 들여쓴 본문을 실행합니다. |
| [61](../주석코드/budget_app/models.py#L61) | <code>            # 조건식의 뒷부분에서 변환한 정수가 1부터 상한까지인지 확인합니다.</code> | 조건식의 뒷부분에서 변환한 정수가 1부터 상한까지인지 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [62](../주석코드/budget_app/models.py#L62) | <code>            or not 0 &lt; int(text) &lt;= 9223372036854775807):</code> | 조건식의 뒷부분에서 변환한 정수가 1부터 상한까지인지 확인합니다. | 앞에서 시작한 괄호 안의 식·인자·조건을 이어 쓰는 줄입니다. 조건식의 뒷부분에서 변환한 정수가 1부터 상한까지인지 확인합니다. |
| [63](../주석코드/budget_app/models.py#L63) | <code>        # 양수 정수 조건을 통과하지 못한 입력을 허용 범위 안내와 함께 거부합니다.</code> | 양수 정수 조건을 통과하지 못한 입력을 허용 범위 안내와 함께 거부합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [64](../주석코드/budget_app/models.py#L64) | <code>        raise AppError(&quot;금액/개수는 양수 정수여야 합니다.&quot;, &quot;1~9223372036854775807 범위의 정수를 입력하세요.&quot;)</code> | 양수 정수 조건을 통과하지 못한 입력을 허용 범위 안내와 함께 거부합니다. | AppError(&#x27;금액/개수는 양수 정수여야 합니다.&#x27;, &#x27;1~9223372036854775807 범위의 정수를 입력하세요.&#x27;) 예외를 발생시켜 현재 정상 처리 흐름을 중단합니다. |
| [65](../주석코드/budget_app/models.py#L65) | <code>    # 모든 검사를 통과한 값만 정수로 바꿔 호출자에게 전달합니다.</code> | 모든 검사를 통과한 값만 정수로 바꿔 호출자에게 전달합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [66](../주석코드/budget_app/models.py#L66) | <code>    return int(value)</code> | 모든 검사를 통과한 값만 정수로 바꿔 호출자에게 전달합니다. | 값을 정수로 변환합니다. 그 반환값을 호출자에게 돌려줍니다. |
| [67](../주석코드/budget_app/models.py#L67) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [68](../주석코드/budget_app/models.py#L68) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [69](../주석코드/budget_app/models.py#L69) | <code># 앞뒤 공백을 정리하고 빈 이름·제어 문자가 없는 카테고리명을 반환합니다.</code> | 앞뒤 공백을 정리하고 빈 이름·제어 문자가 없는 카테고리명을 반환합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [70](../주석코드/budget_app/models.py#L70) | <code>def valid_name(value: str) -&gt; str:</code> | 앞뒤 공백을 정리하고 빈 이름·제어 문자가 없는 카테고리명을 반환합니다. | valid_name 함수를 정의합니다. 인자: value. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [71](../주석코드/budget_app/models.py#L71) | <code>    # 카테고리 입력 앞뒤의 불필요한 공백을 제거합니다.</code> | 카테고리 입력 앞뒤의 불필요한 공백을 제거합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [72](../주석코드/budget_app/models.py#L72) | <code>    value = value.strip()</code> | 카테고리 입력 앞뒤의 불필요한 공백을 제거합니다. | value.strip 함수·메서드를 호출합니다. 반환값을 value에 저장합니다. |
| [73](../주석코드/budget_app/models.py#L73) | <code>    # 빈 이름과 줄바꿈·탭 등 제어 문자는 카테고리로 저장하지 않습니다.</code> | 빈 이름과 줄바꿈·탭 등 제어 문자는 카테고리로 저장하지 않습니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [74](../주석코드/budget_app/models.py#L74) | <code>    if not value or any(ord(c) &lt; 32 for c in value):</code> | 빈 이름과 줄바꿈·탭 등 제어 문자는 카테고리로 저장하지 않습니다. | 조건 not value or any((ord(c) &lt; 32 for c in value))가 참이면 들여쓴 본문을 실행합니다. |
| [75](../주석코드/budget_app/models.py#L75) | <code>        # 빈 이름이나 제어 문자가 포함된 카테고리 이름을 오류로 거부합니다.</code> | 빈 이름이나 제어 문자가 포함된 카테고리 이름을 오류로 거부합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [76](../주석코드/budget_app/models.py#L76) | <code>        raise AppError(&quot;카테고리명은 비어 있거나 제어 문자를 포함할 수 없습니다.&quot;)</code> | 빈 이름이나 제어 문자가 포함된 카테고리 이름을 오류로 거부합니다. | AppError(&#x27;카테고리명은 비어 있거나 제어 문자를 포함할 수 없습니다.&#x27;) 예외를 발생시켜 현재 정상 처리 흐름을 중단합니다. |
| [77](../주석코드/budget_app/models.py#L77) | <code>    # 앞뒤 공백을 제거하고 검증한 카테고리 이름을 반환합니다.</code> | 앞뒤 공백을 제거하고 검증한 카테고리 이름을 반환합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [78](../주석코드/budget_app/models.py#L78) | <code>    return value</code> | 앞뒤 공백을 제거하고 검증한 카테고리 이름을 반환합니다. | value 식을 계산한 값을 호출자에게 반환하고 함수를 끝냅니다. |
| [79](../주석코드/budget_app/models.py#L79) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [80](../주석코드/budget_app/models.py#L80) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [81](../주석코드/budget_app/models.py#L81) | <code># 쉼표 분리 → 공백 정리 → 빈 태그 제외 → 순서를 유지한 중복 제거 → tuple 반환.</code> | 쉼표 분리 → 공백 정리 → 빈 태그 제외 → 순서를 유지한 중복 제거 → tuple 반환. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [82](../주석코드/budget_app/models.py#L82) | <code>def parse_tags(value: str) -&gt; tuple[str, ...]:</code> | 쉼표 분리 → 공백 정리 → 빈 태그 제외 → 순서를 유지한 중복 제거 → tuple 반환. | parse_tags 함수를 정의합니다. 인자: value. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [83](../주석코드/budget_app/models.py#L83) | <code>    # dict의 삽입 순서를 이용해 원래 순서를 유지하면서 태그 중복을 제거합니다.</code> | dict의 삽입 순서를 이용해 원래 순서를 유지하면서 태그 중복을 제거합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [84](../주석코드/budget_app/models.py#L84) | <code>    return tuple(dict.fromkeys(tag.strip() for tag in value.split(&quot;,&quot;) if tag.strip()))</code> | dict의 삽입 순서를 이용해 원래 순서를 유지하면서 태그 중복을 제거합니다. | 값을 순서가 있는 불변 묶음으로 만듭니다. 그 반환값을 호출자에게 돌려줍니다. |
| [85](../주석코드/budget_app/models.py#L85) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [86](../주석코드/budget_app/models.py#L86) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [87](../주석코드/budget_app/models.py#L87) | <code># 필드로 생성자·비교 등을 만들고 필드 재대입을 금지하는 dataclass를 적용합니다.</code> | 필드로 생성자·비교 등을 만들고 필드 재대입을 금지하는 dataclass를 적용합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [88](../주석코드/budget_app/models.py#L88) | <code>@dataclass(frozen=True)</code> | 필드로 생성자·비교 등을 만들고 필드 재대입을 금지하는 dataclass를 적용합니다. | dataclass(frozen=True) 데코레이터를 다음 함수·클래스에 적용합니다. |
| [89](../주석코드/budget_app/models.py#L89) | <code># 한 거래의 계약입니다. dataclass가 생성자를 만들고 frozen=True가 직접 변경을 막습니다.</code> | 한 거래의 계약입니다. dataclass가 생성자를 만들고 frozen=True가 직접 변경을 막습니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [90](../주석코드/budget_app/models.py#L90) | <code>class Transaction:</code> | 한 거래의 계약입니다. dataclass가 생성자를 만들고 frozen=True가 직접 변경을 막습니다. | Transaction 클래스를 정의합니다. 속성과 메서드를 묶는 새 자료형입니다. |
| [91](../주석코드/budget_app/models.py#L91) | <code>    # 고유 거래 식별자입니다. 수정·삭제에서 이 값을 사용합니다.</code> | 고유 거래 식별자입니다. 수정·삭제에서 이 값을 사용합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [92](../주석코드/budget_app/models.py#L92) | <code>    id: str</code> | 고유 거래 식별자입니다. 수정·삭제에서 이 값을 사용합니다. | id의 자료형 힌트를 str로 선언합니다. 이 줄만으로 인스턴스 필드 값을 대입하지는 않습니다. |
| [93](../주석코드/budget_app/models.py#L93) | <code>    # 거래 종류: income(수입) 또는 expense(지출).</code> | 거래 종류: income(수입) 또는 expense(지출). | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [94](../주석코드/budget_app/models.py#L94) | <code>    type: str</code> | 거래 종류: income(수입) 또는 expense(지출). | type의 자료형 힌트를 str로 선언합니다. 이 줄만으로 인스턴스 필드 값을 대입하지는 않습니다. |
| [95](../주석코드/budget_app/models.py#L95) | <code>    # 검증된 YYYY-MM-DD 문자열은 날짜 순서와 사전식 비교 순서가 같습니다.</code> | 검증된 YYYY-MM-DD 문자열은 날짜 순서와 사전식 비교 순서가 같습니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [96](../주석코드/budget_app/models.py#L96) | <code>    date: str</code> | 검증된 YYYY-MM-DD 문자열은 날짜 순서와 사전식 비교 순서가 같습니다. | date의 자료형 힌트를 str로 선언합니다. 이 줄만으로 인스턴스 필드 값을 대입하지는 않습니다. |
| [97](../주석코드/budget_app/models.py#L97) | <code>    # 양수 원 단위 금액입니다. 지출 여부는 부호 대신 type으로 구분합니다.</code> | 양수 원 단위 금액입니다. 지출 여부는 부호 대신 type으로 구분합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [98](../주석코드/budget_app/models.py#L98) | <code>    amount: int</code> | 양수 원 단위 금액입니다. 지출 여부는 부호 대신 type으로 구분합니다. | amount의 자료형 힌트를 int로 선언합니다. 이 줄만으로 인스턴스 필드 값을 대입하지는 않습니다. |
| [99](../주석코드/budget_app/models.py#L99) | <code>    # 카테고리명 자체의 형식은 모델에서, 등록 여부는 서비스에서 검사합니다.</code> | 카테고리명 자체의 형식은 모델에서, 등록 여부는 서비스에서 검사합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [100](../주석코드/budget_app/models.py#L100) | <code>    category: str</code> | 카테고리명 자체의 형식은 모델에서, 등록 여부는 서비스에서 검사합니다. | category의 자료형 힌트를 str로 선언합니다. 이 줄만으로 인스턴스 필드 값을 대입하지는 않습니다. |
| [101](../주석코드/budget_app/models.py#L101) | <code>    # 선택 메모의 기본값은 빈 문자열입니다.</code> | 선택 메모의 기본값은 빈 문자열입니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [102](../주석코드/budget_app/models.py#L102) | <code>    memo: str = &quot;&quot;</code> | 선택 메모의 기본값은 빈 문자열입니다. | memo의 자료형 힌트를 str로 선언합니다. 초기값은 &#x27;&#x27;입니다. |
| [103](../주석코드/budget_app/models.py#L103) | <code>    # 불변 tuple을 사용해 frozen 거래 안의 태그도 임의 변경을 피합니다.</code> | 불변 tuple을 사용해 frozen 거래 안의 태그도 임의 변경을 피합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [104](../주석코드/budget_app/models.py#L104) | <code>    tags: tuple[str, ...] = ()</code> | 불변 tuple을 사용해 frozen 거래 안의 태그도 임의 변경을 피합니다. | tags의 자료형 힌트를 tuple[str, ...]로 선언합니다. 초기값은 ()입니다. |
| [105](../주석코드/budget_app/models.py#L105) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [106](../주석코드/budget_app/models.py#L106) | <code>    # 생성자 실행 직후 호출되어 객체 자체가 유효한 거래인지 검증합니다.</code> | 생성자 실행 직후 호출되어 객체 자체가 유효한 거래인지 검증합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [107](../주석코드/budget_app/models.py#L107) | <code>    def __post_init__(self) -&gt; None:</code> | 생성자 실행 직후 호출되어 객체 자체가 유효한 거래인지 검증합니다. | __post_init__ 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [108](../주석코드/budget_app/models.py#L108) | <code>        # 저장 파일을 복원할 때도 id가 유효한 문자열이어야 합니다.</code> | 저장 파일을 복원할 때도 id가 유효한 문자열이어야 합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [109](../주석코드/budget_app/models.py#L109) | <code>        if not isinstance(self.id, str) or not self.id.strip():</code> | 저장 파일을 복원할 때도 id가 유효한 문자열이어야 합니다. | 조건 not isinstance(self.id, str) or not self.id.strip()가 참이면 들여쓴 본문을 실행합니다. |
| [110](../주석코드/budget_app/models.py#L110) | <code>            # 비어 있거나 유효한 문자열이 아닌 거래 ID를 거부합니다.</code> | 비어 있거나 유효한 문자열이 아닌 거래 ID를 거부합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [111](../주석코드/budget_app/models.py#L111) | <code>            raise AppError(&quot;거래 id가 비어 있습니다.&quot;)</code> | 비어 있거나 유효한 문자열이 아닌 거래 ID를 거부합니다. | AppError(&#x27;거래 id가 비어 있습니다.&#x27;) 예외를 발생시켜 현재 정상 처리 흐름을 중단합니다. |
| [112](../주석코드/budget_app/models.py#L112) | <code>        # 정해진 두 종류만 받아 수입·지출 집계의 기준을 고정합니다.</code> | 정해진 두 종류만 받아 수입·지출 집계의 기준을 고정합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [113](../주석코드/budget_app/models.py#L113) | <code>        if self.type not in (&quot;income&quot;, &quot;expense&quot;):</code> | 정해진 두 종류만 받아 수입·지출 집계의 기준을 고정합니다. | 조건 self.type not in (&#x27;income&#x27;, &#x27;expense&#x27;)가 참이면 들여쓴 본문을 실행합니다. |
| [114](../주석코드/budget_app/models.py#L114) | <code>            # income·expense 이외의 거래 종류를 오류로 거부합니다.</code> | income·expense 이외의 거래 종류를 오류로 거부합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [115](../주석코드/budget_app/models.py#L115) | <code>            raise AppError(&quot;type은 income 또는 expense여야 합니다.&quot;)</code> | income·expense 이외의 거래 종류를 오류로 거부합니다. | AppError(&#x27;type은 income 또는 expense여야 합니다.&#x27;) 예외를 발생시켜 현재 정상 처리 흐름을 중단합니다. |
| [116](../주석코드/budget_app/models.py#L116) | <code>        # 객체를 직접 만들 때도 날짜 검증을 건너뛸 수 없습니다.</code> | 객체를 직접 만들 때도 날짜 검증을 건너뛸 수 없습니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [117](../주석코드/budget_app/models.py#L117) | <code>        valid_date(self.date)</code> | 객체를 직접 만들 때도 날짜 검증을 건너뛸 수 없습니다. | 날짜 형식과 실제 달력 날짜를 검사합니다. |
| [118](../주석코드/budget_app/models.py#L118) | <code>        # 저장 모델에서는 문자열 숫자와 bool을 허용하지 않고 정확한 int만 허용합니다.</code> | 저장 모델에서는 문자열 숫자와 bool을 허용하지 않고 정확한 int만 허용합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [119](../주석코드/budget_app/models.py#L119) | <code>        if type(self.amount) is not int:</code> | 저장 모델에서는 문자열 숫자와 bool을 허용하지 않고 정확한 int만 허용합니다. | 조건 type(self.amount) is not int가 참이면 들여쓴 본문을 실행합니다. |
| [120](../주석코드/budget_app/models.py#L120) | <code>            # 저장 모델의 금액이 정확히 int가 아니면 오류를 발생시킵니다.</code> | 저장 모델의 금액이 정확히 int가 아니면 오류를 발생시킵니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [121](../주석코드/budget_app/models.py#L121) | <code>            raise AppError(&quot;저장된 금액은 정수여야 합니다.&quot;)</code> | 저장 모델의 금액이 정확히 int가 아니면 오류를 발생시킵니다. | AppError(&#x27;저장된 금액은 정수여야 합니다.&#x27;) 예외를 발생시켜 현재 정상 처리 흐름을 중단합니다. |
| [122](../주석코드/budget_app/models.py#L122) | <code>        # 정수여도 0이나 음수면 거래로 사용할 수 없습니다.</code> | 정수여도 0이나 음수면 거래로 사용할 수 없습니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [123](../주석코드/budget_app/models.py#L123) | <code>        positive(self.amount)</code> | 정수여도 0이나 음수면 거래로 사용할 수 없습니다. | 입력값을 허용 범위의 양수 정수로 검증·변환합니다. |
| [124](../주석코드/budget_app/models.py#L124) | <code>        # 정리되지 않은 공백이 파일에 남아 이름 비교를 방해하는 것을 막습니다.</code> | 정리되지 않은 공백이 파일에 남아 이름 비교를 방해하는 것을 막습니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [125](../주석코드/budget_app/models.py#L125) | <code>        if valid_name(self.category) != self.category:</code> | 정리되지 않은 공백이 파일에 남아 이름 비교를 방해하는 것을 막습니다. | 조건 valid_name(self.category) != self.category가 참이면 들여쓴 본문을 실행합니다. |
| [126](../주석코드/budget_app/models.py#L126) | <code>            # 카테고리 앞뒤에 정리되지 않은 공백이 있으면 오류를 발생시킵니다.</code> | 카테고리 앞뒤에 정리되지 않은 공백이 있으면 오류를 발생시킵니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [127](../주석코드/budget_app/models.py#L127) | <code>            raise AppError(&quot;카테고리 앞뒤 공백을 제거하세요.&quot;)</code> | 카테고리 앞뒤에 정리되지 않은 공백이 있으면 오류를 발생시킵니다. | AppError(&#x27;카테고리 앞뒤 공백을 제거하세요.&#x27;) 예외를 발생시켜 현재 정상 처리 흐름을 중단합니다. |
| [128](../주석코드/budget_app/models.py#L128) | <code>        # 메모·태그의 실제 자료형도 검사합니다. 타입 힌트만으로 실행 중 검증되지는 않습니다.</code> | 메모·태그의 실제 자료형도 검사합니다. 타입 힌트만으로 실행 중 검증되지는 않습니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [129](../주석코드/budget_app/models.py#L129) | <code>        if not isinstance(self.memo, str) or not isinstance(self.tags, tuple):</code> | 메모·태그의 실제 자료형도 검사합니다. 타입 힌트만으로 실행 중 검증되지는 않습니다. | 조건 not isinstance(self.memo, str) or not isinstance(self.tags, tuple)가 참이면 들여쓴 본문을 실행합니다. |
| [130](../주석코드/budget_app/models.py#L130) | <code>            # 메모는 문자열, 태그 묶음은 tuple이어야 한다는 자료형 계약을 적용합니다.</code> | 메모는 문자열, 태그 묶음은 tuple이어야 한다는 자료형 계약을 적용합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [131](../주석코드/budget_app/models.py#L131) | <code>            raise AppError(&quot;메모/태그 자료형이 올바르지 않습니다.&quot;)</code> | 메모는 문자열, 태그 묶음은 tuple이어야 한다는 자료형 계약을 적용합니다. | AppError(&#x27;메모/태그 자료형이 올바르지 않습니다.&#x27;) 예외를 발생시켜 현재 정상 처리 흐름을 중단합니다. |
| [132](../주석코드/budget_app/models.py#L132) | <code>        # 태그 하나마다 문자열·빈 값·쉼표 포함 여부를 확인합니다.</code> | 태그 하나마다 문자열·빈 값·쉼표 포함 여부를 확인합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [133](../주석코드/budget_app/models.py#L133) | <code>        if any(not isinstance(t, str) or not t.strip() or &quot;,&quot; in t for t in self.tags):</code> | 태그 하나마다 문자열·빈 값·쉼표 포함 여부를 확인합니다. | 조건 any((not isinstance(t, str) or not t.strip() or &#x27;,&#x27; in t for t in self.tags))가 참이면 들여쓴 본문을 실행합니다. |
| [134](../주석코드/budget_app/models.py#L134) | <code>            # 문자열이 아니거나 비어 있거나 쉼표가 포함된 태그를 거부합니다.</code> | 문자열이 아니거나 비어 있거나 쉼표가 포함된 태그를 거부합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [135](../주석코드/budget_app/models.py#L135) | <code>            raise AppError(&quot;태그는 쉼표가 없는 비어 있지 않은 문자열이어야 합니다.&quot;)</code> | 문자열이 아니거나 비어 있거나 쉼표가 포함된 태그를 거부합니다. | AppError(&#x27;태그는 쉼표가 없는 비어 있지 않은 문자열이어야 합니다.&#x27;) 예외를 발생시켜 현재 정상 처리 흐름을 중단합니다. |
| [136](../주석코드/budget_app/models.py#L136) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [137](../주석코드/budget_app/models.py#L137) | <code>    # key 메서드를 transaction.key처럼 괄호 없이 읽는 계산 속성으로 만듭니다.</code> | key 메서드를 transaction.key처럼 괄호 없이 읽는 계산 속성으로 만듭니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [138](../주석코드/budget_app/models.py#L138) | <code>    @property</code> | key 메서드를 transaction.key처럼 괄호 없이 읽는 계산 속성으로 만듭니다. | property 데코레이터를 다음 함수·클래스에 적용합니다. |
| [139](../주석코드/budget_app/models.py#L139) | <code>    # 정렬 기준을 (날짜, id) 튜플로 반환합니다. 같은 날짜는 id로 순서를 정합니다.</code> | 정렬 기준을 (날짜, id) 튜플로 반환합니다. 같은 날짜는 id로 순서를 정합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [140](../주석코드/budget_app/models.py#L140) | <code>    def key(self) -&gt; tuple[str, str]:</code> | 정렬 기준을 (날짜, id) 튜플로 반환합니다. 같은 날짜는 id로 순서를 정합니다. | key 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [141](../주석코드/budget_app/models.py#L141) | <code>        # 날짜가 같으면 id를 비교하는 튜플 정렬 기준입니다.</code> | 날짜가 같으면 id를 비교하는 튜플 정렬 기준입니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [142](../주석코드/budget_app/models.py#L142) | <code>        return self.date, self.id</code> | 날짜가 같으면 id를 비교하는 튜플 정렬 기준입니다. | (self.date, self.id) 식을 계산한 값을 호출자에게 반환하고 함수를 끝냅니다. |
| [143](../주석코드/budget_app/models.py#L143) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [144](../주석코드/budget_app/models.py#L144) | <code>    # 저장을 위해 dataclass를 dict로 바꿉니다. tuple 태그는 JSON 직렬화 시 배열이 됩니다.</code> | 저장을 위해 dataclass를 dict로 바꿉니다. tuple 태그는 JSON 직렬화 시 배열이 됩니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [145](../주석코드/budget_app/models.py#L145) | <code>    def record(self) -&gt; dict[str, Any]:</code> | 저장을 위해 dataclass를 dict로 바꿉니다. tuple 태그는 JSON 직렬화 시 배열이 됩니다. | record 함수를 정의합니다. 인자: self. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [146](../주석코드/budget_app/models.py#L146) | <code>        # dataclass의 필드 이름과 값을 저장 가능한 사전으로 복사합니다.</code> | dataclass의 필드 이름과 값을 저장 가능한 사전으로 복사합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [147](../주석코드/budget_app/models.py#L147) | <code>        return asdict(self)</code> | dataclass의 필드 이름과 값을 저장 가능한 사전으로 복사합니다. | dataclass 필드 이름과 값을 사전으로 변환합니다. 그 반환값을 호출자에게 돌려줍니다. |
| [148](../주석코드/budget_app/models.py#L148) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [149](../주석코드/budget_app/models.py#L149) | <code>    # from_record를 객체 생성 없이 Transaction.from_record로 호출하는 클래스 메서드로 만듭니다.</code> | from_record를 객체 생성 없이 Transaction.from_record로 호출하는 클래스 메서드로 만듭니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [150](../주석코드/budget_app/models.py#L150) | <code>    @classmethod</code> | from_record를 객체 생성 없이 Transaction.from_record로 호출하는 클래스 메서드로 만듭니다. | classmethod 데코레이터를 다음 함수·클래스에 적용합니다. |
| [151](../주석코드/budget_app/models.py#L151) | <code>    # 파일에서 읽은 dict를 거래 객체로 복원합니다. 저장 태그 배열은 tuple로 변환합니다.</code> | 파일에서 읽은 dict를 거래 객체로 복원합니다. 저장 태그 배열은 tuple로 변환합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [152](../주석코드/budget_app/models.py#L152) | <code>    def from_record(cls, row: dict[str, Any]) -&gt; Transaction:</code> | 파일에서 읽은 dict를 거래 객체로 복원합니다. 저장 태그 배열은 tuple로 변환합니다. | from_record 함수를 정의합니다. 인자: cls, row. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [153](../주석코드/budget_app/models.py#L153) | <code>        # 저장 레코드 복원 중 발생하는 구조·형식 예외를 사용자용 스키마 오류로 변환합니다.</code> | 저장 레코드 복원 중 발생하는 구조·형식 예외를 사용자용 스키마 오류로 변환합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [154](../주석코드/budget_app/models.py#L154) | <code>        try:</code> | 저장 레코드 복원 중 발생하는 구조·형식 예외를 사용자용 스키마 오류로 변환합니다. | 예외가 발생할 수 있는 구간을 시작합니다. 아래 except·finally와 연결됩니다. |
| [155](../주석코드/budget_app/models.py#L155) | <code>            # 원본 dict를 바꾸지 않도록 필드 사본을 만듭니다.</code> | 원본 dict를 바꾸지 않도록 필드 사본을 만듭니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [156](../주석코드/budget_app/models.py#L156) | <code>            fields = dict(row)</code> | 원본 dict를 바꾸지 않도록 필드 사본을 만듭니다. | 키와 값으로 사전을 만듭니다. 반환값을 fields에 저장합니다. |
| [157](../주석코드/budget_app/models.py#L157) | <code>            # 저장 파일의 선택 필드 tags가 생략되면 빈 배열로 처리합니다.</code> | 저장 파일의 선택 필드 tags가 생략되면 빈 배열로 처리합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [158](../주석코드/budget_app/models.py#L158) | <code>            tags = fields.get(&quot;tags&quot;, [])</code> | 저장 파일의 선택 필드 tags가 생략되면 빈 배열로 처리합니다. | fields.get 함수·메서드를 호출합니다. 반환값을 tags에 저장합니다. |
| [159](../주석코드/budget_app/models.py#L159) | <code>            # JSON 스키마에서 tags는 문자열 하나가 아니라 배열이어야 합니다.</code> | JSON 스키마에서 tags는 문자열 하나가 아니라 배열이어야 합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [160](../주석코드/budget_app/models.py#L160) | <code>            if not isinstance(tags, list):</code> | JSON 스키마에서 tags는 문자열 하나가 아니라 배열이어야 합니다. | 조건 not isinstance(tags, list)가 참이면 들여쓴 본문을 실행합니다. |
| [161](../주석코드/budget_app/models.py#L161) | <code>                # 저장 JSON의 tags가 배열이 아니면 복원하지 않고 오류를 알립니다.</code> | 저장 JSON의 tags가 배열이 아니면 복원하지 않고 오류를 알립니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [162](../주석코드/budget_app/models.py#L162) | <code>                raise AppError(&quot;저장된 tags는 배열이어야 합니다.&quot;)</code> | 저장 JSON의 tags가 배열이 아니면 복원하지 않고 오류를 알립니다. | AppError(&#x27;저장된 tags는 배열이어야 합니다.&#x27;) 예외를 발생시켜 현재 정상 처리 흐름을 중단합니다. |
| [163](../주석코드/budget_app/models.py#L163) | <code>            # JSON 배열(list)을 거래 모델이 요구하는 tuple로 복원합니다.</code> | JSON 배열(list)을 거래 모델이 요구하는 tuple로 복원합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [164](../주석코드/budget_app/models.py#L164) | <code>            fields[&quot;tags&quot;] = tuple(tags)</code> | JSON 배열(list)을 거래 모델이 요구하는 tuple로 복원합니다. | 값을 순서가 있는 불변 묶음으로 만듭니다. 반환값을 fields[&#x27;tags&#x27;]에 저장합니다. |
| [165](../주석코드/budget_app/models.py#L165) | <code>            # **로 사전의 필드들을 생성자 인자로 펼칩니다. 누락·알 수 없는 필드는 오류가 됩니다.</code> | **로 사전의 필드들을 생성자 인자로 펼칩니다. 누락·알 수 없는 필드는 오류가 됩니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [166](../주석코드/budget_app/models.py#L166) | <code>            return cls(**fields)</code> | **로 사전의 필드들을 생성자 인자로 펼칩니다. 누락·알 수 없는 필드는 오류가 됩니다. | cls 함수·메서드를 호출합니다. **사전을 키워드 인자로 펼쳐 전달합니다. 그 반환값을 호출자에게 돌려줍니다. |
| [167](../주석코드/budget_app/models.py#L167) | <code>        # 저장 dict의 키·값 구조나 변환이 잘못된 경우의 예외를 잡습니다.</code> | 저장 dict의 키·값 구조나 변환이 잘못된 경우의 예외를 잡습니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [168](../주석코드/budget_app/models.py#L168) | <code>        except (TypeError, ValueError, AttributeError) as exc:</code> | 저장 dict의 키·값 구조나 변환이 잘못된 경우의 예외를 잡습니다. | 해당 종류의 예외가 발생하면 이 처리 구간으로 이동합니다. as 뒤 이름에는 예외 객체가 들어갑니다. |
| [169](../주석코드/budget_app/models.py#L169) | <code>            # 복원 실패 원인을 거래 스키마 오류로 감싸고 원래 예외의 연결 표시를 생략합니다.</code> | 복원 실패 원인을 거래 스키마 오류로 감싸고 원래 예외의 연결 표시를 생략합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [170](../주석코드/budget_app/models.py#L170) | <code>            raise AppError(f&quot;거래 스키마 오류: {exc}&quot;) from None</code> | 복원 실패 원인을 거래 스키마 오류로 감싸고 원래 예외의 연결 표시를 생략합니다. | AppError(f&#x27;거래 스키마 오류: {exc}&#x27;) 예외를 발생시켜 현재 정상 처리 흐름을 중단합니다. |
| [171](../주석코드/budget_app/models.py#L171) | <code>(빈 줄)</code> | 처리 단위를 구분하는 빈 줄입니다. | 실행할 문장이 없습니다. |
| [172](../주석코드/budget_app/models.py#L172) | <code>    # create를 Transaction.create로 호출하며 cls로 해당 클래스를 받게 합니다.</code> | create를 Transaction.create로 호출하며 cls로 해당 클래스를 받게 합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [173](../주석코드/budget_app/models.py#L173) | <code>    @classmethod</code> | create를 Transaction.create로 호출하며 cls로 해당 클래스를 받게 합니다. | classmethod 데코레이터를 다음 함수·클래스에 적용합니다. |
| [174](../주석코드/budget_app/models.py#L174) | <code>    # C(Create)의 모델 생성 단계입니다. 새 UUID id와 정리·검증된 필드로 거래를 만듭니다.</code> | C(Create)의 모델 생성 단계입니다. 새 UUID id와 정리·검증된 필드로 거래를 만듭니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [175](../주석코드/budget_app/models.py#L175) | <code>    def create(cls, *, date: str, type: str, category: str, amount: Any,</code> | C(Create)의 모델 생성 단계입니다. 새 UUID id와 정리·검증된 필드로 거래를 만듭니다. | create 함수를 정의합니다. 인자: cls, date, type, category, amount, memo, tags. 본문의 처리는 함수가 호출될 때 실행됩니다. |
| [176](../주석코드/budget_app/models.py#L176) | <code>               # 선택 메모의 기본값은 빈 문자열입니다.</code> | 선택 메모의 기본값은 빈 문자열입니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [177](../주석코드/budget_app/models.py#L177) | <code>               memo: str = &quot;&quot;, tags: str = &quot;&quot;) -&gt; Transaction:</code> | 선택 메모의 기본값은 빈 문자열입니다. | 앞에서 시작한 괄호 안의 식·인자·조건을 이어 쓰는 줄입니다. 선택 메모의 기본값은 빈 문자열입니다. |
| [178](../주석코드/budget_app/models.py#L178) | <code>        # uuid4로 새 id를 만들고 금액·카테고리·태그를 정리한 뒤 최종 모델 검증을 거칩니다.</code> | uuid4로 새 id를 만들고 금액·카테고리·태그를 정리한 뒤 최종 모델 검증을 거칩니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [179](../주석코드/budget_app/models.py#L179) | <code>        return cls(&quot;TX-&quot; + uuid4().hex, type, date, positive(amount),</code> | uuid4로 새 id를 만들고 금액·카테고리·태그를 정리한 뒤 최종 모델 검증을 거칩니다. | cls 함수·메서드를 호출합니다. 그 반환값을 호출자에게 돌려줍니다. |
| [180](../주석코드/budget_app/models.py#L180) | <code>                   # 정리한 카테고리·원래 메모·변환한 태그를 생성자에 전달하고 거래 객체를 반환합니다.</code> | 정리한 카테고리·원래 메모·변환한 태그를 생성자에 전달하고 거래 객체를 반환합니다. | # 뒤는 Python이 실행하지 않는 설명 주석입니다. |
| [181](../주석코드/budget_app/models.py#L181) | <code>                   valid_name(category), memo, parse_tags(tags))</code> | 정리한 카테고리·원래 메모·변환한 태그를 생성자에 전달하고 거래 객체를 반환합니다. | 앞에서 시작한 괄호 안의 식·인자·조건을 이어 쓰는 줄입니다. 정리한 카테고리·원래 메모·변환한 태그를 생성자에 전달하고 거래 객체를 반환합니다. |
