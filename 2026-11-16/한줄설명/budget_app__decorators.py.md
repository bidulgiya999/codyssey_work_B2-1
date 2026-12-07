# budget_app/decorators.py — 코드 앞 # 주석 설명

[전체 목록](./README.md) · [실제 코드](../../budget_app/decorators.py) · [학습용 사본](../주석코드/budget_app/decorators.py)

## 주석이 붙은 전체 코드

각 코드 바로 위의 `#`가 설명입니다. 아래 코드는 실제 Python 파일과 같은 내용입니다.

```python
# 공통 처리 계층: 실행 함수를 감싸 오류·종료 코드·시간 측정을 한곳에 모읍니다.
# 모델과 서비스는 오류를 발생시키고, 이 데코레이터는 사용자에게 안내합니다.
"""명령 처리의 예외 경계와 실행 시간 로그를 분리한다."""
# 타입 힌트 평가를 늦춰 클래스 자신의 타입과 전방 참조를 안전하게 표기합니다.
from __future__ import annotations

# 쉼표·인용·개행을 직접 나누지 않고 표준 CSV 규칙으로 처리합니다.
import csv
# verbose 옵션에서 실행 결과와 소요 시간 로그를 표시합니다.
import logging
# 오류 출력 스트림과 프로세스 실행 관련 정보를 사용합니다.
import sys
# 명령의 실행 시간을 perf_counter로 측정합니다.
import time
# 데코레이터가 원래 함수의 이름과 메타데이터를 보존하게 합니다.
from functools import wraps
# 데코레이터 입력 함수와 그 인자 타입을 정확히 표현합니다.
from typing import Callable, ParamSpec

# 서비스가 전달한 예상 오류의 원인과 힌트를 공통 처리에서 읽습니다.
from .models import AppError

# 원래 함수의 인자 타입을 감싼 함수에도 전달하는 타입 변수입니다.
P = ParamSpec("P")


# 명령 함수를 받아 종료 코드(int)를 반환하는 함수로 감싸는 데코레이터입니다.
def command_boundary(function: Callable[P, None]) -> Callable[P, int]:
    # 감싸진 함수의 이름·문서 등 메타데이터를 유지합니다.
    @wraps(function)
    # 정상/예상 오류/취소를 구분하고 성공 여부와 무관하게 실행 시간을 기록합니다.
    def wrapped(*args: P.args, **kwargs: P.kwargs) -> int:
        # 벽시계 변경의 영향이 적은 타이머로 소요 시간을 측정합니다.
        started = time.perf_counter()
        # 기본값을 실패로 두고 실제 명령이 끝난 뒤에만 성공으로 바꿉니다.
        status = 1
        # 명령 실행 중 예상 오류와 입력 취소를 아래 except에서 처리할 수 있게 감쌉니다.
        try:
            # 입력 인자를 그대로 원래 execute 함수에 전달합니다.
            function(*args, **kwargs)
            # 정상적으로 끝난 명령의 종료 코드는 0입니다.
            status = 0
        # 모델/서비스의 예상 오류는 원인과 해결 힌트를 따로 안내합니다.
        except AppError as exc:
            # AppError에 담긴 원인 메시지를 표준 오류로 출력합니다.
            print(f"[오류] {exc}", file=sys.stderr)
            # 오류 객체의 hint 속성에 저장된 해결 방법을 표준 오류로 출력합니다.
            print(f"[힌트] {exc.hint}", file=sys.stderr)
        # 없는 파일·권한·인코딩·CSV 파싱 오류도 스택트레이스 대신 안내합니다.
        except (OSError, UnicodeError, csv.Error) as exc:
            # 파일·인코딩·CSV 처리 중 발생한 예외의 내용을 출력합니다.
            print(f"[오류] 파일 처리 실패: {exc}", file=sys.stderr)
            # 파일 오류 해결을 위해 확인할 경로·권한·인코딩·형식 안내를 출력합니다.
            print("[힌트] 경로·권한·UTF-8 인코딩·CSV 형식을 확인하세요. 기존 저장 파일은 유지됩니다.",
                  # 앞에서 시작한 안내 출력의 대상을 표준 오류로 지정하고 print 호출을 닫습니다.
                  file=sys.stderr)
        # 입력 종료와 Ctrl+C를 취소로 취급합니다.
        except (EOFError, KeyboardInterrupt):
            # 사용자 취소도 정상 성공과 구분되는 종료 코드입니다.
            status = 130
            # 사용자 입력이 취소되었음을 알리고 다시 실행하는 방법을 안내합니다.
            print("[오류] 입력이 취소되었습니다.\n[힌트] 명령을 다시 실행해 입력을 완료하세요.",
                  # 취소 안내 역시 표준 오류에 출력하도록 지정하고 print 호출을 닫습니다.
                  file=sys.stderr)
        # 정상·예외 종료 여부와 관계없이 시간 로그 기록을 수행합니다.
        finally:
            # finally이므로 성공·예상 오류·취소 모두 로그를 남깁니다. INFO는 --verbose일 때 보입니다.
            logging.getLogger("budget_app").info("command=%s exit=%d elapsed=%.6fs",
                                                # 로그 형식의 자리표시에 함수 이름·종료 코드·타이머 차이를 차례대로 전달합니다.
                                                function.__name__, status, time.perf_counter() - started)
        # 상위 __main__.py가 이 int를 프로세스 종료 코드로 사용합니다.
        return status
    # 데코레이터 적용 결과로 원래 함수 대신 공통 처리가 포함된 함수를 돌려줍니다.
    return wrapped
```

