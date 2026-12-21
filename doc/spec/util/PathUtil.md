# PathUtil

**경로**

기준 폴더: exe 실행이면 exe가 있는 폴더, 소스 실행이면 소스 폴더.

## 메서드

| 메서드 | 설명 |
|---|---|
| `getAppDir()` | 기준 폴더 |
| `getDbDir()` | `<기준>/resource/db` |
| `getLogDir()` | `<기준>/log` |
| `getPlaywrightDir()` | `<기준>/playwright` (Playwright 스크립트·config 폴더) |

소스: [src/main/util/PathUtil.py](../../../src/main/util/PathUtil.py)
