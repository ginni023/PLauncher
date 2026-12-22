# SystemListDialog

**UI 시스템 관리** — 트레이 메뉴 "시스템 목록(S)"으로 연다. 모양은 [작업목록](TaskListDialog.md)과 같다 (820×440, 아래쪽 "전체 N건" · [닫기]).

데이터: `TestCommDAO.selectTestCommList("PL_UI_SYSTEM_INFO")` — TEST_COMM_LIST의 시스템 줄 전체, META_KEY(systemId) 순.

| 컬럼 | 값 |
|---|---|
| No | 화면 순서 1~N |
| 시스템명 | DIS_NM (없으면 META_KEY) |
| URL | ALIAS_NM |
| 설정 | `⚙ 설정` 버튼 칸 — 누르면 [시스템 수정](SystemEditDialog.md) 창 (세션 유효기간만 수정). 닫으면 목록 다시 조회 |
| 유효기간 | 세션 만료 시각 = VALUE_DESC `sessionSaveDt` + META_VALUE `expMin`(분, 없거나 0이면 20). 만료 전이면 `%d시간 %d분 %d초 남았습니다`(초록, `formatRemainTime`), 만료 후면 `시간이 만료되었습니다.`(빨강) (**확정**) / `세션 없음 (N분)` / loginYn N이면 `로그인 없음`. 창이 열려 있는 동안 **1초마다** 유효기간 칸·색만 다시 계산 (`_onTick`, DB 조회 없음, 닫을 때 타이머 취소) |

작업 상태가 바뀌어 `refreshActiveDialog()`가 불리면 다시 조회한다.

소스: [src/main/ui/dialog/SystemListDialog.py](../../../../src/main/ui/dialog/SystemListDialog.py)