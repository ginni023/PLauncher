# UiTestRunner

**UI 테스트 기본 수행 (STANDARD)**

작업마다 새 객체를 만들고 `initMembers()`로 멤버변수(서버에서 받은 테스트 정보 문자열·keyValue map, 저장한 스크립트 경로, domain, DB 동작 목록, 화면용 동작 목록, 수행기록 `io.StringIO`, Playwright 프로세스)를 초기화한다.

## 실행 순서 (`execute()`)

| 단계 | 내용 |
|---|---|
| 1 | TEST_STATUS = **WRK** — `ManageTestTaskList.startTask()`가 실행 전에 저장 |
| 2 | `getTestInfoData()`: TASK_ADR을 `parseParams`로 읽어(값 디코딩) `SystemApiClient.getTestInfoData(domain, rehearsalId, exeSeq, caseOrd, chordId)` → `POST {domain}/api/ext/retvUiTestRehearsalInfo`. 응답 문자열은 멤버변수 `m_strTestInfo`에 보관. rehearsalId가 없는 예전 주소(reqProdSeq 형식)는 요청하지 않음 |
| 3 | `_applyTestInfo()`: 응답을 JSON 파싱(객체가 아니면 ValueError). `bcdChordBasDTO`(객체, 리스트면 첫 번째)의 `chord_Id`·`chord_Nm`·`chord_Sbst`·`chord_Type`을 작업의 CHORD_ID·CHORD_NM·CHORD_SBST·CHORD_TYPE에 (키가 없으면 기존 값 유지, `bcdChordBasDTO`가 없으면 경고 로그만). `keyValueListDTO`([KeyValueListDTO](../dto/KeyValueListDTO.md)`.fromMap`, 멤버변수 `m_oTestInfoList`, 값은 `_getTestInfoValue(key)`)의 `UI_SYSTEM` 값(시스템 아이디, 없으면 ValueError)은 RESOURCE에. `TestTaskDAO.updateTestTaskChord`로 DB 저장 + 화면 갱신 |
| 3 | `_saveScriptFile()`: `UI_SCRIPT` 값(없으면 ValueError). 먼저 `_loadSystemInfo()`로 로그인 여부를 정함 — **서버 응답 keyValue `loginYn`(크롤링과 같은 키, Y/N)** — Y면 로그인. **없으면 ValueError `서버에서 필수 파라미터가 전달되지 않았습니다 : loginYn`** → 작업 ERR, ERR_MSG에 그 문구. 로그인 필요면 `playwright/tests/<시스템>/`, **로그인 없음이면 `playwright/tests/no_auth/`**에 `<taskId>.spec.ts` 저장 (`PlaywrightUtil.getScriptDirName`) |
| 3 | 스크립트 파일이 없으면(rehearsalId 없는 예전 주소) ValueError |
| 3-1 | `_createTestDtl()`: TEST_TASK_DTL **1건** 만들기·저장 — ELM_ID = 스크립트 파일 이름 `<taskId>.spec.ts` ([TaskDtlManager](../task/TaskDtlManager.md)) |
| 3-1 | `_createDisplayDtl()`: 저장한 스크립트를 `readScriptFile`로 읽어 `PlaywrightUtil.getTestNames`로 `test('이름', …)` 목록을 뽑고, 테스트마다 **화면용** 동작(ACT_SBST = 테스트 이름, RDY)을 만들어 [TaskDtlDisplay](../task/TaskDtlDisplay.md)에 (DB에는 저장 안 함). 테스트가 없으면 화면엔 DB 1건 그대로 |
| 4 | `_startTestDtl()`: DB 동작 WRK, 화면용 첫 테스트 WRK |
| 4-1 | `_checkPlaywright()`: [PlaywrightInstaller](../engine/PlaywrightInstaller.md)`.checkPlaywright` (없으면 npm으로 `@playwright/test` 설치 + `playwright install chromium`) → `PlaywrightUtil.checkPlaywrightConfig(domain)` (없으면 리허설 서버에서 다운로드) → 로그인 필요할 때만 `addSystemConfig` (RESOURCE 시스템 project 없으면 추가). 로그인 없음은 config에 처음부터 있는 `No Auth Tests` project(`testMatch: /no_auth\/.*\.spec\.ts/`)를 씀 |
| 4-1 | `_checkLogin()`: **크롤링은 하지 않고 로그인 기능만** ([SystemSessionManager](SystemSessionManager.md)). 로그인 없음이면 아무것도 안 하고 바로 실행. 로그인 필요면: 시스템 정보가 없으면 세션 파일(`playwright/.auth/<시스템>.json`)이 있을 때만 진행(없으면 ValueError), 세션 파일이 있고 `sessionSaveDt + expMin`이 안 지났으면 건너뜀, 아니면 `_login()` |
| 4-1 | `_login(oComm)`: ALIAS_NM(시스템 URL)로 크롤링 엔진을 만들어 `login()` — 메인 화면 로그인 안내, 사용자가 [로그인 완료]. SAVED면 VALUE_DESC `sessionSaveDt` 저장, 실패면 RuntimeError(`로그인 실패 : …`). 중지면 감시 스레드가 `engine.cancel()` |
| 4-2 | `_runPlaywright()`: `node <PLAYWRIGHT_PATH>/node_modules/@playwright/test/cli.js test tests/<시스템 또는 no_auth>/<taskId>.spec.ts --project "<시스템> Tests 또는 No Auth Tests" --reporter=list` (MINIMIZE_IND가 Y가 아니면 `--headed`, `FORCE_COLOR=0`, 작업 폴더 `playwright/`). 출력 한 줄씩 수행기록(`m_oRunLog`, StringIO)에 쌓으면서 `PlaywrightUtil.parseResultLine`으로 `ok`/`x` 결과 줄을 잘라 화면용 동작에 성공(CMP·Y)/실패(ERR·N) 기록, 다음 테스트 WRK, 화면 갱신. 중지면 감시 스레드가 `taskkill /T /F`로 프로세스 트리 종료 |
| 4-3 | `_applyPlaywrightResult(nExitCode)`: 실패·결과 없음이 없고 exit 0이면 작업 CMP·Y. 아니면 작업 ERR·N(ERR_MSG `Playwright 테스트 실패 : 실패 n건, 결과 없음 n건 / 전체 n건 (exit n)`), DB 동작 ERROR_CLASS = `PLAYWRIGHT_TEST_FAIL`, ERROR_MSG = **수행기록 전체** |
| 끝 | `_finishTestDtl()`: DB 동작 ACT_RST_SBST = 화면용 동작 결과 JSON `[["테스트명","Y"],["테스트명","N"]]` (결과 없으면 `""`), 상태·결과 저장 → 화면용 목록 지움(이후 화면은 ACT_RST_SBST로 펼쳐 보여줌). 예외면 ERROR_CLASS = 예외 클래스 이름, ERROR_MSG = 메시지 + 수행기록 |
| 5 | `_sendResult()`: Playwright가 실행돼 결과가 나왔을 때만(중지·실행 전 오류는 안 보냄) `_finishTestDtl()` 다음에. **TASK_TYPE STANDARD만** `SystemApiClient.sendStandardRst(domain, RESOURCE, "STANDARD", 작업 결과(Y/N), ACT_RST_SBST, buildRehearsalDtlList())` → `POST {domain}/api/ext/updateUiTestRst` 본문 `rhsRehearsalDtlListDTO` 1줄(`rehearsal_Id`=REQ_PROD_SEQ, `exe_Seq`=EXE_CD, `case_Ord`=PREF_RANK, `chord_Id`=CHORD_ID, 빈 값은 빈 문자열) + keyValueDTO `SYSTEM_ID`, `TYPE`=`STANDARD`, `TEST_RESULT`(TEST_RESULT가 Y면 Y, 아니면 N), `RST_SBST`=`[["테스트명","Y"],…]` 문자열. 보내기 실패는 예외 → 작업 ERR |

