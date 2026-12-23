# KTOPIA 런처 개발 문서

> 설계 내용(동작 원리·화면·흐름)은 [설계서](KTOPIA_설계서.md), 코드 작성 규칙은 [CodeConvention_python.md](CodeConvention_python.md), 클래스별 상세는 [spec/](spec/)를 본다. 이 문서는 **현재 상태와 개발 이력**을 기록한다.

## 개발 의의
이 런처는 **UI TEST**와 **DB 테스트**를 수행하기 위한 프로그램이다.

- **수행 작업:** 크롤링(crawling)과 UI TEST를 모두 런처에서 진행한다.
- **실행 방식:** 웹에서 `ktopia://` 주소를 호출하면 런처가 실행되고, 해당 동작을 자동으로 수행한다.
- **UI TEST 방식:** Playwright를 사용한다. 웹에서 Playwright **TypeScript** 소스를 받아서 실행한다.

## 개요
- **이름:** K-TOPIA Launcher (실행 파일: `KTOPIA.exe`)
- **형태:** GUI 데스크톱 프로그램 (Windows), 트레이 상주
- **언어/도구:** Python 3.12.10, tkinter 8.6, ttkbootstrap 2.2.7(화면 테마 flatly), PyInstaller 6.22.3, pystray(트레이), Pillow(아이콘)
- **DB:** SQLite (Python 내장 `sqlite3`, SQLite 3.49.1) — `resource\db\ktopia.db`
  - exe 실행 시: `KTOPIA.exe`가 있는 폴더 기준 (예: `dist\resource\db\ktopia.db`)
  - 시작 시 폴더·파일·테이블이 없으면 자동 생성, 연결마다 외래키 활성화
