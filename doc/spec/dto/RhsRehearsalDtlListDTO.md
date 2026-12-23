# RhsRehearsalDtlListDTO

**리허설 수행 목록** — JSON `{"rhsRehearsalDtlListDTO": {"rhsRehearsalDtlDTO": [{…}]}}`. UI 테스트 정보 요청(`SystemApiClient.getTestInfoData` → `/api/ext/retvUiTestRehearsalInfo`) 본문, UI 테스트 결과(`SystemApiClient.sendStandardRst` → `/api/ext/updateUiTestRst`) 본문에도 keyValueListDTO와 함께 넣음.

| 멤버변수 | 설명 |
|---|---|
| m_lstRehearsalDtl | [RhsRehearsalDtlDTO](RhsRehearsalDtlDTO.md) 목록 |

| 메서드 | 설명 |
|---|---|
| `fromMap(mapData) [static]` | dict → DTO (형식이 다르면 빈 목록, dict가 아닌 항목은 건너뜀) |
| `getLstRehearsalDtl() / setLstRehearsalDtl(lstValue)` | 목록 get/set |
| `addRehearsalDtl(strRehearsalId, strExeSeq, strCaseOrd, strChordId) / addRehearsalDtlDTO(oDtl)` | 항목 추가 |
| `toMap()` | 요청 JSON 객체 |

소스: [src/main/dto/RhsRehearsalDtlListDTO.py](../../../src/main/dto/RhsRehearsalDtlListDTO.py)
