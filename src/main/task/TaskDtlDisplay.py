import json
import logging
import threading

from database.TestTaskDtlDAO import TestTaskDtlDAO
from dto.TestTaskDtlDTO import TestTaskDtlDTO
from task.code.DtlType import DtlType
from task.code.TaskResult import TaskResult
from task.code.TaskStatus import TaskStatus
from util.StringUtil import StringUtil


class TaskDtlDisplay:

	LOGGER = logging.getLogger(__name__)
	LOCK = threading.Lock()
	MAP_DTLS = {}
	RESULT_NAME_INDEX = 0
	RESULT_VALUE_INDEX = 1

	def __init__(self):
		raise TypeError("TaskDtlDisplay cannot be instantiated")

	@staticmethod
	def setDtls(strTaskId, lstDtls):
		with TaskDtlDisplay.LOCK:
			TaskDtlDisplay.MAP_DTLS[strTaskId] = lstDtls

	@staticmethod
	def removeDtls(strTaskId):
		with TaskDtlDisplay.LOCK:
			TaskDtlDisplay.MAP_DTLS.pop(strTaskId, None)

	@staticmethod
	def getDisplayDtls(strTaskId):
		with TaskDtlDisplay.LOCK:
			lstMemory = TaskDtlDisplay.MAP_DTLS.get(strTaskId)
			if lstMemory is not None:
				return list(lstMemory)
		lstDisplay = []
		for oDtl in TestTaskDtlDAO.selectTestTaskDtlList(strTaskId):
			lstExpanded = TaskDtlDisplay.expandPlaywrightDtl(oDtl)
			if lstExpanded is None:
				lstDisplay.append(oDtl)
			else:
				lstDisplay.extend(lstExpanded)
		return lstDisplay

	@staticmethod
	def isPlaywrightDtl(oDtl):
		return StringUtil.equalsIgnoreCase(oDtl.getStrActType(), DtlType.PLAYWRIGHT)

	@staticmethod
	def expandPlaywrightDtl(oDtl):
		if not TaskDtlDisplay.isPlaywrightDtl(oDtl):
			return None
		strRstSbst = oDtl.getStrActRstSbst()
		if StringUtil.isEmpty(strRstSbst):
			return None
		try:
			lstResults = json.loads(strRstSbst)
		except ValueError:
			TaskDtlDisplay.LOGGER.warning("act rst sbst is not json : %s", oDtl.getStrTaskId())
			return None
		if not isinstance(lstResults, list):
			return None
		lstDisplay = []
		for oResult in lstResults:
			if not isinstance(oResult, list) or len(oResult) <= TaskDtlDisplay.RESULT_VALUE_INDEX:
				continue
			strName = str(oResult[TaskDtlDisplay.RESULT_NAME_INDEX])
			oDisplay = TaskDtlDisplay.createDisplayDtl(oDtl, len(lstDisplay) + 1, strName)
			TaskDtlDisplay.setResult(oDisplay, oResult[TaskDtlDisplay.RESULT_VALUE_INDEX], oDtl.getStrActState())
			lstDisplay.append(oDisplay)
		return lstDisplay

	@staticmethod
	def createDisplayDtls(oDtl, lstTestNames):
		lstDisplay = []
		for strName in lstTestNames:
			lstDisplay.append(TaskDtlDisplay.createDisplayDtl(oDtl, len(lstDisplay) + 1, strName))
		return lstDisplay

	@staticmethod
	def createDisplayDtl(oDtl, nActNo, strName):
		oDisplay = TestTaskDtlDTO()
		oDisplay.setStrTaskId(oDtl.getStrTaskId())
		oDisplay.setNDataSeq(oDtl.getNDataSeq())
		oDisplay.setNActNo(nActNo)
		oDisplay.setStrActType(oDtl.getStrActType())
		oDisplay.setStrElmId(oDtl.getStrElmId())
		oDisplay.setStrActSbst(strName)
		oDisplay.setStrActState(TaskStatus.RDY)
		return oDisplay

	@staticmethod
	def setResult(oDisplay, oResult, strParentState):
		if StringUtil.equalsIgnoreCase(str(oResult), TaskResult.SUCCESS):
			oDisplay.setStrActResult(TaskResult.SUCCESS)
			oDisplay.setStrActState(TaskStatus.CMP)
			return
		if StringUtil.equalsIgnoreCase(str(oResult), TaskResult.FAIL):
			oDisplay.setStrActResult(TaskResult.FAIL)
			oDisplay.setStrActState(TaskStatus.ERR)
			return
		if StringUtil.equalsIgnoreCase(strParentState, TaskStatus.STOP):
			oDisplay.setStrActState(TaskStatus.STOP)
