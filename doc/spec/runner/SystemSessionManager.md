# SystemSessionManager

**시스템 로그인·세션** — [CrawlingRunner](CrawlingRunner.md)와 [UiTestRunner](UiTestRunner.md)가 같이 쓴다. UI 테스트는 크롤링은 하지 않고 로그인만 쓴다.

| 메서드 | 설명 |
|---|---|
| `selectSystemInfo(strSystemId)` | TEST_COMM_LIST `PL_UI_SYSTEM_INFO` + systemId 줄 (없으면 None) |
| `loadCrawlerConfig(strStartUrl) / createEngine(strStartUrl)` | 런처 폴더 `crawler.properties`를 읽고 세션 폴더 `playwright/.auth`(고정), 결과 폴더(상대 경로면 런처 폴더 기준), 시작 URL 설정 / 그 설정으로 CrawlerEngine |
| `getSessionPath(strSystemId)` | `playwright/.auth/<systemId>.json` |
| `isLoginRequired(oComm)` | META_VALUE `loginYn`이 Y인지 |
| `getExpMinutes(oComm) / buildLoginMetaValue(oComm)` | META_VALUE `expMin` (양의 정수 아니면 20) / `loginYn:Y,expMin:<분>` |
| `isSessionValid(oComm)` | VALUE_DESC `sessionSaveDt` + expMin이 지금보다 뒤인지 (없거나 형식 오류면 False) |
| `login(oEngine, strUrl, oTask, oTaskManager, strSystemId)` | 메인 화면 로그인 안내(`requestLogin`) → `engine.login()` → `finishLogin`, LoginResult 반환 |
| `isLoginSaved(oLoginResult)` | SAVED인지 |
| `saveSession(oComm, strMetaValue) / saveSystemInfo(oComm, strMetaValue, strValueDesc)` | VALUE_DESC `sessionSaveDt:<지금>`으로 저장 / META_VALUE·VALUE_DESC·수정일 UPDATE (줄 없으면 경고 로그) |
| `toAppPath(strPath)` | 상대 경로를 런처 폴더 기준 절대 경로로 |

소스: [src/main/runner/SystemSessionManager.py](../../../src/main/runner/SystemSessionManager.py)
