import logging
import os

from crawling import CrawlerConfig
from crawling import CrawlerEngine
from crawling import LoginResult

from database.TestCommDAO import TestCommDAO
from dto.TestCommDTO import TestCommDTO
from util.DateUtil import DateUtil
from util.MetaValueUtil import MetaValueUtil
from util.PathUtil import PathUtil
from util.PlaywrightUtil import PlaywrightUtil
from util.StringUtil import StringUtil


class SystemSessionManager:

	LOGGER = logging.getLogger(__name__)
	CRAWLER_CONFIG_FILE_NAME = "crawler.properties"
	UPR_DIV_KEY_SYSTEM_INFO = "PL_UI_SYSTEM_INFO"
	META_KEY_LOGIN_YN = "loginYn"
	META_KEY_EXP_MIN = "expMin"
	META_KEY_SESSION_SAVE_DT = "sessionSaveDt"
	VALUE_DESC_SESSION_PREFIX = "sessionSaveDt:"
	META_VALUE_LOGIN_PREFIX = "loginYn:Y,expMin:"
	LOGIN_YES = "Y"
	DEFAULT_EXP_MIN = "20"
	SESSION_FILE_EXT = ".json"

	def __init__(self):
		raise TypeError("SystemSessionManager cannot be instantiated")

	@staticmethod
	def selectSystemInfo(strSystemId):
		oComm = TestCommDTO()
		oComm.setStrMetaKey(strSystemId)
		oComm.setStrUprDivKey(SystemSessionManager.UPR_DIV_KEY_SYSTEM_INFO)
		return TestCommDAO.selectTestComm(oComm)

	@staticmethod
	def loadCrawlerConfig(strStartUrl):
		strConfigPath = os.path.join(PathUtil.getAppDir(), SystemSessionManager.CRAWLER_CONFIG_FILE_NAME)
		oCrawlerConfig = CrawlerConfig.load(strConfigPath)
		oCrawlerConfig.set_auth_dir(PlaywrightUtil.getAuthDir())
		oCrawlerConfig.set_output_dir(SystemSessionManager.toAppPath(oCrawlerConfig.get_output_dir()))
		oCrawlerConfig.set_start_url(strStartUrl)
		return oCrawlerConfig

	@staticmethod
	def createEngine(strStartUrl):
		return CrawlerEngine(SystemSessionManager.loadCrawlerConfig(strStartUrl))

	@staticmethod
	def getSessionPath(strSystemId):
		return os.path.join(PlaywrightUtil.getAuthDir(), strSystemId + SystemSessionManager.SESSION_FILE_EXT)

	@staticmethod
	def isLoginRequired(oComm):
		strLoginYn = MetaValueUtil.findItem(oComm.getStrMetaValue(), SystemSessionManager.META_KEY_LOGIN_YN)
		return StringUtil.equalsIgnoreCase(strLoginYn, SystemSessionManager.LOGIN_YES)

	@staticmethod
	def getExpMinutes(oComm):
		strExpMin = MetaValueUtil.findItem(oComm.getStrMetaValue(), SystemSessionManager.META_KEY_EXP_MIN)
		if not StringUtil.isPositiveInteger(strExpMin):
			strExpMin = SystemSessionManager.DEFAULT_EXP_MIN
		return int(strExpMin)

	@staticmethod
	def buildLoginMetaValue(oComm):
		return SystemSessionManager.META_VALUE_LOGIN_PREFIX + str(SystemSessionManager.getExpMinutes(oComm))

	@staticmethod
	def isSessionValid(oComm):
		strSaveDt = MetaValueUtil.findItem(oComm.getStrValueDesc(), SystemSessionManager.META_KEY_SESSION_SAVE_DT)
		if StringUtil.isEmpty(strSaveDt):
			SystemSessionManager.LOGGER.info("no saved session, login : %s", oComm.getStrMetaKey())
			return False
		oSaveDt = DateUtil.parseDateTime(strSaveDt)
		if oSaveDt is None:
			SystemSessionManager.LOGGER.warning("invalid session save time, login : %s", strSaveDt)
			return False
		nExpMinutes = SystemSessionManager.getExpMinutes(oComm)
		oExpireDt = DateUtil.addMinutes(oSaveDt, nExpMinutes)
		bValid = oExpireDt > DateUtil.getNow()
		SystemSessionManager.LOGGER.info("session save %s + %d min, valid : %s", strSaveDt, nExpMinutes, bValid)
		return bValid

	@staticmethod
	def login(oEngine, strUrl, oTask, oTaskManager, strSystemId):
		oLoginDoneEvent = oTaskManager.requestLogin(oTask)
		try:
			oLoginResult = oEngine.login(strUrl, oLoginDoneEvent, strSystemId)
		finally:
			oTaskManager.finishLogin(oTask)
		SystemSessionManager.LOGGER.info("login : %s (%s)", oLoginResult.value, strSystemId)
		return oLoginResult

	@staticmethod
	def isLoginSaved(oLoginResult):
		return oLoginResult == LoginResult.SAVED

	@staticmethod
	def saveSession(oComm, strMetaValue):
		strValueDesc = SystemSessionManager.VALUE_DESC_SESSION_PREFIX + DateUtil.getNowDateTime()
		SystemSessionManager.saveSystemInfo(oComm, strMetaValue, strValueDesc)

	@staticmethod
	def saveSystemInfo(oComm, strMetaValue, strValueDesc):
		oComm.setStrMetaValue(strMetaValue)
		oComm.setStrValueDesc(strValueDesc)
		oComm.setStrSysRecdChgDt(DateUtil.getNowDateTime())
		nUpdated = TestCommDAO.updateTestComm(oComm)
		if nUpdated == 0:
			SystemSessionManager.LOGGER.warning("system info not updated, no saved system : %s", oComm.getStrMetaKey())
			return
		SystemSessionManager.LOGGER.info("system info updated : %s (%s)", oComm.getStrMetaKey(), strMetaValue)

	@staticmethod
	def toAppPath(strPath):
		if os.path.isabs(strPath):
			return strPath
		strJoined = os.path.join(PathUtil.getAppDir(), strPath)
		return os.path.normpath(strJoined)
