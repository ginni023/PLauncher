# SystemEditDialog

**시스템 수정** — [UI 시스템 관리](SystemListDialog.md) 창의 `⚙ 설정` 칸을 누르면 그 위에 모달로 열린다 (520×250).

| 항목 | 입력 | 값 |
|---|---|---|
| 시스템명 | 텍스트 박스 **disabled** | DIS_NM (없으면 META_KEY) |
| URL | 텍스트 박스 **disabled** | ALIAS_NM |
| 세션 유효기간(분) | 텍스트 박스 **enabled** | META_VALUE `expMin` (없거나 0이면 20) |

- **[저장]:** 1 이상의 숫자이고 처음 값과 다를 때만 누를 수 있다. 숫자가 아니면 "세션 유효기간은 1 이상의 숫자로 입력하세요."
- 저장: DB에서 그 줄(`PL_UI_SYSTEM_INFO` + systemId)을 다시 조회해 META_VALUE만 `loginYn:Y,expMin:<입력값>`으로 바꾸고 수정일 기록 (`updateTestComm` — DIS_NM·ALIAS_NM·VALUE_DESC는 조회한 값 그대로). 줄이 없으면 "시스템 정보가 없어 저장하지 못했습니다."
- **loginYn N 시스템:** 세션 유효기간 칸도 disabled(`0`), 저장 불가 — 크롤링 때 N이면 expMin이 항상 0으로 바뀌기 때문
- [닫기]로 닫으면 시스템 목록을 다시 조회한다

| 메서드 | 설명 |
|---|---|
| `isLoginRequired(oSystem) [static]` | META_VALUE `loginYn`이 Y인지 |
| `getExpMinutes(oSystem) [static]` | META_VALUE `expMin` (양의 정수가 아니면 20) — 시스템 목록의 유효기간 계산에도 사용 |

소스: [src/main/ui/dialog/SystemEditDialog.py](../../../../src/main/ui/dialog/SystemEditDialog.py)