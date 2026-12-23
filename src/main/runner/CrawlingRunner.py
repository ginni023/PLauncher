import json
import logging
import threading

from crawling import CrawlerEngine
from crawling import Status

from database.TestCommDAO import TestCommDAO
from database.TestTaskDAO import TestTaskDAO
from dto.KeyValueListDTO import KeyValueListDTO
from dto.TestCommDTO import TestCommDTO
from engine.LaunchUrlParser import LaunchUrlParser
from engine.SystemApiClient import SystemApiClient
from runner.CrawlingResultSender import CrawlingResultSender
from runner.SystemSessionManager import SystemSessionManager
from task.TaskDtlManager import TaskDtlManager
from task.code.TaskResult import TaskResult
from task.code.TaskStatus import TaskStatus
from util.DateUtil import DateUtil
from util.StringUtil import StringUtil


class CrawlingRunner:

	LOGGER = logging.getLogger(__name__)
	KEY_SYSTEM_NM = "systemNm"
	KEY_SYSTEM_URL = "systemUrl"
	KEY_LOGIN_YN = "loginYn"
	LOGIN_YES = "Y"
	META_VALUE_NO_LOGIN = "loginYn:N,expMin:0"
	UPLOAD_USER = ""
	CANCEL_CHECK_SECONDS = 0.5
	SUCCESS_STATUSES = (Status.COMPLETED, Status.MAX_STATES)
	CHORD_NM_SUFFIX = " 추출"
	KEEP_INPUTS = False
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
		self._updateTaskChord()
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
		self._clearResults()
		oResult = self._crawl(bLoginRequired)
		if oResult is None:
			return
		self._sendResult(strDomain, oResult)
		self.m_oTask.setStrTestResult(TaskResult.SUCCESS)
		self.m_oTask.setStrTestStatus(TaskStatus.CMP)

	def _updateTaskChord(self):
		strChordNm = StringUtil.nvl(self.m_oTask.getStrChordId(), "") + CrawlingRunner.CHORD_NM_SUFFIX
		self.m_oTask.setStrChordNm(strChordNm)
		nUpdated = TestTaskDAO.updateTestTaskChord(self.m_oTask)
		CrawlingRunner.LOGGER.info("crawling 1 task chord updated : %s (%d)", strChordNm, nUpdated)
		self.m_oTaskManager.notifyTaskDtlChanged(self.m_oTask)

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
		oKeyValueList = KeyValueListDTO.fromMap(oData)
		return oKeyValueList.toValueMap()

	def _applyServerData(self):
		strSystemUrl = self._getServerValue(CrawlingRunner.KEY_SYSTEM_URL)
		if StringUtil.isEmpty(strSystemUrl):
			raise ValueError(CrawlingRunner.ERROR_NO_SYSTEM_URL)
		self.m_oTask.setStrChordSbst(strSystemUrl)

	def _createEngine(self):
		oCrawlerConfig = SystemSessionManager.loadCrawlerConfig(self._getServerValue(CrawlingRunner.KEY_SYSTEM_URL))
		self.m_strOutputDir = oCrawlerConfig.get_output_dir()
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
		oLoginResult = SystemSessionManager.login(self.m_oEngine, strSystemUrl, self.m_oTask, self.m_oTaskManager,
												  self.m_oTask.getStrChordId())
		CrawlingRunner.LOGGER.info("crawling 4-2 login : %s", oLoginResult.value)
		if not SystemSessionManager.isLoginSaved(oLoginResult):
			if not self._isStopped():
				strReason = oLoginResult.value + " " + self.m_oEngine.get_error_message()
				self._setError(CrawlingRunner.ERROR_LOGIN_FAILED + strReason)
			return False
		SystemSessionManager.saveSession(self.m_oSystemInfo, self._buildMetaValue(True))
		return True

	def _clearResults(self):
		strSystemUrl = self._getServerValue(CrawlingRunner.KEY_SYSTEM_URL)
		strSystemId = self.m_oTask.getStrChordId()
		strResultDir = str(self.m_oEngine.get_output_dir(strSystemUrl, strSystemId))
		self.m_oEngine.clear_results(strSystemUrl, strSystemId, CrawlingRunner.KEEP_INPUTS)
		CrawlingRunner.LOGGER.info("crawling 5-1 clear results : %s", strResultDir)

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
		oSaved = SystemSessionManager.selectSystemInfo(self.m_oTask.getStrChordId())
		if oSaved is not None:
			self.m_oSystemInfo = oSaved
			CrawlingRunner.LOGGER.info("crawling 2 system info found : %s (%s)", oSaved.getStrMetaKey(),
									   oSaved.getStrMetaValue())
			return
		oComm = TestCommDTO()
		oComm.setStrMetaKey(self.m_oTask.getStrChordId())
		oComm.setStrUprDivKey(SystemSessionManager.UPR_DIV_KEY_SYSTEM_INFO)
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
		return SystemSessionManager.buildLoginMetaValue(self.m_oSystemInfo)

	def _isSessionValid(self):
		return SystemSessionManager.isSessionValid(self.m_oSystemInfo)

	def _isLoginRequired(self):
		strLoginYn = self._getServerValue(CrawlingRunner.KEY_LOGIN_YN)
		return StringUtil.equalsIgnoreCase(strLoginYn, CrawlingRunner.LOGIN_YES)

	def _saveSystemInfo(self, strMetaValue, strValueDesc):
		SystemSessionManager.saveSystemInfo(self.m_oSystemInfo, strMetaValue, strValueDesc)

	def _setError(self, strMessage):
		CrawlingRunner.LOGGER.warning("crawling error : %s", strMessage)
		self.m_oTask.setStrTestResult(TaskResult.FAIL)
		self.m_oTask.setStrTestStatus(TaskStatus.ERR)
		self.m_oTask.setStrErrMsg(strMessage)

	def _getServerValue(self, strKey):
		return self.m_oTaskManager.getServerValue(strKey)

	def _isStopped(self):
		return self.m_oStopEvent.is_set()
