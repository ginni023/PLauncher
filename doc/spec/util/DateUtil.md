# DateUtil

**날짜**

## 메서드

| 메서드 | 설명 |
|---|---|
| `getNowDateTime()` | `yyyy-MM-dd HH:mm:ss` |
| `getNow()` | 현재 시각 (datetime) |
| `parseDateTime(strValue)` | `yyyy-MM-dd HH:mm:ss` 문자열 → datetime (앞뒤 공백 제거). None·형식 오류면 None |
| `formatDateTime(oDateTime)` | datetime → `yyyy-MM-dd HH:mm:ss` |
| `addMinutes(oDateTime, nMinutes)` | datetime + 분 |
| `getNowTimestamp()` | `yyyyMMddHHmmss` (TASK_ID 앞부분, `Util.makeTaskId`에서 사용) |

소스: [src/main/util/DateUtil.py](../../../src/main/util/DateUtil.py)
