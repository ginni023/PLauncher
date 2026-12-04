import json
import logging
import os
import threading

from crawling import CrawlerConfig
from crawling import CrawlerEngine
from crawling import LoginResult
from crawling import Status

from database.TestCommDAO import TestCommDAO
from dto.TestCommDTO import TestCommDTO
from engine.LaunchUrlParser import LaunchUrlParser
from engine.SystemApiClient import SystemApiClient
from runner.CrawlingResultSender import CrawlingResultSender
from task.TaskDtlManager import TaskDtlManager
from task.code.TaskResult import TaskResult
from task.code.TaskStatus import TaskStatus
from util.DateUtil import DateUtil
from util.MetaValueUtil import MetaValueUtil
from util.PathUtil import PathUtil
from util.StringUtil import StringUtil


class CrawlingRunner:

	LOGGER = logging.getLogger(__name__)
	CRAWLER_CONFIG_FILE_NAME = "crawler.properties"
	KEY_SYSTEM_NM = "systemNm"
	KEY_SYSTEM_URL = "systemUrl"
	KEY_LOGIN_YN = "loginYn"
	LOGIN_YES = "Y"
	UPR_DIV_KEY_SYSTEM_INFO = "PL_UI_SYSTEM_INFO"
	META_VALUE_NO_LOGIN = "loginYn:N,expMin:0"
	META_VALUE_LOGIN_PREFIX = "loginYn:Y,expMin:"
	DEFAULT_EXP_MIN = "20"
	META_KEY_EXP_MIN = "expMin"
	META_KEY_SESSION_SAVE_DT = "sessionSaveDt"
	VALUE_DESC_SESSION_PREFIX = "sessionSaveDt:"
	UPLOAD_USER = ""
	CANCEL_CHECK_SECONDS = 0.5
	SUCCESS_STATUSES = (Status.COMPLETED, Status.MAX_STATES)
	RESPONSE_KEY_VALUE_LIST = "keyValueListDTO"
	RESPONSE_KEY_VALUE = "keyValueDTO"
	RESPONSE_KEY = "key"
	RESPONSE_VALUE = "value"
	ERROR_NOT_OBJECT ="서버 응답이 JSON 객체가 아닙니다 : "
	ERROR_NO_SYSTEM_URL ="서버 정보에 시스템 URL(systemUrl)이 없습니다."
	ERROR_LOGIN_FAILED = "로그인 실패 : "
	ERROR_CRAWL_FAILED = "크롤링 실패 : "

	def __init__(self, oTask, oConfig, oStopEvent, oTaskManager):
		self.m_oTask = oTask
		self.m_oConfig = oConfig
		self.m_oStopEvent = oStopEvent
		self.m_oTaskManager = oTaskManager
		self.m_oSystemInfo = None
		self.m_oEngine = None
		self.m_oDoneEvent = None
		self.m_strOutputDir = ""
		self.m_lstTestDtl = []

	@staticmethod
	def run(oTask, oConfig, oStopEvent, oTaskManager):
		oRunner = CrawlingRunner(oTask, oConfig, oStopEvent, oTaskManager)
		oRunner.execute()

	def initMembers(self):
		self.m_oSystemInfo = None
		self.m_oEngine = None
		self.m_oDoneEvent = threading.Event()
		self.m_strOutputDir = ""
		self.m_lstTestDtl = []

	def execute(self):
		self.initMembers()
		try:
			self._executeSteps()
		except Exception:
			self._finishTestDtl(TaskStatus.ERR, TaskResult.FAIL)
			raise
		finally:
			self.m_oDoneEvent.set()
		strState = TaskDtlManager.getFinishState(self.m_oTask, self._isStopped())
		self._finishTestDtl(strState, self.m_oTask.getStrTestResult())

	def _executeSteps(self):
		mapParams = LaunchUrlParser.parseParams(self.m_oTask.getStrTaskAdr())
		strDomain = LaunchUrlParser.getParam(mapParams, LaunchUrlParser.PARAM_DOMAIN)
		strSystemId = self.m_oTask.getStrChordId()
		strType = self.m_oTask.getStrTaskType()
		self._loadSystemInfo()
		CrawlingRunner.LOGGER.info("crawling 2 server data : %s, %s, %s", strDomain, strSystemId, strType)
		strResponse = SystemApiClient.getServerData(strDomain, strSystemId, strType)
		mapData = self._parseServerData(strResponse)
		self.m_oTaskManager.setServerData(mapData)
		CrawlingRunner.LOGGER.info("crawling 3 parse : %s", mapData)
		self._applyServerData()
		self._saveServerData()
		self._createTestDtl()
		if self._isStopped():
			return
		self._startTestDtl()
		self._createEngine()
		bLoginRequired = self._isLoginRequired()
		CrawlingRunner.LOGGER.info("crawling 4 login required : %s", bLoginRequired)
		if bLoginRequired:
			if self._isSessionValid():
				CrawlingRunner.LOGGER.info("crawling 4-2 session valid, skip login : %s",
										   self.m_oSystemInfo.getStrValueDesc())
			elif not self._login():
				return
		else:
			self._saveSystemInfo(CrawlingRunner.META_VALUE_NO_LOGIN, None)
		if self._isStopped():
			return
		oResult = self._crawl(bLoginRequired)
		if oResult is None:
			return
		self._sendResult(strDomain, oResult)
		self.m_oTask.setStrTestResult(TaskResult.SUCCESS)
		self.m_oTask.setStrTestStatus(TaskStatus.CMP)

	def _createTestDtl(self):
		self.m_lstTestDtl = TaskDtlManager.createTaskDtls(self.m_oTask)
		CrawlingRunner.LOGGER.info("crawling 3-1 task dtl : %d", len(self.m_lstTestDtl))
		self.m_oTaskManager.notifyTaskDtlChanged(self.m_oTask)

	def _startTestDtl(self):
		TaskDtlManager.startTaskDtls(self.m_lstTestDtl)
		CrawlingRunner.LOGGER.info("crawling 4 task dtl working : %d", len(self.m_lstTestDtl))
		self.m_oTaskManager.notifyTaskDtlChanged(self.m_oTask)

	def _finishTestDtl(self, strState, strResult):
		TaskDtlManager.finishTaskDtls(self.m_lstTestDtl, strState, strResult)
		self.m_oTaskManager.notifyTaskDtlChanged(self.m_oTask)

	def _parseServerData(self, strResponse):
		oData = json.loads(strResponse)
		if not isinstance(oData, dict):
			raise ValueError(CrawlingRunner.ERROR_NOT_OBJECT + strResponse)
		mapData = {}
		oKeyValueList = oData.get(CrawlingRunner.RESPONSE_KEY_VALUE_LIST)
		if not isinstance(oKeyValueList, dict):
			return mapData
		lstKeyValue = oKeyValueList.get(CrawlingRunner.RESPONSE_KEY_VALUE)
		if not isinstance(lstKeyValue, list):
			return mapData
		for oKeyValue in lstKeyValue:
			if not isinstance(oKeyValue, dict):
				continue
			oKey = oKeyValue.get(CrawlingRunner.RESPONSE_KEY)
			if oKey is None:
				continue
			oValue = oKeyValue.get(CrawlingRunner.RESPONSE_VALUE)
			if oValue is None:
				mapData[str(oKey)] = ""
			else:
				mapData[str(oKey)] = str(oValue)
		return mapData

	def _applyServerData(self):
		strSystemUrl = self._getServerValue(CrawlingRunner.KEY_SYSTEM_URL)
		if StringUtil.isEmpty(strSystemUrl):
			raise ValueError(CrawlingRunner.ERROR_NO_SYSTEM_URL)
		self.m_oTask.setStrChordNm(self._getServerValue(CrawlingRunner.KEY_SYSTEM_NM))
		self.m_oTask.setStrChordSbst(strSystemUrl)

	def _createEngine(self):
		strConfigPath = os.path.join(PathUtil.getAppDir(), CrawlingRunner.CRAWLER_CONFIG_FILE_NAME)
		oCrawlerConfig = CrawlerConfig.load(strConfigPath)
		oCrawlerConfig.set_auth_dir(CrawlingRunner._toAppPath(oCrawlerConfig.get_auth_dir()))
		self.m_strOutputDir = CrawlingRunner._toAppPath(oCrawlerConfig.get_output_dir())
		oCrawlerConfig.set_output_dir(self.m_strOutputDir)
		oCrawlerConfig.set_start_url(self._getServerValue(CrawlingRunner.KEY_SYSTEM_URL))
		self.m_oEngine = CrawlerEngine(oCrawlerConfig)
		oThread = threading.Thread(target=self._watchCancel, name="CrawlingCancelWatcher", daemon=True)
		oThread.start()

	def _watchCancel(self):
		while not self.m_oDoneEvent.wait(CrawlingRunner.CANCEL_CHECK_SECONDS):
			if self.m_oStopEvent.is_set():
				CrawlingRunner.LOGGER.info("crawling cancel : %s", self.m_oTask.getStrTaskId())
				self.m_oEngine.cancel()
				return

	def _login(self):
		strSystemUrl = self._getServerValue(CrawlingRunner.KEY_SYSTEM_URL)
		oLoginDoneEvent = self.m_oTaskManager.requestLogin(self.m_oTask)
		try:
			oLoginResult = self.m_oEngine.login(strSystemUrl, oLoginDoneEvent, self.m_oTask.getStrChordId())
		finally:
			self.m_oTaskManager.finishLogin(self.m_oTask)
		CrawlingRunner.LOGGER.info("crawling 4-2 login : %s", oLoginResult.value)
		if oLoginResult != LoginResult.SAVED:
			if not self._isStopped():
				strReason = oLoginResult.value + " " + self.m_oEngine.get_error_message()
				self._setError(CrawlingRunner.ERROR_LOGIN_FAILED + strReason)
			return False
		strValueDesc = CrawlingRunner.VALUE_DESC_SESSION_PREFIX + DateUtil.getNowDateTime()
		self._saveSystemInfo(self._buildMetaValue(True), strValueDesc)
		return True

	def _crawl(self, bLoginRequired):
		strSystemUrl = self._getServerValue(CrawlingRunner.KEY_SYSTEM_URL)
		oResult = self.m_oEngine.crawl(strSystemUrl, bLoginRequired, None, None, self.m_oTask.getStrChordId())
		CrawlingRunner.LOGGER.info("crawling 5 crawl : %s (%s)", oResult.status.value, oResult.output_dir)
		if oResult.status in CrawlingRunner.SUCCESS_STATUSES:
			return oResult
		if not self._isStopped():
			self._setError(CrawlingRunner.ERROR_CRAWL_FAILED + oResult.status.value + " " + oResult.message)
		return None

	def _sendResult(self, strDomain, oResult):
		strSystemId = self.m_oTask.getStrChordId()
		strType = self.m_oTask.getStrTaskType()
		nMaxBytes = self.m_oConfig.getApiMaxSizeBytes()
		CrawlingRunner.LOGGER.info("crawling 6 send json result : %s, %s, %s (%s)", strDomain, strSystemId, strType,
								   oResult.output_dir)
		lstResponses = CrawlingResultSender.sendJsonResult(strDomain, strSystemId, strType, self.m_strOutputDir,
														   nMaxBytes)
		CrawlingRunner.LOGGER.info("crawling 6 send json result done : %d times", len(lstResponses))
		lstUploadResponses = CrawlingResultSender.sendScreenshots(strDomain, CrawlingRunner.UPLOAD_USER, strSystemId,
																  self.m_strOutputDir, nMaxBytes)
		CrawlingRunner.LOGGER.info("crawling 6 send screenshots done : %d times", len(lstUploadResponses))
		strResponse = SystemApiClient.sendRstDone(strDomain, strSystemId, strType, TaskStatus.CMP)
		CrawlingRunner.LOGGER.info("crawling 6 send done : %s", strResponse)

	def _loadSystemInfo(self):
		oComm = TestCommDTO()
		oComm.setStrMetaKey(self.m_oTask.getStrChordId())
		oComm.setStrUprDivKey(CrawlingRunner.UPR_DIV_KEY_SYSTEM_INFO)
		oSaved = TestCommDAO.selectTestComm(oComm)
		if oSaved is not None:
			self.m_oSystemInfo = oSaved
			CrawlingRunner.LOGGER.info("crawling 2 system info found : %s (%s)", oSaved.getStrMetaKey(),
									   oSaved.getStrMetaValue())
			return
		oComm.setStrSysRecdCretDt(DateUtil.getNowDateTime())
		TestCommDAO.insertTestComm(oComm)
		self.m_oSystemInfo = oComm
		CrawlingRunner.LOGGER.info("crawling 2 system info created : %s", oComm.getStrMetaKey())

	def _saveServerData(self):
		oComm = self.m_oSystemInfo
		oComm.setStrDisNm(self._getServerValue(CrawlingRunner.KEY_SYSTEM_NM))
		oComm.setStrAliasNm(self._getServerValue(CrawlingRunner.KEY_SYSTEM_URL))
		oComm.setStrMetaValue(self._buildMetaValue(self._isLoginRequired()))
		oComm.setStrSysRecdChgDt(DateUtil.getNowDateTime())
		nUpdated = TestCommDAO.updateTestCommServerData(oComm)
		if nUpdated == 0:
			CrawlingRunner.LOGGER.warning("crawling 3 server data not updated, no saved system : %s",
										  oComm.getStrMetaKey())
			return
		CrawlingRunner.LOGGER.info("crawling 3 server data updated : %s (%s, %s, %s)", oComm.getStrMetaKey(),
								   oComm.getStrDisNm(), oComm.getStrAliasNm(), oComm.getStrMetaValue())

	def _buildMetaValue(self, bLoginRequired):
		if not bLoginRequired:
			return CrawlingRunner.META_VALUE_NO_LOGIN
		return CrawlingRunner.META_VALUE_LOGIN_PREFIX + str(self._getExpMinutes())

	def _getSavedExpMin(self):
		return MetaValueUtil.findItem(self.m_oSystemInfo.getStrMetaValue(), CrawlingRunner.META_KEY_EXP_MIN)

	def _getExpMinutes(self):
		strExpMin = self._getSavedExpMin()
		if not StringUtil.isPositiveInteger(strExpMin):
			strExpMin = CrawlingRunner.DEFAULT_EXP_MIN
		return int(strExpMin)

	def _isSessionValid(self):
		strSaveDt = MetaValueUtil.findItem(self.m_oSystemInfo.getStrValueDesc(), CrawlingRunner.META_KEY_SESSION_SAVE_DT)
		if StringUtil.isEmpty(strSaveDt):
			CrawlingRunner.LOGGER.info("crawling 4-2 no saved session, login")
			return False
		oSaveDt = DateUtil.parseDateTime(strSaveDt)
		if oSaveDt is None:
			CrawlingRunner.LOGGER.warning("crawling 4-2 invalid session save time, login : %s", strSaveDt)
			return False
		nExpMinutes = self._getExpMinutes()
		oExpireDt = DateUtil.addMinutes(oSaveDt, nExpMinutes)
		bValid = oExpireDt > DateUtil.getNow()
		CrawlingRunner.LOGGER.info("crawling 4-2 session save %s + %d min, valid : %s", strSaveDt, nExpMinutes,
								   bValid)
		return bValid

	def _isLoginRequired(self):
		strLoginYn = self._getServerValue(CrawlingRunner.KEY_LOGIN_YN)
		return StringUtil.equalsIgnoreCase(strLoginYn, CrawlingRunner.LOGIN_YES)

	def _saveSystemInfo(self, strMetaValue, strValueDesc):
		oComm = self.m_oSystemInfo
		oComm.setStrMetaValue(strMetaValue)
		oComm.setStrValueDesc(strValueDesc)
		oComm.setStrSysRecdChgDt(DateUtil.getNowDateTime())
		nUpdated = TestCommDAO.updateTestComm(oComm)
		if nUpdated == 0:
			CrawlingRunner.LOGGER.warning("crawling system info not updated, no saved system : %s",
										  oComm.getStrMetaKey())
			return
		CrawlingRunner.LOGGER.info("crawling system info updated : %s (%s)", oComm.getStrMetaKey(), strMetaValue)

	def _setError(self, strMessage):
		CrawlingRunner.LOGGER.warning("crawling error : %s", strMessage)
		self.m_oTask.setStrTestResult(TaskResult.FAIL)
		self.m_oTask.setStrTestStatus(TaskStatus.ERR)
		self.m_oTask.setStrErrMsg(strMessage)

	def _getServerValue(self, strKey):
		return self.m_oTaskManager.getServerValue(strKey)

	def _isStopped(self):
		return self.m_oStopEvent.is_set()

	@staticmethod
	def _toAppPath(strPath):
		if os.path.isabs(strPath):
			return strPath
		strJoined = os.path.join(PathUtil.getAppDir(), strPath)
		return os.path.normpath(strJoined)
