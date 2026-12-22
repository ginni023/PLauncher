# TaskDetailDialog

**수행상세** — 작업목록의 [수행상세] 버튼으로 연다 (600x440).

- 위: 테스트명(CHORD_NM, 없으면 `-`, 굵게), `작업타입 : … | 상태 : … | 결과 : … | 수행시간 : …`
- 표: 동작 목록([TaskDtlDisplay](../../task/TaskDtlDisplay.md)`.getDisplayDtls`, playwright는 테스트별) — **메인 화면과 같은 방식**: No, 동작내용(ACT_SBST), 결과(`UiTheme.getDtlResultText` — 크롤링은 상태 이름, 그 밖은 `✔ 성공`/`✖ 실패`). 작업중(WRK) 동작만 파랑 + 굵게, 나머지 검정 + 보통. (수행결과 ACT_RST_SBST 칸은 없앰 — 사용자 요청)
- 아래: 건수, [오류](빨간 테두리) → 이 작업의 [오류 창](ErrorDialog.md) (메인 [오류]와 같은 창, 수행상세 위에 모달), [닫기]
- 작업목록이 열려 있는 동안 작업·동작 상태가 바뀌면 작업목록이 다시 읽을 때 이 창도 새 작업 객체로 갱신 (`TaskHistoryDialog._refreshDetailDialog` → `setTask`)

| 메서드 | 설명 |
|---|---|
| `refresh()` | 요약·동작 목록 다시 읽기 |
| `getTaskId() / setTask(oTask)` | 표시 중인 작업 ID / 작업 바꾸고 다시 읽기 |
| `openErrorDialog()` | [오류] 버튼 — ErrorDialog 열기 |

소스: [src/main/ui/dialog/TaskDetailDialog.py](../../../../src/main/ui/dialog/TaskDetailDialog.py)
