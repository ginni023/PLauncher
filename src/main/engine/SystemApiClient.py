import json
import logging
import mimetypes
import os
import urllib.error
import urllib.parse
import urllib.request
import uuid

from dto.KeyValueListDTO import KeyValueListDTO
from dto.RhsRehearsalDtlListDTO import RhsRehearsalDtlListDTO
from util.LogUtil import LogUtil
from util.StringUtil import StringUtil


class SystemApiClient:

	LOGGER = logging.getLogger(__name__)
	FILE_LOGGER = LogUtil.getFileOnlyLogger(__name__)
	SERVER_DATA_PATH = "/api/ext/retvUiTestInfo"
	TEST_INFO_PATH = "/api/ext/retvUiTestRehearsalInfo"
	PING_PATH = "/api/ext/ping"
	DOWNLOAD_PATH = "/api/ext/downloadLibFile?path="
	DOWNLOAD_NAME_PARAM = "&name="
	DOWNLOAD_SAFE_CHARS = ""
	METHOD_GET = "GET"
	SEND_CRAWLING_RSLT_PATH = "/api/ext/updateCrawlingData"
	REQUEST_TIMEOUT_SECONDS = 10
	UPLOAD_SCREENSHOTS_PATH = "/api/ext/uploadCrawlingScreenShots"
	SEND_RST_DONE_PATH = "/api/ext/updateCrawlingDone"
	SEND_STANDARD_RST_PATH = "/api/ext/updateUiTestRst"
	SEND_TIMEOUT_SECONDS = 120
	HEADER_CONTENT_TYPE = "Content-Type"
	HEADER_SYSTEM_ID = "X-SystemId"
	HEADER_TOKEN = "X-Token"
	HEADER_X_USER_AGENT = "X-User-Agent"
	HEADER_FIRST_YN = "X-First-Yn"
	CONTENT_TYPE_MULTIPART = "multipart/form-data; boundary="
	CONTENT_TYPE_OCTET_STREAM = "application/octet-stream"
	MULTIPART_FIELD_FILES = "files"
	DISPOSITION_FORMAT = "Content-Disposition: form-data; name=\"{0}\"; filename=\"{1}\""
	BOUNDARY_PREFIX = "----KtopiaLauncher"
	BOUNDARY_DASHES = "--"
	LINE_BREAK = "\r\n"
	HEADER_AUTHORIZATION = "Authorization"
	HEADER_USER_AGENT = "User-Agent"
	USER_AGENT_LAUNCHER = "Launcher"
	AUTH_SCHEME_BEARER = "Bearer "
	CONTENT_TYPE_JSON = "application/json; charset=utf-8"
	METHOD_POST = "POST"
	ENCODING = "utf-8"
	REQUEST_SYSTEM_ID = "SYSTEM_ID"
	REQUEST_TYPE = "TYPE"
	REQUEST_FIRST_YN = "FIRST_YN"
	REQUEST_DONE_TYPE = "TYPE"
	REQUEST_DONE_STATE = "STATE"
	REQUEST_RST_SBST = "RST_SBST"
	REQUEST_TEST_RESULT = "TEST_RESULT"
	URL_SEPARATOR = "/"
	ERROR_NO_DOMAIN = "서버 주소(domain)가 없습니다."
	ERROR_RESULT_FAIL = "{0} 통신 중 에러 발생 : {1}"
	ERROR_RESULT_NO_DESC = "서버 처리 실패 [{0}]"
	RESPONSE_RESULT_DTO = "resultDTO"
	RESPONSE_RESULT_CD = "resultCd"
	RESPONSE_ERROR_CD = "errorCd"
	RESPONSE_DTL_DESC = "dtlDesc"
	RESULT_CD_FAIL = "N"

	s_strAuthToken = ""

	def __init__(self):
		raise TypeError("SystemApiClient cannot be instantiated")

	@staticmethod
	def setAuthToken(strToken):
		if strToken is None:
			SystemApiClient.s_strAuthToken = ""
		else:
			SystemApiClient.s_strAuthToken = strToken.strip()

	@staticmethod
	def hasAuthToken():
		return not StringUtil.isEmpty(SystemApiClient.s_strAuthToken)

	@staticmethod
	def fetchLatestVersion(strDomain, strCurrentVersion):
		SystemApiClient.LOGGER.info("fetchLatestVersion domain : [%s]", strDomain)
		SystemApiClient.LOGGER.info("fetchLatestVersion not implemented yet : %s (current %s)", strDomain,
									strCurrentVersion)
		return strCurrentVersion

	@staticmethod
	def fetchReservations(strDomain):
		SystemApiClient.LOGGER.info("fetchReservations domain : [%s]", strDomain)
		SystemApiClient.LOGGER.info("fetchReservations not implemented yet : %s", strDomain)
		return []

	@staticmethod
	def authenticate(strDomain, strToken):
		SystemApiClient.LOGGER.info("authenticate domain : [%s]", strDomain)
		if StringUtil.isEmpty(strToken):
			return False
		try:
			SystemApiClient.ping(strDomain, strToken)
		except (urllib.error.URLError, OSError, ValueError) as oException:
			SystemApiClient.LOGGER.warning("authenticate failed : %s (%s)", strDomain, oException)
			return False
		SystemApiClient.LOGGER.info("authenticate ok : %s", strDomain)
		return True

	@staticmethod
	def ping(strDomain, strToken):
		strUrl = SystemApiClient.buildUrl(strDomain, SystemApiClient.PING_PATH)
		oKeyValueList = KeyValueListDTO()
		strBody = json.dumps(oKeyValueList.toMap(), ensure_ascii=False)
		byBody = strBody.encode(SystemApiClient.ENCODING)
		oRequest = urllib.request.Request(strUrl, data=byBody, method=SystemApiClient.METHOD_POST)
		oRequest.add_header(SystemApiClient.HEADER_CONTENT_TYPE, SystemApiClient.CONTENT_TYPE_JSON)
		oRequest.add_header(SystemApiClient.HEADER_USER_AGENT, SystemApiClient.USER_AGENT_LAUNCHER)
		oRequest.add_header(SystemApiClient.HEADER_AUTHORIZATION, SystemApiClient.AUTH_SCHEME_BEARER + strToken.strip())
		SystemApiClient.LOGGER.info("api request : %s %s (token given)", strUrl, strBody)
		return SystemApiClient.sendRequest(oRequest, strUrl, SystemApiClient.REQUEST_TIMEOUT_SECONDS)

	@staticmethod
	def getServerData(strDomain, strSystemId, strType):
		SystemApiClient.LOGGER.info("getServerData domain : [%s] systemId : [%s] type : [%s]", strDomain, strSystemId,
									strType)
		strUrl = SystemApiClient.buildUrl(strDomain, SystemApiClient.SERVER_DATA_PATH)
		oKeyValueList = KeyValueListDTO()
		oKeyValueList.addKeyValue(SystemApiClient.REQUEST_SYSTEM_ID, strSystemId)
		oKeyValueList.addKeyValue(SystemApiClient.REQUEST_TYPE, strType)
		return SystemApiClient.postJson(strUrl, oKeyValueList.toMap())

	@staticmethod
	def getTestInfoData(strDomain, strRehearsalId, strExeSeq, strCaseOrd, strChordId):
		SystemApiClient.LOGGER.info("getTestInfoData domain : [%s] rehearsalId : [%s] exeSeq : [%s] caseOrd : [%s] chordId : [%s]",
									strDomain, strRehearsalId, strExeSeq, strCaseOrd, strChordId)
		strUrl = SystemApiClient.buildUrl(strDomain, SystemApiClient.TEST_INFO_PATH)
		oRehearsalDtlList = RhsRehearsalDtlListDTO()
		oRehearsalDtlList.addRehearsalDtl(strRehearsalId, strExeSeq, strCaseOrd, strChordId)
		return SystemApiClient.postJson(strUrl, oRehearsalDtlList.toMap())

	@staticmethod
	def downloadFile(strDomain, strPath, strName):
		SystemApiClient.LOGGER.info("downloadFile domain : [%s] path : [%s] name : [%s]", strDomain, strPath, strName)
		strQueryPath = urllib.parse.quote(strPath, safe=SystemApiClient.DOWNLOAD_SAFE_CHARS)
		strQueryName = urllib.parse.quote(strName, safe=SystemApiClient.DOWNLOAD_SAFE_CHARS)
		strQuery = SystemApiClient.DOWNLOAD_PATH + strQueryPath + SystemApiClient.DOWNLOAD_NAME_PARAM + strQueryName
		strUrl = SystemApiClient.buildUrl(strDomain, strQuery)
		oRequest = urllib.request.Request(strUrl, method=SystemApiClient.METHOD_GET)
		bHasToken = SystemApiClient.addCommonHeaders(oRequest)
		SystemApiClient.LOGGER.info("api request : %s (token %s)", strUrl, bHasToken)
		try:
			with urllib.request.urlopen(oRequest, timeout=SystemApiClient.SEND_TIMEOUT_SECONDS) as oResponse:
				byResponse = oResponse.read()
		except urllib.error.HTTPError as oException:
			strErrorBody = oException.read().decode(SystemApiClient.ENCODING, errors="replace")
			SystemApiClient.LOGGER.error("api error : %s %s %s", strUrl, oException.code, strErrorBody)
			raise
		SystemApiClient.LOGGER.info("api download : %s %d bytes", strUrl, len(byResponse))
		return byResponse

	@staticmethod
	def sendCrawlingRslt(strDomain, oKeyValueList):
		SystemApiClient.LOGGER.info("sendCrawlingRslt domain : [%s] items : %d", strDomain,
									len(oKeyValueList.getLstKeyValue()))
		strUrl = SystemApiClient.buildUrl(strDomain, SystemApiClient.SEND_CRAWLING_RSLT_PATH)
		return SystemApiClient.postJson(strUrl, oKeyValueList.toMap(), SystemApiClient.SEND_TIMEOUT_SECONDS)

	@staticmethod
	def sendRstDone(strDomain, strSystemId, strType, strState):
		SystemApiClient.LOGGER.info("sendRstDone domain : [%s] systemId : [%s] type : [%s] state : [%s]", strDomain,
									strSystemId, strType, strState)
		strUrl = SystemApiClient.buildUrl(strDomain, SystemApiClient.SEND_RST_DONE_PATH)
		oKeyValueList = KeyValueListDTO()
		oKeyValueList.addKeyValue(SystemApiClient.REQUEST_SYSTEM_ID, strSystemId)
		oKeyValueList.addKeyValue(SystemApiClient.REQUEST_DONE_TYPE, strType)
		oKeyValueList.addKeyValue(SystemApiClient.REQUEST_DONE_STATE, strState)
		return SystemApiClient.postJson(strUrl, oKeyValueList.toMap())

	@staticmethod
	def sendStandardRst(strDomain, strSystemId, strType, strTestResult, strRstSbst, oRehearsalDtlList):
		SystemApiClient.LOGGER.info("sendStandardRst domain : [%s] systemId : [%s] type : [%s] testResult : [%s] "
									"rstSbst : [%s]", strDomain, strSystemId, strType, strTestResult, strRstSbst)
		if StringUtil.isEmpty(SystemApiClient.SEND_STANDARD_RST_PATH):
			SystemApiClient.LOGGER.warning("sendStandardRst skipped, api path not set")
			return ""
		strUrl = SystemApiClient.buildUrl(strDomain, SystemApiClient.SEND_STANDARD_RST_PATH)
		oKeyValueList = KeyValueListDTO()
		oKeyValueList.addKeyValue(SystemApiClient.REQUEST_SYSTEM_ID, strSystemId)
		oKeyValueList.addKeyValue(SystemApiClient.REQUEST_DONE_TYPE, strType)
		oKeyValueList.addKeyValue(SystemApiClient.REQUEST_TEST_RESULT, strTestResult)
		oKeyValueList.addKeyValue(SystemApiClient.REQUEST_RST_SBST, strRstSbst)
		mapBody = oRehearsalDtlList.toMap()
		mapBody.update(oKeyValueList.toMap())
		return SystemApiClient.postJson(strUrl, mapBody)

	@staticmethod
	def buildUrl(strDomain, strPath):
		SystemApiClient.LOGGER.info("buildUrl domain : [%s] path : [%s]", strDomain, strPath)
		if StringUtil.isEmpty(strDomain):
			raise ValueError(SystemApiClient.ERROR_NO_DOMAIN)
		strBase = strDomain.rstrip(SystemApiClient.URL_SEPARATOR)
		return strBase + strPath

	@staticmethod
	def addCommonHeaders(oRequest):
		oRequest.add_header(SystemApiClient.HEADER_USER_AGENT, SystemApiClient.USER_AGENT_LAUNCHER)
		return SystemApiClient.addAuthHeader(oRequest)

	@staticmethod
	def addAuthHeader(oRequest):
		bHasToken = SystemApiClient.hasAuthToken()
		if bHasToken:
			strAuthorization = SystemApiClient.AUTH_SCHEME_BEARER + SystemApiClient.s_strAuthToken
			oRequest.add_header(SystemApiClient.HEADER_AUTHORIZATION, strAuthorization)
		return bHasToken

	@staticmethod
	def postJson(strUrl, mapRequest, nTimeoutSeconds=REQUEST_TIMEOUT_SECONDS):
		strBody = json.dumps(mapRequest, ensure_ascii=False)
		byBody = strBody.encode(SystemApiClient.ENCODING)
		oRequest = urllib.request.Request(strUrl, data=byBody, method=SystemApiClient.METHOD_POST)
		oRequest.add_header(SystemApiClient.HEADER_CONTENT_TYPE, SystemApiClient.CONTENT_TYPE_JSON)
		bHasToken = SystemApiClient.addCommonHeaders(oRequest)
		SystemApiClient.LOGGER.info("api request : %s %d bytes (token %s)", strUrl, len(byBody), bHasToken)
		SystemApiClient.FILE_LOGGER.info("api request body : %s %s", strUrl, strBody)
		return SystemApiClient.sendRequest(oRequest, strUrl, nTimeoutSeconds)

	@staticmethod
	def uploadMultiFiles(lstFiles, strDomain, strUser, strSystemId, strFirstYn):
		SystemApiClient.LOGGER.info("uploadMultiFiles domain : [%s] user : [%s] systemId : [%s] firstYn : [%s] files : %d",
									strDomain, strUser, strSystemId, strFirstYn, len(lstFiles))
		strUrl = SystemApiClient.buildUrl(strDomain, SystemApiClient.UPLOAD_SCREENSHOTS_PATH)
		strBoundary = SystemApiClient.BOUNDARY_PREFIX + uuid.uuid4().hex
		byBody = SystemApiClient.buildMultipartBody(lstFiles, strBoundary)
		oRequest = urllib.request.Request(strUrl, data=byBody, method=SystemApiClient.METHOD_POST)
		oRequest.add_header(SystemApiClient.HEADER_CONTENT_TYPE, SystemApiClient.CONTENT_TYPE_MULTIPART + strBoundary)
		oRequest.add_header(SystemApiClient.HEADER_SYSTEM_ID, strSystemId)
		oRequest.add_header(SystemApiClient.HEADER_TOKEN, SystemApiClient.s_strAuthToken)
		oRequest.add_header(SystemApiClient.HEADER_X_USER_AGENT, SystemApiClient.USER_AGENT_LAUNCHER)
		oRequest.add_header(SystemApiClient.HEADER_FIRST_YN, strFirstYn)
		bHasToken = SystemApiClient.addCommonHeaders(oRequest)
		lstFileNames = []
		for strPath in lstFiles:
			lstFileNames.append(os.path.basename(strPath))
		SystemApiClient.LOGGER.info("api request : %s %d bytes (token %s) files %s", strUrl, len(byBody), bHasToken,
									lstFileNames)
		return SystemApiClient.sendRequest(oRequest, strUrl, SystemApiClient.SEND_TIMEOUT_SECONDS)

	@staticmethod
	def buildMultipartBody(lstFiles, strBoundary):
		byLineBreak = SystemApiClient.LINE_BREAK.encode(SystemApiClient.ENCODING)
		byBoundaryLine = (SystemApiClient.BOUNDARY_DASHES + strBoundary).encode(SystemApiClient.ENCODING)
		lstParts = []
		for strPath in lstFiles:
			strFileName = os.path.basename(strPath)
			strContentType = mimetypes.guess_type(strFileName)[0]
			if strContentType is None:
				strContentType = SystemApiClient.CONTENT_TYPE_OCTET_STREAM
			strDisposition = SystemApiClient.DISPOSITION_FORMAT.format(SystemApiClient.MULTIPART_FIELD_FILES, strFileName)
			lstParts.append(byBoundaryLine)
			lstParts.append(byLineBreak)
			lstParts.append(strDisposition.encode(SystemApiClient.ENCODING))
			lstParts.append(byLineBreak)
			lstParts.append((SystemApiClient.HEADER_CONTENT_TYPE + ": " + strContentType).encode(SystemApiClient.ENCODING))
			lstParts.append(byLineBreak)
			lstParts.append(byLineBreak)
			with open(strPath, "rb") as oFile:
				lstParts.append(oFile.read())
			lstParts.append(byLineBreak)
		lstParts.append(byBoundaryLine)
		lstParts.append(SystemApiClient.BOUNDARY_DASHES.encode(SystemApiClient.ENCODING))
		lstParts.append(byLineBreak)
		return b"".join(lstParts)

	@staticmethod
	def sendRequest(oRequest, strUrl, nTimeoutSeconds):
		try:
			with urllib.request.urlopen(oRequest, timeout=nTimeoutSeconds) as oResponse:
				byResponse = oResponse.read()
		except urllib.error.HTTPError as oException:
			strErrorBody = oException.read().decode(SystemApiClient.ENCODING, errors="replace")
			SystemApiClient.LOGGER.error("api error : %s %s %s", strUrl, oException.code, strErrorBody)
			raise
		strResponse = byResponse.decode(SystemApiClient.ENCODING)
		SystemApiClient.LOGGER.info("api response : %s %s", strUrl, strResponse)
		SystemApiClient.checkResult(strUrl, strResponse)
		return strResponse

	@staticmethod
	def checkResult(strUrl, strResponse):
		try:
			oData = json.loads(strResponse)
		except ValueError:
			return
		if not isinstance(oData, dict):
			return
		oResult = oData.get(SystemApiClient.RESPONSE_RESULT_DTO)
		if not isinstance(oResult, dict):
			return
		strResultCd = StringUtil.nvl(oResult.get(SystemApiClient.RESPONSE_RESULT_CD), "")
		if not StringUtil.equalsIgnoreCase(strResultCd, SystemApiClient.RESULT_CD_FAIL):
			return
		strErrorCd = StringUtil.nvl(oResult.get(SystemApiClient.RESPONSE_ERROR_CD), "")
		strDtlDesc = StringUtil.nvl(oResult.get(SystemApiClient.RESPONSE_DTL_DESC), "")
		SystemApiClient.LOGGER.error("api result fail : %s %s %s", strUrl, strErrorCd, strDtlDesc)
		if StringUtil.isEmpty(strDtlDesc):
			strDtlDesc = SystemApiClient.ERROR_RESULT_NO_DESC.format(strErrorCd)
		oParsedUrl = urllib.parse.urlparse(strUrl)
		raise ValueError(SystemApiClient.ERROR_RESULT_FAIL.format(oParsedUrl.path, strDtlDesc))
