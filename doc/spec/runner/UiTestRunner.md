# UiTestRunner

**UI TEST(Playwright) 실행**

**현재 임시 구현.** 시작하면 `createTestDtl()`로 TEST_TASK_DTL을 만들고(DTL_TYPE PLAYWRIGHT → 1건, [TaskDtlManager](../task/TaskDtlManager.md)), 동작 상태 WRK(메인 화면 갱신), 3초 기다린 뒤 CMP, 결과 "UI TEST(Playwright) 실행 기능 미구현". 동작(DTL) 상태도 CMP로 (중지면 STOP).

기본 업무의 3·4번 사이(업무 정보 파싱 후, 실행 전)에 들어갈 DTL 만들기는 지금 임시 실행기의 시작 부분에서 부른다 — UI TEST를 구현할 때 3번 다음으로 옮긴다.

## 메서드

| 메서드 | 설명 |
|---|---|
| `createTestDtl(oTask) [static]` | TEST_TASK_DTL 만들기·저장 (TaskDtlManager), 목록 반환. 추가 처리는 이 함수에 넣는다 |
| `run(oTask, oConfig, oStopEvent, oTaskManager)` | 중지 신호가 오면 상태를 바꾸지 않고 돌아간다 (관리자가 STOP 처리) |

## 참고

구현 예정: 웹에서 TypeScript 소스를 받아 NODEJS_PATH의 Node.js와 PLAYWRIGHT_PATH의 Playwright로 실행, MINIMIZE_IND=Y면 headless, 캡처는 SAVE_PATH, 동작별 결과는 TEST_TASK_DTL에 기록.

소스: [src/main/runner/UiTestRunner.py](../../../src/main/runner/UiTestRunner.py)
