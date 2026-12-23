import io
import json
import logging
import os
import subprocess
import threading

from database.TestTaskDAO import TestTaskDAO
from dto.KeyValueListDTO import KeyValueListDTO
from dto.RhsRehearsalDtlListDTO import RhsRehearsalDtlListDTO
from dto.TestCommDTO import TestCommDTO
from engine.LaunchUrlParser import LaunchUrlParser
from engine.LauncherConfig import LauncherConfig
from engine.PlaywrightInstaller import PlaywrightInstaller
from engine.SystemApiClient import SystemApiClient
from runner.SystemSessionManager import SystemSessionManager
from task.TaskDtlDisplay import TaskDtlDisplay
from task.TaskDtlManager import TaskDtlManager
from task.code.TaskResult import TaskResult
from task.code.TaskStatus import TaskStatus
from task.code.TaskType import TaskType
from util.PathUtil import PathUtil
from util.PlaywrightUtil import PlaywrightUtil
from util.StringUtil import StringUtil


class UiTestRunner:

	LOGGER = logging.getLogger(__name__)
	RESPONSE_CHORD_BAS = "bcdChordBasDTO"
	RESPONSE_CHORD_ID = "chord_Id"
	RESPONSE_CHORD_NM = "chord_Nm"
	RESPONSE_CHORD_SBST = "chord_Sbst"
	RESPONSE_CHORD_TYPE = "chord_Type"
	KEY_UI_SYSTEM = "UI_SYSTEM"
	KEY_UI_SCRIPT = "UI_SCRIPT"
	KEY_LOGIN_YN = "loginYn"
	LOGIN_YES = "Y"
	ENCODING = "utf-8"
	LINE_FEED = "\n"
	PATH_SEPARATOR = "/"
	ARG_TEST = "test"
	ARG_PROJECT = "--project"
	ARG_REPORTER_LIST = "--reporter=list"
	ARG_HEADED = "--headed"
	ENV_FORCE_COLOR = "FORCE_COLOR"
	FORCE_COLOR_OFF = "0"
	CANCEL_CHECK_SECONDS = 0.5
	KILL_COMMAND = ("taskkill", "/T", "/F", "/PID")
	ERROR_CLASS_TEST_FAIL = "PLAYWRIGHT_TEST_FAIL"
	ERROR_NOT_OBJECT = "테스트 정보 응답이 JSON 객체가 아닙니다 : "
	ERROR_NO_UI_SYSTEM = "테스트 정보에 시스템(UI_SYSTEM)이 없습니다."
	ERROR_NO_UI_SCRIPT = "테스트 정보에 스크립트(UI_SCRIPT)가 없습니다."
	ERROR_NO_SCRIPT_FILE = "실행할 Playwright 스크립트가 없습니다 (rehearsalId 없는 주소)"
	ERROR_NO_REQUIRED_PARAM = "서버에서 필수 파라미터가 전달되지 않았습니다 : "
	ERROR_NO_SYSTEM_INFO = "시스템 정보가 없어 로그인할 수 없습니다 (먼저 시스템 크롤링 필요) : "
	ERROR_NO_SYSTEM_URL = "시스템 URL이 없어 로그인할 수 없습니다 : "
	ERROR_LOGIN_FAILED = "로그인 실패 : "
	ERROR_TEST_FAILED = "Playwright 테스트 실패 : 실패 %d건, 결과 없음 %d건 / 전체 %d건 (exit %d)"

	def __init__(self, oTask, oConfig, oStopEvent, oTaskManager):
		self.m_oTask = oTask
		self.m_oConfig = oConfig
		self.m_oStopEvent = oStopEvent
		self.m_oTaskManager = oTaskManager
		self.m_strTestInfo = ""
		self.m_oTestInfoList = KeyValueListDTO()
		self.m_strScriptPath = ""
		self.m_oSystemInfo = None
		self.m_bLoginRequired = True
		self.m_strScriptDirName = ""
		self.m_strDomain = ""
		self.m_lstTestDtl = []
		self.m_lstDisplayDtl = []
		self.m_oRunLog = io.StringIO()
		self.m_oProcess = None
		self.m_oDoneEvent = threading.Event()
		self.m_bTestFinished = False

	@staticmethod
	def run(oTask, oConfig, oStopEvent, oTaskManager):
		oRunner = UiTestRunner(oTask, oConfig, oStopEvent, oTaskManager)
		oRunner.execute()

	def initMembers(self):
		self.m_strTestInfo = ""
		self.m_oTestInfoList = KeyValueListDTO()
		self.m_strScriptPath = ""
		self.m_oSystemInfo = None
		self.m_bLoginRequired = True
		self.m_strScriptDirName = ""
		self.m_strDomain = ""
		self.m_lstTestDtl = []
		self.m_lstDisplayDtl = []
		self.m_oRunLog = io.StringIO()
		self.m_oProcess = None
		self.m_oDoneEvent = threading.Event()
		self.m_bTestFinished = False

	def execute(self):
		self.initMembers()
		try:
			self._executeSteps()
		except Exception as oException:
			self._setDtlError(type(oException).__name__, str(oException) + UiTestRunner.LINE_FEED + self.m_oRunLog.getvalue())
			self._finishTestDtl(TaskStatus.ERR, TaskResult.FAIL)
			raise
		finally:
			self.m_oDoneEvent.set()
		strState = TaskDtlManager.getFinishState(self.m_oTask, self._isStopped())
		self._finishTestDtl(strState, self.m_oTask.getStrTestResult())
		if self.m_bTestFinished:
			self._sendResult()

	def _executeSteps(self):
		UiTestRunner.LOGGER.info("ui test start : %s", self.m_oTask.getStrTaskId())
		self.m_strTestInfo = self.getTestInfoData()
		if not StringUtil.isEmpty(self.m_strTestInfo):
			self._applyTestInfo()
			self._saveScriptFile()
		if StringUtil.isEmpty(self.m_strScriptPath):
			raise ValueError(UiTestRunner.ERROR_NO_SCRIPT_FILE)
		self._createTestDtl()
		self._createDisplayDtl()
		if self._isStopped():
			return
		self._startTestDtl()
		self._checkPlaywright()
		if self._isStopped():
			return
		self._checkLogin()
		if self._isStopped():
			return
		nExitCode = self._runPlaywright()
		self._applyPlaywrightResult(nExitCode)

	def getTestInfoData(self):
		mapParams = LaunchUrlParser.parseParams(self.m_oTask.getStrTaskAdr())
		strDomain = LaunchUrlParser.getParam(mapParams, LaunchUrlParser.PARAM_DOMAIN)
		self.m_strDomain = strDomain
		strRehearsalId = LaunchUrlParser.getParam(mapParams, LaunchUrlParser.PARAM_REHEARSAL_ID)
		strExeSeq = LaunchUrlParser.getParam(mapParams, LaunchUrlParser.PARAM_EXE_SEQ)
		strCaseOrd = LaunchUrlParser.getParam(mapParams, LaunchUrlParser.PARAM_CASE_ORD)
		strChordId = LaunchUrlParser.getParam(mapParams, LaunchUrlParser.PARAM_CHORD_ID)
		if StringUtil.isEmpty(strRehearsalId):
			UiTestRunner.LOGGER.info("ui test 2 test info skipped, no rehearsalId : %s", self.m_oTask.getStrTaskId())
			return ""
		UiTestRunner.LOGGER.info("ui test 2 test info : %s, %s, %s, %s, %s", strDomain, strRehearsalId, strExeSeq,
								 strCaseOrd, strChordId)
		strResponse = SystemApiClient.getTestInfoData(strDomain, strRehearsalId, strExeSeq, strCaseOrd, strChordId)
		UiTestRunner.LOGGER.info("ui test 2 test info received : %d chars", len(strResponse))
		return strResponse

	def _applyTestInfo(self):
		oData = json.loads(self.m_strTestInfo)
		if not isinstance(oData, dict):
			raise ValueError(UiTestRunner.ERROR_NOT_OBJECT + self.m_strTestInfo)
		self.m_oTestInfoList = KeyValueListDTO.fromMap(oData)
		strSystemId = self._getTestInfoValue(UiTestRunner.KEY_UI_SYSTEM)
		if StringUtil.isEmpty(strSystemId):
			raise ValueError(UiTestRunner.ERROR_NO_UI_SYSTEM)
		mapChord = UiTestRunner.getChordBas(oData)
		if mapChord is None:
			UiTestRunner.LOGGER.warning("ui test 3 no %s : %s", UiTestRunner.RESPONSE_CHORD_BAS,
										self.m_oTask.getStrTaskId())
		else:
			self.m_oTask.setStrChordId(mapChord.get(UiTestRunner.RESPONSE_CHORD_ID, self.m_oTask.getStrChordId()))
			self.m_oTask.setStrChordNm(mapChord.get(UiTestRunner.RESPONSE_CHORD_NM, self.m_oTask.getStrChordNm()))
			self.m_oTask.setStrChordSbst(mapChord.get(UiTestRunner.RESPONSE_CHORD_SBST,
													  self.m_oTask.getStrChordSbst()))
			self.m_oTask.setStrChordType(mapChord.get(UiTestRunner.RESPONSE_CHORD_TYPE,
													  self.m_oTask.getStrChordType()))
		self.m_oTask.setStrResource(strSystemId)
		nUpdated = TestTaskDAO.updateTestTaskChord(self.m_oTask)
		UiTestRunner.LOGGER.info("ui test 3 task chord updated : %s, %s, system %s (%d)",
								 self.m_oTask.getStrChordId(), self.m_oTask.getStrChordNm(), strSystemId, nUpdated)
		self.m_oTaskManager.notifyTaskDtlChanged(self.m_oTask)

	def _getTestInfoValue(self, strKey):
		return StringUtil.nvl(self.m_oTestInfoList.getValue(strKey), "")

	@staticmethod
	def getChordBas(oData):
		oChord = oData.get(UiTestRunner.RESPONSE_CHORD_BAS)
		if isinstance(oChord, list):
			if len(oChord) == 0:
				return None
			oChord = oChord[0]
		if not isinstance(oChord, dict):
			return None
		return oChord

	def _saveScriptFile(self):
		strScript = self._getTestInfoValue(UiTestRunner.KEY_UI_SCRIPT)
		if StringUtil.isEmpty(strScript):
			raise ValueError(UiTestRunner.ERROR_NO_UI_SCRIPT)
		self._loadSystemInfo()
		strFileName = PlaywrightUtil.getScriptFileName(self.m_oTask.getStrTaskId())
		self.m_strScriptDirName = PlaywrightUtil.getScriptDirName(self.m_oTask.getStrResource(), self.m_bLoginRequired)
		self.m_strScriptPath = PlaywrightUtil.makePlaywrightScriptFile(strFileName, strScript, self.m_strScriptDirName)
		UiTestRunner.LOGGER.info("ui test 3 script saved : %s (%d chars)", self.m_strScriptPath, len(strScript))

	def _loadSystemInfo(self):
		strSystemId = self.m_oTask.getStrResource()
		self.m_oSystemInfo = SystemSessionManager.selectSystemInfo(strSystemId)
		strLoginYn = self._getTestInfoValue(UiTestRunner.KEY_LOGIN_YN)
		if StringUtil.isEmpty(strLoginYn):
			raise ValueError(UiTestRunner.ERROR_NO_REQUIRED_PARAM + UiTestRunner.KEY_LOGIN_YN)
		self.m_bLoginRequired = StringUtil.equalsIgnoreCase(strLoginYn.strip(), UiTestRunner.LOGIN_YES)
		UiTestRunner.LOGGER.info("ui test 3 system %s login required : %s", strSystemId, self.m_bLoginRequired)

	def _createTestDtl(self):
		self.m_lstTestDtl = TaskDtlManager.createTaskDtls(self.m_oTask)
		UiTestRunner.LOGGER.info("ui test 3-1 task dtl : %d", len(self.m_lstTestDtl))
		self.m_oTaskManager.notifyTaskDtlChanged(self.m_oTask)

	def _createDisplayDtl(self):
		if len(self.m_lstTestDtl) == 0:
			return
		strScript = PlaywrightUtil.readScriptFile(os.path.dirname(self.m_strScriptPath),
												  os.path.basename(self.m_strScriptPath))
		lstTestNames = PlaywrightUtil.getTestNames(strScript)
		UiTestRunner.LOGGER.info("ui test 3-1 script tests : %s", lstTestNames)
		if len(lstTestNames) == 0:
			return
		self.m_lstDisplayDtl = TaskDtlDisplay.createDisplayDtls(self.m_lstTestDtl[0], lstTestNames)
		TaskDtlDisplay.setDtls(self.m_oTask.getStrTaskId(), self.m_lstDisplayDtl)
		self.m_oTaskManager.notifyTaskDtlChanged(self.m_oTask)

	def _startTestDtl(self):
		TaskDtlManager.startTaskDtls(self.m_lstTestDtl)
		self._markNextWorking()
		self.m_oTaskManager.notifyTaskDtlChanged(self.m_oTask)

	def _checkPlaywright(self):
		UiTestRunner.LOGGER.info("ui test 4-1 check playwright")
		PlaywrightInstaller.checkPlaywright(self.m_oConfig)
		PlaywrightUtil.checkPlaywrightConfig(self.m_strDomain)
		if not self.m_bLoginRequired:
			UiTestRunner.LOGGER.info("ui test 4-1 playwright ready, no auth project")
			return
		oComm = TestCommDTO()
		oComm.setStrMetaKey(self.m_oTask.getStrResource())
		bAdded = PlaywrightUtil.addSystemConfig(oComm)
		UiTestRunner.LOGGER.info("ui test 4-1 playwright ready, system config added : %s", bAdded)

	def _checkLogin(self):
		strSystemId = self.m_oTask.getStrResource()
		if not self.m_bLoginRequired:
			UiTestRunner.LOGGER.info("ui test 4-1 login not required : %s", strSystemId)
			return
		oComm = self.m_oSystemInfo
		if oComm is None:
			if PlaywrightUtil.existFile(SystemSessionManager.getSessionPath(strSystemId)):
				UiTestRunner.LOGGER.info("ui test 4-1 no system info, use session file : %s", strSystemId)
				return
			raise ValueError(UiTestRunner.ERROR_NO_SYSTEM_INFO + strSystemId)
		bSessionFile = PlaywrightUtil.existFile(SystemSessionManager.getSessionPath(strSystemId))
		if bSessionFile and SystemSessionManager.isSessionValid(oComm):
			UiTestRunner.LOGGER.info("ui test 4-1 session valid, skip login : %s", strSystemId)
			return
		self._login(oComm)

	def _login(self, oComm):
		strSystemId = oComm.getStrMetaKey()
		strSystemUrl = oComm.getStrAliasNm()
		if StringUtil.isEmpty(strSystemUrl):
			raise ValueError(UiTestRunner.ERROR_NO_SYSTEM_URL + strSystemId)
		UiTestRunner.LOGGER.info("ui test 4-1 login : %s (%s)", strSystemId, strSystemUrl)
		oEngine = SystemSessionManager.createEngine(strSystemUrl)
		oLoginDoneEvent = threading.Event()
		oThread = threading.Thread(target=self._watchLoginCancel, args=(oEngine, oLoginDoneEvent),
								   name="LoginCancelWatcher", daemon=True)
		oThread.start()
		try:
			oLoginResult = SystemSessionManager.login(oEngine, strSystemUrl, self.m_oTask, self.m_oTaskManager,
													  strSystemId)
		finally:
			oLoginDoneEvent.set()
		if SystemSessionManager.isLoginSaved(oLoginResult):
			SystemSessionManager.saveSession(oComm, SystemSessionManager.buildLoginMetaValue(oComm))
			return
		if self._isStopped():
			return
		raise RuntimeError(UiTestRunner.ERROR_LOGIN_FAILED + oLoginResult.value + " " + oEngine.get_error_message())

	def _watchLoginCancel(self, oEngine, oLoginDoneEvent):
		while not oLoginDoneEvent.wait(UiTestRunner.CANCEL_CHECK_SECONDS):
			if self.m_oStopEvent.is_set():
				UiTestRunner.LOGGER.info("ui test login cancel : %s", self.m_oTask.getStrTaskId())
				oEngine.cancel()
				return

	def _buildCommand(self):
		strScriptPath = PlaywrightUtil.TEST_DIR_NAME + UiTestRunner.PATH_SEPARATOR + self.m_strScriptDirName \
			+ UiTestRunner.PATH_SEPARATOR + os.path.basename(self.m_strScriptPath)
		lstCommand = []
		lstCommand.append(PlaywrightInstaller.getNodeExePath(self.m_oConfig))
		lstCommand.append(PlaywrightInstaller.getCliPath(self.m_oConfig))
		lstCommand.append(UiTestRunner.ARG_TEST)
		lstCommand.append(strScriptPath)
		lstCommand.append(UiTestRunner.ARG_PROJECT)
		lstCommand.append(PlaywrightUtil.getRunProjectName(self.m_oTask.getStrResource(), self.m_bLoginRequired))
		lstCommand.append(UiTestRunner.ARG_REPORTER_LIST)
		if not self.m_oConfig.isYes(LauncherConfig.MINIMIZE_IND):
			lstCommand.append(UiTestRunner.ARG_HEADED)
		return lstCommand

	def _runPlaywright(self):
		lstCommand = self._buildCommand()
		strDir = PathUtil.getPlaywrightDir()
		mapEnv = dict(os.environ)
		mapEnv[UiTestRunner.ENV_FORCE_COLOR] = UiTestRunner.FORCE_COLOR_OFF
		UiTestRunner.LOGGER.info("ui test 4-2 run : %s (%s)", " ".join(lstCommand), strDir)
		self.m_oProcess = subprocess.Popen(lstCommand, cwd=strDir, env=mapEnv, stdout=subprocess.PIPE,
										   stderr=subprocess.STDOUT, creationflags=PlaywrightInstaller.CREATE_NO_WINDOW)
		oThread = threading.Thread(target=self._watchCancel, name="PlaywrightCancelWatcher", daemon=True)
		oThread.start()
		for byLine in self.m_oProcess.stdout:
			strLine = byLine.decode(UiTestRunner.ENCODING, errors="replace").rstrip()
			self.m_oRunLog.write(strLine + UiTestRunner.LINE_FEED)
			self._applyResultLine(strLine)
		nExitCode = self.m_oProcess.wait()
		self.m_oDoneEvent.set()
		UiTestRunner.LOGGER.info("ui test 4-2 playwright exit %d : %s", nExitCode, self.m_oRunLog.getvalue())
		return nExitCode

	def _watchCancel(self):
		while not self.m_oDoneEvent.wait(UiTestRunner.CANCEL_CHECK_SECONDS):
			if self.m_oStopEvent.is_set():
				UiTestRunner.LOGGER.info("ui test cancel : %s", self.m_oTask.getStrTaskId())
				self._killProcess()
				return

	def _killProcess(self):
		lstCommand = list(UiTestRunner.KILL_COMMAND)
		lstCommand.append(str(self.m_oProcess.pid))
		subprocess.run(lstCommand, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
					   creationflags=PlaywrightInstaller.CREATE_NO_WINDOW)

	def _applyResultLine(self, strLine):
		arrResult = PlaywrightUtil.parseResultLine(strLine)
		if arrResult is None:
			return
		oDisplay = self._findDisplayDtl(arrResult[0])
		if oDisplay is None:
			UiTestRunner.LOGGER.warning("ui test result for unknown test : %s", arrResult[0])
			return
		strResult = TaskResult.FAIL
		if arrResult[1]:
			strResult = TaskResult.SUCCESS
		TaskDtlDisplay.setResult(oDisplay, strResult, None)
		UiTestRunner.LOGGER.info("ui test 4-2 test result : %s %s", arrResult[0], strResult)
		self._markNextWorking()
		self.m_oTaskManager.notifyTaskDtlChanged(self.m_oTask)

	def _findDisplayDtl(self, strName):
		oFound = None
		for oDisplay in self.m_lstDisplayDtl:
			if oDisplay.getStrActSbst() != strName:
				continue
			if not TaskStatus.isFinished(oDisplay.getStrActState()):
				return oDisplay
			oFound = oDisplay
		return oFound

	def _markNextWorking(self):
		for oDisplay in self.m_lstDisplayDtl:
			if StringUtil.equalsIgnoreCase(oDisplay.getStrActState(), TaskStatus.WRK):
				return
		for oDisplay in self.m_lstDisplayDtl:
			if StringUtil.equalsIgnoreCase(oDisplay.getStrActState(), TaskStatus.RDY):
				oDisplay.setStrActState(TaskStatus.WRK)
				return

	def buildResultJson(self):
		lstResults = []
		for oDisplay in self.m_lstDisplayDtl:
			lstResult = []
			lstResult.append(oDisplay.getStrActSbst())
			lstResult.append(StringUtil.nvl(oDisplay.getStrActResult(), ""))
			lstResults.append(lstResult)
		return json.dumps(lstResults, ensure_ascii=False)

	def _applyPlaywrightResult(self, nExitCode):
		if self._isStopped():
			return
		self.m_bTestFinished = True
		strResultJson = self.buildResultJson()
		nFailed = 0
		nMissing = 0
		for oDisplay in self.m_lstDisplayDtl:
			if StringUtil.equalsIgnoreCase(oDisplay.getStrActResult(), TaskResult.FAIL):
				nFailed += 1
			elif StringUtil.isEmpty(oDisplay.getStrActResult()):
				nMissing += 1
		bFailed = nExitCode != 0 or nFailed > 0 or nMissing > 0 or len(self.m_lstDisplayDtl) == 0
		UiTestRunner.LOGGER.info("ui test 4-3 result : %s (failed %d, missing %d, exit %d)", strResultJson, nFailed,
								 nMissing, nExitCode)
		if not bFailed:
			self.m_oTask.setStrTestResult(TaskResult.SUCCESS)
			self.m_oTask.setStrTestStatus(TaskStatus.CMP)
			return
		strMessage = UiTestRunner.ERROR_TEST_FAILED % (nFailed, nMissing, len(self.m_lstDisplayDtl), nExitCode)
		self._setDtlError(UiTestRunner.ERROR_CLASS_TEST_FAIL, self.m_oRunLog.getvalue())
		self.m_oTask.setStrTestResult(TaskResult.FAIL)
		self.m_oTask.setStrTestStatus(TaskStatus.ERR)
		self.m_oTask.setStrErrMsg(strMessage)

	def _sendResult(self):
		if not StringUtil.equalsIgnoreCase(self.m_oTask.getStrTaskType(), TaskType.STANDARD):
			UiTestRunner.LOGGER.info("ui test 5 send result skipped, task type : %s", self.m_oTask.getStrTaskType())
			return
		strRstSbst = ""
		if len(self.m_lstTestDtl) > 0:
			strRstSbst = StringUtil.nvl(self.m_lstTestDtl[0].getStrActRstSbst(), "")
		strSystemId = self.m_oTask.getStrResource()
		strTestResult = TaskResult.FAIL
		if StringUtil.equalsIgnoreCase(self.m_oTask.getStrTestResult(), TaskResult.SUCCESS):
			strTestResult = TaskResult.SUCCESS
		UiTestRunner.LOGGER.info("ui test 5 send result : %s, %s, %s", self.m_strDomain, strSystemId, strTestResult)
		strResponse = SystemApiClient.sendStandardRst(self.m_strDomain, strSystemId, TaskType.STANDARD, strTestResult,
													 strRstSbst, self.buildRehearsalDtlList())
		UiTestRunner.LOGGER.info("ui test 5 send result done : %s", strResponse)

	def buildRehearsalDtlList(self):
		strRehearsalId = StringUtil.nvl(self.m_oTask.getStrReqProdSeq(), "")
		strExeSeq = StringUtil.nvl(self.m_oTask.getStrExeCd(), "")
		strCaseOrd = StringUtil.nvl(self.m_oTask.getStrPrefRank(), "")
		strChordId = StringUtil.nvl(self.m_oTask.getStrChordId(), "")
		oRehearsalDtlList = RhsRehearsalDtlListDTO()
		oRehearsalDtlList.addRehearsalDtl(strRehearsalId, strExeSeq, strCaseOrd, strChordId)
		return oRehearsalDtlList

	def _setDtlError(self, strErrorClass, strErrorMsg):
		for oDtl in self.m_lstTestDtl:
			oDtl.setStrErrorClass(strErrorClass)
			oDtl.setStrErrorMsg(strErrorMsg)

	def _finishTestDtl(self, strState, strResult):
		if len(self.m_lstDisplayDtl) > 0:
			strResultJson = self.buildResultJson()
			for oDtl in self.m_lstTestDtl:
				oDtl.setStrActRstSbst(strResultJson)
		TaskDtlManager.finishTaskDtls(self.m_lstTestDtl, strState, strResult)
		TaskDtlDisplay.removeDtls(self.m_oTask.getStrTaskId())
		self.m_oTaskManager.notifyTaskDtlChanged(self.m_oTask)

	def _isStopped(self):
		return self.m_oStopEvent.is_set()
