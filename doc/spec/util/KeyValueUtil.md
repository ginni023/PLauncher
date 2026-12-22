# KeyValueUtil

**서버 응답의 `keyValueListDTO` 읽기**

| 메서드 | 설명 |
|---|---|
| `parseKeyValueList(oData)` | JSON 객체의 `keyValueListDTO.keyValueDTO` `[{key, value}]` → map `{key: value 문자열}`. value가 null이면 `""`, key 없는 항목은 건너뜀. 형식이 다르면 빈 map |

사용: [CrawlingRunner](../runner/CrawlingRunner.md), [UiTestRunner](../runner/UiTestRunner.md)

소스: [src/main/util/KeyValueUtil.py](../../../src/main/util/KeyValueUtil.py)
