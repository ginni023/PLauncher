# MetaValueUtil

**`key:value,key:value` 문자열 읽기** (TEST_COMM_LIST META_VALUE · VALUE_DESC)

| 메서드 | 설명 |
|---|---|
| `findItem(strText, strKey)` | `,`로 나눈 항목 중 키가 같은(대소문자 무시) 항목의 값 (`:` 첫 번째에서만 나눔, 앞뒤 공백 제거). 없으면 `""` |

사용: [CrawlingRunner](../runner/CrawlingRunner.md), [SystemListDialog](../ui/dialog/SystemListDialog.md)

소스: [src/main/util/MetaValueUtil.py](../../../src/main/util/MetaValueUtil.py)