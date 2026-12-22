import logging
import os
import re

from engine.SystemApiClient import SystemApiClient
from util.FileUtil import FileUtil
from util.PathUtil import PathUtil
from util.StringUtil import StringUtil


class PlaywrightUtil:

	LOGGER = logging.getLogger(__name__)
	TEST_DIR_NAME = "tests"
	AUTH_DIR_NAME = ".auth"
	NO_AUTH_DIR_NAME = "no_auth"
	NO_AUTH_PROJECT_NAME = "No Auth Tests"
	CONFIG_FILE_NAME = "playwright.config.ts"
	CONFIG_DOWNLOAD_PATH = "/playwright"
	SYSTEM_CONFIG_MARKER = "//${SYSTEM_CONFIG}"
	SYSTEM_NAME_SUFFIX = " Tests"
	LINE_FEED = "\n"
	CARRIAGE_RETURN_LINE_FEED = "\r\n"
	SYSTEM_CONFIG_LINES = (
		"{",
		"    name: '{0}" + SYSTEM_NAME_SUFFIX + "',",
		"    use: {",
		"        ...devices['Desktop Chrome'],",
		"        storageState: '.auth/{0}.json',",
		"    },",
		"    testMatch: /{0}\\/.*\\.spec\\.ts/,",
		"},",
	)
	PATH_SEPARATOR = "/"
	INVALID_NAME_CHARS = ("/", "\\", ":")
	PARENT_DIR = ".."
	ERROR_INVALID_NAME = "파일·폴더 이름이 올바르지 않습니다 : "
	SCRIPT_FILE_EXT = ".spec.ts"
	TEST_NAME_PATTERN = re.compile(r"^[ \t]*test(?:\.only)?\(\s*(['\"`])((?:\\.|(?!\1).)*)\1", re.MULTILINE)
	ESCAPE_PATTERN = re.compile(r"\\(.)")
	RESULT_LINE_PATTERN = re.compile(r"^\s*(ok|x|✓|✘)\s+\d+\s+(.*)$")
	RESULT_SUFFIX_PATTERN = re.compile(r"(\s+\((?:retry #\d+|\d+(?:\.\d+)?m?s)\))+$")
	RESULT_PASSED_MARKS = ("ok", "✓")
	TITLE_SEPARATOR = " › "

	def __init__(self):
		raise TypeError("PlaywrightUtil cannot be instantiated")

	@staticmethod
	def getTestDir(strSystemId):
		PlaywrightUtil.checkName(strSystemId)
		return os.path.join(PathUtil.getPlaywrightDir(), PlaywrightUtil.TEST_DIR_NAME, strSystemId)

	@staticmethod
	def getAuthDir():
		return os.path.join(PathUtil.getPlaywrightDir(), PlaywrightUtil.AUTH_DIR_NAME)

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
	def checkPlaywrightConfig(strDomain):
		strConfigPath = PlaywrightUtil.getConfigPath()
		if PlaywrightUtil.existFile(strConfigPath):
			PlaywrightUtil.LOGGER.info("playwright config exists : %s", strConfigPath)
			return strConfigPath
		PlaywrightUtil.LOGGER.info("playwright config not found, download : %s", PlaywrightUtil.CONFIG_DOWNLOAD_PATH)
		byContent = SystemApiClient.downloadFile(strDomain, PlaywrightUtil.CONFIG_DOWNLOAD_PATH,
												   PlaywrightUtil.CONFIG_FILE_NAME)
		FileUtil.writeBytesToFile(strConfigPath, byContent)
		return strConfigPath

	@staticmethod
	def hasSystemConfig(strSystemId):
		strContent = PlaywrightUtil.readScriptFile(PathUtil.getPlaywrightDir(), PlaywrightUtil.CONFIG_FILE_NAME)
		bFound = PlaywrightUtil.getSystemConfigName(strSystemId) in strContent
		PlaywrightUtil.LOGGER.info("playwright config system %s : %s", strSystemId, bFound)
		return bFound

	@staticmethod
	def addSystemConfig(oComm):
		strSystemId = oComm.getStrMetaKey()
		if PlaywrightUtil.hasSystemConfig(strSystemId):
			return False
		strContent = PlaywrightUtil.readScriptFile(PathUtil.getPlaywrightDir(), PlaywrightUtil.CONFIG_FILE_NAME)
		strEdited = PlaywrightUtil.editPlaywrightConfigScript(strContent, oComm)
		if strEdited == strContent:
			return False
		strConfigPath = PlaywrightUtil.getConfigPath()
		if PlaywrightUtil.isCrLfFile(strConfigPath):
			strEdited = strEdited.replace(PlaywrightUtil.LINE_FEED, PlaywrightUtil.CARRIAGE_RETURN_LINE_FEED)
		FileUtil.writeStringToFile(strConfigPath, strEdited)
		PlaywrightUtil.LOGGER.info("playwright config system added : %s", strSystemId)
		return True

	@staticmethod
	def isCrLfFile(strFilePath):
		with open(strFilePath, "rb") as oFile:
			byContent = oFile.read()
		return PlaywrightUtil.CARRIAGE_RETURN_LINE_FEED.encode() in byContent

	@staticmethod
	def getSystemConfigName(strSystemId):
		return "'" + PlaywrightUtil.getProjectName(strSystemId) + "'"

	@staticmethod
	def getScriptDirName(strSystemId, bLoginRequired):
		if bLoginRequired:
			return strSystemId
		return PlaywrightUtil.NO_AUTH_DIR_NAME

	@staticmethod
	def getRunProjectName(strSystemId, bLoginRequired):
		if bLoginRequired:
			return PlaywrightUtil.getProjectName(strSystemId)
		return PlaywrightUtil.NO_AUTH_PROJECT_NAME

	@staticmethod
	def getProjectName(strSystemId):
		return strSystemId + PlaywrightUtil.SYSTEM_NAME_SUFFIX

	@staticmethod
	def editPlaywrightConfigScript(strScriptContent, oComm):
		strSystemId = oComm.getStrMetaKey()
		PlaywrightUtil.checkName(strSystemId)
		nMarkerPos = strScriptContent.find(PlaywrightUtil.SYSTEM_CONFIG_MARKER)
		if nMarkerPos < 0:
			PlaywrightUtil.LOGGER.warning("playwright config marker not found : %s", PlaywrightUtil.SYSTEM_CONFIG_MARKER)
			return strScriptContent
		nLineStart = strScriptContent.rfind(PlaywrightUtil.LINE_FEED, 0, nMarkerPos) + 1
		strIndent = strScriptContent[nLineStart:nMarkerPos]
		strLineBreak = PlaywrightUtil.LINE_FEED
		if PlaywrightUtil.CARRIAGE_RETURN_LINE_FEED in strScriptContent:
			strLineBreak = PlaywrightUtil.CARRIAGE_RETURN_LINE_FEED
		lstLines = []
		for strLine in PlaywrightUtil.SYSTEM_CONFIG_LINES:
			lstLines.append(strIndent + strLine.replace("{0}", strSystemId))
		strBlock = strLineBreak.join(lstLines) + strLineBreak
		return strScriptContent[:nLineStart] + strBlock + strScriptContent[nLineStart:]

	@staticmethod
	def checkName(strName):
		if StringUtil.isEmpty(strName) or strName.strip() == PlaywrightUtil.PARENT_DIR:
			raise ValueError(PlaywrightUtil.ERROR_INVALID_NAME + str(strName))
		for strChar in PlaywrightUtil.INVALID_NAME_CHARS:
			if strChar in strName:
				raise ValueError(PlaywrightUtil.ERROR_INVALID_NAME + strName)

	@staticmethod
	def getScriptFileName(strTaskId):
		return strTaskId + PlaywrightUtil.SCRIPT_FILE_EXT

	@staticmethod
	def getTestNames(strScript):
		lstNames = []
		if StringUtil.isEmpty(strScript):
			return lstNames
		for oMatch in PlaywrightUtil.TEST_NAME_PATTERN.finditer(strScript):
			strName = PlaywrightUtil.ESCAPE_PATTERN.sub(r"\1", oMatch.group(2))
			lstNames.append(strName)
		return lstNames

	@staticmethod
	def parseResultLine(strLine):
		oMatch = PlaywrightUtil.RESULT_LINE_PATTERN.match(strLine)
		if oMatch is None:
			return None
		strRest = PlaywrightUtil.RESULT_SUFFIX_PATTERN.sub("", oMatch.group(2).rstrip())
		nSeparatorPos = strRest.rfind(PlaywrightUtil.TITLE_SEPARATOR)
		if nSeparatorPos < 0:
			return None
		strName = strRest[nSeparatorPos + len(PlaywrightUtil.TITLE_SEPARATOR):]
		bPassed = oMatch.group(1) in PlaywrightUtil.RESULT_PASSED_MARKS
		return (strName, bPassed)
