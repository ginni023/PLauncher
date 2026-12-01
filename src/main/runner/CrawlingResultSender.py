import logging
import os

from engine.SystemApiClient import SystemApiClient
from util.FileUtil import FileUtil


class CrawlingResultSender:

	LOGGER = logging.getLogger(__name__)
	ROOT_FILE_NAMES = ("site-map.json", "smoke-prompt.md", "inputs.json")
	STATES_DIR_NAME = "states"
	JSON_EXTENSION = ".json"
	MIN_FILES_PER_SEND = 1

	def __init__(self):
		raise TypeError("CrawlingResultSender cannot be instantiated")

	@staticmethod
	def getResultDir(strOutputDir, strSystemId):
		return os.path.join(strOutputDir, strSystemId)

	@staticmethod
	def sendJsonResult(strDomain, strSystemId, strType, strOutputDir, nMaxBytes):
		strResultDir = CrawlingResultSender.getResultDir(strOutputDir, strSystemId)
		lstBatches = CrawlingResultSender.buildBatches(strResultDir, nMaxBytes)
		lstResponses = []
		nSendNo = 1
		for lstPaths in lstBatches:
			lstKeyValues = []
			lstKeyValues.append((SystemApiClient.REQUEST_SYSTEM_ID, strSystemId))
			lstKeyValues.append((SystemApiClient.REQUEST_TYPE, strType))
			lstKeyValues.extend(CrawlingResultSender.readKeyValues(lstPaths))
			CrawlingResultSender.LOGGER.info("send json result %d/%d : %d files", nSendNo, len(lstBatches), len(lstPaths))
			strResponse = SystemApiClient.sendCrawlingRslt(strDomain, lstKeyValues)
			lstResponses.append(strResponse)
			nSendNo += 1
		return lstResponses

	@staticmethod
	def buildBatches(strResultDir, nMaxBytes):
		lstRootPaths = CrawlingResultSender.getRootFiles(strResultDir)
		lstStatePaths = CrawlingResultSender.getStateFiles(os.path.join(strResultDir, CrawlingResultSender.STATES_DIR_NAME))
		nTotalSize = CrawlingResultSender.getTotalSize(lstStatePaths)
		CrawlingResultSender.LOGGER.info("send json result : %s, states %d files %d bytes, max %d bytes", strResultDir,
										 len(lstStatePaths), nTotalSize, nMaxBytes)
		if nTotalSize < nMaxBytes:
			lstAllPaths = list(lstRootPaths)
			lstAllPaths.extend(lstStatePaths)
			return [lstAllPaths]
		nSendCount = nTotalSize // nMaxBytes + 1
		nPerSend = max(len(lstStatePaths) // nSendCount, CrawlingResultSender.MIN_FILES_PER_SEND)
		CrawlingResultSender.LOGGER.info("send json result split : %d times, %d state files each", nSendCount, nPerSend)
		lstBatches = []
		nStart = 0
		while nStart < len(lstStatePaths):
			lstBatch = []
			if nStart == 0:
				lstBatch.extend(lstRootPaths)
			lstBatch.extend(lstStatePaths[nStart:nStart + nPerSend])
			lstBatches.append(lstBatch)
			nStart += nPerSend
		if len(lstBatches) == 0:
			lstBatches.append(list(lstRootPaths))
		return lstBatches

	@staticmethod
	def getRootFiles(strResultDir):
		lstPaths = []
		for strFileName in CrawlingResultSender.ROOT_FILE_NAMES:
			strPath = os.path.join(strResultDir, strFileName)
			if os.path.isfile(strPath):
				lstPaths.append(strPath)
			else:
				CrawlingResultSender.LOGGER.warning("send json result : file not found %s", strPath)
		return lstPaths

	@staticmethod
	def getStateFiles(strStatesDir):
		if not os.path.isdir(strStatesDir):
			CrawlingResultSender.LOGGER.warning("send json result : states folder not found %s", strStatesDir)
			return []
		lstPaths = []
		for strFileName in sorted(os.listdir(strStatesDir)):
			strPath = os.path.join(strStatesDir, strFileName)
			strLowerName = strFileName.lower()
			if os.path.isfile(strPath) and strLowerName.endswith(CrawlingResultSender.JSON_EXTENSION):
				lstPaths.append(strPath)
		return lstPaths

	@staticmethod
	def getTotalSize(lstPaths):
		nTotalSize = 0
		for strPath in lstPaths:
			nTotalSize += os.path.getsize(strPath)
		return nTotalSize

	@staticmethod
	def readKeyValues(lstPaths):
		lstKeyValues = []
		for strPath in lstPaths:
			strContent = FileUtil.readFileToString(strPath)
			lstKeyValues.append((os.path.basename(strPath), strContent))
		return lstKeyValues
