# PlaywrightUtil

**Playwright 스크립트·config 파일** — UI 테스트 기본 수행에서 쓸 공통 함수 (사용자 명세). 기준 폴더 `/playwright` = `PathUtil.getPlaywrightDir()` (런처 폴더 아래 `playwright`).

| 메서드 | 설명 |
|---|---|
| `makePlaywrightScriptFile(strFileName, strScript, strSystemId)` | `/playwright/test/<systemId>/<파일 이름>`에 스크립트 저장 (폴더 없으면 만듦, UTF-8). 저장한 경로 반환. 이름에 `/` `\` `:` 이 있거나 `..`이면 ValueError (폴더 밖에 쓰지 않게) |
| `readScriptFile(strPath, strFileName)` | 스크립트 파일을 문자열로 읽어 반환 (`FileUtil.readFileToString`, 없으면 FileNotFoundError) |
| `existFile(strFilePath)` | 파일이 있는지 (`FileUtil.existFile`) |
| `checkPlaywrightConfig(strDomain, strCategory)` | `/playwright/playwright.config.ts`가 있으면 그대로, **없으면 다운로드 API**(`SystemApiClient.downloadFile(domain, "<분류>/playwright.config.ts")`)로 받아 저장. config 경로 반환. **분류(strCategory)는 사용자가 알려줄 예정** — 그때까지 부르는 쪽에서 넘김 |
| `hasSystemConfig(strSystemId)` | config 내용을 `readScriptFile`로 읽어 systemId가 있는지 (문자열 포함 여부) |
| `getTestDir(strSystemId) / getConfigPath()` | 스크립트 폴더 / config 경로 |
| `checkName(strName)` | 파일·폴더 이름 검사 |

**예정 (5번):** config에 systemId 정보가 없으면 **내용 추가** — 추가할 형식은 사용자가 알려줄 예정. 지금은 있는지 확인(`hasSystemConfig`)까지.

소스: [src/main/util/PlaywrightUtil.py](../../../src/main/util/PlaywrightUtil.py)
