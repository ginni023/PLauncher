# TrayIcon

**트레이**

메뉴: 열기(O)(기본, 더블클릭), 작업목록(T), 시스템 목록(S)([UI 시스템 관리](dialog/SystemListDialog.md)), 설정(C), 구분선, 종료. 메뉴 동작은 런처의 UI 큐로 보낸다. 종료 메뉴로만 프로그램이 끝난다.

## 메서드

| 메서드 | 설명 |
|---|---|
| `start() / stop()` | 트레이 스레드 시작 / 아이콘 제거 |

소스: [src/main/ui/TrayIcon.py](../../../src/main/ui/TrayIcon.py)
