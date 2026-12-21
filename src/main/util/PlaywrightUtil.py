import logging
import os

from engine.SystemApiClient import SystemApiClient
from util.FileUtil import FileUtil
from util.PathUtil import PathUtil
from util.StringUtil import StringUtil


class PlaywrightUtil:

	LOGGER = logging.getLogger(__name__)
	TEST_DIR_NAME = "test"
	CONFIG_FILE_NAME = "playwright.config.ts"
	PATH_SEPARATOR = "/"
	INVALID_NAME_CHARS = ("/", "\\", ":")
	PARENT_DIR = ".."
	ERROR_INVALID_NAME = "파일·폴더 이름이 올바르지 않습니다 : "

	def __init__(self):
		raise TypeError("PlaywrightUtil cannot be instantiated")

	@staticmethod
	def getTestDir(strSystemId):
		PlaywrightUtil.checkName(strSystemId)
		return os.path.join(PathUtil.getPlaywrightDir(), PlaywrightUtil.TEST_DIR_NAME, strSystemId)

	@staticmethod
	def getConfigPath():
		return os.path.join(PathUtil.getPlaywrightDir(), PlaywrightUtil.CONFIG_FILE_NAME)

	@staticmethod
	def makePlaywrightScriptFile(strFileName, strScript, strSystemId):
		PlaywrightUtil.checkName(strFileName)
		strFilePath = os.path.join(PlaywrightUtil.getTestDir(strSystemId), strFileName)
		FileUtil.writeStringToFile(strFilePath, StringUtil.nvl(strScript, ""))
		PlaywrightUtil.LOGGER.info("playwright script created : %s", strFilePath)
		return strFilePath

	@staticmethod
	def readScriptFile(strPath, strFileName):
		strFilePath = os.path.join(strPath, strFileName)
		return FileUtil.readFileToString(strFilePath)

	@staticmethod
	def existFile(strFilePath):
		return FileUtil.existFile(strFilePath)

	@staticmethod
	def checkPlaywrightConfig(strDomain, strCategory):
		strConfigPath = PlaywrightUtil.getConfigPath()
		if PlaywrightUtil.existFile(strConfigPath):
			PlaywrightUtil.LOGGER.info("playwright config exists : %s", strConfigPath)
			return strConfigPath
		strDownloadPath = strCategory + PlaywrightUtil.PATH_SEPARATOR + PlaywrightUtil.CONFIG_FILE_NAME
		PlaywrightUtil.LOGGER.info("playwright config not found, download : %s", strDownloadPath)
		byContent = SystemApiClient.downloadFile(strDomain, strDownloadPath)
		FileUtil.writeBytesToFile(strConfigPath, byContent)
		return strConfigPath

	@staticmethod
	def hasSystemConfig(strSystemId):
		strContent = PlaywrightUtil.readScriptFile(PathUtil.getPlaywrightDir(), PlaywrightUtil.CONFIG_FILE_NAME)
		bFound = strSystemId in strContent
		PlaywrightUtil.LOGGER.info("playwright config system %s : %s", strSystemId, bFound)
		return bFound

	@staticmethod
	def checkName(strName):
		if StringUtil.isEmpty(strName) or strName.strip() == PlaywrightUtil.PARENT_DIR:
			raise ValueError(PlaywrightUtil.ERROR_INVALID_NAME + str(strName))
		for strChar in PlaywrightUtil.INVALID_NAME_CHARS:
			if strChar in strName:
				raise ValueError(PlaywrightUtil.ERROR_INVALID_NAME + strName)
