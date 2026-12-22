# SystemApiClient

**서버 API**

웹이 보낸 `domain`(또는 설정의 RESERVATION_SYSTEM) 서버와 통신한다. **통신만 하고 응답은 해석하지 않는다** — 응답 본문 문자열을 그대로 돌려주고, 해석(JSON 파싱)·저장은 API를 부른 쪽에서 한다. 실패(연결 안 됨, HTTP 오류)는 예외로 올린다 → 작업이면 `ManageTestTaskList._runTask`에서 결과 N, 상태 ERR.

## API 주소 목록

| 상수 | 주소 | 메서드 | 용도 |
|---|---|---|---|
| `SERVER_DATA_PATH` | `POST /api/ext/retvUiTestInfo` | `getServerData` | 크롤링 시스템 정보 |
| `TEST_INFO_PATH` | `POST /api/ext/retvUiTestRehearsalInfo` | `getTestInfoData` | UI 테스트 수행 정보 |
| `PING_PATH` | `POST /api/ext/ping` | `ping` / `authenticate` | 설정 [인증] |
| `DOWNLOAD_PATH` | `GET /api/ext/downloadLibFile?path=…&name=…` | `downloadFile` | playwright.config.ts 다운로드 |
| `SEND_CRAWLING_RSLT_PATH` | `POST /api/ext/updateCrawlingData` | `sendCrawlingRslt` | 크롤링 결과 json |
| `UPLOAD_SCREENSHOTS_PATH` | `POST /api/ext/uploadCrawlingScreenShots` | `uploadMultiFiles` | 크롤링 스크린샷 |
| `SEND_RST_DONE_PATH` | `POST /api/ext/updateCrawlingDone` (2026-12-22 변경, 이전 `/api/ext/updateRstDataByLauncher`) | `sendRstDone` | 크롤링 완료 알림 |
| `SEND_STANDARD_RST_PATH` | `POST /api/ext/updateUiTestRst` (2026-12-22 확정) | `sendStandardRst` | UI 테스트(STANDARD) 결과 |

## 메서드

