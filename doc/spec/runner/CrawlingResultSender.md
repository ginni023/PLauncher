# CrawlingResultSender

**크롤링 결과 보내기 (json · 스크린샷 파일)** — 크롤링 6단계에서 [CrawlingRunner](CrawlingRunner.md)가 json → 스크린샷 순서로 부른다.

결과 폴더 = `crawler.properties`의 `outputDir`(런처 폴더 기준 절대 경로) + `/` + systemId

## 1. 결과 json 보내기 (`sendJsonResult`)

| 보낼 파일 | 위치 |
|---|---|
| `site-map.json`, `smoke-prompt.md`, `inputs.json` (루트 파일) | 결과 폴더 (없는 파일은 경고 로그 후 건너뜀) |
| View json (`*.json`, 파일명 순) | 결과 폴더 `/states` |

**요청 형식** — `SystemApiClient.sendCrawlingRslt()` (`/api/ext/updateCrawlingData`): `keyValueListDTO.keyValueDTO`에 `[{key: 파일명, value: 파일 내용 전체}]`. 매 요청 맨 앞에 **항상 `{key: "SYSTEM_ID", value: systemId}`, `{key: "TYPE", value: 작업 타입(예: CRAWLING)}`, `{key: "FIRST_YN", value: Y/N}`**을 넣는다 (**확정**). 루트 파일은 1번째 요청에만.

## 2. 스크린샷 파일 보내기 (`sendScreenshots`)

| 보낼 파일 | 위치 |
|---|---|
| png 파일 전부 (`*.png`, 파일명 순) | 결과 폴더 `/screenshots` |

**요청 형식** — `SystemApiClient.uploadMultiFiles(lstFiles, domain, user, systemId)` (`/api/ext/uploadCrawlingScreenShots`): `multipart/form-data`, 파일 필드 이름 `files`(여러 개), 각 파일의 filename은 **경로 없이 파일 이름만**, Content-Type은 확장자로(`image/png`). 주요 값은 헤더로: `X-SystemId` = systemId, `X-Token` = config.properties `API_TOKEN`, `X-User-Agent` = `Launcher`, `X-First-Yn` = Y/N (+ 공통 헤더 `Authorization: Bearer`, `User-Agent: Launcher`). `user`는 인자로만 받고 아직 보내지 않음 (런처에 사용자 정보 없음 — 지금 `""`). **확정:** 공통 값은 요청 헤더(`X-`)에만, 파일마다 다른 정보(파일 이름 `filename`, `Content-Type`)는 각 파일 조각(part)의 헤더에 담는다 — keyValueDTO 조각은 넣지 않음.

## 첫 전송 표시 (`FIRST_YN` · `X-First-Yn`)

서버가 **첫 요청을 받을 때만 그 시스템의 과거 결과를 지우도록** 매 요청에 첫 전송 여부를 넣는다. json·스크린샷 **API마다 각각** 1번째 요청만 `Y`, 2번째부터 `N` (`getFirstYn(nSendNo)`). 나눠 보내지 않으면 요청 1번이 곧 `Y`.

## 나눠 보내기 (json · 스크린샷 공통 — `splitBySize`)

전체 View 크기 = states의 json(또는 screenshots의 png) 파일 크기 합, 최대 용량 = config.properties `API_MAX_SIZE_MB` × 1024 × 1024

| 조건 | 보내는 방식 |
|---|---|
| 전체 View 크기 < 최대 용량 | 1번에 전부 |
| 전체 View 크기 ≥ 최대 용량 | 전송 횟수 = 전체 View 크기 ÷ 최대 용량(몫) + 1, 한 번에 보낼 View 수 = View 수 ÷ 전송 횟수 (**몫 — 버림**, 0이면 1). 나머지 파일이 남으면 마지막에 **따로 한 번 더** 보낸다 (**확정** — 마지막 전송에 합치면 최대 용량을 넘을 수 있어서. 예: View 10개 ÷ 4번 → 2개씩 5번) |

스크린샷은 명세의 "한 번에 보낼 개수 = states 폴더의 전체 파일 개수 ÷ 전송 횟수"를 **screenshots 폴더의 png 개수**로 해석했다 (크기도 screenshots 기준이라서).

전송 중 오류(연결·HTTP 오류)는 그대로 던져서 작업은 ERR.

## 메서드

| 메서드 | 설명 |
|---|---|
| `getFirstYn(nSendNo) [static]` | 몇 번째 전송인지로 `Y`(1번째)/`N` |
| `sendJsonResult(strDomain, strSystemId, strType, strOutputDir, nMaxBytes) [static]` | json을 나눠서 차례로 보내고 응답 문자열 목록 반환 |
| `sendScreenshots(strDomain, strUser, strSystemId, strOutputDir, nMaxBytes) [static]` | 스크린샷을 나눠서 차례로 업로드하고 응답 문자열 목록 반환 |
| `buildBatches(strResultDir, nMaxBytes) [static]` | json 요청별 파일 경로 목록 (1번째에 루트 파일 추가) |
| `buildScreenshotBatches(strResultDir, nMaxBytes) [static]` | 스크린샷 요청별 파일 경로 목록 (file[]) |
| `splitBySize(lstPaths, nMaxBytes, strDir) [static]` | 크기 기준 나누기 (위 규칙) |
| `getRootFiles / getFilesByExtension / getTotalSize [static]` | 파일 찾기 · 크기 합 |
| `addFileKeyValues(oKeyValueList, lstPaths) [static]` | 파일마다 (파일명, 내용)을 [KeyValueListDTO](../dto/KeyValueListDTO.md)에 추가 (`FileUtil.readFileToString`) |

소스: [src/main/runner/CrawlingResultSender.py](../../../src/main/runner/CrawlingResultSender.py)
