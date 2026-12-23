# KeyValueDTO

**외부 API key-value 한 쌍** — JSON `{"key": "...", "value": "..."}`. [KeyValueListDTO](KeyValueListDTO.md) 안에 담는다.

| 멤버변수 | JSON | 설명 |
|---|---|---|
| m_strKey | `key` | 키 |
| m_strValue | `value` | 값 (문자열, None이면 null) |

| 메서드 | 설명 |
|---|---|
| `of(strKey, strValue) [static]` | 키·값으로 만들기 |
| `fromMap(mapData) [static]` | JSON 객체(dict) → DTO. dict가 아니거나 `key`가 없으면 None |
| `getStrKey() / setStrKey()`, `getStrValue() / setStrValue()` | get/set (None이 아니면 문자열로) |
| `toMap()` | `{"key": …, "value": …}` |

소스: [src/main/dto/KeyValueDTO.py](../../../src/main/dto/KeyValueDTO.py)
