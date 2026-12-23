# KeyValueListDTO

**외부 API key-value 목록** — JSON `{"keyValueListDTO": {"keyValueDTO": [{"key", "value"}, …]}}`. 서버 API 요청·응답에 계속 쓰는 형식.

| 멤버변수 | 설명 |
|---|---|
| m_lstKeyValue | [KeyValueDTO](KeyValueDTO.md) 목록 |

| 메서드 | 설명 |
|---|---|
| `fromMap(mapData) [static]` | 응답 JSON 객체(dict) → DTO. 형식이 다르면 빈 목록, `key` 없는 항목은 건너뜀 |
| `getLstKeyValue() / setLstKeyValue(lstValue)` | 목록 get/set |
| `addKeyValue(strKey, strValue) / addKeyValueDTO(oKeyValue)` | 항목 추가 |
| `getValue(strKey)` | 키가 같은 첫 항목의 값 (없으면 None) |
| `toValueMap()` | `{key: value}` dict |
| `toMap()` | 요청 JSON 객체 `{"keyValueListDTO": {"keyValueDTO": [...]}}` |

사용 예: `oList = KeyValueListDTO()` → `oList.addKeyValue("systemId", strSystemId)` → `json.dumps(oList.toMap())`

소스: [src/main/dto/KeyValueListDTO.py](../../../src/main/dto/KeyValueListDTO.py)
