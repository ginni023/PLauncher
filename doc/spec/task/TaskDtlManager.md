# TaskDtlManager

**작업 동작(TEST_TASK_DTL) 만들기·저장** — 기본 업무(UiTestRunner)와 추출 업무(CrawlingRunner)가 3번(업무 정보 파싱)과 4번 사이에 부른다.

| 메서드 | 설명 |
|---|---|
| `createTaskDtls(oTask) [static]` | TestTaskDtlDTO 목록을 만들어 저장하고 반환. **DTL_TYPE = PLAYWRIGHT면 1건만 add** (**확정**). 그 밖의 DTL_TYPE은 아직 0건 |
| `getActType(oTask) [static]` | ACT_TYPE 값: TASK_TYPE이 CRAWLING이면 `crawling`, 아니면 `playwright` (**확정**) |
| `getActSbst(oTask) [static]` | ACT_SBST 값: TASK_TYPE이 CRAWLING이면 `<systemId(CHORD_ID)> 시스템 추출`, 아니면 비움 (**확정**) — 메인 화면 표의 테스트명 |
| `createPlaywrightDtl(oTask) [static]` | PLAYWRIGHT 1건: TASK_ID, DATA_SEQ 0, ACT_NO 1, ACT_TYPE은 `getActType()`, ACT_SBST는 `getActSbst()`, ELM_ID는 `getElmId()`, ACT_STATE `RDY` (**확정**) |
| `getElmId(oTask) [static]` | ELM_ID 값: 크롤링이면 비움, 아니면 스크립트 파일 이름 `<taskId>.spec.ts` |
| `saveTaskDtl(oDtl) [static]` | 같은 키(TASK_ID·DATA_SEQ·ACT_NO)가 없으면 INSERT, 있으면(다시 실행) `updateTestTaskDtlReset`으로 ACT_TYPE·ACT_SBST·ELM_ID·결과·상태를 처음 값으로 UPDATE |
| `startTaskDtls(lstTestDtl) [static]` | 4번 업무 수행으로 넘어갈 때 ACT_STATE = **WRK** (RDY → WRK, **확정**) |
| `finishTaskDtls(lstTestDtl, strState, strResult) [static]` | 작업이 끝날 때 ACT_STATE(CMP/ERR/STOP)·ACT_RESULT(Y/N) 업데이트 (**확정** — RDY로 저장, 끝나면 작업 상태로) |
| `getFinishState(oTask, bStopped) [static]` | 중지면 STOP, 작업이 종료 상태면 그 상태, 아니면 CMP |

**ACT_STATE 흐름:** RDY(대기중, 저장 때) → WRK(작업중, 4번 시작) → CMP(완료)/ERR(오류)/STOP. 추출은 CMP면 결과 Y(성공), ERR면 N(실패). 상태가 바뀔 때마다 실행기가 `ManageTestTaskList.notifyTaskDtlChanged()`로 메인 화면을 갱신한다.

ACT_STATE는 작업 상태 코드([TaskStatus](code/TaskStatus.md))를 그대로 쓴다. ERROR_MSG는 넣지 않는다 (작업 오류는 TEST_TASK_LIST.ERR_MSG — 오류 창에 두 번 나오지 않게).

소스: [src/main/task/TaskDtlManager.py](../../../src/main/task/TaskDtlManager.py)
