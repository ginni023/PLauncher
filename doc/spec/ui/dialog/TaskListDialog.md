# TaskListDialog

**작업목록**

TASK_TYPE이 RESERVATION이 아닌 작업 전체, 최근 등록순. 작업 상태가 바뀌면 열린 채로 갱신된다.

컬럼: No, 테스트명, 작업타입, 상태, 결과, 수행결과확인, 수행시간(RUN_DATE — 작업이 시작된 시각). No는 화면에 보이는 순서대로 1~N (DB 값이 아님). 등록일시는 보여주지 않는다 (정렬에만 사용).

| 칸 | 내용 |
|---|---|
| 결과 | `Y` → 성공, `N` → 실패 ([TaskResult](../../task/code/TaskResult.md)). **상태가 ERR이면 성공/실패 대신 [오류확인] 버튼**(빨강) — 누르면 그 작업의 [ErrorDialog](ErrorDialog.md) (메인 [오류] 버튼과 같은 창). 성공/실패는 완료했을 때의 결과이고, 오류 없이 실패하는 경우도 있다 (**확정**) |
| 수행결과확인 | [수행상세] 버튼(파랑 테두리) — 누르면 [TaskDetailDialog](TaskDetailDialog.md) |

버튼은 칸 위에 올린 진짜 버튼이다 ([TaskCellButton](TaskCellButton.md)).

소스: [src/main/ui/dialog/TaskListDialog.py](../../../../src/main/ui/dialog/TaskListDialog.py)