## 줄 번호별 설명

주석·빈 줄을 포함해 총 74줄입니다. VS Code에서 실제 파일을 열고 Ctrl+G로 줄 번호를 입력하면 해당 위치를 볼 수 있습니다.

| 줄 | 실제 코드 | 역할 |
| ---: | --- | --- |
| [1](../주석코드/budget_app/decorators.py#L1) | <code># 공통 처리 계층: 실행 함수를 감싸 오류·종료 코드·시간 측정을 한곳에 모읍니다.</code> | 설명 주석: 공통 처리 계층: 실행 함수를 감싸 오류·종료 코드·시간 측정을 한곳에 모읍니다. |
| [2](../주석코드/budget_app/decorators.py#L2) | <code># 모델과 서비스는 오류를 발생시키고, 이 데코레이터는 사용자에게 안내합니다.</code> | 설명 주석: 모델과 서비스는 오류를 발생시키고, 이 데코레이터는 사용자에게 안내합니다. |
| [3](../주석코드/budget_app/decorators.py#L3) | <code>&quot;&quot;&quot;명령 처리의 예외 경계와 실행 시간 로그를 분리한다.&quot;&quot;&quot;</code> | 문서 문자열(docstring)입니다. 파일·함수의 목적을 설명합니다. |
| [4](../주석코드/budget_app/decorators.py#L4) | <code># 타입 힌트 평가를 늦춰 클래스 자신의 타입과 전방 참조를 안전하게 표기합니다.</code> | 설명 주석: 타입 힌트 평가를 늦춰 클래스 자신의 타입과 전방 참조를 안전하게 표기합니다. |
| [5](../주석코드/budget_app/decorators.py#L5) | <code>from __future__ import annotations</code> | 타입 힌트 평가를 늦춰 클래스 자신의 타입과 전방 참조를 안전하게 표기합니다. |
| [6](../주석코드/budget_app/decorators.py#L6) | <code>(빈 줄)</code> | 빈 줄입니다. 실행 동작 없이 처리 단위를 구분합니다. |
| [7](../주석코드/budget_app/decorators.py#L7) | <code># 쉼표·인용·개행을 직접 나누지 않고 표준 CSV 규칙으로 처리합니다.</code> | 설명 주석: 쉼표·인용·개행을 직접 나누지 않고 표준 CSV 규칙으로 처리합니다. |
| [8](../주석코드/budget_app/decorators.py#L8) | <code>import csv</code> | 쉼표·인용·개행을 직접 나누지 않고 표준 CSV 규칙으로 처리합니다. |
| [9](../주석코드/budget_app/decorators.py#L9) | <code># verbose 옵션에서 실행 결과와 소요 시간 로그를 표시합니다.</code> | 설명 주석: verbose 옵션에서 실행 결과와 소요 시간 로그를 표시합니다. |
| [10](../주석코드/budget_app/decorators.py#L10) | <code>import logging</code> | verbose 옵션에서 실행 결과와 소요 시간 로그를 표시합니다. |
| [11](../주석코드/budget_app/decorators.py#L11) | <code># 오류 출력 스트림과 프로세스 실행 관련 정보를 사용합니다.</code> | 설명 주석: 오류 출력 스트림과 프로세스 실행 관련 정보를 사용합니다. |
| [12](../주석코드/budget_app/decorators.py#L12) | <code>import sys</code> | 오류 출력 스트림과 프로세스 실행 관련 정보를 사용합니다. |
| [13](../주석코드/budget_app/decorators.py#L13) | <code># 명령의 실행 시간을 perf_counter로 측정합니다.</code> | 설명 주석: 명령의 실행 시간을 perf_counter로 측정합니다. |
| [14](../주석코드/budget_app/decorators.py#L14) | <code>import time</code> | 명령의 실행 시간을 perf_counter로 측정합니다. |
| [15](../주석코드/budget_app/decorators.py#L15) | <code># 데코레이터가 원래 함수의 이름과 메타데이터를 보존하게 합니다.</code> | 설명 주석: 데코레이터가 원래 함수의 이름과 메타데이터를 보존하게 합니다. |
| [16](../주석코드/budget_app/decorators.py#L16) | <code>from functools import wraps</code> | 데코레이터가 원래 함수의 이름과 메타데이터를 보존하게 합니다. |
| [17](../주석코드/budget_app/decorators.py#L17) | <code># 데코레이터 입력 함수와 그 인자 타입을 정확히 표현합니다.</code> | 설명 주석: 데코레이터 입력 함수와 그 인자 타입을 정확히 표현합니다. |
| [18](../주석코드/budget_app/decorators.py#L18) | <code>from typing import Callable, ParamSpec</code> | 데코레이터 입력 함수와 그 인자 타입을 정확히 표현합니다. |
| [19](../주석코드/budget_app/decorators.py#L19) | <code>(빈 줄)</code> | 빈 줄입니다. 실행 동작 없이 처리 단위를 구분합니다. |
| [20](../주석코드/budget_app/decorators.py#L20) | <code># 서비스가 전달한 예상 오류의 원인과 힌트를 공통 처리에서 읽습니다.</code> | 설명 주석: 서비스가 전달한 예상 오류의 원인과 힌트를 공통 처리에서 읽습니다. |
| [21](../주석코드/budget_app/decorators.py#L21) | <code>from .models import AppError</code> | 서비스가 전달한 예상 오류의 원인과 힌트를 공통 처리에서 읽습니다. |
| [22](../주석코드/budget_app/decorators.py#L22) | <code>(빈 줄)</code> | 빈 줄입니다. 실행 동작 없이 처리 단위를 구분합니다. |
| [23](../주석코드/budget_app/decorators.py#L23) | <code># 원래 함수의 인자 타입을 감싼 함수에도 전달하는 타입 변수입니다.</code> | 설명 주석: 원래 함수의 인자 타입을 감싼 함수에도 전달하는 타입 변수입니다. |
| [24](../주석코드/budget_app/decorators.py#L24) | <code>P = ParamSpec(&quot;P&quot;)</code> | 원래 함수의 인자 타입을 감싼 함수에도 전달하는 타입 변수입니다. |
| [25](../주석코드/budget_app/decorators.py#L25) | <code>(빈 줄)</code> | 빈 줄입니다. 실행 동작 없이 처리 단위를 구분합니다. |
| [26](../주석코드/budget_app/decorators.py#L26) | <code>(빈 줄)</code> | 빈 줄입니다. 실행 동작 없이 처리 단위를 구분합니다. |
| [27](../주석코드/budget_app/decorators.py#L27) | <code># 명령 함수를 받아 종료 코드(int)를 반환하는 함수로 감싸는 데코레이터입니다.</code> | 설명 주석: 명령 함수를 받아 종료 코드(int)를 반환하는 함수로 감싸는 데코레이터입니다. |
| [28](../주석코드/budget_app/decorators.py#L28) | <code>def command_boundary(function: Callable[P, None]) -&gt; Callable[P, int]:</code> | 명령 함수를 받아 종료 코드(int)를 반환하는 함수로 감싸는 데코레이터입니다. |
| [29](../주석코드/budget_app/decorators.py#L29) | <code>    # 감싸진 함수의 이름·문서 등 메타데이터를 유지합니다.</code> | 설명 주석: 감싸진 함수의 이름·문서 등 메타데이터를 유지합니다. |
| [30](../주석코드/budget_app/decorators.py#L30) | <code>    @wraps(function)</code> | 감싸진 함수의 이름·문서 등 메타데이터를 유지합니다. |
| [31](../주석코드/budget_app/decorators.py#L31) | <code>    # 정상/예상 오류/취소를 구분하고 성공 여부와 무관하게 실행 시간을 기록합니다.</code> | 설명 주석: 정상/예상 오류/취소를 구분하고 성공 여부와 무관하게 실행 시간을 기록합니다. |
| [32](../주석코드/budget_app/decorators.py#L32) | <code>    def wrapped(*args: P.args, **kwargs: P.kwargs) -&gt; int:</code> | 정상/예상 오류/취소를 구분하고 성공 여부와 무관하게 실행 시간을 기록합니다. |
| [33](../주석코드/budget_app/decorators.py#L33) | <code>        # 벽시계 변경의 영향이 적은 타이머로 소요 시간을 측정합니다.</code> | 설명 주석: 벽시계 변경의 영향이 적은 타이머로 소요 시간을 측정합니다. |
| [34](../주석코드/budget_app/decorators.py#L34) | <code>        started = time.perf_counter()</code> | 벽시계 변경의 영향이 적은 타이머로 소요 시간을 측정합니다. |
| [35](../주석코드/budget_app/decorators.py#L35) | <code>        # 기본값을 실패로 두고 실제 명령이 끝난 뒤에만 성공으로 바꿉니다.</code> | 설명 주석: 기본값을 실패로 두고 실제 명령이 끝난 뒤에만 성공으로 바꿉니다. |
| [36](../주석코드/budget_app/decorators.py#L36) | <code>        status = 1</code> | 기본값을 실패로 두고 실제 명령이 끝난 뒤에만 성공으로 바꿉니다. |
| [37](../주석코드/budget_app/decorators.py#L37) | <code>        # 명령 실행 중 예상 오류와 입력 취소를 아래 except에서 처리할 수 있게 감쌉니다.</code> | 설명 주석: 명령 실행 중 예상 오류와 입력 취소를 아래 except에서 처리할 수 있게 감쌉니다. |
| [38](../주석코드/budget_app/decorators.py#L38) | <code>        try:</code> | 명령 실행 중 예상 오류와 입력 취소를 아래 except에서 처리할 수 있게 감쌉니다. |
| [39](../주석코드/budget_app/decorators.py#L39) | <code>            # 입력 인자를 그대로 원래 execute 함수에 전달합니다.</code> | 설명 주석: 입력 인자를 그대로 원래 execute 함수에 전달합니다. |
| [40](../주석코드/budget_app/decorators.py#L40) | <code>            function(*args, **kwargs)</code> | 입력 인자를 그대로 원래 execute 함수에 전달합니다. |
| [41](../주석코드/budget_app/decorators.py#L41) | <code>            # 정상적으로 끝난 명령의 종료 코드는 0입니다.</code> | 설명 주석: 정상적으로 끝난 명령의 종료 코드는 0입니다. |
| [42](../주석코드/budget_app/decorators.py#L42) | <code>            status = 0</code> | 정상적으로 끝난 명령의 종료 코드는 0입니다. |
| [43](../주석코드/budget_app/decorators.py#L43) | <code>        # 모델/서비스의 예상 오류는 원인과 해결 힌트를 따로 안내합니다.</code> | 설명 주석: 모델/서비스의 예상 오류는 원인과 해결 힌트를 따로 안내합니다. |
| [44](../주석코드/budget_app/decorators.py#L44) | <code>        except AppError as exc:</code> | 모델/서비스의 예상 오류는 원인과 해결 힌트를 따로 안내합니다. |
| [45](../주석코드/budget_app/decorators.py#L45) | <code>            # AppError에 담긴 원인 메시지를 표준 오류로 출력합니다.</code> | 설명 주석: AppError에 담긴 원인 메시지를 표준 오류로 출력합니다. |
| [46](../주석코드/budget_app/decorators.py#L46) | <code>            print(f&quot;[오류] {exc}&quot;, file=sys.stderr)</code> | AppError에 담긴 원인 메시지를 표준 오류로 출력합니다. |
| [47](../주석코드/budget_app/decorators.py#L47) | <code>            # 오류 객체의 hint 속성에 저장된 해결 방법을 표준 오류로 출력합니다.</code> | 설명 주석: 오류 객체의 hint 속성에 저장된 해결 방법을 표준 오류로 출력합니다. |
| [48](../주석코드/budget_app/decorators.py#L48) | <code>            print(f&quot;[힌트] {exc.hint}&quot;, file=sys.stderr)</code> | 오류 객체의 hint 속성에 저장된 해결 방법을 표준 오류로 출력합니다. |
| [49](../주석코드/budget_app/decorators.py#L49) | <code>        # 없는 파일·권한·인코딩·CSV 파싱 오류도 스택트레이스 대신 안내합니다.</code> | 설명 주석: 없는 파일·권한·인코딩·CSV 파싱 오류도 스택트레이스 대신 안내합니다. |
| [50](../주석코드/budget_app/decorators.py#L50) | <code>        except (OSError, UnicodeError, csv.Error) as exc:</code> | 없는 파일·권한·인코딩·CSV 파싱 오류도 스택트레이스 대신 안내합니다. |
| [51](../주석코드/budget_app/decorators.py#L51) | <code>            # 파일·인코딩·CSV 처리 중 발생한 예외의 내용을 출력합니다.</code> | 설명 주석: 파일·인코딩·CSV 처리 중 발생한 예외의 내용을 출력합니다. |
| [52](../주석코드/budget_app/decorators.py#L52) | <code>            print(f&quot;[오류] 파일 처리 실패: {exc}&quot;, file=sys.stderr)</code> | 파일·인코딩·CSV 처리 중 발생한 예외의 내용을 출력합니다. |
| [53](../주석코드/budget_app/decorators.py#L53) | <code>            # 파일 오류 해결을 위해 확인할 경로·권한·인코딩·형식 안내를 출력합니다.</code> | 설명 주석: 파일 오류 해결을 위해 확인할 경로·권한·인코딩·형식 안내를 출력합니다. |
| [54](../주석코드/budget_app/decorators.py#L54) | <code>            print(&quot;[힌트] 경로·권한·UTF-8 인코딩·CSV 형식을 확인하세요. 기존 저장 파일은 유지됩니다.&quot;,</code> | 파일 오류 해결을 위해 확인할 경로·권한·인코딩·형식 안내를 출력합니다. |
| [55](../주석코드/budget_app/decorators.py#L55) | <code>                  # 앞에서 시작한 안내 출력의 대상을 표준 오류로 지정하고 print 호출을 닫습니다.</code> | 설명 주석: 앞에서 시작한 안내 출력의 대상을 표준 오류로 지정하고 print 호출을 닫습니다. |
| [56](../주석코드/budget_app/decorators.py#L56) | <code>                  file=sys.stderr)</code> | 앞에서 시작한 안내 출력의 대상을 표준 오류로 지정하고 print 호출을 닫습니다. |
| [57](../주석코드/budget_app/decorators.py#L57) | <code>        # 입력 종료와 Ctrl+C를 취소로 취급합니다.</code> | 설명 주석: 입력 종료와 Ctrl+C를 취소로 취급합니다. |
| [58](../주석코드/budget_app/decorators.py#L58) | <code>        except (EOFError, KeyboardInterrupt):</code> | 입력 종료와 Ctrl+C를 취소로 취급합니다. |
| [59](../주석코드/budget_app/decorators.py#L59) | <code>            # 사용자 취소도 정상 성공과 구분되는 종료 코드입니다.</code> | 설명 주석: 사용자 취소도 정상 성공과 구분되는 종료 코드입니다. |
| [60](../주석코드/budget_app/decorators.py#L60) | <code>            status = 130</code> | 사용자 취소도 정상 성공과 구분되는 종료 코드입니다. |
| [61](../주석코드/budget_app/decorators.py#L61) | <code>            # 사용자 입력이 취소되었음을 알리고 다시 실행하는 방법을 안내합니다.</code> | 설명 주석: 사용자 입력이 취소되었음을 알리고 다시 실행하는 방법을 안내합니다. |
| [62](../주석코드/budget_app/decorators.py#L62) | <code>            print(&quot;[오류] 입력이 취소되었습니다.\n[힌트] 명령을 다시 실행해 입력을 완료하세요.&quot;,</code> | 사용자 입력이 취소되었음을 알리고 다시 실행하는 방법을 안내합니다. |
| [63](../주석코드/budget_app/decorators.py#L63) | <code>                  # 취소 안내 역시 표준 오류에 출력하도록 지정하고 print 호출을 닫습니다.</code> | 설명 주석: 취소 안내 역시 표준 오류에 출력하도록 지정하고 print 호출을 닫습니다. |
| [64](../주석코드/budget_app/decorators.py#L64) | <code>                  file=sys.stderr)</code> | 취소 안내 역시 표준 오류에 출력하도록 지정하고 print 호출을 닫습니다. |
| [65](../주석코드/budget_app/decorators.py#L65) | <code>        # 정상·예외 종료 여부와 관계없이 시간 로그 기록을 수행합니다.</code> | 설명 주석: 정상·예외 종료 여부와 관계없이 시간 로그 기록을 수행합니다. |
| [66](../주석코드/budget_app/decorators.py#L66) | <code>        finally:</code> | 정상·예외 종료 여부와 관계없이 시간 로그 기록을 수행합니다. |
| [67](../주석코드/budget_app/decorators.py#L67) | <code>            # finally이므로 성공·예상 오류·취소 모두 로그를 남깁니다. INFO는 --verbose일 때 보입니다.</code> | 설명 주석: finally이므로 성공·예상 오류·취소 모두 로그를 남깁니다. INFO는 --verbose일 때 보입니다. |
| [68](../주석코드/budget_app/decorators.py#L68) | <code>            logging.getLogger(&quot;budget_app&quot;).info(&quot;command=%s exit=%d elapsed=%.6fs&quot;,</code> | finally이므로 성공·예상 오류·취소 모두 로그를 남깁니다. INFO는 --verbose일 때 보입니다. |
| [69](../주석코드/budget_app/decorators.py#L69) | <code>                                                # 로그 형식의 자리표시에 함수 이름·종료 코드·타이머 차이를 차례대로 전달합니다.</code> | 설명 주석: 로그 형식의 자리표시에 함수 이름·종료 코드·타이머 차이를 차례대로 전달합니다. |
| [70](../주석코드/budget_app/decorators.py#L70) | <code>                                                function.__name__, status, time.perf_counter() - started)</code> | 로그 형식의 자리표시에 함수 이름·종료 코드·타이머 차이를 차례대로 전달합니다. |
| [71](../주석코드/budget_app/decorators.py#L71) | <code>        # 상위 __main__.py가 이 int를 프로세스 종료 코드로 사용합니다.</code> | 설명 주석: 상위 __main__.py가 이 int를 프로세스 종료 코드로 사용합니다. |
| [72](../주석코드/budget_app/decorators.py#L72) | <code>        return status</code> | 상위 __main__.py가 이 int를 프로세스 종료 코드로 사용합니다. |
| [73](../주석코드/budget_app/decorators.py#L73) | <code>    # 데코레이터 적용 결과로 원래 함수 대신 공통 처리가 포함된 함수를 돌려줍니다.</code> | 설명 주석: 데코레이터 적용 결과로 원래 함수 대신 공통 처리가 포함된 함수를 돌려줍니다. |
| [74](../주석코드/budget_app/decorators.py#L74) | <code>    return wrapped</code> | 데코레이터 적용 결과로 원래 함수 대신 공통 처리가 포함된 함수를 돌려줍니다. |
