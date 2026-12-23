# CrawlingRunner

**크롤링 실행 (CRAWLING · VALIDATION)**

크롤링은 `lib/`의 whl로 설치한 **`crawling` 패키지의 `CrawlerEngine`**(login · crawl · cancel)을 그대로 쓴다. 런처는 엔진을 만들지 않고, 서버 정보 받기 → 로그인 → 크롤링 → 결과 처리 순서만 관리한다.

작업마다 새 객체를 만들고 `initMembers()`로 멤버변수(서버 정보 map, 엔진, 종료 신호)를 초기화한다 — 업무가 바뀌면 이전 정보가 남지 않는다.

## 실행 순서 (`execute()`)

| 단계 | 내용 |
|---|---|
| 1 | TEST_STATUS = **WRK** — `ManageTestTaskList.startTask()`가 실행 전에 저장 |
| 1-1 | `_updateTaskChord()`: CHORD_NM = systemId + `" 추출"` → `TestTaskDAO.updateTestTaskChord`로 DB 저장 + 화면 갱신 (작업 목록 테스트명) |
| 2-0 | `_loadSystemInfo()`: TEST_COMM_LIST를 systemId(`PL_UI_SYSTEM_INFO` + systemId)로 **한 번만** 조회해 그 줄을 멤버변수 `m_oSystemInfo`(TestCommDTO)에 보관. **없을 때만** 시스템 줄 생성 (`insertTestComm`, META_KEY·UPR_DIV_KEY·등록일만) 후 그 객체를 보관. 이후 3·4단계는 DB를 다시 조회하지 않고 `m_oSystemInfo`의 값을 고쳐서 업데이트 |
| 2 | `SystemApiClient.getServerData(domain, systemId, TASK_TYPE)` — domain은 TASK_ADR의 `domain`, systemId는 CHORD_ID |
| 3 | 응답 문자열을 `_parseServerData()`로 JSON 파싱(객체가 아니면 ValueError) → [KeyValueListDTO](../dto/KeyValueListDTO.md)`.fromMap(...).toValueMap()`으로 `keyValueListDTO.keyValueDTO`의 `[{key, value}]`를 map `{key: value 문자열}`로 만듦 (null → 빈 문자열, 없으면 빈 map) → `oTaskManager.setServerData(map)`으로 [ManageTestTaskList](../task/ManageTestTaskList.md) 멤버변수에 저장 → `_applyServerData()`: 작업 객체에 CHORD_SBST = `systemUrl` (CHORD_NM은 1-1단계 값 유지) (`systemUrl` 없으면 ValueError) → `_saveServerData()`: 이미 저장된 시스템 줄(`PL_UI_SYSTEM_INFO` + systemId)을 **업데이트만** (`updateTestCommServerData`: DIS_NM = systemNm, ALIAS_NM = systemUrl, META_VALUE = `loginYn` Y면 `loginYn:Y,expMin:<저장된 expMin, 없으면 20>` 아니면 `loginYn:N,expMin:0`, 수정일 — VALUE_DESC는 그대로), 줄이 없으면 경고 로그만. 이후 값은 `_getServerValue()` → `oTaskManager.getServerValue()`로 꺼냄 |
| 3-1 | `_createTestDtl()`: [TaskDtlManager](../task/TaskDtlManager.md)`.createTaskDtls(작업)`으로 TEST_TASK_DTL을 만들어 저장하고 멤버변수 `m_lstTestDtl`(TestTaskDtlDTO 목록)에 보관. DTL_TYPE이 PLAYWRIGHT면 1건만, ACT_TYPE `crawling`, ACT_SBST `<systemId> 시스템 추출`, ACT_STATE RDY (**확정**). 저장 후 메인 화면 갱신. 추가 처리는 이 함수에 넣는다 |
| 4-0 | `_startTestDtl()`: `m_lstTestDtl`의 ACT_STATE = **WRK** (작업중 — 메인 화면에서 파랑·굵게) |
| 4 | `loginYn`에 따라 로그인 여부 결정. 엔진 설정은 런처 폴더의 `crawler.properties` |
| 4-1 | `loginYn` ≠ Y: 로그인 프로세스를 아예 하지 않음. TEST_COMM_LIST에 시스템 정보 저장 (META_VALUE `loginYn:N,expMin:0`, VALUE_DESC 없음) |
| 4-2 | `loginYn` = Y: 먼저 `_isSessionValid()` — `m_oSystemInfo`의 VALUE_DESC `sessionSaveDt`가 비었거나 형식이 잘못됐으면 로그인, `sessionSaveDt + expMin(분) > 현재 시각`이면 세션 유효 → **로그인 생략**(저장된 세션 json으로 크롤링), 아니면(만료) 로그인. 로그인: `CrawlerEngine.login()` 실행 + 런처에 [로그인 안내](../ui/dialog/LoginGuideDialog.md) 창. [확인]을 누르면 로그인 완료 신호. 세션(json) 저장(`LoginResult.SAVED`)되면 시스템 정보 저장 (META_VALUE `loginYn:Y,expMin:<저장된 값, 없으면 20>`, VALUE_DESC `sessionSaveDt:YYYY-MM-DD HH:MM:SS`) |
| 5-1 | `_clearResults()`: 크롤링 전에 이 시스템의 결과 폴더(`outputDir/<systemId>` — states·screenshots·inputs.json·crawl.log 등)를 **통째로 지움** — `CrawlerEngine.clear_results(systemUrl, systemId, KEEP_INPUTS=False)`. 엔진 기본은 지난 결과에 이어서 하기라 지우지 않으면 예전 화면(예: 로그인 전 시작 화면)이 그대로 남아 결과로 나감 |
| 5 | `CrawlerEngine.crawl(systemUrl, 로그인 여부, system_name=systemId)` |
| 6 | 결과 보내기 — json: [CrawlingResultSender](CrawlingResultSender.md)`.sendJsonResult(domain, systemId, TASK_TYPE, outputDir, API 최대 용량)` (용량을 넘으면 나눠서 여러 번) → 스크린샷: `.sendScreenshots(domain, user="", systemId, outputDir, API 최대 용량)` (`uploadMultiFiles`, 같은 규칙으로 나눠서) → 완료 알림: `SystemApiClient.sendRstDone(domain, systemId, TASK_TYPE, CMP)` (`/api/ext/updateCrawlingDone`, keyValueDTO `SYSTEM_ID`·`TYPE`·`STATE`) |
| 7 | TEST_RESULT = **Y**, TEST_STATUS = **CMP** |
| 끝 | `_finishTestDtl(상태, 결과)`: `m_lstTestDtl`의 ACT_STATE·ACT_RESULT를 작업 결과로 업데이트 — 성공 CMP·Y(성공), 실패·예외 ERR·N(실패), 중지 STOP. 메인 화면 갱신 |
| 8 | `startTask()` — 성공·실패와 상관없이 `ManageTestTaskList._finishTask`가 다음 업무로 넘어간다 |

