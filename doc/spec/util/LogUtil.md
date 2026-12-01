# LogUtil

**로그 설정**

`<기준>/log/ktopia.log`, UTF-8, 5MB × 5개 순환, INFO 이상. 각 클래스는 `LOGGER = logging.getLogger(__name__)`. 로그는 **파일과 콘솔(stderr)** 둘 다에 찍힌다 (exe처럼 콘솔이 없으면 파일만). 처리 안 된 예외(메인·스레드)도 로그로 남긴다.

**파일 전용 로거:** 너무 긴 내용(예: API 요청 본문)은 `LogUtil.getFileOnlyLogger(__name__)`로 받은 로거에 찍으면 콘솔에는 안 나오고 파일에만 남는다 (`fileOnly.*` — 루트로 전달하지 않고 같은 파일 핸들러만 사용).

## 메서드

| 메서드 | 설명 |
|---|---|
| `setup()` | 한 번만 설정 |
| `getFileOnlyLogger(strName) [static]` | 파일에만 찍는 로거 (`fileOnly.<strName>`) |

소스: [src/main/util/LogUtil.py](../../../src/main/util/LogUtil.py)
