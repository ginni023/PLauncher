import logging

from task.TaskDtlManager import TaskDtlManager
from task.code.TaskStatus import TaskStatus


class UiTestRunner:

	LOGGER = logging.getLogger(__name__)
	STUB_SECONDS = 3
	RESULT_NOT_IMPLEMENTED = "UI TEST(Playwright) 실행 기능 미구현"

	def __init__(self):
		raise TypeError("UiTestRunner cannot be instantiated")

	@staticmethod
	def createTestDtl(oTask):
		lstTestDtl = TaskDtlManager.createTaskDtls(oTask)
		UiTestRunner.LOGGER.info("ui test task dtl : %d", len(lstTestDtl))
		return lstTestDtl

	@staticmethod
	def run(oTask, oConfig, oStopEvent, oTaskManager):
		UiTestRunner.LOGGER.info("ui test start (stub) : %s", oTask.getStrTaskId())
		lstTestDtl = UiTestRunner.createTestDtl(oTask)
		oTaskManager.notifyTaskDtlChanged(oTask)
		TaskDtlManager.startTaskDtls(lstTestDtl)
		oTaskManager.notifyTaskDtlChanged(oTask)
		oStopEvent.wait(UiTestRunner.STUB_SECONDS)
		if oStopEvent.is_set():
			TaskDtlManager.finishTaskDtls(lstTestDtl, TaskStatus.STOP, None)
			return
		oTask.setStrTestStatus(TaskStatus.CMP)
		oTask.setStrTestResult(UiTestRunner.RESULT_NOT_IMPLEMENTED)
		TaskDtlManager.finishTaskDtls(lstTestDtl, TaskStatus.CMP, None)