**로그인·세션 공용 처리:** 시스템 정보 조회, 엔진 설정(세션 폴더 `playwright/.auth`), 세션 유효 판단, 로그인, 세션 저장은 [SystemSessionManager](SystemSessionManager.md)에 있다 (UI 테스트도 같이 씀). `_isSessionValid()`·`_login()`·`_saveSystemInfo()`·`_buildMetaValue()`는 그 함수를 부른다.

**시스템 정보 저장 (TEST_COMM_LIST)** — META_KEY = systemId, UPR_DIV_KEY = `PL_UI_SYSTEM_INFO`, DIS_NM = systemNm, ALIAS_NM = systemUrl. **1줄 = 1시스템.** 처음 systemId로 조회했을 때(2-0단계) 줄이 없을 때만 생성하고, 그 뒤로는 **업데이트만** 한다. 3단계 `_saveServerData()`(DIS_NM·ALIAS_NM·META_VALUE, `updateTestCommServerData`)와 4단계 `_saveSystemInfo()`(META_VALUE·VALUE_DESC 포함 전체, `updateTestComm`) 모두 수정일만 기록한다. 줄이 없으면 경고 로그만 남기고 계속 진행.

**expMin (세션 유지 분)** — `_buildMetaValue(bLoginRequired)`: loginYn Y면 `m_oSystemInfo`(처음 조회한 줄)의 META_VALUE에서 `expMin` 값을 그대로 쓴다 (예: `loginYn:Y,expMin:40` → 40). 저장된 값이 없거나 양의 정수가 아니면(0 포함) 기본값 **20**. loginYn N이면 저장된 expMin과 상관없이 `loginYn:N,expMin:0` (**확정** — N이면 expMin은 0으로 바꿈). 3단계·4단계 모두 이 규칙.

