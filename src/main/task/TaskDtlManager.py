import logging

from database.TestTaskDtlDAO import TestTaskDtlDAO
from dto.TestTaskDtlDTO import TestTaskDtlDTO
from task.code.DtlType import DtlType
from task.code.TaskStatus import TaskStatus
from task.code.TaskType import TaskType
from util.PlaywrightUtil import PlaywrightUtil
from util.StringUtil import StringUtil


class TaskDtlManager:

	LOGGER = logging.getLogger(__name__)
	FIRST_DATA_SEQ = 0
	FIRST_ACT_NO = 1
	CRAWLING_ACT_SBST_SUFFIX = " 시스템 추출"

	def __init__(self):
		raise TypeError("TaskDtlManager cannot be instantiated")

	@staticmethod
	def createTaskDtls(oTask):
		lstTestDtl = []
		if StringUtil.equalsIgnoreCase(oTask.getStrDtlType(), DtlType.PLAYWRIGHT):
			oDtl = TaskDtlManager.createPlaywrightDtl(oTask)
			lstTestDtl.append(oDtl)
		for oDtl in lstTestDtl:
			TaskDtlManager.saveTaskDtl(oDtl)
		TaskDtlManager.LOGGER.info("task dtl created : %s, dtlType %s, %d dtls", oTask.getStrTaskId(),
								   oTask.getStrDtlType(), len(lstTestDtl))
		return lstTestDtl

	@staticmethod
	def createPlaywrightDtl(oTask):
		oDtl = TestTaskDtlDTO()
		oDtl.setStrTaskId(oTask.getStrTaskId())
		oDtl.setNDataSeq(TaskDtlManager.FIRST_DATA_SEQ)
		oDtl.setNActNo(TaskDtlManager.FIRST_ACT_NO)
		oDtl.setStrActType(TaskDtlManager.getActType(oTask))
		oDtl.setNDelayTime(0)
		oDtl.setStrCaptureInd("N")
		oDtl.setStrPageNo("1")
		oDtl.setStrActState(TaskStatus.RDY)
		oDtl.setStrActSbst(TaskDtlManager.getActSbst(oTask))
		oDtl.setStrElmId(TaskDtlManager.getElmId(oTask))
		return oDtl

	@staticmethod
	def getActType(oTask):
		if StringUtil.equalsIgnoreCase(oTask.getStrTaskType(), TaskType.CRAWLING):
			return TaskType.CRAWLING.lower()
		return DtlType.PLAYWRIGHT.lower()

	@staticmethod
	def getActSbst(oTask):
		if StringUtil.equalsIgnoreCase(oTask.getStrTaskType(), TaskType.CRAWLING):
			return StringUtil.nvl(oTask.getStrChordId(), "") + TaskDtlManager.CRAWLING_ACT_SBST_SUFFIX
		return None

	@staticmethod
	def getElmId(oTask):
		if StringUtil.equalsIgnoreCase(oTask.getStrTaskType(), TaskType.CRAWLING):
			return None
		return PlaywrightUtil.getScriptFileName(oTask.getStrTaskId())

	@staticmethod
	def saveTaskDtl(oDtl):
		oSavedDtl = TestTaskDtlDAO.selectTestTaskDtl(oDtl)
		if oSavedDtl is None:
			TestTaskDtlDAO.insertTestTaskDtl(oDtl)
			return
		TaskDtlManager.LOGGER.info("task dtl exists, reset : %s, act %d", oDtl.getStrTaskId(), oDtl.getNActNo())
		TestTaskDtlDAO.updateTestTaskDtlReset(oDtl)

	@staticmethod
	def startTaskDtls(lstTestDtl):
		for oDtl in lstTestDtl:
			oDtl.setStrActState(TaskStatus.WRK)
			TestTaskDtlDAO.updateTestTaskDtlResult(oDtl)
		if len(lstTestDtl) > 0:
			TaskDtlManager.LOGGER.info("task dtl started : %s", lstTestDtl[0].getStrTaskId())

	@staticmethod
	def finishTaskDtls(lstTestDtl, strState, strResult):
		for oDtl in lstTestDtl:
			oDtl.setStrActState(strState)
			oDtl.setStrActResult(strResult)
			TestTaskDtlDAO.updateTestTaskDtlResult(oDtl)
		if len(lstTestDtl) > 0:
			TaskDtlManager.LOGGER.info("task dtl finished : %s, %s, %s", lstTestDtl[0].getStrTaskId(), strState,
									   strResult)

	@staticmethod
	def getFinishState(oTask, bStopped):
		if bStopped:
			return TaskStatus.STOP
		strStatus = oTask.getStrTestStatus()
		if TaskStatus.isFinished(strStatus):
			return strStatus
		return TaskStatus.CMP