| 메서드 | 설명 |
|---|---|
| `setAuthToken(strToken) [static]` | 요청에 쓸 토큰 (앞뒤 공백 제거). 런처 시작·설정 적용 때 설정의 API_TOKEN으로 호출 |
| `hasAuthToken()` | 토큰이 있는지 |
| `getServerData(strDomain, strSystemId, strType)` | 업무 정보 요청. `POST {domain}/api/ext/retvUiTestInfo`, 본문은 key-value 형식으로 `systemId`, `TYPE` (TYPE = TASK_TYPE, 예 `CRAWLING` — 서버가 타입별로 다른 정보를 보낼 수 있게). 응답 본문 문자열을 그대로 돌려준다 (해석은 [CrawlingRunner](../runner/CrawlingRunner.md)) |
| `buildKeyValueRequest(lstKeyValues)` | `(key, value)` 목록을 서버 요청 본문 형식 `{"keyValueListDTO": {"keyValueDTO": [{"key": …, "value": …}, …]}}`으로 만든다 (순서 유지) |
| `buildUrl(strDomain, strPath)` | domain 끝의 `/`를 떼고 경로를 붙인다. domain이 없으면 ValueError |
| `addCommonHeaders(oRequest)` | 공통 헤더 추가: `User-Agent: Launcher` + `addAuthHeader()`. 토큰 헤더를 넣었는지 돌려줌. **모든 서버 API 요청은 이 메서드를 거친다** |
| `addAuthHeader(oRequest)` | 토큰이 있으면 `Authorization: Bearer <토큰>` 헤더 추가, 추가했는지 돌려줌 |
| `getTestInfoData(strDomain, strRehearsalId, strExeSeq, strCaseOrd, strChordId)` | UI 테스트 수행 정보 요청. `POST {domain}/api/ext/retvUiTestRehearsalInfo` (`TEST_INFO_PATH`), 본문 `{"rhsRehearsalDtlListDTO":{"rhsRehearsalDtlDTO":[{"rehearsal_Id", "exe_Seq", "case_Ord", "chord_Id"}]}}` (값은 디코딩된 문자열, 사용자 명세), 제한 시간 10초. 응답 문자열 반환 |
| `downloadFile(strDomain, strPath, strName)` | 파일 다운로드. `GET {domain}/api/ext/downloadLibFile?path=<폴더>&name=<파일 이름>` (`DOWNLOAD_PATH`, 값은 모두 URL 인코딩 — `/`도 `%2F`. 예: `?path=%2Fplaywright&name=playwright.config.ts`) + 공통 헤더, 제한 시간 120초. 받은 바이트 반환 (저장은 부르는 쪽) |
| `sendCrawlingRslt(strDomain, lstKeyValues)` | 크롤링 결과(json) 보내기. `POST {domain}/api/ext/updateCrawlingData` (`SEND_CRAWLING_RSLT_PATH`), 본문 `{"keyValueListDTO":{"keyValueDTO":[{key, value}...]}}`, 제한 시간 120초. 응답 문자열 반환 |
| `sendRstDone(strDomain, strSystemId, strType, strState)` | 결과 다 보냈다고 알리기. `POST {domain}/api/ext/updateCrawlingDone` (`SEND_RST_DONE_PATH`), 본문 keyValueDTO `systemId`, `Type`, `State` (예: `S1`, `CRAWLING`, `CMP` — 키 이름은 사용자 명세 그대로), 제한 시간 10초. 응답 문자열 반환 |
| `sendStandardRst(strDomain, strSystemId, strType, strState, strRstSbst, strTestInfo)` | UI 테스트(STANDARD) 결과 보내기. `POST {domain}/api/ext/updateUiTestRst` (`SEND_STANDARD_RST_PATH`, 빈 값이면 경고 로그만 남기고 안 보냄). 본문 keyValueDTO `systemId`, `Type`, `State`, `rstSbst`(ACT_RST_SBST JSON 문자열), `TEST_INFO`(`"req_prod_seq,exe_cd,pref_rank,chord_id"`) |
| `uploadMultiFiles(lstFiles, strDomain, strUser, strSystemId, strFirstYn)` | 스크린샷 파일 업로드. `POST {domain}/api/ext/uploadCrawlingScreenShots` (`UPLOAD_SCREENSHOTS_PATH`), `multipart/form-data`(필드 `files`, filename은 파일 이름만), 헤더 `X-SystemId` = systemId, `X-Token` = API 토큰, `X-User-Agent` = `Launcher`, `X-First-Yn` = 첫 전송 여부(Y/N) + 공통 헤더. multipart 본문은 파일만 담으므로 systemId 같은 값은 `X-` 헤더로 보낸다 (json API는 본문 keyValueDTO에 담음). `strUser`는 아직 보내지 않음. 제한 시간 120초. 로그에는 파일 이름·바이트 수만. 응답 문자열 반환 |
| `buildMultipartBody(lstFiles, strBoundary)` | multipart 본문 바이트 만들기 (Content-Type은 확장자로, 모르면 `application/octet-stream`) |
| `sendRequest(oRequest, strUrl, nTimeoutSeconds)` | 요청 보내기·응답 읽기 공통 (HTTP 오류는 ERROR 로그 후 다시 던짐) |
| `postJson(strUrl, mapRequest, nTimeoutSeconds=10)` | JSON POST (UTF-8, 기본 제한 시간 10초). 요청 로그: 콘솔·파일에 `api request : 주소 바이트 수 (token True/False)` 한 줄, **본문 전체는 파일(log/ktopia.log)에만** (`FILE_LOGGER` = `LogUtil.getFileOnlyLogger`, `api request body : ...`). 응답·HTTP 오류는 콘솔·파일 모두. `addCommonHeaders()`로 공통 헤더 추가. HTTP 오류는 주소·상태코드·응답 본문을 ERROR로 남기고 다시 던짐. |
| `fetchLatestVersion(strDomain, strCurrentVersion)` | 최신 런처 버전 (init 1단계). **임시:** 받은 현재 버전을 그대로 돌려줌 |
| `fetchReservations(strDomain)` | 예약 작업 목록. **임시:** 빈 리스트 |
| `authenticate(strDomain, strToken)` | API 토큰 인증 결과 (설정 창 [인증], domain = 시스템 도메인 RESERVATION_SYSTEM). `ping()`이 HTTP 2xx로 응답하면 True, HTTP 오류(401 등)·연결 실패·도메인 없음·토큰 빈 값이면 False (경고 로그). 로그에 토큰 값은 남기지 않음 |
| `ping(strDomain, strToken)` | `POST {domain}/api/ext/ping` (`PING_PATH`), 본문 빈 keyValueListDTO `{"keyValueListDTO":{"keyValueDTO":[]}}` (`application/json`, **확정** — 본문이 없으면 서버 오류), 헤더 `User-Agent: Launcher` + `Authorization: Bearer <strToken>` — **인자로 받은 토큰**(설정 창에서 아직 적용 전인 값)으로 보냄, 제한 시간 10초. 응답 문자열 반환, 실패면 예외 |

## 참고

- **요청 본문 형식 (확정):** 런처 → 서버 API는 모두 JSON, `buildKeyValueRequest()` 형식으로 보낸다
  ```json
  {"keyValueListDTO": {"keyValueDTO": [{"key": "systemId", "value": "<systemId>"}, {"key": "TYPE", "value": "CRAWLING"}]}}
  ```

- **API 인증:** 설정(config.properties)의 `API_TOKEN`을 `Authorization: Bearer <토큰>`으로 모든 서버 API 요청에 넣는다. 토큰이 비어 있으면 헤더를 넣지 않는다. 새 API(파일 업로드 등)도 요청을 만든 뒤 `addCommonHeaders()`를 호출한다
- **User-Agent:** 모든 서버 API 요청에 `User-Agent: Launcher`
- `authenticate`는 설정 창에서 아직 적용 전인 토큰(`strToken` 인자)으로 보낸다 (저장된 토큰이 아님)

- 서버 API는 아직 서버에 없다. 경로 `/api/ext/retvUiTestInfo`와 요청·응답 키는 런처에서 먼저 정한 것 — 서버가 만들어지면 맞춘다
- 결과 json `sendCrawlingRslt`, 스크린샷 `uploadMultiFiles` 모두 구현됨, 다 보낸 뒤 완료 알림 `sendRstDone` ([CrawlingResultSender](../runner/CrawlingResultSender.md), [CrawlingRunner](../runner/CrawlingRunner.md) 6단계)
- UI 테스트(STANDARD) 결과는 `sendStandardRst` ([UiTestRunner](../runner/UiTestRunner.md) 5단계)

소스: [src/main/engine/SystemApiClient.py](../../../src/main/engine/SystemApiClient.py)
