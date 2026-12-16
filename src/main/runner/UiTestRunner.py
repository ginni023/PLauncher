import logging

from engine.LaunchUrlParser import LaunchUrlParser
from engine.SystemApiClient import SystemApiClient
from task.TaskDtlManager import TaskDtlManager
from task.code.TaskResult import TaskResult
from task.code.TaskStatus import TaskStatus
from util.StringUtil import StringUtil


class UiTestRunner:

	LOGGER = logging.getLogger(__name__)
	STUB_SECONDS = 3
	RESULT_NOT_IMPLEMENTED = "UI TEST(Playwright) 실행 기능 미구현"

	def __init__(self, oTask, oConfig, oStopEvent, oTaskManager):
		self.m_oTask = oTask
		self.m_oConfig = oConfig
		self.m_oStopEvent = oStopEvent
		self.m_oTaskManager = oTaskManager
		self.m_strTestInfo = ""
		self.m_lstTestDtl = []

	@staticmethod
	def run(oTask, oConfig, oStopEvent, oTaskManager):
		oRunner = UiTestRunner(oTask, oConfig, oStopEvent, oTaskManager)
		oRunner.execute()

	def initMembers(self):
		self.m_strTestInfo = ""
		self.m_lstTestDtl = []

	def execute(self):
		self.initMembers()
		try:
			self._executeSteps()
		except Exception:
			self._finishTestDtl(TaskStatus.ERR, TaskResult.FAIL)
			raise
		strState = TaskDtlManager.getFinishState(self.m_oTask, self._isStopped())
		self._finishTestDtl(strState, None)

	def _executeSteps(self):
		UiTestRunner.LOGGER.info("ui test start : %s", self.m_oTask.getStrTaskId())
		self.m_strTestInfo = self.getTestInfoData()
		self._createTestDtl()
		if self._isStopped():
			return
		self._startTestDtl()
		self.m_oStopEvent.wait(UiTestRunner.STUB_SECONDS)
		if self._isStopped():
			return
		self.m_oTask.setStrTestStatus(TaskStatus.CMP)
		self.m_oTask.setStrTestResult(UiTestRunner.RESULT_NOT_IMPLEMENTED)

	def getTestInfoData(self):
		mapParams = LaunchUrlParser.parseParams(self.m_oTask.getStrTaskAdr())
		strDomain = LaunchUrlParser.getParam(mapParams, LaunchUrlParser.PARAM_DOMAIN)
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

	def _createTestDtl(self):
		self.m_lstTestDtl = TaskDtlManager.createTaskDtls(self.m_oTask)
		UiTestRunner.LOGGER.info("ui test 3-1 task dtl : %d", len(self.m_lstTestDtl))
		self.m_oTaskManager.notifyTaskDtlChanged(self.m_oTask)

	def _startTestDtl(self):
		TaskDtlManager.startTaskDtls(self.m_lstTestDtl)
		self.m_oTaskManager.notifyTaskDtlChanged(self.m_oTask)

	def _finishTestDtl(self, strState, strResult):
		TaskDtlManager.finishTaskDtls(self.m_lstTestDtl, strState, strResult)
		self.m_oTaskManager.notifyTaskDtlChanged(self.m_oTask)

	def _isStopped(self):
		return self.m_oStopEvent.is_set()
