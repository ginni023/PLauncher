# RhsRehearsalDtlDTO

**리허설 수행 한 건** — JSON `{"rehearsal_Id", "exe_Seq", "case_Ord", "chord_Id"}`. [RhsRehearsalDtlListDTO](RhsRehearsalDtlListDTO.md) 안에 담는다.

| 멤버변수 | JSON | 설명 (실행 주소 파라미터) |
|---|---|---|
| m_strRehearsalId | `rehearsal_Id` | 리허설 ID (`rehearsalId`) |
| m_strExeSeq | `exe_Seq` | 수행 순번 (`exeSeq`) |
| m_strCaseOrd | `case_Ord` | 케이스 순서 (`caseOrd`) |
| m_strChordId | `chord_Id` | CHORD ID (`chordId`) |

| 메서드 | 설명 |
|---|---|
| `of(strRehearsalId, strExeSeq, strCaseOrd, strChordId) [static]` | 값으로 만들기 |
| `fromMap(mapData) [static]` | dict → DTO (dict가 아니면 None, 값은 문자열로) |
| get/set (`getStrRehearsalId` …) | None이 아니면 문자열로 |
| `toMap()` | JSON 객체 |

소스: [src/main/dto/RhsRehearsalDtlDTO.py](../../../src/main/dto/RhsRehearsalDtlDTO.py)
