# TaskCellButton

**목록 칸 위의 버튼** — Treeview 칸에는 글자만 들어가므로, ttkbootstrap 버튼을 표(Treeview)의 자식으로 만들어 칸 위에 `place`로 올린다. [TaskHistoryDialog](TaskHistoryDialog.md)가 행마다 만든다.

- 생성: `TaskCellButton(oTree, strItemId, strColumnKey, strText, strBootstyle, oTask, fnOnClick)` — 누르면 `fnOnClick(oTask)`
- `place()`: `oTree.bbox(행, 칸)` 위치에 좌우 6px·위아래 2px 여백을 두고 놓는다. 행이 화면 밖이라 bbox가 없으면 숨김
- `destroy()`: 버튼 삭제 (목록을 다시 읽을 때)

소스: [src/main/ui/dialog/TaskCellButton.py](../../../../src/main/ui/dialog/TaskCellButton.py)
