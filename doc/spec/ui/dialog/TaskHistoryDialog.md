# TaskHistoryDialog

**작업목록·예약목록 공통**

작업 목록 표(남색 머리글)와 건수, 닫기 버튼. `refresh()`가 불릴 때마다 다시 읽고, 선택한 행은 유지한다.

- 행 전체 글자색 = 작업 상태 색 (완료 초록, 오류·실패 빨강, 강제종료 주황, 작동중 파랑, 대기 회색 — [UiTheme](../UiTheme.md))
- 상태 칸은 `● 완료`처럼 점 + 상태 이름(`TaskStatus.getName`)
- No, 작업타입, 상태, 결과, 수행결과확인, 예약일시, 수행시간 칸은 가운데 정렬
- 결과 칸은 `TaskResult.getLabel()` (Y 성공 / N 실패). 상태가 ERR이면 글자 대신 [오류확인] 버튼 → `ErrorDialog`
- 수행결과확인(`detail`) 칸이 컬럼에 있으면 행마다 [수행상세] 버튼 → `TaskDetailDialog`
- 버튼은 [TaskCellButton](TaskCellButton.md)으로 칸 위에 올리고, `refresh()`·스크롤(`yscrollcommand`)·크기 변경(`<Configure>`) 때 다시 놓는다. 창은 자식 창으로 연다 (`openChild`)

## 메서드

| 메서드 | 설명 |
|---|---|
| `_loadTasks()` | 하위 클래스가 구현 — 목록 조회 |
| `_getColumnDefs()` | (컬럼키, 제목, 폭) 목록. 기본: 등록일시, 작업타입, 테스트명(CHORD_NM, 없으면 `-`), 상태, 결과 |
| `hasError(oTask) [static]` | 상태가 ERR이면 True (**확정** — ERR_MSG는 보지 않음) |
| `_refreshDetailDialog()` | `refresh()` 끝에서 — 수행상세 창이 열려 있으면 새로 읽은 같은 작업으로 `setTask` |
| `_addCellButtons(oTask, mapValues)` | 그 행의 [오류확인]·[수행상세] 버튼 만들기 |
| `_placeCellButtons()` | 버튼 전부 칸 위치로 다시 놓기 |

소스: [src/main/ui/dialog/TaskHistoryDialog.py](../../../../src/main/ui/dialog/TaskHistoryDialog.py)
