# TaskResult

**작업 결과 코드 (TEST_RESULT)**

| 상수 | 값 | 뜻 |
|---|---|---|
| `SUCCESS` | `Y` | 성공 |
| `FAIL` | `N` | 실패 |

`getLabel(strResult)`: Y → 성공, N → 실패, 그 밖의 값은 그대로 (작업목록·예약목록 결과 칸, 수행상세).

화면에서는 UiTheme이 Y를 성공(초록 ✔), N을 실패(빨강 ✖)로 표시한다.

소스: [src/main/task/code/TaskResult.py](../../../../src/main/task/code/TaskResult.py)
