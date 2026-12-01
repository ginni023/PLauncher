# FileUtil

**파일**

| 메서드 | 설명 |
|---|---|
| `readFileToString(strFilePath, strEncoding="utf-8-sig")` | 파일 경로를 받아 내용 전체를 문자열로 읽어 돌려줌 (UTF-8, BOM 있으면 제거). 경로가 비었으면 ValueError, 파일이 없으면 FileNotFoundError. 읽은 경로·글자 수를 로그에 남김 |

소스: [src/main/util/FileUtil.py](../../../src/main/util/FileUtil.py)