**서버 응답(JSON 객체) 키** — 서버 API가 아직 없어 런처에서 먼저 정한 이름: `systemNm`(시스템 이름), `systemUrl`(시스템 URL, 필수), `loginYn`(Y/N). 그 외 키도 map에 그대로 담는다.

## 결과

| 경우 | TEST_RESULT | TEST_STATUS | ERR_MSG |
|---|---|---|---|
| 끝까지 성공 | Y | CMP | — |
| **서버 API 통신 실패** (연결 안 됨, HTTP 오류, JSON 아님 — 서버 정보 받기·결과 보내기 모두) · 응답에 `systemUrl` 없음 · 그 밖의 예외 | N | **ERR** | 예외 메시지 (`ManageTestTaskList._runTask` 경계에서 처리) |
| 로그인 실패 (SAVED가 아님) | N | ERR | `로그인 실패 : <LoginResult> <엔진 오류>` |
| 크롤링 실패 (COMPLETED · MAX_STATES가 아님) | N | ERR | `크롤링 실패 : <Status> <메시지>` |
| 중지 (작업 중지 · 런처 종료) | — | STOP | — |

## 메서드

| 메서드 | 설명 |
|---|---|
| `run(oTask, oConfig, oStopEvent, oTaskManager) [static]` | 객체를 만들어 `execute()` |
| `initMembers()` | 멤버변수 초기화 |
| `execute()` | 위 순서 실행. 끝나면 중지 감시 스레드를 끝내고 `_finishTestDtl()` |
| `_updateTaskChord()` | 1-1단계 — CHORD_NM = systemId + " 추출" 저장 |
| `_createTestDtl()` | 3-1단계 — TEST_TASK_DTL 만들기·저장, `m_lstTestDtl`에 보관 |
| `_startTestDtl()` | 4번 시작 — 동작 ACT_STATE WRK |
| `_finishTestDtl(strState, strResult)` | `m_lstTestDtl`을 끝난 상태·결과로 업데이트 |

## 참고

- **경로:** 로그인 세션 폴더는 crawler.properties `authDir`과 상관없이 **`playwright/.auth`** (`PlaywrightUtil.getAuthDir()`, UI 테스트 config의 `storageState: '.auth/<시스템>.json'`과 같은 곳). `outputDir`(결과)가 상대 경로면 런처 폴더 기준으로 바꾼다 (웹에서 실행돼 작업 폴더가 달라도 같은 곳). 세션 파일은 `playwright/.auth/{systemId}.json`, 결과는 `outputDir/{systemId}/`
- **중지:** 감시 스레드(`CrawlingCancelWatcher`)가 0.5초마다 중지 신호를 보고 `CrawlerEngine.cancel()`을 부른다
- 크롤링 엔진은 프로세스 전체에서 한 번에 하나만 돈다 (런처도 작업을 하나씩만 실행)

소스: [src/main/runner/CrawlingRunner.py](../../../src/main/runner/CrawlingRunner.py)