- **설정 파일:** `config.properties` (실행 파일과 같은 폴더)
- **로그:** `log\ktopia.log` (실행 파일과 같은 폴더, 5MB × 5개 순환)
- **현재 버전:** 1.0 — 프로젝트 루트의 `.launcher` 파일에 저장 (빌드 시 `dist\`로 복사, 런처가 시작할 때 읽음 — 파일이 없으면 `1.0`으로 자동 생성)

## 폴더 구조
```
PLauncher/                         # 프로젝트 폴더 (D:\PLauncher, 가칭 — 이름 확정 시 다시 변경)
├─ main.py                         # 시작점: src/main을 import 경로에 넣고 KtopiaLauncher 실행
├─ build.bat                       # exe 빌드 스크립트 (+ .launcher·crawler.properties·XML을 dist로 복사)
├─ .launcher                       # 런처 버전 (현재 1.0)
├─ crawler.properties              # 크롤러 엔진 설정 (PC마다 다름 — git 제외)
├─ .vscode/launch.json             # VS Code 디버그 실행 방식
├─ src/main/                       # 소스 (import 기준 경로)
│  ├─ KtopiaLauncher.py            # 전체 조립: 중복 실행 방지, 설정, DB, 작업관리, 트레이, 메인 UI
│  ├─ engine/                      # 런처 기반 — 웹 실행 주소, 설정, 시스템 서버 연동
│  │  ├─ LaunchUrlParser.py        #   ktopia:// 주소 → 작업 객체
│  │  ├─ ProtocolRegistry.py       #   레지스트리에 ktopia:// 등록/해제
│  │  ├─ SingleInstanceServer.py   #   중복 실행 방지, 두 번째 실행의 주소를 기존 런처로 전달
│  │  ├─ LauncherConfig.py         #   config.properties 관리, 런처 버전
│  │  ├─ LauncherEnvironment.py    #   Node.js·Playwright 설치 확인
│  │  ├─ PlaywrightInstaller.py    #   Playwright(npm @playwright/test + chromium) 설치
│  │  └─ SystemApiClient.py        #   서버 API: 서버 정보(getServerData, Bearer 토큰) — 버전·예약 조회·인증은 임시 구현
│  ├─ task/                        # 작업 관리
│  │  ├─ ManageTestTaskList.py     #   기본/예약 QUEUE, INTERRUPT FLAG, startTask()
│  │  ├─ ReservationScheduler.py   #   예약 시간 확인, 예약 API 주기 조회
│  │  ├─ TaskRunner.py             #   작업 타입별 실행기 선택
│  │  ├─ TaskDtlManager.py         #   작업 동작(TEST_TASK_DTL) 만들기·저장·끝난 상태 기록
│  │  ├─ TaskDtlDisplay.py         #   화면에 보여줄 동작 목록 (playwright는 테스트별로 펼침)
│  │  └─ code/                     #   코드값: TaskStatus, TaskType, DtlType, TaskResult(Y/N)
│  ├─ runner/                      # 실행기
│  │  ├─ UiTestRunner.py           #   UI TEST(Playwright) — 테스트 정보 받기, 스크립트 저장, Playwright 실행·결과
│  │  ├─ CrawlingResultSender.py   #   크롤링 결과 json 보내기 (용량 넘으면 나눠서)
│  │  ├─ SystemSessionManager.py   #   시스템 로그인·세션 (크롤링·UI 테스트 공용)
│  │  └─ CrawlingRunner.py         #   크롤링 — whl crawling 패키지의 CrawlerEngine 사용 (결과 json 보내기 구현, 파일 보내기 예정)
│  ├─ ui/                          # 화면
│  │  ├─ dialog/                   #   창: WorkDialog(메인), ChildDialog(모달 공통), TaskHistoryDialog(목록 공통),
│  │  │                            #       TaskListDialog, TaskDetailDialog, TaskCellButton, SystemListDialog, SystemEditDialog, ReservationListDialog, ErrorDialog, ConfigDialog, LoginGuideDialog
│  │  ├─ TrayIcon.py               #   트레이
│  │  ├─ IconFactory.py            #   창·트레이 아이콘
│  │  ├─ UiAction.py               #   UI 요청 종류
│  │  └─ UiTheme.py                #   테마·글꼴·상태 색 규칙
│  ├─ dto/                         # 객체: TestTaskDTO, TestTaskDtlDTO, TestCommDTO, KeyValueDTO·KeyValueListDTO·RhsRehearsalDtlDTO·RhsRehearsalDtlListDTO(외부 API)
│  ├─ database/                    # DB: DatabaseUtil, TestTaskDAO, TestTaskDtlDAO, TestCommDAO
│  ├─ util/                        # 공통: Util(makeTaskId), PathUtil, StringUtil, DateUtil, MetaValueUtil, FileUtil, LogUtil, PropertiesUtil, PlaywrightUtil
│  └─ secure/                      # 보안 (비어 있음 — 인증·암호화가 생기면 사용)
├─ lib/                           # 설치용 Python 패키지 원본(whl) — 실행 중에 읽지 않음, 배포 폴더에 넣지 않음
│  ├─ crawling-0.1.0-py3-none-any.whl          # 크롤러 (D:\pefer\crawling-py 에서 빌드)
│  └─ playwright-1.63.0…, greenlet-3.5.6-cp312…, pyee-13.0.1…, typing_extensions-4.16.0…
├─ resource/db/
│  ├─ ktopia.db                    # SQLite DB (소스 실행 시)
│  ├─ initSql.xml                  # 구조 변경 SQL
│  └─ mainSql.xml                  # 데이터 변경·조회 SQL
├─ doc/
│  ├─ DEVELOPMENT.md               # 이 문서
│  ├─ KTOPIA_설계서.md              # 설계서
│  ├─ CodeConvention_python.md     # 코드 규칙 (Python 적용판)
│  └─ spec/<폴더>/<클래스명>.md     # 클래스별 명세서 (소스와 같은 폴더 구조)
└─ dist/                           # 빌드 결과 (KTOPIA.exe, resource/db, config.properties, log)
```

**폴더 기준**
- 각 폴더에는 빈 `__init__.py`가 있다 (Python 패키지).
- `engine`: 런처가 돌아가기 위한 기반(실행 방법·설정·시스템 서버 연동). **작업을 실제로 실행하는 코드는 `task`·`runner`에 둔다.**
- 파일이 한두 개뿐인 폴더는 만들지 않는다. 파일이 늘어나면 그때 나눈다 (예: API가 늘면 `engine`에서 `api`로, 트레이 파일이 늘면 `ui`에서 `tray`로).
- 외부 라이브러리와 같은 이름의 폴더를 만들지 않는다 (예: `playwright`는 Python용 Playwright 패키지를 가리므로 `runner`로 지었다).

## 실행 / 빌드 방법
- 소스로 실행: `python main.py` (또는 `python main.py "ktopia://start?..."`)
- **디버깅 (VS Code):** Python 확장 + 인터프리터 Python 3.12.10 선택 → 실행 및 디버그(`Ctrl+Shift+D`)에서 실행 방식 선택 후 F5
  - 실행 방식(`.vscode/launch.json`): 그냥 실행 / CRAWLING 주소로 실행 / UI TEST 주소로 실행 / 주소 직접 입력
  - 디버깅 전에 트레이의 KTOPIA.exe를 종료할 것 (켜져 있으면 디버그 실행이 신호만 보내고 끝남)
  - 소스 실행 로그: 콘솔(디버그 콘솔/터미널)과 `log\ktopia.log` 둘 다 (파일 실시간 보기: `Get-Content log\ktopia.log -Wait -Tail 50 -Encoding utf8`)
  - 소스로 실행하면 `ktopia://` 레지스트리 등록이 `pythonw main.py`로 바뀜 → exe로 되돌리려면 `dist\KTOPIA.exe`를 한 번 실행
- exe 빌드: `build.bat` 실행 → `dist\KTOPIA.exe` 생성
  - 옵션: `--onefile --noconsole --name KTOPIA --paths src\main --hidden-import pystray._win32 --collect-all crawling --collect-all playwright` (크롤러·Playwright 드라이버 포함, 약 59MB)
  - `.launcher`, `crawler.properties`를 `dist\`로, `resource\db\initSql.xml`, `mainSql.xml`을 `dist\resource\db\`로 복사
  - XML만 고친 경우: 재빌드 없이 `dist\resource\db\`의 XML만 바꿔도 됨
- 필요한 패키지: `pip install pyinstaller pystray pillow ttkbootstrap`
- 크롤러 패키지 (인터넷 없이 `lib\`에서 설치):
  `pip install --no-index --find-links lib lib\crawling-0.1.0-py3-none-any.whl`
  - `greenlet`은 Python 3.12 전용(cp312) whl이다. Python 버전을 바꾸면 그 버전용 whl을 다시 받아야 한다

## SQL 작성 규칙
SQL은 Python 코드에 직접 쓰지 않고 XML 파일에 작성한다. 두 파일 모두 `resource\db`에 둔다.

| 파일 | 넣는 SQL | 사용 방식 |
|---|---|---|
| `initSql.xml` | CREATE, DROP, ALTER, 인덱스 생성/삭제 등 **테이블·인덱스 구조 변경** | 런처 시작 시 `DatabaseUtil.initDb()`가 자동 실행 |
| `mainSql.xml` | INSERT, UPDATE, DELETE, SELECT 등 **데이터 변경·조회** | `DatabaseUtil.executeUpdate(id, 파라미터)`, `DatabaseUtil.selectRows(id, 파라미터)` |

**XML 형식**
```xml
<sqls>
  <sql id="아이디" version="1"><![CDATA[
    SQL문
  ]]></sql>
</sqls>
```

**initSql.xml 규칙**
- `version`: DB에 기록된 버전(`PRAGMA user_version`)보다 큰 항목만 실행되고, 실행 후 DB 버전이 최댓값으로 올라간다.
- 이미 적용된 항목은 수정하지 않는다. 구조를 바꿀 때는 새 `<sql>`을 **아래에 추가**하고 `version`을 하나 올린다.
- 현재 DB 버전: **1**

**mainSql.xml 규칙**
- `id`는 파일 안에서 중복되지 않게 한다. `version`은 쓰지 않는다.
- **`type` 필수**: `S`(SELECT) → selectQueryMap, `I`/`U`/`D`(INSERT/UPDATE/DELETE) → executeQueryMap. 런처 시작 init 2단계 `DatabaseUtil.initMappingQuery()`가 나눠 담는다. type이 없거나 다르면 시작 오류
  - 예) `<sql id="selectTaskList" type="S">`, `<sql id="insertTestTask" type="I">`
- initSql.xml의 SQL은 systemQueryMap에 담긴다
- 바인드 변수는 **콜론 하나 + 영문 소문자로 시작**, 컬럼명 모양을 따른다: `TASK_ID` → `:task_Id`, `SYS_RECD_CRET_DT` → `:sys_Recd_Cret_Dt`
- DTO의 `toParams()`가 이 이름으로 값을 만들어 준다.
- **SELECT는 `*`를 쓰지 않고 컬럼을 모두 적는다** (테이블 정의 순서)
- 현재 등록된 SQL

| id | type | 내용 |
|---|---|---|
| `insertTestTask` | I | 작업 등록 (TEST_TASK_LIST 전체 컬럼) |
| `updateTestTaskStatus` | U | 작업 상태·결과·에러메시지·작업일 변경 |
| `selectTaskList` | S | 예약이 아닌 작업 전체, 최근 등록순 |
| `selectReservationList` | S | 예약 작업 전체, 최근 등록순 |
| `selectReadyTaskList` | S | 예약이 아닌 RDY 작업, 등록 오래된 순 (init 5단계) |
| `selectPendingReservationList` | S | RDY·WAIT 예약 작업, 예약일시 순 (init 6단계) |
| `selectTestTaskDtlList` | S | 작업의 동작 목록 (TASK_ID, DATA_SEQ·ACT_NO 순) |
| `selectTestTaskDtl` | S | 동작 1건 (TASK_ID + DATA_SEQ + ACT_NO) |
| `insertTestTaskDtl` | I | 동작 등록 (TEST_TASK_DTL 전체 컬럼) |
| `updateTestTaskDtlReset` | U | 다시 실행할 때 동작 타입·내용·결과·상태·결과 상세·에러 CLASS·에러 메시지를 처음 값으로, 조건 TASK_ID + DATA_SEQ + ACT_NO |
| `updateTestTaskDtlResult` | U | 동작 결과·상태·결과 상세·에러 CLASS·에러 메시지 변경, 조건 TASK_ID + DATA_SEQ + ACT_NO |
| `insertTestComm` | I | 공통 정보 등록 (SYS_RECD_CHG_DT 제외 — 수정일은 updateTestComm에서만) |
| `updateTestComm` | U | 공통 정보 수정 (수정일·제목·추가 제목·값·상세 설명), 조건 UPR_DIV_KEY + META_KEY |
| `updateTestCommServerData` | U | 서버 정보 반영 (수정일·DIS_NM·ALIAS_NM·META_VALUE, 상세 설명은 그대로), 조건 UPR_DIV_KEY + META_KEY |
| `selectTestCommList` | S | 구분키(UPR_DIV_KEY)의 공통 정보 목록, META_KEY 순 |
| `selectTestComm` | S | 공통 정보 1건 (UPR_DIV_KEY + META_KEY) |

## DB 스키마 (`ktopia.db`)
정의 위치: [resource/db/initSql.xml](../resource/db/initSql.xml)

### TEST_TASK_LIST — 작업 테이블 (객체: TestTaskDTO)
런처에서의 모든 작업이 저장된다.
- **PK:** TASK_ID
- **NOT NULL:** TASK_ID, TASK_TYPE, SYS_RECD_CRET_DT, TASK_ADR, TEST_STATUS
- **INDEX:** `TEST_TASK_LIST_1IDX` (TASK_TYPE, TASK_ADR), `TEST_TASK_LIST_2IDX` (TASK_ID) UNIQUE

| 컬럼 | 타입 | 멤버변수 | 설명 |
|---|---|---|---|
| TASK_ID | VARCHAR | m_strTaskId | 작업아이디 |
| TASK_TYPE | VARCHAR | m_strTaskType | 작업 타입: STANDARD 기본수행, VALIDATION 검사, RESERVATION 예약 |
| DTL_TYPE | VARCHAR | m_strDtlType | 작업 TOOL 작동 방식: RECORD (XPATH 의존), STANDARD 기본, PLAYWRIGHT |
| DEVICE | VARCHAR | m_strDevice | UI 테스트 장치 (기본값 `PC`) |
| SYS_RECD_CRET_DT | VARCHAR | m_strSysRecdCretDt | 작업등록일(시간) |
| TASK_ADR | VARCHAR | m_strTaskAdr | 주소 (실행 주소의 domain) |
| TEST_STATUS | VARCHAR | m_strTestStatus | 작업 상태: RDY, WAIT, WRK, CMP, FAIL, ERR, STOP |
| TEST_RESULT | VARCHAR | m_strTestResult | 작업 결과 |
| ERR_MSG | VARCHAR | m_strErrMsg | 에러메시지 |
| RUN_DATE | VARCHAR | m_strRunDate | 작업일(시간) |
| REQ_PROD_SEQ | VARCHAR | m_strReqProdSeq | 수행 SR |
| EXE_CD | VARCHAR | m_strExeCd | 수행 INST NUMBER (실행 주소의 exeSeq) |
| PREF_RANK | VARCHAR | m_strPrefRank | 수행 INST 순서 |
| CHORD_ID | VARCHAR | m_strChordId | CHORD ID (크롤링은 chordToken) |
| CHORD_NM | VARCHAR | m_strChordNm | CHORD 명 (작업 목록 테스트명) — 크롤링은 systemId + " 추출", UI 테스트는 `bcdChordBasDTO.chord_Nm` |
| CHORD_TYPE | VARCHAR | m_strChordType | CHORD 타입 |
| CHORD_SBST | VARCHAR | m_strChordSbst | CHORD 상세정보 |
| RESERVE_DATE | VARCHAR | m_strReserveDate | 예약일(시간) (구 START_DATE) |
| RESOURCE | VARCHAR | m_strResource | UI 테스트 시스템 아이디 (`UI_SYSTEM`) |
| SYS_TRTR_ID | VARCHAR | m_strSysTrtrId | 수행인 (지금은 저장하지 않음 — 설정의 인증 아이디 삭제) |

### TEST_TASK_DTL — 작업 동작 테이블 (객체: TestTaskDtlDTO)
작업에서 필요한 테스트 동작들이 저장된다. TEST_TASK_LIST의 자식 테이블.
- **FK:** TASK_ID → TEST_TASK_LIST(TASK_ID)
- **NOT NULL:** TASK_ID, DATA_SEQ, ACT_NO, ACT_TYPE, ACT_STATE
- **INDEX:** `TEST_TASK_DTL_1IDX` (TASK_ID, DATA_SEQ, ACT_NO) UNIQUE

| 컬럼 | 타입 | 멤버변수 | 설명 |
|---|---|---|---|
| TASK_ID | VARCHAR | m_strTaskId | 작업아이디 (FK) |
| DATA_SEQ | INTEGER | m_nDataSeq | 작업 SEQ, 같은 작업을 여러 번 반복할 때 사용 (기본값 0) |
| ACT_TYPE | VARCHAR | m_strActType | 동작 타입 |
| ACT_RESULT | VARCHAR | m_strActResult | 동작 결과 (메인 UI 표의 "결과") |
| ACT_STATE | VARCHAR | m_strActState | 동작 상태 |
| ELM_ID | VARCHAR | m_strElmId | HTML ELEMENT 아이디 |
| INPUT_VALUE | VARCHAR | m_strInputValue | INPUT 값 |
| DELAY_TIME | INTEGER | m_nDelayTime | 지연 시간(초) (기본값 2) |
| CAPTURE_IND | VARCHAR | m_strCaptureInd | 캡처 여부 |
| ACT_SBST | VARCHAR | m_strActSbst | 동작 상세설명 (메인 UI 표의 "테스트명") |
| ACT_NO | INTEGER | m_nActNo | 동작 순서 |
| ACT_RST_SBST | VARCHAR | m_strActRstSbst | 동작 결과 상세 |
| ELM_TAG | VARCHAR | m_strElmTag | HTML ELEMENT TAG |
| ELM_NM | VARCHAR | m_strElmNm | HTML ELEMENT NAME |
| ELM_TYPE | VARCHAR | m_strElmType | HTML ELEMENT TYPE / XPATH |
| ELM_SEQ | VARCHAR | m_strElmSeq | HTML ELEMENT SEQ |
| ELM_CLASS | VARCHAR | m_strElmClass | HTML ELEMENT CLASS |
| INNER_TEXT | VARCHAR | m_strInnerText | HTML ELEMENT INNERTEXT |
| ERROR_CLASS | VARCHAR | m_strErrorClass | 에러 CLASS |
| ERROR_MSG | VARCHAR | m_strErrorMsg | 에러 메시지 |
| PAGE_NO | VARCHAR | m_strPageNo | 화면 번호 |
| TARGET | VARCHAR | m_strTarget | 화면 아이디 (MAIN, ...) |

- STEP_SEQ는 정의서의 "삭제할 것 → ACT_NO로 통합"에 따라 만들지 않음

### TEST_COMM_LIST — 공통 테이블 (객체: TestCommDTO)
런처에서 필요한 정보들이 저장된다.
- **INDEX:** `TEST_COMM_LIST_1IDX` (UPR_DIV_KEY, META_KEY) UNIQUE

| 컬럼 | 타입 | 멤버변수 | 설명 |
|---|---|---|---|
| META_KEY | VARCHAR | m_strMetaKey | KEY 아이디 |
| UPR_DIV_KEY | VARCHAR | m_strUprDivKey | 구분키/용도 |
| SYS_RECD_CRET_DT | VARCHAR | m_strSysRecdCretDt | 등록일 |
| SYS_RECD_CHG_DT | VARCHAR | m_strSysRecdChgDt | 수정일 |
| DIS_NM | VARCHAR | m_strDisNm | 제목 |
| ALIAS_NM | VARCHAR | m_strAliasNm | 추가 제목 |
| META_VALUE | VARCHAR | m_strMetaValue | 값 |
| VALUE_DESC | VARCHAR | m_strValueDesc | 상세 설명 |

## 명세 해석 / 임시 결정 사항
사용자 확인 전까지 아래 기본안으로 구현했다. 확정되면 이 표를 고친다.

| 항목 | 현재 구현 |
|---|---|
| 실행 주소 → 컬럼 | **확정:** TASK_ADR = 주소 전체(웹이 보낸 원래 모양, 인코딩 유지). reqProdSeq→REQ_PROD_SEQ, exeSeq→EXE_CD, chordId→CHORD_ID, chordType→CHORD_TYPE |
| 주소 파싱 | **확정:** 첫 `?` 다음부터, `&`로 나누고 각 조각을 첫 `=`로 나눔, 값만 디코딩 (`LaunchUrlParser.parseParams`) |
| Windows가 넣는 `start/?` | **확정:** 저장할 때 `/`를 빼서 `start?`로 되돌림 |
| `mode=CRAWLING` | **확정:** TASK_TYPE=CRAWLING, 크롤링 실행기 사용 |
| `systemId` | CHORD_ID (CRAWLING 필수). 그 밖의 파라미터는 컬럼에 저장하지 않음 (TASK_ADR에서 `parseParams`로 꺼내 씀) |
| 서버 정보 API | `POST {domain}/api/ext/retvUiTestInfo` (2026-11-30 변경, 이전 `/api/launcher/getServerData`), 요청 keyValueListDTO 형식(`systemId`, `TYPE`) **확정**, 응답 키 `systemNm`·`systemUrl`(필수)·`loginYn` — 서버 미구현이라 런처가 먼저 정함 |
| 크롤링 실패 상태 | 서버 API 통신 실패·로그인 실패·크롤링 실패 모두 → N·ERR (**확정** 2026-12-02 — 로직에서 FAIL 상태는 쓰지 않음, 성공/실패는 결과에만) |
| 로그인 안내 창 | 항상 위, X(닫기)도 [확인]과 같음, 로그인이 끝나면 자동으로 닫힘 |
| API 토큰 전송 | `Authorization: Bearer <토큰>` |
| 설정 [인증] | API 토큰으로 인증. 서버 인증 API가 없어 **임시로 토큰이 비어 있지 않으면 성공** (서버 생기면 연결) |
| SYS_TRTR_ID(수행인) | 인증 아이디 삭제로 지금은 저장하지 않음 |
| `chordToken` 저장 위치 | CHORD_ID |
| UITEST 작업의 DTL_TYPE | PLAYWRIGHT |
| CRAWLING 작업의 DTL_TYPE | PLAYWRIGHT (**확정** 2026-12-03) |
| TASK_ID 생성 규칙 | **확정:** `Util.makeTaskId()` = `yyyyMMddHHmmss` + 순번(런처 시작 시 1000부터 1씩 증가), 예: `202611261839261000` |
| 메인 UI 표의 "테스트명" / "결과" | TEST_TASK_DTL.ACT_SBST / ACT_RESULT |
| 예약 작업 상태 흐름 | 등록 RDY → 예약 시간 도달 시 WAIT + 예약 QUEUE에 추가 → WRK → 종료 상태 |
| 예약 작업 실행기 | UI TEST 실행기 사용 |
| 메인 UI에 표시할 작업 | WRK 작업. 작업이 끝나도 다음 작업이 시작될 때까지 마지막 작업을 계속 보여줌 |
| 오류 Dialog 대상 | 메인 UI에 표시 중인 작업 (ERR_MSG + 동작별 ERROR_MSG) |
| 웹 실행 주소 등록 시점 | 런처 시작 시 LINK_REGST_IND=Y이면 등록, N이면 해제 (현재 사용자 레지스트리, 관리자 권한 불필요) |
| 중복 실행 | 두 번째 실행은 `127.0.0.1:47321`로 기존 런처에 주소를 넘기고 종료 |
| 설치 경로 계열(INSTALL/NODEJS/PLAYWRIGHT/SAVE_PATH) | 시작할 때마다 현재 폴더 기준으로 다시 계산해 저장 |
| Node.js | **확정:** 런처 폴더에 Node.js를 따로 넣어 배포한다 (`설치폴더\node`, NODEJS_PATH). PC에 설치된 Node.js는 쓰지 않는다 |

## 개발 이력

### 2026-11-06 — v0.1.0 기본 골격
- Python 3.12.10 설치 (winget, 사용자 범위)
- `main.py` 작성: 기능 없는 GUI 골격 (헤더 / 사이드바 / 콘텐츠 / 상태바)
- `build.bat` 작성, PyInstaller로 `dist\KTOPIA.exe` 빌드 (약 11MB)
- 실행 확인: "KTOPIA Launcher" 창이 정상적으로 열림
- `doc/DEVELOPMENT.md` 개발 문서 생성
- DB로 SQLite 사용 결정: Python 내장 `sqlite3` 모듈 동작 확인 (추가 설치 없음)
- DB 파일명 `ktopia.db`로 결정, `db.py` 추가 (연결 함수 `connect()`, 초기화 `init_db()`)
- `main.py` 시작 시 `db.init_db()` 호출 → exe 옆에 `ktopia.db` 자동 생성
- exe 재빌드 및 실행 확인: `dist\ktopia.db` 생성됨 (KTOPIA.exe 약 12MB)
- DB 위치를 `resource\db\ktopia.db`로 변경 (`db.py`의 `DB_DIR`, 폴더 자동 생성)
  - `resource\db` 폴더 생성, 기존 `dist\ktopia.db`(빈 파일) 삭제
  - exe 재빌드 및 실행 확인: `dist\resource\db\ktopia.db` 생성됨
- 테이블 3개 생성: TEST_TASK_LIST, TEST_TASK_DTL, TEST_COMM_LIST (+ 인덱스 4개)
  - 외래키 활성화 (`PRAGMA foreign_keys = ON`)
  - TEST_TASK_DTL의 STEP_SEQ는 정의서 지시대로 제외 (ACT_NO로 통합)
  - 검증: 부모 없는 TEST_TASK_DTL 입력이 외래키 오류로 거부됨, 기본값 DEVICE=PC / DATA_SEQ=0 / DELAY_TIME=2 확인
  - exe 재빌드 및 실행 확인: `dist\resource\db\ktopia.db`에 테이블 3개 생성됨
- SQL을 XML로 분리
  - `resource\db\initSql.xml` 생성: 테이블 3개 + 인덱스 4개 생성 SQL을 `db.py`에서 옮김 (version 1)
  - `resource\db\mainSql.xml` 생성: 데이터 변경 SQL용
  - `build.bat` 수정: 빌드 후 XML 두 개를 `dist\resource\db\`로 복사
  - 빈 DB 두 개(소스용, exe용)를 지우고 XML로 다시 생성해 확인: 테이블 3개, 인덱스 4개, 외래키, DB 버전 1
- 개발 의의 정리 (UI TEST·DB 테스트·크롤링, 웹 주소로 실행, Playwright TypeScript)

### 2026-11-06 — 기본 명세 구현 (객체·실행 방법·작업 원리·UI·설정)
- **코드 규칙 적용:** `D:\pefer\bchord_202608\doc\CodeConvention_java.md`를 Python에 맞춰 적용 → [CodeConvention_python.md](CodeConvention_python.md)
  - camelCase 메서드, 헝가리언 접두사(`str`, `n`, `lst`, `map`, `o` …), 멤버 `m_`, 클래스 변수 `s_`, 탭 들여쓰기
  - 클래스당 파일 1개(파일명 = 클래스명), 람다·메서드 체이닝 금지, 소스 주석 없이 `doc/spec/<클래스명>.md`에 명세
  - 예외는 경계(작업 1건 실행, UI 이벤트, 스레드 루프, 시작점)에서 받아 처리
  - 기존 `db.py` → `DatabaseUtil.py`, 기존 화면 골격(`main.py`의 Launcher) → `WorkDialog.py` 등으로 재작성
- **객체:** `TestTaskDTO`, `TestTaskDtlDTO` — 컬럼별 멤버변수(`m_strTaskId`, `m_nActNo`)와 get/set 함수
- **DB 접근:** `TestTaskDAO`, `TestTaskDtlDAO`, mainSql.xml에 SQL 5개 추가 (바인드 변수 `:task_Id` 형식)
- **실행 방법:** `ktopia://start?...` 레지스트리 등록(`ProtocolRegistry`), 주소 해석(`LaunchUrlParser`), 중복 실행 시 기존 런처로 전달(`SingleInstanceServer`)
  - reqProdSeq·exeSeq·chordId → STANDARD(UI TEST), chordToken → VALIDATION(크롤링)
- **작업 원리:** `ManageTestTaskList` — 기본/예약 QUEUE 2개, INTERRUPT FLAG, `startTask()`, 한 번에 하나만 실행, 상태 RDY/WAIT/WRK/CMP/FAIL/ERR/STOP
  - `ReservationScheduler`: 10초마다 예약 시간 확인, RESERVATION_USE=Y이면 RESERVATION_CHECK_TIME(분)마다 예약 API 조회
- **UI:** `WorkDialog`(메인, 크기 고정, 최소화·닫기만, 닫아도 트레이에 남음), `TaskListDialog`, `ReservationListDialog`, `ErrorDialog`, `ConfigDialog`, `TrayIcon`(열기(O)/작업목록(T)/설정(C)/종료)
  - 자식 Dialog는 모달: 열려 있는 동안 부모 조작 불가
  - 작업 상태가 바뀌면 상태표시·메인 화면·열린 목록이 자동 갱신
- **설정:** `LauncherConfig` — `config.properties`, 없으면 기본값으로 생성하고 첫 실행 시 설정 창을 띄움
  - 적용 버튼은 변경이 있을 때만 활성화, 인증 아이디는 인증 후에만 적용 가능
- **임시 구현(내용 미정):** UI TEST(Playwright) 실행, 크롤링 실행, 예약 조회 API, 인증 API
  - 실행기는 3초 기다린 뒤 결과 "…미구현"으로 CMP 처리, 예약 API는 빈 목록, 인증은 아이디가 있으면 성공
- **검증:** 임시 폴더 복사본으로 기능 검사 22개 통과
  - 설정 기본값 생성·재로딩, 주소 해석(두 예시 주소 + 잘못된 주소 3종), TASK_ID 1000개 중복 없음
  - 실행 순서: 진행 중 작업 → 예약 QUEUE → 기본 QUEUE, INTERRUPT FLAG 설정·해제
  - 강제종료 → STOP, 실행 중 예외 → ERR + 에러메시지, 목록 조회 정렬, 외래키
  - 메인/작업목록/오류/설정 화면 캡처 확인
- **exe 빌드·실행 확인:** `build.bat`에 pystray 모듈 포함, `dist\KTOPIA.exe` 약 20MB
  - 첫 실행: `dist\config.properties` 기본값 생성, `HKCU\Software\Classes\ktopia` 등록 (`"D:\ktopiaLauncher\dist\KTOPIA.exe" "%1"`)
  - Windows에서 `ktopia://` 예시 주소 2개 호출 → 새 실행이 주소를 기존 런처로 넘기고 종료 → STANDARD/PLAYWRIGHT, VALIDATION 작업으로 등록·CMP 처리 확인
  - Windows가 주소를 `ktopia://start/?...` 형태로 넘기는 것 확인 (처리됨)
- **실행 주소 파라미터 확정:** UI TEST의 chord ID는 `chordId`만 받는다 (예시 주소의 `chord=`는 명세 오기로 확인, 별칭 처리 제거). `chord=`만 있으면 작업 타입을 알 수 없다는 안내가 나온다
- **소스 정리 시작:** `src/main` 아래 `ui`, `playwright`, `util`, `secure`, `dto`, `database` 폴더 생성 (아직 비어 있음, 소스 이동 전)
  - `src/main/ui` 아래 `dialog`(창), `tray`(트레이), `common`(dialog와 tray가 함께 쓰는 것만 — IconFactory, UiAction 예정) 생성
- **소스 정리 완료:** 루트의 소스 35개를 `src/main` 아래 폴더로 이동 (구조는 위 "폴더 구조")
  - 파일이 하나뿐인 폴더는 두지 않기로 함: `config`·`api` 대신 `engine`, `ui/tray`·`ui/common` 대신 `ui` 바로 아래 (빈 폴더 삭제)
  - 폴더마다 `__init__.py` 추가, import를 `from util.DateUtil import DateUtil` 형태로 변경 (74곳)
  - `main.py`는 루트에 두고 `src/main`을 import 경로에 추가
  - `PathUtil.getAppDir()`: 소스 실행 시 `src/main/util`에서 세 단계 위(프로젝트 루트)를 기준으로 계산 → `resource/db`, `config.properties`, `log` 위치는 그대로
  - `ProtocolRegistry`: 소스 실행 시 등록 명령이 루트의 `main.py`를 가리키도록 수정
  - `build.bat`: `--paths src\main` 추가
  - 명세서를 `doc/spec/<폴더>/<클래스명>.md`로 이동, 링크 수정
  - 검증: 기능 검사 22개 통과, exe 재빌드 후 `ktopia://` 주소 호출 → 작업 등록·CMP 확인, 로그 이름이 `playwright.UiTestRunner`처럼 폴더 포함으로 바뀜
- **`playwright` 폴더 → `runner`로 이름 변경:** Python용 Playwright 패키지(`pip install playwright`)와 이름이 겹쳐 import가 꼬일 수 있어서. `TaskRunner` import, 명세서 폴더(`doc/spec/runner`) 함께 변경
- **Node.js 배포 방식 확정:** 런처 폴더에 Node.js를 따로 넣어 배포 (PC에 설치된 Node.js v24.13.1은 쓰지 않음)

### 2026-11-09
- **작업목록 컬럼 변경:** 등록일시 대신 작업일(RUN_DATE)을 **"수행시간"**으로 표시 (`TaskListDialog._getColumnDefs`, `TaskHistoryDialog`에 `COLUMN_RUN_DATE` 추가). 정렬은 그대로 최근 등록순. 예약목록은 변경 없음
  - 처음엔 "수행완료시간"으로 했으나 RUN_DATE는 작업 **시작** 시각이라 "수행시간"으로 바꿈. RUN_DATE 저장 시점과 테이블 구조는 바꾸지 않기로 결정
  - 대기(RDY) 중인 작업은 수행시간이 비어 있다
  - 화면 캡처 확인, exe 재빌드 후 `ktopia://` 호출로 작업 등록·RUN_DATE 저장 확인
- **예약목록 컬럼 변경:** 등록일시 제거, 순서를 **No, 테스트명, 상태, 결과, 예약일시, 수행시간**으로 변경. No는 화면 순서 1~N (`TaskHistoryDialog.COLUMN_NO`, 가운데 정렬). 정렬은 그대로 최근 등록순
- **작업목록 컬럼 순서 변경:** **No, 테스트명, 작업타입, 상태, 결과, 수행시간** (No는 예약목록과 같은 방식)
- **중복 실행 시 메인 창 열기 확인 (코드 변경 없음):** 이미 실행 중일 때 `KTOPIA.exe`를 다시 실행하면 새 런처는 뜨지 않고 기존 런처의 메인 창(WorkDialog)이 열림
  - 확인: 메인 창이 닫기 버튼으로 숨겨진 상태 / 최소화 상태 / 다른 창 뒤에 있는 상태 모두 다시 보임, 프로세스는 늘지 않음 (onefile exe라 원래 2개)
  - 숨겨졌거나 다른 창 뒤에 있던 경우 Windows 정책상 맨 앞(포커스)까지는 오지 않을 수 있음 → 사용자 결정으로 맨 앞으로 올리는 처리는 넣지 않음

### 2026-11-25
- **화면 디자인 변경 (ttkbootstrap, 밝은 테마 flatly)**
  - 견본 비교: ① sv-ttk(테마만) ② ttkbootstrap(테마 + 꾸밈) → ② 밝은 테마 선택
  - 사용자 조정: 상단 남색 머리글 띠 제거, 테스트 명·내용은 원래 배치 유지, 창 크기 유지, 글자 10pt → 9pt, 버튼 작게(고정 폭 제거, 여백 (10,2))
  - `ui/UiTheme.py` 추가: 테마·글꼴·표 줄 높이·버튼·상태 색 규칙을 한곳에 모음
  - WorkDialog: `ttkbootstrap.Window`로 변경, 표 머리글 남색, 동작 결과 성공/실패 색과 `✔`/`✖`, 하단 상태 점(●) 색, 버튼 구분(작업목록 강조, 오류 빨간 테두리, 예약목록 회색 테두리)
  - `setStatusMessage(strMessage, strStatus)`: 작업 상태에 따라 점 색 변경 (KtopiaLauncher가 상태 전달, 잘못된 실행 주소는 빨강)
  - ChildDialog: `ttkbootstrap.Toplevel`로 변경 (메인의 K 아이콘 그대로 사용)
  - 작업목록·예약목록: 행 글자색 = 작업 상태 색, 상태 칸 `● 완료` 형식(`TaskStatus.getName` 추가), 일부 칸 가운데 정렬
  - 오류: 텍스트 영역 테두리·여백, 설정: Y/N 항목을 켜고 끄는 스위치로, 버튼 스타일 통일
  - DPI: 지금처럼 Windows 배율(이 PC 125%)로 창 전체를 확대 (`high_dpi=False`). 견본 캡처는 배율을 끈 상태로 찍어서 실제보다 작게 보였음
  - `build.bat`에 ttkbootstrap 설치 추가, exe 약 21MB
  - 검증: 코드 규칙 점검(람다·체이닝·주석·탭) 이상 없음, 기능 검사 22개 통과, 5개 창 캡처 확인, exe 실행 후 `ktopia://` 작업 등록·CMP 및 화면 확인
  - ⚠ 동작 결과(ACT_RESULT)의 성공/실패 판단은 결과값 형식이 정해지지 않아 `성공/SUCCESS/PASS/OK/Y/CMP`, `실패/FAIL/ERROR/ERR/N` 단어로 임시 판단

### 2026-11-26
- **크롤러 패키지(crawling) 설치** — 크롤링은 Java판 jar 대신 Python판 `crawling`(D:\pefer\crawling-py)을 쓰기로 함 (Java 설치 불필요, 콘솔 입력 없는 `CrawlerEngine` API)
  - `D:\pefer\crawling-py\dist`의 whl 5개를 프로젝트 `lib\`로 복사: crawling 0.1.0, playwright 1.63.0, greenlet 3.5.6(cp312), pyee 13.0.1, typing_extensions 4.16.0
  - `lib\`에서만 설치(`--no-index`, 인터넷 사용 안 함) → Python 3.12 환경에 설치됨
  - 확인: `src\main`을 import 경로에 넣은 상태에서 `crawling`, `playwright` 정상 import (런처 폴더와 이름 겹침 없음), Playwright 드라이버(node.exe) 포함, crawling 리소스(js, prompt) 포함
  - Java판 jar(`D:\pefer\crowling\target\lib`)는 복사하지 않음
  - **아직 하지 않은 것:** `CrawlingRunner` 연결, exe 빌드 옵션(crawling 리소스·Playwright 드라이버 포함), `requirements.txt`
- **리허설 문제 수정: `ktopia://start?...` 호출 시 작업이 add되지 않음**
  - 원인: 리허설 주소 `ktopia://start/?domain=…&systemId=UI_SYSTEM_261126141219738&mode=CRAWLING`의 `mode=CRAWLING`을 몰라 "작업 타입을 알 수 없습니다"로 거부 → insert 안 됨 (로그로 확인)
  - TaskType에 **CRAWLING** 추가 (`mode=CRAWLING` → CRAWLING, CrawlingRunner로 실행)
  - TASK_ADR에 **주소 전체** 저장 (이전: domain 값만). Windows가 `start?`를 `start/?`로 바꿔 넘기므로 저장 때 원래 모양으로 되돌림 (`restoreOriginalUrl`)
  - 주소 파싱을 직접 구현: 첫 `?` 다음 → `&` → 첫 `=` → 값 디코딩 (`parseParams`, 실행기에서도 쓰도록 공개)
- **`Util.makeTaskId()` 추가** (`util/Util.py`): `yyyyMMddHHmmss` + `digit_seq`(클래스 변수 `s_nDigitSeq`, 1000부터, 호출마다 +1). 기존 `TaskIdGenerator` 삭제, `DateUtil.getNowTimestamp()`로 변경
- **런처 시작 init 추가** (`WorkDialog.init()`, 메인 창 생성 직후 KtopiaLauncher가 호출)
  1. 런처 버전 체크 — `SystemApiClient.fetchLatestVersion` (임시: 항상 최신), 버전 상수 `LauncherConfig.LAUNCHER_VERSION = 0.1.0`
  2. `DatabaseUtil.initMappingQuery()` — mainSql `type` S → selectQueryMap, I/U/D → executeQueryMap, initSql → systemQueryMap. `selectRows`/`executeUpdate`는 각 맵에서만 찾음. 기존 `getSql` 삭제
  3. Node.js 설치 체크 — `NODEJS_PATH\node.exe` (`engine/LauncherEnvironment.py`)
  4. Playwright 설치 체크 — `PLAYWRIGHT_PATH\node_modules\@playwright\test\package.json`
  5. 구동할 작업 체크 — `checkReadyTasks()`: DB의 RDY 작업을 기본 QUEUE로 (런처 재시작 시 남은 작업 처리)
  6. 예약 작업 체크 — `checkReservedTasks()`: DB의 RDY·WAIT 예약 작업을 불러와 시간이 된 것은 실행
  - 결과는 로그 `init 1`~`init 6`과 상태 표시("초기화 완료 (Node.js 없음, Playwright 없음)")
- mainSql.xml: `selectTaskList`에 빠져 있던 `type="S"` 추가, `selectReadyTaskList`·`selectPendingReservationList` 추가
- 검증: 기능 검사 22개 통과 (쿼리 맵 분류, makeTaskId 형식·순번, 리허설 주소 → CRAWLING·RDY·insert·실행, 주소 복원, 파싱 규칙, 재시작 시 남은 RDY·예약 작업 처리·중복 없음), 코드 규칙 점검 이상 없음
  - exe: Windows로 리허설 주소와 UI TEST 주소 호출 → 두 작업 모두 insert·CMP, TASK_ADR이 `ktopia://start?…`(웹이 보낸 모양)로 저장, 로그에 init 1~6 확인
- **문서:** [KTOPIA_설계서.md](KTOPIA_설계서.md), [CodeConvention_python.md](CodeConvention_python.md), 클래스별 명세서 36개 [spec/](spec/)

### 2026-11-26 — 프로젝트 이름 가칭 변경
- **프로젝트 폴더 `D:\ktopiaLauncher` → `D:\PLauncher`** (PLauncher는 가칭. 이름이 확정되면 그때 전부 바꾼다)
  - 바꾼 범위: 프로젝트 폴더 이름, 문서 속 폴더 이름·경로 (폴더 구조 그림, 설계서 설정 화면 그림)
  - 그대로 둔 것: 실행 파일 `KTOPIA.exe`, 창·트레이 이름 "K-TOPIA Launcher", 웹 실행 주소 `ktopia://`, `ktopia.db`·`ktopia.log`, 클래스 이름 `KtopiaLauncher`, 개발 이력 속 당시 경로
  - 코드는 폴더 이름을 쓰지 않아 수정 없음. `config.properties` 경로와 `ktopia://` 레지스트리 등록은 새 위치에서 처음 실행할 때 자동으로 다시 잡힌다
  - 설계서 5.6 설정 화면 그림이 뒤섞여 있던 것(Playwright 경로·캡처 저장 경로 줄)을 원래 순서로 복구
- **GitHub 저장소 첫 커밋:** https://github.com/ginni023/PLauncher (`main` 브랜치, 첫 커밋 `b8c3c1a`)
  - `.gitignore`로 제외: `__pycache__`, `build/`·`dist/`·`*.spec`(빌드 결과), `log/`, `config.properties`(PC마다 다름), `resource/db/ktopia.db`(로컬 데이터 — 테이블은 initSql.xml로 다시 생성), 배포 때 넣는 `node/`·`playwright/`·`screenShot/`·`auth/`·`crawl-output/`
  - `lib/`의 whl(약 37MB, 대부분 Playwright)은 오프라인 설치용이라 저장소에 포함

### 2026-11-27
- **VS Code 디버깅 설정 추가:** `.vscode/launch.json` — F5 실행 방식 4개 (그냥 실행 / CRAWLING 주소 / UI TEST 주소 / 주소 직접 입력). 사용법은 "실행 / 빌드 방법" 참고
  - VS Code Python 확장(Python, Python Debugger, Pylance) 설치 확인
- **런처 버전을 `.launcher` 파일에서 읽도록 변경:** 버전 상수 `LauncherConfig.LAUNCHER_VERSION`(0.1.0) 삭제 → `LauncherConfig.readLauncherVersion()`
  - `.launcher` 위치: 실행 파일 기준 폴더 (소스 실행 = 프로젝트 루트, exe = exe 옆). 내용은 버전 문자열만 (현재 `1.0`), 앞뒤 공백·줄바꿈·UTF-8 BOM 무시
  - 파일이 없으면 init 1단계에서 버전 체크를 건너뛰고 상태 표시에 "버전 파일(.launcher) 없음"
  - `build.bat`: 빌드 후 `.launcher`를 `dist\`로 복사
  - 검증: 파일 없음 / `1.0` / 줄바꿈 / BOM 4가지 통과, 기존 기능 검사 통과, exe 로그 `init 1 version : current 1.0`
- **`TestCommDTO` 추가:** TEST_COMM_LIST 대응 객체 (`src/main/dto/TestCommDTO.py`), TestTaskDTO와 같은 형식 — 컬럼별 `m_strXxx`·get/set, `COLUMNS`, `fromRow()`, `toParams()` (바인드 변수 `:meta_Key` 등)
  - 명세: [spec/dto/TestCommDTO.md](spec/dto/TestCommDTO.md)
- **TEST_COMM_LIST SQL 추가 (mainSql.xml):** `insertTestComm`(I), `updateTestComm`(U), `selectTestCommList`(S), `selectTestComm`(S) — 바인드 값은 `TestCommDTO.toParams()` 그대로
  - 수정·1건 조회 조건은 유니크 인덱스(UPR_DIV_KEY, META_KEY), 등록일(SYS_RECD_CRET_DT)은 수정하지 않음
  - 검증: 메모리 DB에서 등록 → 수정(1건) → 목록·1건 조회 확인, `initMappingQuery()` 로딩 확인. 아직 부르는 DAO는 없음
- **mainSql.xml 정리:** 모든 SELECT의 `*`를 컬럼 명시로 변경 (테이블 정의 순서)
  - 날짜 값은 기존처럼 바인드 변수(`:sys_Recd_Cret_Dt`, `:run_Date` 등)로 넣는다 — SQLite에는 `sysdate()`가 없어서 쓰지 않음
  - 검증: 임시 DB에서 작업 등록·상태 변경·조회 4종·동작 목록·공통 정보 등록/수정/조회 확인, 기존 기능 검사 통과
- **TEST_TASK_DTL SQL 추가 (mainSql.xml):** `selectTestTaskDtl`(S), `insertTestTaskDtl`(I), `updateTestTaskDtlResult`(U) — 바인드 값은 `TestTaskDtlDTO.toParams()` 그대로 (객체는 기존 DTO, 컬럼 22개 일치 확인)
  - 1건 조회·수정 조건은 유니크 인덱스(TASK_ID, DATA_SEQ, ACT_NO)
  - 검증: 임시 DB에서 동작 2건 등록 → 결과 수정 → 목록·1건 조회 확인, 없는 TASK_ID 등록은 외래키 오류. DAO 함수는 아래 이름 변경 때 추가
- **TEST_TASK_DTL 이름 정리 (`TestTaskDtl`로 통일):**
  - 객체 `TestInfoDTO` → `TestTaskDtlDTO` (`src/main/dto/TestTaskDtlDTO.py`), DAO `TestInfoDAO` → `TestTaskDtlDAO` (`src/main/database/TestTaskDtlDAO.py`), 명세 파일도 같이 변경
  - SQL id: `selectTestInfoList` → `selectTestTaskDtlList`, `selectTestInfo` → `selectTestTaskDtl`, `insertTestInfo` → `insertTestTaskDtl`, `updateTestInfoResult` → `updateTestTaskDtlResult`
  - `TestTaskDtlDAO`에 함수 추가: `selectTestTaskDtl(oDtl)`(없으면 None), `insertTestTaskDtl(oDtl)`, `updateTestTaskDtlResult(oDtl)` — 기존 `selectTestTaskDtlList(strTaskId)`와 함께 mainSql 4개 모두 사용
  - WorkDialog·ErrorDialog는 새 DAO 이름으로 변경 (변수 `lstInfos`/`oInfo` → `lstDtls`/`oDtl`)
  - 검증: 임시 DB에서 DAO로 등록 2건 → 결과 수정 → 목록·1건 조회(없는 건 None), 기존 기능 검사·코드 규칙 점검 통과
- **크롤링 업무 구현 (CrawlingRunner):** whl `crawling` 패키지의 `CrawlerEngine`을 그대로 사용 (엔진은 만들지 않음)
  - 주소 `ktopia://start?domain=…&mode=CRAWLING&systemId=…` — `systemId`는 CHORD_ID에 저장, CRAWLING인데 없으면 잘못된 주소
  - 순서: WRK → `SystemApiClient.getServerData(domain, systemId, type)` → 응답을 멤버변수 map·작업 객체에 저장 → `loginYn` N이면 바로 / Y면 `CrawlerEngine.login()` + **로그인 안내** 창([확인] → 완료) → TEST_COMM_LIST에 시스템 정보 저장(`PL_UI_SYSTEM_INFO`, 있으면 수정) → `CrawlerEngine.crawl()` → 결과 보내기(**지금은 콘솔에 "보내기"만**) → Y·CMP → 다음 업무(startTask)
  - 서버 API 통신 실패(모든 서버 API)는 결과 N, 상태 ERR — `ManageTestTaskList._runTask` 경계에서 결과 N도 저장. 로그인·크롤링 실패는 N·FAIL
  - 새 클래스: `TestCommDAO`, `TaskResult`(Y/N), `LoginGuideDialog`. 변경: `SystemApiClient`(getServerData·postJson, JSON POST `/api/launcher/getServerData`), `ManageTestTaskList`(requestLogin·confirmLogin·finishLogin, 이벤트 LOGIN_REQUEST·LOGIN_DONE), `TaskRunner`·`UiTestRunner`(oTaskManager 인자), `LaunchUrlParser`, `KtopiaLauncher`, `WorkDialog`(openLoginGuide·closeLoginGuide)
  - `crawler.properties`(런처 폴더)로 엔진 설정, `authDir`·`outputDir` 상대 경로는 런처 폴더 기준
  - `build.bat`: `--collect-all crawling --collect-all playwright` 추가(KTOPIA.exe 약 59MB), 빌드 후 `crawler.properties`를 `dist\`로 복사
  - 검증: 가짜 서버로 서버 실패 → ERR/N, loginYn N → CMP/Y + 공통정보 등록, loginYn Y → 로그인 안내 확인 → CMP/Y + 공통정보 수정(sessionSaveDt), 크롤링 실패 → FAIL/N, systemUrl 없음 → ERR/N, 실제 CrawlerEngine으로 로컬 페이지 headless 크롤링 → COMPLETED. exe에서도 같은 주소로 끝까지(CMP/Y) 확인. 실제 서버(localhost:8082)는 API가 없어 지금은 ERR/N이 정상
- **설정: API 토큰 추가, 인증 아이디 삭제**
  - `API_TOKEN` 추가 — 서버 API 요청 때 `Authorization: Bearer <토큰>` 헤더로 보냄 (비어 있으면 헤더 없음). `SystemApiClient.setAuthToken()`으로 런처 시작·설정 [적용] 때 반영, 로그에는 토큰 값 대신 있음/없음만
  - 설정 창: "API 토큰" 칸(`*`로 가림) 옆에 [인증] — 토큰을 바꾸면 인증해야 [적용] 가능 (빈 값 허용). `SystemApiClient.authenticate(strDomain, strToken)`은 **임시** (비어 있지 않으면 성공)
  - 인증 아이디(`DEV_TRTR_ID`) 삭제 — 설정 키·칸 삭제, `LaunchUrlParser.parse(strUrl)` 인자 삭제, 작업의 SYS_TRTR_ID는 지금 저장하지 않음. 기존 config.properties의 `DEV_TRTR_ID` 줄은 다음 저장 때 빠짐
  - config.properties에 토큰 평문 저장 (암호화는 추후 `secure`)
  - 검증: 토큰 없음 → 헤더 없음, 저장한 토큰 → `Bearer` 헤더 전송, 토큰 변경 시 인증 전 [적용] 막힘, 예전 설정 파일의 DEV_TRTR_ID 제거, 기존 기능·크롤링 검사 통과
- `.gitignore`에 `crawler.properties`(PC별 크롤러 설정), `.vscode/settings.json`(개인 VS Code 설정) 추가

### 2026-11-30
- **로그를 콘솔에도 출력** (`LogUtil.setup()`)
  - 파일 로그(`log\ktopia.log`)에 더해 콘솔(stderr)에도 같은 형식으로 출력 — 소스 실행·VS Code 디버그 때 오류 위치(Traceback)를 바로 볼 수 있음. exe(창 모드)·`pythonw`는 콘솔이 없어 파일에만 기록
  - 잡히지 않은 오류도 기록: `sys.excepthook`(메인) → `uncaught error`, `threading.excepthook`(스레드) → `uncaught error in thread : <스레드 이름>` (Traceback 포함)
- **서버 API HTTP 오류 상세 기록** (`SystemApiClient.postJson`)
  - HTTP 오류 시 `api error : <주소> <상태코드> <응답 본문>`을 ERROR로 남긴 뒤 예외를 그대로 다시 던짐 (작업 결과 처리는 기존과 같이 N·ERR)
- 검증: 콘솔 출력, 스레드 오류 Traceback 출력 확인
- `SystemApiClient` domain 확인용 로그 (임시, 확인 후 주석 처리 예정): `fetchLatestVersion`·`fetchReservations`·`authenticate`·`getServerData`·`buildUrl` 맨 앞에서 `<메서드> domain : [<domain>]` 기록 (`getServerData`는 systemId·type, `buildUrl`은 path도). 대괄호로 앞뒤 공백·빈 값 확인 가능
- **API 인증 방식 확정:** config.properties의 `API_TOKEN`을 `Authorization: Bearer <토큰>`으로 모든 서버 API 요청에 넣음 (비어 있으면 헤더 없음). 헤더 추가를 `SystemApiClient.addAuthHeader(oRequest)`로 분리 — 앞으로 추가되는 API(결과 보내기·파일 업로드)도 이 메서드를 거침
  - 검증: 가짜 서버로 토큰 `  abc123  ` → `Bearer abc123`(앞뒤 공백 제거), 토큰 없음 → 헤더 없음
- **API 요청 본문 형식 확정:** `{"keyValueListDTO": {"keyValueDTO": [{"key": …, "value": …}, …]}}` — `SystemApiClient.buildKeyValueRequest(lstKeyValues)` 추가, `getServerData`는 `systemId`, `TYPE`(TASK_TYPE 값, 예 `CRAWLING`)을 이 형식으로 보냄 (이전 `{"systemId", "type"}`)
  - 검증: 가짜 서버로 본문 `{"keyValueListDTO": {"keyValueDTO": [{"key": "systemId", "value": "SYS1"}, {"key": "TYPE", "value": "CRAWLING"}]}}` 확인
- **API 공통 헤더 `User-Agent: Launcher`:** `SystemApiClient.addCommonHeaders(oRequest)` 추가 (User-Agent + `addAuthHeader()`), `postJson`이 이 메서드를 사용 — 앞으로의 API도 `addCommonHeaders()`를 거침
  - 검증: 가짜 서버에서 토큰 있음 → (`Bearer abc123`, `Launcher`), 토큰 없음 → (없음, `Launcher`)
- **API 응답 해석을 부른 쪽으로 이동:** `SystemApiClient.postJson`·`getServerData`는 응답 본문 문자열을 그대로 돌려줌 (JSON 파싱 삭제). `CrawlingRunner._parseServerData(strResponse)` 추가 — JSON 파싱, 객체가 아니면 ValueError (`ERROR_NOT_OBJECT`를 CrawlingRunner로 이동). 실패 처리(N·ERR)는 기존과 같음
  - 검증: 가짜 서버 응답이 str로 반환, 파싱 결과 dict, `[1,2]` → ValueError, JSON 아님 → JSONDecodeError
- **서버 응답 keyValueListDTO 파싱 → ManageTestTaskList에 저장**
  - `CrawlingRunner._parseServerData()`: 응답 `keyValueListDTO.keyValueDTO`의 `[{key, value}]` → map `{key: value 문자열}` (null → 빈 문자열, keyValueListDTO가 없으면 빈 map)
  - `ManageTestTaskList`: 멤버변수 `m_mapServerData = {}` (생성 때·`startTask` 때 새 map), `setServerData(mapData)`·`getServerData()`·`getServerValue(strKey)` 추가
  - `CrawlingRunner`: 자체 `m_mapServerData` 삭제, `_storeServerData` → `_applyServerData`(작업 객체에 systemNm·systemUrl 반영), `_getServerValue()`는 `oTaskManager.getServerValue()` 사용
  - 검증: keyValueListDTO 응답 → map·ManageTestTaskList 저장·작업 객체 반영 확인, 숫자 값 → 문자열, null → 빈 문자열, resultDTO만 있는 응답 → 빈 map → systemUrl 없음 ValueError
- **서버 정보 → TEST_COMM_LIST 업데이트 (크롤링 3단계):** 크롤링 URL이 없어 서버 API로 받아오는 것이므로, 이미 저장된 시스템 줄(UPR_DIV_KEY `PL_UI_SYSTEM_INFO` + META_KEY systemId)을 **업데이트만** 함 (등록 안 함)
  - `systemNm` → DIS_NM, `systemUrl` → ALIAS_NM, 수정일 기록 — META_VALUE·VALUE_DESC는 그대로
  - SQL `updateTestCommName`(mainSql.xml), `TestCommDAO.updateTestCommName()` 추가, `DatabaseUtil.executeUpdate()`가 바뀐 줄 수를 돌려줌
  - 해당 systemId 줄이 없으면 경고 로그만 남기고 계속 진행
  - `CrawlingRunner._saveServerData()`·`_createSystemInfo()` 추가 (`_saveSystemInfo`도 `_createSystemInfo` 사용)
  - `ManageTestTaskList.getServerValue()`: 키를 대소문자 구분 없이 찾음 (`SystemNm`·`systemURL`도 인식)
  - 검증: 임시 DB에서 기존 줄 → DIS_NM·ALIAS_NM·수정일만 바뀌고 META_VALUE·VALUE_DESC 유지, `SystemNm`·`systemURL` 키 인식, 없는 systemId → 경고·등록 안 함
- **시스템 정보 저장(4단계 `_saveSystemInfo`)도 업데이트만:** TEST_COMM_LIST는 1줄 = 1시스템, 런처는 등록(insert)하지 않음. `updateTestComm`(META_VALUE `loginYn:…,expMin:…`·VALUE_DESC·수정일), 줄이 없으면 경고 로그만. `TestCommDAO.updateTestComm()`이 바뀐 줄 수를 돌려줌. 줄 생성은 아래 `_createSystemInfoIfAbsent()`에서만
  - 검증: 임시 DB에서 loginYn N → `loginYn:N,expMin:0`·VALUE_DESC 없음, loginYn Y → `loginYn:Y,expMin:20`·`sessionSaveDt:…`, 없는 systemId → 경고·줄 수 1 그대로
- **시스템 줄 최초 생성:** `CrawlingRunner._createSystemInfoIfAbsent()` — 크롤링 시작(서버 API 호출 전)에 systemId로 TEST_COMM_LIST 조회(`selectTestComm`), **없을 때만** `insertTestComm`(META_KEY = systemId, UPR_DIV_KEY `PL_UI_SYSTEM_INFO`, 등록일). 이후 3·4단계는 모두 업데이트
- 서버 정보 API 경로 변경: `SystemApiClient.SERVER_DATA_PATH` `/api/launcher/getServerData` → `/api/ext/retvUiTestInfo`

### 2026-12-01
- **서버 정보의 `loginYn`도 TEST_COMM_LIST에 저장 (크롤링 3단계):** `_saveServerData()`가 DIS_NM·ALIAS_NM과 함께 META_VALUE도 업데이트 — `loginYn` Y → `loginYn:Y,expMin:20`, 그 외(N·없음) → `loginYn:N,expMin:0` (4단계와 같은 값). VALUE_DESC(세션 저장 일시)는 그대로
  - SQL `updateTestCommName` → `updateTestCommServerData`(META_VALUE 추가), `TestCommDAO.updateTestCommName()` → `updateTestCommServerData()`
  - `CrawlingRunner._isLoginRequired()` 추가 (3·4단계 공용, 키 대소문자 구분 없음)
  - 검증: 임시 DB에서 loginYn Y → `loginYn:Y,expMin:20`, `LOGINYN`=`n` → `loginYn:N,expMin:0`, 키 없음 → `loginYn:N,expMin:0`, 세 경우 모두 VALUE_DESC 유지
- **expMin은 저장된 값 유지:** loginYn Y일 때 META_VALUE의 expMin은 DB에 저장된 값을 조회해서 그대로 씀 (예: `loginYn:Y,expMin:40` → 40 유지). 저장된 expMin이 없거나 양의 정수가 아니면(0 포함) 기본값 20. loginYn N은 `loginYn:N,expMin:0`
  - `CrawlingRunner._buildMetaValue(bLoginRequired)`·`_findSavedExpMin()` 추가 — 3단계(`_saveServerData`)·4단계(로그인 후 세션 저장) 모두 사용. 상수 `META_VALUE_LOGIN` → `META_VALUE_LOGIN_PREFIX` + `DEFAULT_EXP_MIN`
  - 검증: 새 줄 → 20, 저장 40 → 40(3단계·로그인 저장 모두), 저장 0·expMin 없음 → 20, ` expMin : 35`(공백) → 35, N → `expMin:0`
- **시스템 줄은 한 번만 조회:** `_createSystemInfoIfAbsent()` → `_loadSystemInfo()` — 크롤링 시작 때 한 번 조회한 줄(없으면 생성한 줄)을 멤버변수 `m_oSystemInfo`에 보관. 3단계(`_saveServerData`)·4단계(`_saveSystemInfo`)·expMin 확인(`_getSavedExpMin`)은 DB를 다시 조회하지 않고 이 객체를 고쳐서 업데이트. `_createSystemInfo()`·`_findSavedExpMin()` 삭제
  - 검증: 한 번 실행(2-0~4단계)에 `selectTestComm` 1회, 위 expMin 7가지 결과 동일
- loginYn N이면 저장된 expMin과 상관없이 `expMin:0`으로 바꾸는 것으로 **확정** (코드 변경 없음)
- **로그인 로직: 저장된 세션이 유효하면 로그인 생략** (크롤링 4단계)
  - loginYn N: 로그인 프로세스를 아예 하지 않음 (기존과 같음)
  - loginYn Y: `CrawlingRunner._isSessionValid()` — 처음 조회한 줄(`m_oSystemInfo`)의 VALUE_DESC `sessionSaveDt`가 null·빈 값·형식 오류면 바로 로그인. `sessionSaveDt + expMin(분) > 현재 시각`이면 세션 유효 → 로그인 생략, 저장된 세션 json으로 크롤링(`crawl(login_required=True)`). 만료면 로그인 → 크롤러가 세션 저장 → `sessionSaveDt` 업데이트
  - **확정:** 세션 저장 일시 + expMin > 현재 시각이면 유효 → 로그인 생략, 만료되면 로그인 (처음 받은 명세의 부등호 방향을 사용자가 정정함)
  - expMin은 저장된 값(없으면 20) 사용 — `_getExpMinutes()`. VALUE_DESC·META_VALUE 항목 읽기는 `_findMetaItem(strText, strKey)`로 통일 (이후 `MetaValueUtil.findItem`으로 옮김)
  - `DateUtil.getNow()`·`parseDateTime()`·`addMinutes()` 추가
  - 검증: 세션 null·빈 값·형식 오류 → 로그인, 5분 전 저장(20분) → 생략, 25분 전(20분) → 로그인, 25분 전(40분) → 생략, 15분 전(expMin 없음 → 20) → 생략. expMin 저장 규칙 7가지 결과 동일
- **`.launcher` 파일이 없으면 자동 생성:** `LauncherConfig.readLauncherVersion()`이 버전 파일을 못 찾으면 `createVersionFile()`로 기본 버전 `1.0`(`DEFAULT_VERSION`)을 써서 만든 뒤 읽음 → init 1단계 버전 체크가 그대로 진행됨. "버전 파일(.launcher) 없음"은 파일이 비어 있을 때만
  - 배포 때 `.launcher`를 빠뜨려도 exe 옆에 생성됨
  - 검증: 임시 폴더에서 첫 호출 → 파일 생성·`1.0`, 두 번째 호출 → 기존 파일에서 `1.0`
- **UI 시스템 관리 창 추가 (트레이 "시스템 목록(S)"):** `SystemListDialog` — 제목 "UI 시스템 관리", 모양은 작업목록과 같음. 데이터는 `TestCommDAO.selectTestCommList("PL_UI_SYSTEM_INFO")`
  - 컬럼: No, 시스템명(DIS_NM), URL(ALIAS_NM), 설정(`⚙ 설정` 버튼 칸), 유효기간(sessionSaveDt + expMin — `~ 만료시각 (N분)` 초록 / `만료 …` 빨강 / `세션 없음 (N분)` / loginYn N이면 `로그인 없음`)
  - 설정 버튼은 처음엔 "준비 중" 안내만 → 아래 시스템 수정 창으로 바뀜
  - `UiAction.SYSTEM_LIST`, `KtopiaLauncher._dispatchUiAction`, `WorkDialog.openSystemList()` 추가
  - `CrawlingRunner._findMetaItem()` → 공용 `util/MetaValueUtil.findItem()`으로 옮김 (창과 크롤링이 같이 씀). `DateUtil.formatDateTime()` 추가
  - 검증: 샘플 4줄(유효·세션 없음·만료·로그인 없음) 표시·색상 확인, 세션 판단 7가지 결과 동일
- **시스템 수정 창 추가 ([설정] 버튼):** `SystemEditDialog` — 시스템명·URL은 disabled 텍스트 박스, **세션 유효기간(분)만 수정**. 1 이상의 숫자이고 바뀌었을 때만 [저장]. 저장은 그 줄을 다시 조회해 META_VALUE `loginYn:Y,expMin:<입력값>`만 바꿔 `updateTestComm`(VALUE_DESC 등 유지). loginYn N이면 칸 disabled(0)·저장 불가. 닫으면 시스템 목록 다시 조회
  - 유효기간 표시(만료 시각) 방식은 사용자 확인 완료. loginYn·expMin 읽기는 `SystemEditDialog.isLoginRequired()`·`getExpMinutes()`로 목록 창과 같이 씀
  - 검증: 임시 DB — 40 표시, `abc` → 안내·저장 불가, 60 저장 → `loginYn:Y,expMin:60`·VALUE_DESC 유지·수정일 기록, 닫은 뒤 목록 `(60분)` 반영, loginYn N → 0·disabled
- **config.properties에 `API_MAX_SIZE_MB` 추가 (API 연동 최대 용량, 기본 20MB):** `LauncherConfig.API_MAX_SIZE_MB`·`DEFAULT_API_MAX_SIZE_MB`(20), `getApiMaxSizeMb()`·`getApiMaxSizeBytes()`. 기존 config.properties에는 다음 실행 때 기본값 20으로 자동 추가
  - 설정 창: "API 연동 최대 용량(MB)" 숫자 칸(1~1024), 1 이상이 아니면 [적용] 불가 — 창 높이 470 → 505
  - 이후 크롤링 결과 json 보내기의 나눠 보내기 기준으로 사용 (아래 참고)
  - 검증: 키 없는 기존 파일 → 20 자동 추가, 잘못된 값 → 20, 설정 창 0 → 안내·적용 불가, 50 → 적용 가능
- **`util/FileUtil.readFileToString(strFilePath)` 추가:** 파일 경로를 받아 내용을 문자열로 읽음 (UTF-8, BOM 제거). 경로가 비면 ValueError, 파일이 없으면 FileNotFoundError
  - 검증: 한글 2줄 파일 읽기, 없는 파일·빈 경로·None 예외
- **config.properties 기본값:** 시스템 도메인 기본값 `http://www.ktopia.co.kr` → `http://localhost:8082/` (`DEFAULT_RESERVATION_SYSTEM`). 파일이 없으면 런처를 켤 때(`LauncherConfig.load()`) 기본값으로 생성하는 로직은 기존 그대로 — 설치 경로 = 런처 폴더, node·playwright·screenShot = 설치 경로 하위, API 토큰 빈 값
  - 프로젝트 루트·`dist\`의 config.properties에 `API_MAX_SIZE_MB=20` 직접 추가
  - 검증: 빈 임시 폴더에서 load → 위 기본값 12개 키로 파일 생성
- **크롤링 결과 json 보내기 (6단계):** 콘솔에 "보내기"만 찍던 것을 실제 전송으로 바꿈 — `runner/CrawlingResultSender.sendJsonResult()` → `SystemApiClient.sendCrawlingRslt()`
  - 결과 폴더 = crawler.properties `outputDir` + `/` + systemId. 루트의 `site-map.json`·`smoke-prompt.md`·`inputs.json` + `states/`의 json 전부
  - states 전체 크기 < `API_MAX_SIZE_MB`: 1번에 전부. 이상이면 전송 횟수 = 크기 ÷ 최대(몫) + 1, 한 번에 보낼 View 수 = View 수 ÷ 횟수 **몫(버림, 사용자 지정 — 최소 1)**, 1번째에만 루트 파일 포함. 나머지 파일은 따로 한 번 더 보냄 (**확정** — 마지막에 합치면 최대 용량을 넘을 수 있음)
  - 요청: `keyValueListDTO.keyValueDTO`에 `{key: 파일명, value: 파일 내용 전체}` + 맨 앞에 항상 `{key: "systemId"}`, `{key: "TYPE"}`(작업 타입) (**확정** — 사용자 요청으로 TYPE 추가)
  - API 경로 `SEND_CRAWLING_RSLT_PATH = "/api/ext/updateCrawlingData"` (처음엔 임시 `/api/ext/sendCrawlingRslt` → 사용자가 경로 확정), 제한 시간 120초, `postJson(nTimeoutSeconds)` 추가
  - `CrawlingRunner`: 엔진 만들 때 outputDir 절대 경로를 `m_strOutputDir`에 보관, `MESSAGE_SEND` 삭제
  - 검증: 실제 크롤링 결과(states 10개, 182KB)를 임시 HTTP 서버로 — 20MB → 1번(키 14개), 최대 60KB → 처음엔 올림으로 4번(3/3/3/1) → 사용자 요청으로 몫(버림)으로 바꿔 5번(루트 3 + View 2 / 2 / 2 / 2 / 2), 파일 내용 원본과 같음, User-Agent `Launcher`
- **버그 수정: 시스템 수정 창의 시스템명·URL 칸이 비어 보임** — disabled 칸에 연결한 StringVar를 지역 변수로 만들어 함수가 끝나면 사라졌음 → 멤버변수 `m_oNameVar`·`m_oUrlVar`로 보관. 클릭한 시스템의 DIS_NM(없으면 systemId)·ALIAS_NM이 보임
  - 검증: 창을 띄운 뒤 칸에 실제로 보이는 값 확인 — `가 시스템`(disabled), URL(disabled), `40`(enabled)
- **API 요청 전체를 콘솔·로그에 출력:** `postJson()`이 보내기 전에 `api request : <주소> <바이트 수> (token True/False) <본문 전체>`를 찍음 — 결과 json 보내기도 본문 전체 (전에는 바이트 수만). `bLogBody` 인자 삭제. 토큰 값은 찍지 않음
  - → 콘솔에 너무 길어서 사용자 요청으로 바꿈: **콘솔에는 요약 한 줄(`api request : 주소 바이트 수 (token)`)만, 본문 전체는 파일(log/ktopia.log)에만** (`api request body : ...`)
  - `LogUtil.getFileOnlyLogger(strName)` 추가: `fileOnly.*` 로거는 루트로 전달하지 않고 같은 파일 핸들러만 씀 → 콘솔에 안 나옴. `SystemApiClient.FILE_LOGGER` 사용
  - `.vscode/settings.json`: `terminal.integrated.scrollback` 100000 (VS Code 터미널 기본 1000줄이라 앞부분이 잘렸음)
  - 검증: 임시 로그 폴더 — 콘솔엔 요약 한 줄, 파일엔 요약 + 본문 전체

### 2026-12-02
- **크롤링 스크린샷 업로드 (6단계, json 보내기 다음):** `SystemApiClient.uploadMultiFiles(lstFiles, strDomain, strUser, strSystemId)` — `POST {domain}/api/ext/uploadCrawlingScreenShots`, `multipart/form-data`(필드 `files`, filename은 파일 이름만, Content-Type은 확장자로)
  - 헤더: `X-SystemId` = systemId, `X-Token` = API_TOKEN, `X-User-Agent` = `Launcher` + 공통 헤더(`Authorization: Bearer`, `User-Agent`) — multipart 본문은 파일만 담으므로 값은 `X-` 헤더로
  - `user`: 런처에 사용자 정보가 없어 인자로만 받고 보내지 않음 (사용자 결정, 지금 `""` — `CrawlingRunner.UPLOAD_USER`)
  - **확정:** 공통 값은 요청 헤더(`X-`)에만, 파일별 정보(`filename`·`Content-Type`)는 각 파일 조각(part) 헤더에 — json처럼 keyValueDTO 조각을 넣는 방식은 쓰지 않음
- **첫 전송 표시 추가:** 서버가 결과를 받을 때 과거 자료를 지우는데, 여러 번 나눠 보낼 수 있어 **첫 요청에서만 지우도록** 표시 — json은 keyValueDTO `{key: "firstYn", value: Y/N}`, 스크린샷은 헤더 `X-First-Yn: Y/N`. json·스크린샷 API마다 각각 1번째만 `Y`, 이후 `N` (`CrawlingResultSender.getFirstYn()`, `uploadMultiFiles(..., strFirstYn)`)
  - 검증: 임시 HTTP 서버 — 20MB면 json Y 1번·업로드 Y 1번, 나눠 보내면 json Y/N/N/N/N·업로드 Y/N/N/N
  - 보낼 파일: 결과 폴더 `/screenshots`의 png 전부. 나눠 보내기 규칙은 json과 같음 (크기 합 < 최대 → 1번, 이상 → 몫+1번, 한 번에 개수 = png 수 ÷ 횟수 몫, 나머지는 따로 한 번 더). 명세의 "states 폴더의 전체 파일 갯수"는 screenshots의 png 개수로 해석
  - `CrawlingResultSender`: 나누기 로직을 `splitBySize()`로 공통화, `sendScreenshots()`·`buildScreenshotBatches()`·`getFilesByExtension()` 추가 (`getStateFiles` 대체). `SystemApiClient`: `buildMultipartBody()`, 요청·응답 공통 `sendRequest()` 추가
  - urllib는 헤더 이름을 `X-systemid`처럼 바꿔 보내지만 HTTP 헤더 이름은 대소문자를 구분하지 않으므로 서버에서는 `X-SystemId`로 읽힘
  - 검증: 실제 스크린샷 10개(2.5MB)를 임시 HTTP 서버로 — 20MB → 1번 10개, 최대 1MB → 4번(3/3/3/1), 서버가 받은 파일 바이트가 원본과 같음, `X-SystemId`·`X-Token`·`X-User-Agent`·Bearer 확인, json 보내기도 그대로 동작
- **작업목록 변경:**
  - 결과 칸: TEST_RESULT `Y` → **성공**, `N` → **실패** (`TaskResult.getLabel()` 추가, 예약목록 결과 칸도 같이 적용). **상태가 ERR이면 결과 칸에 성공/실패 대신 [오류확인] 버튼** (사용자 확정 — 성공/실패는 완료했을 때 의미가 있고, 오류 없이 실패하는 경우도 있음)
  - 결과 옆에 **수행결과확인** 칸([수행상세] 버튼) 추가 → 새 창 **`TaskDetailDialog`(수행상세)**: 작업 요약(작업타입·상태·결과·수행시간)과 동작별 No·동작내용·결과·수행결과(ACT_RST_SBST)
  - [오류확인] 버튼: **상태가 ERR인 작업만** (`TaskHistoryDialog.hasError()`, 사용자 확정) → 메인 [오류] 버튼과 같은 `ErrorDialog`를 그 작업으로 연다. 따로 두었던 오류확인 칸은 없앰
  - 버튼은 **진짜 버튼**으로 (사용자 요청 — 누가 봐도 버튼처럼): Treeview 칸에는 글자만 들어가므로 새 클래스 `TaskCellButton`이 ttkbootstrap 버튼을 칸 위에 `place`로 올린다 (오류확인 빨강 채움 `danger`, 수행상세 파랑 테두리 `info-outline`). 목록 갱신·스크롤·크기 변경 때 칸 위치(`bbox`)로 다시 놓고, 화면 밖 행의 버튼은 숨김
  - **로직에서 FAIL 상태 안 씀 (사용자 확정):** 정상 완료가 아니면 상태는 모두 ERR, 성공/실패는 결과(Y/N)에만 쓰는 말. `CrawlingRunner._setFail()` → `_setError()`(로그인·크롤링 실패 → N·ERR). `TaskStatus.FAIL` 코드 정의와 문서의 상태 표는 그대로 둠
  - 작업타입 이름 CRAWLING: 크롤링 → **추출** (`TaskType.LABELS`, 화면 표시만 — 코드값·오류 메시지는 그대로)
  - 컬럼: No, 테스트명, 작업타입, 상태, 결과, 수행결과확인, 수행시간
  - 검증: 임시 DB(완료 Y·완료 N·오류·대기 작업) — 결과 성공/실패/[오류확인]/빈칸, 수행상세 창 동작 1건 `✖ 실패`, 오류 창에 작업 오류·동작 오류 표시, 34건 목록을 맨 아래로 스크롤해도 버튼이 행을 따라가고 머리글 위로 올라가지 않음 (화면 캡처로 확인)

### 2026-12-03
- **CRAWLING 작업의 DTL_TYPE = PLAYWRIGHT:** 주소를 해석할 때(`LaunchUrlParser.parse`) `mode=CRAWLING`이면 `DtlType.PLAYWRIGHT`를 넣어 TEST_TASK_LIST INSERT 때 함께 저장 (사용자 확정). 기본 업무·추출 업무 3번과 4번 사이에 들어갈 프로세스는 아래
- **3번과 4번 사이 — TestTaskDtlDTO 만들고 저장 (사용자 명세):** 실행기 멤버변수 목록(`m_lstTestDtl`, 명세의 `m_aryTestDtlDTO`)에 DTL_TYPE == PLAYWRIGHT면 **TestTaskDtlDTO 1건만** add 하고 저장
  - 새 클래스 `task/TaskDtlManager`: `createTaskDtls(oTask)`, `createPlaywrightDtl()`, `saveTaskDtl()`(이미 있으면 다시 실행으로 보고 UPDATE), `finishTaskDtls()`, `getFinishState()`
  - 값 (사용자 확정): ACT_TYPE은 TASK_TYPE이 CRAWLING이면 `crawling`, 아니면 `playwright` (`TaskDtlManager.getActType()`), ACT_STATE 저장 때 `RDY` → 작업이 끝나면 CMP/ERR/STOP, ACT_RESULT 작업 결과(Y/N), ACT_SBST 비움(→ 아래에서 크롤링은 `<systemId> 시스템 추출`), DATA_SEQ 0, ACT_NO 1
  - **별도 함수로 (사용자 요청 — 추가 사항을 넣을 예정):** `CrawlingRunner._createTestDtl()`(3-1단계, `_saveServerData()` 다음)·`_finishTestDtl()`, `UiTestRunner.createTestDtl()`(임시 실행기라 시작 부분에서 호출 — UI TEST 구현 때 3번 다음으로)
  - 검증: 임시 DB — 추출 4단계 진입 시 DTL 1건 PLAYWRIGHT/RDY, 엔진 예외 → ERR/N, 크롤링 실패(_setError) → ERR/N, 같은 작업 다시 실행해도 키 중복 없이 갱신, UI TEST → CMP, 검사(VALIDATION, DTL_TYPE 없음) → 0건
- **동작(DTL)을 메인 화면에 출력 + 상태 흐름 (사용자 명세):**
  - ACT_STATE: 저장 때 RDY(대기중) → 4번 업무 수행으로 넘어가면 **WRK(작업중)** (`TaskDtlManager.startTaskDtls`, `CrawlingRunner._startTestDtl()`) → 끝나면 CMP(완료)/ERR + 결과 성공/실패 (크롤링: CMP·Y 성공 / ERR·N 실패, 중지 STOP)
  - 크롤링 ACT_SBST = `<systemId> 시스템 추출` (`TaskDtlManager.getActSbst`) → 메인 표 테스트명
  - 메인 표 글자: **WRK 동작만 파랑(`#0D6EFD`) + 굵게**, 대기중·끝난 동작은 검정 + 보통 (`UiTheme.configureDtlTags / getDtlTagName`). 결과 칸 `TaskResult.getLabel` → `✔ 성공`/`✖ 실패` (행 전체 초록·빨강 색은 없앰). **크롤링 동작(ACT_TYPE `crawling`)은 결과 칸에 상태 이름** (`UiTheme.getDtlResultText` → `TaskStatus.getName`: 대기중/작동중/완료/오류/강제종료, 사용자 요청)
  - 화면 갱신: 실행기가 동작을 만들 때·WRK로 바꿀 때·끝낼 때 `ManageTestTaskList.notifyTaskDtlChanged()` → DTL_CHANGED 이벤트 → `KtopiaLauncher`가 표시 중인 작업이면 `refreshDisplayedTask()` (작업 스레드 → UI 큐)
  - 다시 실행: 기존 동작 줄은 새 SQL `updateTestTaskDtlReset`(ACT_TYPE·ACT_SBST 포함)으로 처음 값으로 — 예전에 ACT_SBST 없이 저장된 줄도 채워짐
  - 검증: 임시 DB — 추출 성공 RDY → WRK → CMP·Y, 실패 RDY → WRK → ERR·N, 상태마다 갱신 알림, 예전 줄(playwright·내용 없음) 다시 실행 시 crawling·`S1 시스템 추출`로 갱신. 메인 화면 캡처: WRK 줄만 파랑·굵게, CMP/ERR/RDY 줄 검정·보통, 결과 `✔ 성공`/`✖ 실패`
- **수행상세 창 = 메인 화면 동작 표시 (사용자 요청):** 결과 칸 `UiTheme.getDtlResultText`(WorkDialog에서 UiTheme로 옮겨 공통), 작업중 동작 파랑·굵게 태그. **수행결과(ACT_RST_SBST) 칸 없앰**, 창 폭 760 → 600. 아래 **[오류] 버튼** → 이 작업의 ErrorDialog (수행상세 위 모달). 작업목록이 다시 읽을 때 열린 수행상세도 갱신 (`TaskHistoryDialog._refreshDetailDialog`)
  - 검증: 화면 캡처 — 작동중(파랑·굵게) → 상태 변경 후 작업목록 갱신 시 수행상세가 완료(검정)·요약 `상태 : 완료 | 결과 : 성공`으로 바뀜, [오류] → 작업 오류 메시지 창

### 2026-12-04
- **크롤링 결과 완료 알림 API (사용자 명세):** 결과 json(`sendCrawlingRslt`)·스크린샷(`uploadMultiFiles`)을 다 보낸 뒤 `SystemApiClient.sendRstDone()` → `POST {domain}/api/ext/updateRstDataByLauncher`(→ 2026-12-22 `/api/ext/updateCrawlingDone`으로 변경), 본문 keyValueDTO `systemId` = systemId, `Type` = TASK_TYPE(CRAWLING), `State` = `CMP` (키 이름 대소문자는 명세 그대로 — 서버 정보 요청의 `TYPE`과 다름). `CrawlingRunner._sendResult` 마지막에 호출, 실패하면 다른 서버 API처럼 예외 → 작업 ERR
  - 검증: 요청 URL·본문 확인 (`{"keyValueListDTO":{"keyValueDTO":[{"key":"systemId","value":"S1"},{"key":"Type","value":"CRAWLING"},{"key":"State","value":"CMP"}]}}`). 실제 서버 미확인

### 2026-12-16
- **UI 테스트 기본 수행 로직 시작 (사용자 명세):**
  - 주소: `ktopia://start?domain=…&rehearsalId=…&exeSeq=…&caseOrd=…&chordId=…&mode=UITEST` — **`mode=UITEST` + `rehearsalId` 있으면** STANDARD(DTL_TYPE PLAYWRIGHT). 파라미터는 모두 디코딩. 저장: REQ_PROD_SEQ = rehearsalId, EXE_CD = exeSeq, PREF_RANK = caseOrd, CHORD_ID = chordId (런처 결정 — 실행기는 TASK_ADR에서 다시 읽음)
  - 실행 동작 `start`는 다른 주소와 같이 필수 (처음 받은 예시에 `start`가 빠져 있었음 — 사용자 확인, 웹에서 `'ktopia://start?domain=' + …`로)
  - `UiTestRunner`를 CrawlingRunner처럼 작업마다 객체를 만드는 구조로 바꿈 (`run` → `execute`, `initMembers`, `_createTestDtl/_startTestDtl/_finishTestDtl`)
  - 2단계 `getTestInfoData()` → `SystemApiClient.getTestInfoData()`: `POST {domain}/api/ext/retvUiTestRehearsalInfo`, 본문 `{"rhsRehearsalDtlListDTO":{"rhsRehearsalDtlDTO":[{"rehearsal_Id","exe_Seq","case_Ord","chord_Id"}]}}` (값은 문자열). 응답은 `m_strTestInfo`에 보관만 — 파싱은 응답 형식을 받은 뒤
  - 검증: `ktopia://start?`·`ktopia://start/?`(Windows 표준화) STANDARD로 해석, `start` 없으면 오류, 값 디코딩(`RH 001/가`, `C&1`), 요청 URL·본문 확인, 통신 실패 시 예외(작업 ERR). 실제 서버 미확인

### 2026-12-21
- **Playwright 파일 공통 함수 (사용자 명세, `util/PlaywrightUtil`):**
  1. `makePlaywrightScriptFile(strFileName, strScript, strSystemId)` — `/playwright/test/<systemId>/`에 스크립트 파일 생성 (`/playwright` = 런처 폴더 아래 `playwright`, `PathUtil.getPlaywrightDir()`). 이름에 경로 문자·`..`가 있으면 ValueError
  2. `readScriptFile(strPath, strFileName)` — 파일 내용을 문자열로
  3. `existFile(strFilePath)` — 파일이 있는지 (`FileUtil.existFile`)
  4. `checkPlaywrightConfig(strDomain)` — `/playwright/playwright.config.ts`가 없으면 다운로드 API로 받아 저장
  5. `hasSystemConfig(strSystemId)` — config에 systemId가 있는지 확인까지. **없을 때 추가할 내용은 사용자가 형식을 알려줄 예정**
- **다운로드 API:** `SystemApiClient.downloadFile(strDomain, strPath)` — `GET {domain}/api/ext/download?path=<분류/파일>` (공통 헤더, 120초), 바이트 반환. config 다운로드 path는 아래 2026-12-22 참고
- `FileUtil.existFile / writeStringToFile / writeBytesToFile`, `PathUtil.getPlaywrightDir` 추가
- 검증: 임시 폴더 — 스크립트 생성·읽기(한글 포함), 잘못된 이름(`../x`, `a/b`, `..`) 오류, 로컬 HTTP 서버로 config 다운로드(`/api/ext/download?path=pw%20cat/playwright.config.ts`, User-Agent Launcher) 후 저장, 두 번째는 다운로드 안 함, systemId 있음/없음 확인

### 2026-12-22
- **playwright.config.ts 다운로드 경로 확정 (사용자):** 분류 `playwright`, 파일 `playwright.config.ts` → `GET {domain}/api/ext/download?path=playwright/playwright.config.ts`. `PlaywrightUtil.CONFIG_DOWNLOAD_CATEGORY` 상수로, `checkPlaywrightConfig(strDomain)`에서 분류 파라미터 없앰
  - 검증: 로컬 HTTP 서버로 요청 path 확인
- **`PlaywrightUtil.editPlaywrightConfigScript(strScriptContent, oComm)` (사용자 명세):** config에 `//${SYSTEM_CONFIG}`가 있으면 그 줄 위에 시스템 project 블록 추가 — `name: '<systemId> Tests'`, `use: {...devices['Desktop Chrome'], storageState: '.auth/<systemId>.json'}`, `testMatch: /<systemId>\/.*\.spec\.ts/` (systemId = TestCommDTO META_KEY). 표시 줄은 남김(다음 시스템도 추가)
  - 5번 마무리: `addSystemConfig(oComm)` — 없으면 추가해 저장 (CRLF 유지). `hasSystemConfig`는 `'<systemId> Tests'` 이름 전체로 비교하도록 바꿈 (`UI_SYSTEM`이 `UI_SYSTEM_1`에 걸리지 않게)
  - 검증: 실제 config 복사본 — UI_SYSTEM_1 추가 True, 다시 False, UI_SYSTEM 추가 True, 블록 2개 표시 줄 위에 들여쓰기 맞게, 줄바꿈 CRLF 그대로(43/43), 표시 없는 문자열은 그대로
- **시스템 목록 유효기간 표시 변경 (사용자 요청):** 만료시각(`sessionSaveDt + expMin`) 전이면 `%d시간 %d분 %d초 남았습니다`, 후면 `시간이 만료되었습니다.` (`SystemListDialog.formatRemainTime`). 1초마다 칸만 갱신(`_onTick`, `closeDialog`에서 `after_cancel`). 세션 없음·로그인 없음 표시는 그대로
- **playwright project 이름:** `'<systemId> Tests'` (Tests 앞 띄어쓰기, 사용자 요청)
- **다운로드 API 주소 변경 (사용자):** `GET {domain}/api/ext/downloadLibFile?path=%2Fplaywright&name=playwright.config.ts` — `SystemApiClient.downloadFile(strDomain, strPath, strName)`로 폴더·파일 이름을 나눠 받고 둘 다 URL 인코딩(`/` → `%2F`). `PlaywrightUtil.CONFIG_DOWNLOAD_PATH = "/playwright"` (이전 `/api/ext/download?path=분류/파일`은 위 기록)
  - 검증: 로컬 HTTP 서버로 요청 path 확인
- **설정 [인증] → `/api/ext/ping` 연결 (사용자 요청):** `SystemApiClient.ping(strDomain, strToken)` 새로 — `POST {시스템 도메인}/api/ext/ping`(사용자 요청으로 GET → POST, 본문은 빈 keyValueListDTO `{"keyValueListDTO":{"keyValueDTO":[]}}` — 본문 없이 보냈을 때 서버 오류, 사용자 확인), `Authorization: Bearer <입력한 토큰>` + `User-Agent: Launcher`. `authenticate()`가 ping 성공(HTTP 2xx)이면 True, HTTP 오류·연결 실패면 False (응답 본문은 보지 않음 — 런처 결정)
  - 검증: 로컬 HTTP 서버 — 맞는 토큰 200 → True, 틀린 토큰 401 → False, 연결 안 됨 → False, 도메인·토큰 빈 값 → False. 실제 서버 미확인
- **작업 목록 테스트명 = CHORD_NM (사용자 요청):** 표시는 원래 CHORD_NM(없으면 CHORD_ID)인데 CHORD_NM이 DB에 저장되지 않아 CHORD_ID가 보였음. `updateTestTaskChord` SQL·`TestTaskDAO.updateTestTaskChord` 추가 (CHORD_ID·CHORD_NM·CHORD_TYPE·CHORD_SBST·RESOURCE)
  - 테스트명은 **무조건 CHORD_NM만** 표시, null·빈 값이면 `-` (사용자 요청 — CHORD_ID·TASK_ID로 대신하지 않음). `ManageTestTaskList.getTaskName`(상태 메시지), 작업 목록·수행상세·메인 화면(`UiTheme.TASK_NAME_EMPTY`)
  - 크롤링: 시작 때 `CrawlingRunner._updateTaskChord()` — CHORD_NM = systemId + `" 추출"` 저장 (서버 `systemNm`으로 덮어쓰던 것 없앰, systemNm은 TEST_COMM_LIST DIS_NM에만)
  - UI 테스트 3단계: `retvUiTestRehearsalInfo` 응답의 `bcdChordBasDTO` → CHORD_ID·CHORD_NM·CHORD_SBST·CHORD_TYPE, `keyValueListDTO`의 `UI_SYSTEM` → RESOURCE, DB 저장 (`UiTestRunner._applyTestInfo`). `UI_SCRIPT` → `makePlaywrightScriptFile("<taskId>.spec.ts", …, 시스템)` (`_saveScriptFile`). UI_SYSTEM·UI_SCRIPT 없으면 오류
  - 응답 형식은 런처 가정: 최상위에 `bcdChordBasDTO`(객체, 리스트면 첫 번째)와 `keyValueListDTO` — 실제 서버 응답으로 확인 필요
  - keyValueListDTO 파싱을 `util/KeyValueUtil.parseKeyValueList`로 빼서 CrawlingRunner와 같이 씀 (2026-12-23 `KeyValueListDTO`로 바꾸고 없앰)
  - 검증: 임시 DB·폴더 — 크롤링 CHORD_NM `S1 추출` DB 저장, UI 테스트 chord 4개·RESOURCE DB 저장, `playwright/test/UI_SYS/<taskId>.spec.ts` 생성(한글 포함), UI_SCRIPT 없으면 오류
- **UI 테스트 Playwright 실행 (사용자 명세):**
  - DB 동작은 1건 — ELM_ID = 스크립트 파일 이름(`<taskId>.spec.ts`, `TaskDtlManager.getElmId`). `updateTestTaskDtlReset`에 ELM_ID 추가
  - 화면은 스크립트의 `test('s0010 주문서', …)` 이름마다 한 줄 (`PlaywrightUtil.getTestNames`) — 실행 중엔 메모리(`task/TaskDtlDisplay`), 끝나면 ACT_RST_SBST JSON을 펼쳐서. `WorkDialog`·`TaskDetailDialog`가 `TaskDtlDisplay.getDisplayDtls` 사용
  - 실행 전: `engine/PlaywrightInstaller.checkPlaywright` — `@playwright/test` 없으면 PLAYWRIGHT_PATH에 package.json 만들고 `npm install --save-dev @playwright/test`, 이어서 `playwright install chromium`(이미 있으면 바로 끝남). Node.js는 NODEJS_PATH, 없으면 PATH → `checkPlaywrightConfig`(다운로드) → `addSystemConfig`(RESOURCE 시스템)
  - 실행: `node cli.js test tests/<시스템>/<파일> --project "<시스템> Tests" --reporter=list` (MINIMIZE_IND Y가 아니면 `--headed`). 출력은 수행기록(StringIO)에 쌓고, 결과 줄(`ok`/`x` — Windows 파이프 출력 형식)을 잘라 테스트별 성공/실패를 메모리에. 중지는 `taskkill /T /F`
  - 끝: ACT_RST_SBST = `[["테스트명","Y"],["테스트명","N"]]` JSON. 실패(실패·결과 없음·exit≠0)면 작업 ERR·N, DB 동작 ERROR_CLASS `PLAYWRIGHT_TEST_FAIL`, ERROR_MSG 수행기록 전체
  - 결정(런처): 성공/실패 코드는 Y/N, 결과가 안 나온 테스트는 `""`, 같은 이름 테스트는 안 끝난 것부터 매칭
  - **스크립트 저장 폴더 `playwright/test/<시스템>/` → `playwright/tests/<시스템>/` (사용자 요청)** — `PlaywrightUtil.TEST_DIR_NAME = "tests"`, playwright.config.ts의 `testDir: './tests'`와 맞춤. 실행 인자도 `tests/<시스템>/<파일>`
  - **크롤링 로그인 세션 폴더 `playwright/auth/` → `playwright/.auth/` (사용자 요청):** config project의 `storageState: '.auth/<시스템>.json'`과 맞춤. `CrawlingRunner._createEngine`이 crawler.properties `authDir`과 상관없이 `PlaywrightUtil.getAuthDir()`(= `playwright/.auth`)로 고정. 로컬 crawler.properties도 `authDir=./playwright/.auth`로, 기존 세션 파일 1개 옮김
  - **UI 테스트 로그인 (사용자 요청 — 크롤링 없이 크롤링의 로그인 기능만):** 4-1에 `UiTestRunner._checkLogin()` — 시스템 정보(TEST_COMM_LIST) `loginYn` Y이고 세션 파일이 없거나 `sessionSaveDt + expMin` 지났으면 크롤링 엔진 `login()`(메인 화면 로그인 안내 → [로그인 완료]) 후 세션 시간 저장. `loginYn` N이면 빈 세션 파일을 만들어 storageState 오류 방지. 시스템 정보가 없으면 세션 파일이 있을 때만 진행(없으면 "먼저 시스템 크롤링 필요" 오류)
  - 로그인·세션 코드는 `runner/SystemSessionManager`로 빼서 CrawlingRunner와 같이 씀 (시스템 정보 조회, 엔진 설정, 세션 유효, 로그인, 세션 저장)
  - 검증(가짜 엔진): 정보 없음 → 오류 / loginYn N → (아래 no_auth로 바뀜) / 유효+파일 → 로그인 안 함 / 만료 → 로그인·세션 시간 저장 / 파일 없음 → 로그인, 실패면 오류. 크롤링 흐름 회귀 확인. 실제 로그인 창은 미확인
  - **로그인 없는 시스템 → `tests/no_auth/` (사용자 요청):** 스크립트를 `playwright/tests/no_auth/<taskId>.spec.ts`에 저장, config에 처음부터 있는 `No Auth Tests` project(`testMatch: /no_auth\/.*\.spec\.ts/`)로 로그인 없이 바로 실행. 시스템 project 추가·빈 세션 파일 만들기 없앰
  - **로그인 여부는 서버가 줄 예정 (사용자):** 응답 keyValueListDTO의 `loginYn`(크롤링 서버 정보와 같은 키, Y/N — 사용자 확정)만 사용, **없으면 작업 ERR — ERR_MSG `서버에서 필수 파라미터가 전달되지 않았습니다 : loginYn`** (사용자 요청, 시스템 정보·세션 파일로 대신하지 않음)
  - 검증(실제 Playwright): 서버 N·시스템 정보 없음 → `tests/no_auth/`에 저장, No Auth Tests로 실행 CMP·Y / loginYn 없음 → 필수 파라미터 오류 / 서버 Y·정보 없음·세션 없음 → `tests/SYS5/` 저장·config 추가 후 로그인 단계에서 오류
  - **UI 테스트 결과 보내기 (사용자 요청):** 테스트가 끝나면(중지·실행 전 오류 제외) TASK_TYPE STANDARD일 때 keyValue `systemId`(RESOURCE), `Type`=`STANDARD`, `State`(작업 상태 CMP/ERR), `rstSbst`(ACT_RST_SBST JSON 문자열) — `UiTestRunner._sendResult()`. 처음엔 `updateRstDataByLauncher`(sendRstDone)로 했다가 **사용자 요청으로 새 API 함수 `SystemApiClient.sendStandardRst`로 변경** (sendRstDone은 크롤링 원래대로). 주소 `/api/ext/updateUiTestRst` (사용자 확정 — 잠깐 `/api/ext/updateUiTestRehearsalRst`였음). `SEND_STANDARD_RST_PATH`가 빈 값이면 경고 로그만 남기고 안 보냄
  - **UI 테스트 결과에 `TEST_INFO` 추가 (사용자 요청):** keyValue `TEST_INFO` = `"req_prod_seq,exe_cd,pref_rank,chord_id"` (작업의 REQ_PROD_SEQ·EXE_CD·PREF_RANK·CHORD_ID를 `,`로, 사용자 확인 — 4개 모두). `UiTestRunner.buildTestInfo()`, `sendStandardRst`에 `strTestInfo` 인자. 검증: 로컬 서버에 `"R1,1,2,C1"` 도착
  - **UI 테스트 결과 `State` → `test_Result` (사용자 요청, 2026-12-23):** 작업 상태(CMP/ERR) 대신 결과만 — key `test_Result`, 성공 Y / 실패 N (작업 TEST_RESULT가 Y면 Y, 아니면 N). `sendStandardRst(…, strTestResult, …)`. 크롤링 완료 알림(`State`)은 그대로. 검증: 로컬 서버에 성공 `Y`, 실패 `N` 도착
  - **API 주소 변경 (사용자):** 크롤링 완료 알림 `updateRstDataByLauncher` → `/api/ext/updateCrawlingDone`, UI 테스트 결과 `/api/ext/updateUiTestRst`
  - 검증(로컬 HTTP 서버 + 실제 Playwright): 성공 → State CMP, rstSbst `[["s0010 주문서", "Y"]]` / 실패 → State ERR, `"N"` / 주소 빈 값 → 안 보냄, 작업 CMP. 실제 서버 미확인
  - 검증(스크래치 폴더, 실제 Node 24 + @playwright/test 1.63): 3개 테스트 중 1개 실패 → 화면 RDY→WRK→CMP/ERR 차례로, 작업 ERR·N, DB JSON·ERROR_CLASS·수행기록 저장 / 모두 성공 → CMP·Y / 4초 뒤 중지 → 프로세스 종료, STOP, 결과 `""` / 빈 폴더 자동 설치(npm + chromium) 확인 / config에 SYS2 project 추가 확인

### 2026-12-23
- **외부 API용 DTO 추가 (사용자 요청):** `dto/KeyValueDTO` (`m_strKey`·`m_strValue`, `of(key, value)`, `fromMap`/`toMap` — JSON `{"key", "value"}`), `dto/KeyValueListDTO` (`m_lstKeyValue`, `addKeyValue`/`addKeyValueDTO`, `getValue(key)`, `toValueMap()`, `fromMap`/`toMap` — JSON `{"keyValueListDTO": {"keyValueDTO": [...]}}`). value는 문자열(None은 null 그대로)
  - 검증: `toMap()`이 `buildKeyValueRequest` 결과와 같음, `fromMap`은 key 없는 항목 건너뜀·숫자 값은 문자열로
- **keyValueListDTO를 직접 만들던 코드 모두 DTO로 (사용자 요청):**
  - `SystemApiClient`: `ping`·`getServerData`·`sendRstDone`·`sendStandardRst`가 `KeyValueListDTO`에 담아 `toMap()`으로 보냄, `sendCrawlingRslt(strDomain, oKeyValueList)`는 DTO를 받음. `buildKeyValueRequest()`와 `REQUEST_KEY_VALUE_LIST`·`REQUEST_KEY_VALUE`·`REQUEST_KEY`·`REQUEST_VALUE` 상수 없앰
  - `CrawlingResultSender`: `readKeyValues` → `addFileKeyValues(oKeyValueList, lstPaths)`
  - 응답 읽기: `CrawlingRunner._parseServerData` → `KeyValueListDTO.fromMap(...).toValueMap()` (null → 빈 문자열, 이전과 같음), `UiTestRunner`는 `m_oTestInfoList`(DTO) + `_getTestInfoValue(key)`
  - `util/KeyValueUtil` 삭제
  - 요청 key 상수가 대문자로 바뀜(사용자 수정): `SYSTEM_ID`, `TYPE`, `STATE`, `TEST_RESULT`, `RST_SBST`, `TEST_INFO`
  - **`REQUEST_FIRST_YN` 다시 살림 (사용자 요청):** 상수 수정 때 빠져 크롤링 json 보내기가 AttributeError → `REQUEST_FIRST_YN = "FIRST_YN"`로 복원. 검증: 로컬 서버에 `SYSTEM_ID`·`TYPE`·`FIRST_YN`=Y·파일 키 도착. 관련 문서의 key 이름도 대문자로 맞춤 (스크린샷 헤더 `X-First-Yn`은 그대로)
  - **`RhsRehearsalDtlDTO`·`RhsRehearsalDtlListDTO` 추가 (사용자 요청):** `{"rhsRehearsalDtlListDTO": {"rhsRehearsalDtlDTO": [{"rehearsal_Id", "exe_Seq", "case_Ord", "chord_Id"}]}}`. `getTestInfoData`가 이 DTO로 요청을 만듦 (`REQUEST_REHEARSAL_*`·`REQUEST_EXE_SEQ`·`REQUEST_CASE_ORD`·`REQUEST_CHORD_ID` 상수 없앰). 검증: 요청 본문 이전과 같음(한글·특수문자 포함), `fromMap`은 숫자를 문자열로·dict 아닌 항목 건너뜀
  - 검증(로컬 HTTP 서버): ping `{"keyValueListDTO":{"keyValueDTO":[]}}`, 서버 정보·완료 알림·크롤링 json·UI 테스트 결과 본문 확인. 크롤링 흐름·UI 테스트(실제 Playwright) 회귀 확인
- **크롤링할 때마다 결과 폴더를 지우고 처음부터 (사용자 요청):** 크롤링 엔진은 같은 결과 폴더가 있으면 처리한 메뉴는 건너뛰고 이어서 함. 그래서 12-01 첫 크롤링(로그인 없음)의 시작 화면 `s0001`(`link "♙ 로그인"`)이 로그인 크롤링에서도 "중복 상태"로 그대로 남았고, 그 결과로 만든 UI 테스트 스크립트가 로그인 세션에서 실패함
  - `CrawlingRunner._clearResults()`: 로그인 확인 뒤 `crawl` 직전에 `CrawlerEngine.clear_results(systemUrl, systemId, KEEP_INPUTS=False)` — `outputDir/<systemId>` 폴더 전체 삭제(inputs.json 포함, 로그인 세션 `.auth`는 그대로)
  - 검증: 임시 폴더에서 해당 시스템 폴더만 지워지고 다른 시스템 폴더는 남음, 폴더가 없을 때 다시 불러도 오류 없음
- **UI 테스트 결과 요청에 리허설 상세 줄 추가, `TEST_INFO` 뺌 (사용자 요청):** 서버가 `/api/ext/updateUiTestRst`에 `NO_ROWS` "요청에 리허설 상세 줄(rhsRehearsalDtlListDTO)이 없습니다."로 응답 → 본문을 `{"rhsRehearsalDtlListDTO": {"rhsRehearsalDtlDTO": [{"rehearsal_Id", "exe_Seq", "case_Ord", "chord_Id"}]}, "keyValueListDTO": {…}}`로
  - `UiTestRunner.buildTestInfo()` → `buildRehearsalDtlList()` (작업의 REQ_PROD_SEQ·EXE_CD·PREF_RANK·CHORD_ID), `sendStandardRst(…, oRehearsalDtlList)`는 두 DTO의 `toMap()`을 한 본문으로 합침. `REQUEST_TEST_INFO`·`TEST_INFO_SEPARATOR` 없앰
  - 검증(로컬 HTTP 서버): 리허설 상세 1줄 + keyValue `SYSTEM_ID`·`TYPE`·`TEST_RESULT`·`RST_SBST` 도착, None 값은 빈 문자열. 실제 서버 미확인
- **서버가 `resultCd: N`을 돌려주면 작업 에러로 (사용자 요청):** 이전엔 HTTP 오류만 실패로 봐서 `NO_ROWS`(resultCd N)인데도 작업이 성공으로 끝남
  - `SystemApiClient.sendRequest` → `checkResult(strUrl, strResponse)`: `resultDTO.resultCd` = N이면 `ValueError` — 모든 JSON API(서버 정보·테스트 정보·크롤링 json·스크린샷·완료 알림·UI 테스트 결과·ping)에 적용. 파일 내려받기(`downloadFile`)는 제외
  - 에러 메시지(작업 ERR_MSG): `"<API 경로> 통신 중 에러 발생 : <dtlDesc>"` (사용자 요청 — dtlDesc 적고 어느 주소인지 표시), dtlDesc가 비면 `서버 처리 실패 [<errorCd>]`
  - 검증(로컬 HTTP 서버): N+dtlDesc → `/api/ext/updateUiTestRst 통신 중 에러 발생 : 요청에 리허설 상세 줄(rhsRehearsalDtlListDTO)이 없습니다.`, N+빈 dtlDesc → `… 서버 처리 실패 [X1]`, Y·JSON 아님·resultDTO 없음 → 통과, ping N → 인증 실패
- **작업 완료 알림 창 (사용자 요청):** 작업이 CMP(완료)로 끝나면 `messagebox.showinfo("K-TOPIA Launcher", "완료했습니다.")` — `KtopiaLauncher._handleTaskEvent`에서 EVENT_FINISHED + CMP일 때 `WorkDialog.showCompleteAlert()` (창을 앞으로 띄운 뒤 알림). ERR·STOP은 안 띄움. 검증: 가짜 화면 객체로 FINISHED+CMP만 호출, ERR·STOP·DTL_CHANGED는 안 부름
- **확인된 문제 (미해결):** 저장 세션(`.auth/<id>.json`, `JSESSIONID` 세션 쿠키 하나)은 서버에서 이미 끊겼는데 런처는 expMin(300분) 기준으로 유효하다고 보고 로그인을 건너뜀 → UI 테스트가 로그아웃 화면으로 돌아 실패. 해결 방식(expMin 조정 / 실행 전 세션 확인 / 매번 로그인) 사용자 결정 대기
- 참고: 17:17 UI 테스트에서 서버(`retvUiTestRehearsalInfo`)가 준 `UI_SCRIPT`는 테스트 8개(서버 리허설 화면은 10개) — 런처는 받은 그대로 저장·실행함을 로그로 확인, 서버 쪽 확인 필요

## 다음 할 일
- [ ] 크롤링 스크린샷 업로드 `uploadMultiFiles`: 실제 서버(`/api/ext/uploadCrawlingScreenShots`)로 테스트, `user` 값 출처 정하기 (지금은 보내지 않음)
- [ ] UI 테스트 기본 수행: `retvUiTestRehearsalInfo` 실제 응답으로 `bcdChordBasDTO`·`keyValueListDTO` 위치 확인, 4번(스크립트 실행) 이후 구현
- [ ] UI 테스트 저장 세션이 서버에서 끊긴 경우 처리 (expMin 조정 / 실행 전 세션 확인 / 매번 로그인 중 결정)
- [ ] UI 테스트 캡처(SAVE_PATH)
- [ ] Node.js 배포 방식: 런처 폴더 `node\`에 넣을 Node.js 버전과 넣는 시점(설치 파일에 포함 / 첫 실행 때 시스템 도메인에서 내려받기) 결정
- [ ] 완료 알림 `/api/ext/updateCrawlingDone`: 실제 서버로 테스트, 키 이름(`SYSTEM_ID`·`TYPE`·`STATE`) 서버와 맞는지 확인
- [ ] UI 테스트 결과 `/api/ext/updateUiTestRst`: 실제 서버로 테스트
- [ ] 크롤링 결과 json 보내기: 실제 서버(`/api/ext/updateCrawlingData`)로 보냈을 때 **HTTP 500** (2026-12-01 17:12, 서버 내부 오류 — 서버 쪽 확인 필요)
- [ ] 서버 정보 API `getServerData` 서버 구현 후 경로(`/api/ext/retvUiTestInfo`)·요청·응답 키(`systemNm`, `systemUrl`, `loginYn`) 맞추기
- [ ] 크롤링에서 받은 시스템 URL(CHORD_SBST)을 DB에도 저장할지 (CHORD_NM은 2026-12-22부터 저장)
- [ ] 서버 API 연동: 예약 조회, **API 토큰 인증**은 `/api/ext/ping` 연결됨(2026-12-22) — 실제 서버 테스트 필요
- [ ] SYS_TRTR_ID(수행인)에 넣을 값 결정 (예: 토큰 인증 결과의 사용자 아이디)
- [ ] 설치 과정: Node.js·Playwright 자동 설치, 버전 확인·업데이트
- [ ] DB 관련 개발: 사용자가 다음 차수에 내용 전달 예정
- [ ] "명세 해석 / 임시 결정 사항" 표의 항목 확정
- [ ] TEST_TASK_DTL 삭제 시 동작 확정 (부모 작업 삭제 시 자식 동작 함께 삭제 여부)
- [ ] 런처가 실행 중(WRK)에 비정상 종료되어 WRK로 남은 작업 처리 방법 결정 (RDY·WAIT는 init에서 다시 불러옴, WRK는 그대로 남음)
- [ ] 런처 버전 확인·업데이트 API 구현 (지금은 임시)
- [ ] Node.js·Playwright가 없을 때 처리 (지금은 상태 표시만, UI TEST는 아직 임시 실행기)
