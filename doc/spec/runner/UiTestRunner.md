# UiTestRunner

**UI 테스트 기본 수행 (STANDARD)**

작업마다 새 객체를 만들고 `initMembers()`로 멤버변수(서버에서 받은 테스트 정보, 동작 목록)를 초기화한다.

## 실행 순서 (`execute()`)

| 단계 | 내용 |
|---|---|
| 1 | TEST_STATUS = **WRK** — `ManageTestTaskList.startTask()`가 실행 전에 저장 |
| 2 | `getTestInfoData()`: TASK_ADR을 `parseParams`로 읽어(값 디코딩) `SystemApiClient.getTestInfoData(domain, rehearsalId, exeSeq, caseOrd, chordId)` → `POST {domain}/api/ext/retvUiTestRehearsalInfo`. 응답 문자열은 멤버변수 `m_strTestInfo`에 보관. rehearsalId가 없는 예전 주소(reqProdSeq 형식)는 요청하지 않음 |
| 3 | 받은 테스트 정보 파싱 — **응답 형식 정해지면 구현 예정** |
| 3-1 | `_createTestDtl()`: TEST_TASK_DTL 만들기·저장 (DTL_TYPE PLAYWRIGHT → 1건, [TaskDtlManager](../task/TaskDtlManager.md)) + 메인 화면 갱신. 추가 처리는 이 함수에 넣는다 |
| 4 | `_startTestDtl()`: 동작 상태 WRK. **임시:** 3초 기다린 뒤 CMP, 결과 "UI TEST(Playwright) 실행 기능 미구현" |
| 끝 | `_finishTestDtl()`: 동작 상태를 작업 상태로 (예외 ERR·N, 중지 STOP) |

서버 API 통신 실패(연결 안 됨, HTTP 오류)는 예외 → `ManageTestTaskList._runTask`에서 작업 ERR·N.

## 메서드

| 메서드 | 설명 |
|---|---|
| `run(oTask, oConfig, oStopEvent, oTaskManager) [static]` | 객체를 만들어 `execute()` |
| `initMembers()` | 멤버변수 초기화 |
| `execute()` | 위 순서 실행, 끝나면 `_finishTestDtl()` |
| `getTestInfoData()` | 2단계 — 서버에 테스트 수행 정보 요청, 응답 문자열 반환 |
| `_createTestDtl() / _startTestDtl() / _finishTestDtl(strState, strResult)` | 동작 만들기 / WRK / 끝 |

## 참고

구현 예정: 웹에서 TypeScript 소스를 받아 NODEJS_PATH의 Node.js와 PLAYWRIGHT_PATH의 Playwright로 실행, MINIMIZE_IND=Y면 headless, 캡처는 SAVE_PATH, 동작별 결과는 TEST_TASK_DTL에 기록.

소스: [src/main/runner/UiTestRunner.py](../../../src/main/runner/UiTestRunner.py)
