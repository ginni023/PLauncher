# TaskDtlDisplay

**화면에 보여줄 동작 목록** — playwright 동작은 DB에 1건만 저장하고 화면에는 스크립트의 테스트마다 한 줄씩 보여준다.

| 메서드 | 설명 |
|---|---|
| `setDtls(strTaskId, lstDtls) / removeDtls(strTaskId)` | 실행 중인 작업의 화면용 목록을 메모리에 두기 / 지우기 (잠금) |
| `getDisplayDtls(strTaskId)` | 메모리에 있으면 그 목록, 없으면 DB 동작 목록 — playwright 동작은 `expandPlaywrightDtl`로 펼침 |
| `expandPlaywrightDtl(oDtl)` | ACT_TYPE playwright + ACT_RST_SBST가 `[["테스트명","Y"], …]` JSON이면 테스트별 동작으로. 아니면 None(그대로 표시) |
| `createDisplayDtls(oDtl, lstTestNames) / createDisplayDtl(oDtl, nActNo, strName)` | 테스트 이름으로 화면용 동작(ACT_SBST = 이름, RDY) |
| `setResult(oDisplay, oResult, strParentState)` | Y → CMP·Y, N → ERR·N, 그 밖은 부모가 STOP이면 STOP (아니면 RDY 그대로) |

사용: [UiTestRunner](../runner/UiTestRunner.md), [WorkDialog](../ui/dialog/WorkDialog.md), [TaskDetailDialog](../ui/dialog/TaskDetailDialog.md)

소스: [src/main/task/TaskDtlDisplay.py](../../../src/main/task/TaskDtlDisplay.py)
