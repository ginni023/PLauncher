# CrawlingResultSender

**크롤링 결과(json) 보내기** — 크롤링 6단계에서 [CrawlingRunner](CrawlingRunner.md)가 부른다.

결과 폴더 = `crawler.properties`의 `outputDir`(런처 폴더 기준 절대 경로) + `/` + systemId

| 보낼 파일 | 위치 |
|---|---|
| `site-map.json`, `smoke-prompt.md`, `inputs.json` (루트 파일) | 결과 폴더 (없는 파일은 경고 로그 후 건너뜀) |
| View json (`*.json`, 파일명 순) | 결과 폴더 `/states` |

**나눠 보내기** — 전체 View 크기 = states의 json 파일 크기 합, 최대 용량 = config.properties `API_MAX_SIZE_MB` × 1024 × 1024

| 조건 | 보내는 방식 |
|---|---|
| 전체 View 크기 < 최대 용량 | 1번: 루트 파일 + View 전부 |
| 전체 View 크기 ≥ 최대 용량 | 전송 횟수 = 전체 View 크기 ÷ 최대 용량(몫) + 1, 한 번에 보낼 View 수 = View 수 ÷ 전송 횟수 (**몫 — 버림**, 0이면 1). 1번째: 루트 파일 + View N개, 2번째부터: View N개씩. 나머지 파일이 남으면 마지막에 **따로 한 번 더** 보낸다 (**확정** — 마지막 전송에 합치면 최대 용량을 넘을 수 있어서. 예: View 10개 ÷ 4번 → 2개씩 5번) |

**요청 형식** — `SystemApiClient.sendCrawlingRslt()`: `keyValueListDTO.keyValueDTO`에 `[{key: 파일명, value: 파일 내용 전체}]`. 매 요청 맨 앞에 **항상 `{key: "systemId", value: systemId}`, `{key: "TYPE", value: 작업 타입(예: CRAWLING)}`**을 넣는다 (**확정**).

전송 중 오류(연결·HTTP 오류)는 그대로 던져서 작업은 ERR.

| 메서드 | 설명 |
|---|---|
| `sendJsonResult(strDomain, strSystemId, strType, strOutputDir, nMaxBytes) [static]` | 나눠서 차례로 보내고 응답 문자열 목록 반환 |
| `buildBatches(strResultDir, nMaxBytes) [static]` | 요청별 보낼 파일 경로 목록 |
| `getRootFiles / getStateFiles / getTotalSize / readKeyValues [static]` | 파일 찾기 · 크기 합 · (파일명, 내용) 읽기 (`FileUtil.readFileToString`) |

소스: [src/main/runner/CrawlingResultSender.py](../../../src/main/runner/CrawlingResultSender.py)