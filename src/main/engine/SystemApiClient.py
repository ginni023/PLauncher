import json
import logging
import urllib.error
import urllib.request

from util.StringUtil import StringUtil


class SystemApiClient:

	LOGGER = logging.getLogger(__name__)
	SERVER_DATA_PATH = "/api/ext/retvUiTestInfo"
	REQUEST_TIMEOUT_SECONDS = 10
	HEADER_CONTENT_TYPE = "Content-Type"
	HEADER_AUTHORIZATION = "Authorization"
	HEADER_USER_AGENT = "User-Agent"
	USER_AGENT_LAUNCHER = "Launcher"
	AUTH_SCHEME_BEARER = "Bearer "
	CONTENT_TYPE_JSON = "application/json; charset=utf-8"
	METHOD_POST = "POST"
	ENCODING = "utf-8"
	REQUEST_SYSTEM_ID = "systemId"
	REQUEST_TYPE = "TYPE"
	REQUEST_KEY_VALUE_LIST = "keyValueListDTO"
	REQUEST_KEY_VALUE = "keyValueDTO"
	REQUEST_KEY = "key"
	REQUEST_VALUE = "value"
	URL_SEPARATOR = "/"
	ERROR_NO_DOMAIN = "서버 주소(domain)가 없습니다."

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
		SystemApiClient.LOGGER.info("authenticate not implemented yet : %s", strDomain)
		return not StringUtil.isEmpty(strToken)

	@staticmethod
	def getServerData(strDomain, strSystemId, strType):
		SystemApiClient.LOGGER.info("getServerData domain : [%s] systemId : [%s] type : [%s]", strDomain, strSystemId,
									strType)
		strUrl = SystemApiClient.buildUrl(strDomain, SystemApiClient.SERVER_DATA_PATH)
		lstKeyValues = []
		lstKeyValues.append((SystemApiClient.REQUEST_SYSTEM_ID, strSystemId))
		lstKeyValues.append((SystemApiClient.REQUEST_TYPE, strType))
		mapRequest = SystemApiClient.buildKeyValueRequest(lstKeyValues)
		return SystemApiClient.postJson(strUrl, mapRequest)

	@staticmethod
	def buildKeyValueRequest(lstKeyValues):
		lstKeyValueDto = []
		for tKeyValue in lstKeyValues:
			mapKeyValue = {}
			mapKeyValue[SystemApiClient.REQUEST_KEY] = tKeyValue[0]
			mapKeyValue[SystemApiClient.REQUEST_VALUE] = tKeyValue[1]
			lstKeyValueDto.append(mapKeyValue)
		mapKeyValueList = {}
		mapKeyValueList[SystemApiClient.REQUEST_KEY_VALUE] = lstKeyValueDto
		mapRequest = {}
		mapRequest[SystemApiClient.REQUEST_KEY_VALUE_LIST] = mapKeyValueList
		return mapRequest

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
	def postJson(strUrl, mapRequest):
		strBody = json.dumps(mapRequest, ensure_ascii=False)
		byBody = strBody.encode(SystemApiClient.ENCODING)
		oRequest = urllib.request.Request(strUrl, data=byBody, method=SystemApiClient.METHOD_POST)
		oRequest.add_header(SystemApiClient.HEADER_CONTENT_TYPE, SystemApiClient.CONTENT_TYPE_JSON)
		bHasToken = SystemApiClient.addCommonHeaders(oRequest)
		SystemApiClient.LOGGER.info("api request : %s %s (token %s)", strUrl, strBody, bHasToken)
		try:
			with urllib.request.urlopen(oRequest, timeout=SystemApiClient.REQUEST_TIMEOUT_SECONDS) as oResponse:
				byResponse = oResponse.read()
		except urllib.error.HTTPError as oException:
			strErrorBody = oException.read().decode(SystemApiClient.ENCODING, errors="replace")
			SystemApiClient.LOGGER.error("api error : %s %s %s", strUrl, oException.code, strErrorBody)
			raise
		strResponse = byResponse.decode(SystemApiClient.ENCODING)
		SystemApiClient.LOGGER.info("api response : %s %s", strUrl, strResponse)
		return strResponse