서버 API 통신 실패(연결 안 됨, HTTP 오류)는 예외 → `ManageTestTaskList._runTask`에서 작업 ERR·N.

## 메서드

| 메서드 | 설명 |
|---|---|
| `run(oTask, oConfig, oStopEvent, oTaskManager) [static]` | 객체를 만들어 `execute()` |
| `initMembers()` | 멤버변수 초기화 |
| `execute()` | 위 순서 실행, 끝나면 `_finishTestDtl()` |
| `getTestInfoData()` | 2단계 — 서버에 테스트 수행 정보 요청, 응답 문자열 반환 |
| `_applyTestInfo()` | 3단계 — chord 정보·RESOURCE 저장 |
| `getChordBas(oData) [static]` | 응답의 `bcdChordBasDTO` 객체 (리스트면 첫 번째, 없으면 None) |
| `_saveScriptFile()` | 3단계 — `UI_SCRIPT`를 spec.ts 파일로 저장 |
| `_createTestDtl() / _startTestDtl() / _finishTestDtl(strState, strResult)` | 동작 만들기 / WRK / 끝 |
| `_createDisplayDtl()` | 스크립트의 테스트 이름으로 화면용 동작 목록 |
| `_checkPlaywright()` | Playwright·config·시스템 project 확인 |
| `_loadSystemInfo()` | 시스템 정보 조회, 로그인 여부(서버 `loginYn` 필수) |
| `_checkLogin() / _login(oComm) / _watchLoginCancel(oEngine, oLoginDoneEvent)` | 로그인 확인 / 로그인 / 로그인 중지 감시 |
| `_buildCommand() / _runPlaywright()` | 실행 명령 / 실행·출력 읽기, exit code 반환 |
| `_watchCancel() / _killProcess()` | 중지 감시 / 프로세스 트리 종료 |
| `_applyResultLine(strLine) / _findDisplayDtl(strName) / _markNextWorking()` | 결과 줄 반영 / 이름으로 화면용 동작 찾기(안 끝난 것 먼저, retry면 마지막) / 다음 RDY를 WRK |
| `buildResultJson()` | `[[테스트명, 결과], …]` JSON 문자열 |
| `_applyPlaywrightResult(nExitCode) / _setDtlError(strErrorClass, strErrorMsg)` | 작업 결과 / DB 동작 오류 기록 |
| `_sendResult()` | 5단계 — 결과 보내기 (STANDARD만) |
| `buildRehearsalDtlList()` | 작업의 REQ_PROD_SEQ(rehearsal_Id)·EXE_CD(exe_Seq)·PREF_RANK(case_Ord)·CHORD_ID(chord_Id)로 `RhsRehearsalDtlListDTO`(1줄)를 만들어 돌려줌 |

## 참고

- **저장과 화면이 다르다 (playwright만):** DB에는 동작 1건(ELM_ID = 스크립트 파일, ACT_RST_SBST = 테스트별 결과 JSON), 화면에는 스크립트의 테스트 하나하나가 한 줄씩.
- Node.js는 `NODEJS_PATH\node.exe`, 없으면 PATH의 node.
- 캡처(SAVE_PATH)는 아직 안 함.

소스: [src/main/runner/UiTestRunner.py](../../../src/main/runner/UiTestRunner.py)
