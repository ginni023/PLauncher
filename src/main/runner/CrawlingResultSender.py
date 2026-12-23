import logging
import os

from dto.KeyValueListDTO import KeyValueListDTO
from engine.SystemApiClient import SystemApiClient
from util.FileUtil import FileUtil


class CrawlingResultSender:

	LOGGER = logging.getLogger(__name__)
	ROOT_FILE_NAMES = ("site-map.json", "smoke-prompt.md", "inputs.json")
	STATES_DIR_NAME = "states"
	SCREENSHOTS_DIR_NAME = "screenshots"
	JSON_EXTENSION = ".json"
	PNG_EXTENSION = ".png"
	MIN_FILES_PER_SEND = 1
	FIRST_SEND_NO = 1
	YES = "Y"
	NO = "N"

	def __init__(self):
		raise TypeError("CrawlingResultSender cannot be instantiated")

	@staticmethod
	def getFirstYn(nSendNo):
		if nSendNo == CrawlingResultSender.FIRST_SEND_NO:
			return CrawlingResultSender.YES
		return CrawlingResultSender.NO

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
			oKeyValueList = KeyValueListDTO()
			oKeyValueList.addKeyValue(SystemApiClient.REQUEST_SYSTEM_ID, strSystemId)
			oKeyValueList.addKeyValue(SystemApiClient.REQUEST_TYPE, strType)
			oKeyValueList.addKeyValue(SystemApiClient.REQUEST_FIRST_YN, CrawlingResultSender.getFirstYn(nSendNo))
			CrawlingResultSender.addFileKeyValues(oKeyValueList, lstPaths)
			CrawlingResultSender.LOGGER.info("send json result %d/%d : %d files", nSendNo, len(lstBatches), len(lstPaths))
			strResponse = SystemApiClient.sendCrawlingRslt(strDomain, oKeyValueList)
			lstResponses.append(strResponse)
			nSendNo += 1
		return lstResponses

	@staticmethod
	def sendScreenshots(strDomain, strUser, strSystemId, strOutputDir, nMaxBytes):
		strResultDir = CrawlingResultSender.getResultDir(strOutputDir, strSystemId)
		lstBatches = CrawlingResultSender.buildScreenshotBatches(strResultDir, nMaxBytes)
		lstResponses = []
		nSendNo = 1
		for lstFiles in lstBatches:
			CrawlingResultSender.LOGGER.info("send screenshots %d/%d : %d files", nSendNo, len(lstBatches), len(lstFiles))
			strResponse = SystemApiClient.uploadMultiFiles(lstFiles, strDomain, strUser, strSystemId,
														   CrawlingResultSender.getFirstYn(nSendNo))
			lstResponses.append(strResponse)
			nSendNo += 1
		return lstResponses

	@staticmethod
	def buildBatches(strResultDir, nMaxBytes):
		lstRootPaths = CrawlingResultSender.getRootFiles(strResultDir)
		strStatesDir = os.path.join(strResultDir, CrawlingResultSender.STATES_DIR_NAME)
		lstStatePaths = CrawlingResultSender.getFilesByExtension(strStatesDir, CrawlingResultSender.JSON_EXTENSION)
		lstBatches = CrawlingResultSender.splitBySize(lstStatePaths, nMaxBytes, strStatesDir)
		if len(lstBatches) == 0:
			lstBatches.append([])
		lstFirstBatch = list(lstRootPaths)
		lstFirstBatch.extend(lstBatches[0])
		lstBatches[0] = lstFirstBatch
		return lstBatches

	@staticmethod
	def buildScreenshotBatches(strResultDir, nMaxBytes):
		strScreenshotsDir = os.path.join(strResultDir, CrawlingResultSender.SCREENSHOTS_DIR_NAME)
		lstPngPaths = CrawlingResultSender.getFilesByExtension(strScreenshotsDir, CrawlingResultSender.PNG_EXTENSION)
		return CrawlingResultSender.splitBySize(lstPngPaths, nMaxBytes, strScreenshotsDir)

	@staticmethod
	def splitBySize(lstPaths, nMaxBytes, strDir):
		nTotalSize = CrawlingResultSender.getTotalSize(lstPaths)
		CrawlingResultSender.LOGGER.info("send result : %s, %d files %d bytes, max %d bytes", strDir, len(lstPaths),
										 nTotalSize, nMaxBytes)
		if len(lstPaths) == 0:
			return []
		if nTotalSize < nMaxBytes:
			return [list(lstPaths)]
		nSendCount = nTotalSize // nMaxBytes + 1
		nPerSend = max(len(lstPaths) // nSendCount, CrawlingResultSender.MIN_FILES_PER_SEND)
		CrawlingResultSender.LOGGER.info("send result split : %d times, %d files each", nSendCount, nPerSend)
		lstBatches = []
		nStart = 0
		while nStart < len(lstPaths):
			lstBatches.append(lstPaths[nStart:nStart + nPerSend])
			nStart += nPerSend
		return lstBatches

	@staticmethod
	def getRootFiles(strResultDir):
		lstPaths = []
		for strFileName in CrawlingResultSender.ROOT_FILE_NAMES:
			strPath = os.path.join(strResultDir, strFileName)
			if os.path.isfile(strPath):
				lstPaths.append(strPath)
			else:
				CrawlingResultSender.LOGGER.warning("send result : file not found %s", strPath)
		return lstPaths

	@staticmethod
	def getFilesByExtension(strDir, strExtension):
		if not os.path.isdir(strDir):
			CrawlingResultSender.LOGGER.warning("send result : folder not found %s", strDir)
			return []
		lstPaths = []
		for strFileName in sorted(os.listdir(strDir)):
			strPath = os.path.join(strDir, strFileName)
			strLowerName = strFileName.lower()
			if os.path.isfile(strPath) and strLowerName.endswith(strExtension):
				lstPaths.append(strPath)
		return lstPaths

	@staticmethod
	def getTotalSize(lstPaths):
		nTotalSize = 0
		for strPath in lstPaths:
			nTotalSize += os.path.getsize(strPath)
		return nTotalSize

	@staticmethod
	def addFileKeyValues(oKeyValueList, lstPaths):
		for strPath in lstPaths:
			strContent = FileUtil.readFileToString(strPath)
			oKeyValueList.addKeyValue(os.path.basename(strPath), strContent)
