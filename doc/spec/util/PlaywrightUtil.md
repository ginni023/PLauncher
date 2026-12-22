# PlaywrightUtil

**Playwright 스크립트·config 파일** — UI 테스트 기본 수행에서 쓸 공통 함수 (사용자 명세). 기준 폴더 `/playwright` = `PathUtil.getPlaywrightDir()` (런처 폴더 아래 `playwright`).

| 메서드 | 설명 |
|---|---|
| `makePlaywrightScriptFile(strFileName, strScript, strSystemId)` | `/playwright/tests/<systemId>/<파일 이름>` (`TEST_DIR_NAME = "tests"` — config `testDir: './tests'`와 맞춤)에 스크립트 저장 (폴더 없으면 만듦, UTF-8). 저장한 경로 반환. 이름에 `/` `\` `:` 이 있거나 `..`이면 ValueError (폴더 밖에 쓰지 않게) |
| `readScriptFile(strPath, strFileName)` | 스크립트 파일을 문자열로 읽어 반환 (`FileUtil.readFileToString`, 없으면 FileNotFoundError) |
| `existFile(strFilePath)` | 파일이 있는지 (`FileUtil.existFile`) |
| `checkPlaywrightConfig(strDomain)` | `/playwright/playwright.config.ts`가 있으면 그대로, **없으면 다운로드 API**(`SystemApiClient.downloadFile(domain, "/playwright", "playwright.config.ts")` → `/api/ext/downloadLibFile?path=%2Fplaywright&name=playwright.config.ts`, **확정**)로 받아 `/playwright/playwright.config.ts`에 저장. config 경로 반환 |
| `hasSystemConfig(strSystemId)` | config 내용을 `readScriptFile`로 읽어 그 시스템 project(`name: '<systemId> Tests'`)가 있는지 — 이름 전체로 비교해 `UI_SYSTEM`이 `UI_SYSTEM_1`에 걸리지 않음 |
| `addSystemConfig(oComm)` | **5번:** `hasSystemConfig`로 확인 후 없으면 `editPlaywrightConfigScript`로 넣어 config 저장 (원래 줄바꿈 CRLF 유지). 추가했으면 True, 이미 있거나 표시가 없으면 False |
| `editPlaywrightConfigScript(strScriptContent, oComm)` | config 문자열에 `//${SYSTEM_CONFIG}`가 있으면 **그 줄 바로 위에** 시스템 project 블록을 넣은 문자열 반환 (사용자 명세). systemId = `oComm`(TestCommDTO)의 META_KEY. 들여쓰기는 표시 줄과 같게, 표시는 남겨 다음 시스템도 추가 가능. 표시가 없으면 그대로 반환(경고 로그) |
| `getProjectName(strSystemId)` | project 이름 `<systemId> Tests` (실행 `--project`) |
| `getScriptFileName(strTaskId)` | `<taskId>.spec.ts` |
| `getScriptDirName(strSystemId, bLoginRequired)` | 스크립트 폴더 이름: 로그인 필요면 systemId, 아니면 `no_auth` |
| `getRunProjectName(strSystemId, bLoginRequired)` | 실행 project: 로그인 필요면 `<systemId> Tests`, 아니면 `No Auth Tests` |
| `getTestNames(strScript)` | 스크립트에서 줄 앞의 `test('이름', …)` / `test.only(…)`의 이름 목록 (`'` `"` `` ` `` 따옴표, `\x` 이스케이프 풀기. `test.describe`·`test.step`은 제외) |
| `parseResultLine(strLine)` | list reporter 결과 줄 `  ok 1 [프로젝트] › 파일:줄:칸 › (describe ›) 테스트명 (120ms)` → `(테스트명, 성공여부)`. `ok`/`✓` 성공, `x`/`✘` 실패, `(retry #n)`·시간 꼬리 제거. 결과 줄이 아니면 None |
| `getSystemConfigName(strSystemId) / isCrLfFile(strFilePath)` | `'<systemId> Tests'` / 파일 줄바꿈이 CRLF인지 |
| `getTestDir(strSystemId) / getConfigPath()` | 스크립트 폴더 / config 경로 |
| `getAuthDir()` | 로그인 세션 폴더 `playwright/.auth` — 크롤링이 `<systemId>.json` 저장, config `storageState`가 읽음 |
| `checkName(strName)` | 파일·폴더 이름 검사 |

**추가되는 블록** (systemId = `UI_SYSTEM_1`):
```ts
        {
            name: 'UI_SYSTEM_1 Tests',
            use: {
                ...devices['Desktop Chrome'],
                storageState: '.auth/UI_SYSTEM_1.json',
            },
            testMatch: /UI_SYSTEM_1\/.*\.spec\.ts/,
        },
        //${SYSTEM_CONFIG}
```

소스: [src/main/util/PlaywrightUtil.py](../../../src/main/util/PlaywrightUtil.py)
