import logging
import os

from util.PathUtil import PathUtil
from util.PropertiesUtil import PropertiesUtil
from util.StringUtil import StringUtil


class LauncherConfig:

	LOGGER = logging.getLogger(__name__)
	FILE_NAME = "config.properties"
	FILE_HEADER = "K-TOPIA Launcher configuration"
	VERSION_FILE_NAME = ".launcher"
	VERSION_FILE_ENCODING = "utf-8-sig"
	VERSION_FILE_WRITE_ENCODING = "utf-8"
	DEFAULT_VERSION = "1.0"
	YES = "Y"
	NO = "N"

	RESERVATION_SYSTEM = "RESERVATION_SYSTEM"
	INSTALL_PATH = "INSTALL_PATH"
	LINK_REGST_IND = "LINK_REGST_IND"
	RESERVATION_USE = "RESERVATION_USE"
	API_TOKEN = "API_TOKEN"
	NODEJS_PATH = "NODEJS_PATH"
	PLAYWRIGHT_PATH = "PLAYWRIGHT_PATH"
	MINIMIZE_IND = "MINIMIZE_IND"
	SAVE_PATH = "SAVE_PATH"
	RESERVATION_CHECK_TIME = "RESERVATION_CHECK_TIME"
	API_MAX_SIZE_MB = "API_MAX_SIZE_MB"

	KEY_ORDER = (
		RESERVATION_SYSTEM, INSTALL_PATH, LINK_REGST_IND, RESERVATION_USE, API_TOKEN,
		NODEJS_PATH, PLAYWRIGHT_PATH, MINIMIZE_IND, SAVE_PATH, RESERVATION_CHECK_TIME, API_MAX_SIZE_MB,
	)
	AUTO_PATH_KEYS = (INSTALL_PATH, NODEJS_PATH, PLAYWRIGHT_PATH, SAVE_PATH)
	FLAG_KEYS = (LINK_REGST_IND, RESERVATION_USE, MINIMIZE_IND)
	SECRET_KEYS = (API_TOKEN,)

	DEFAULT_RESERVATION_SYSTEM = "http://localhost:8082/"
	DEFAULT_RESERVATION_CHECK_TIME = 5
	DEFAULT_API_MAX_SIZE_MB = 20
	BYTES_PER_MB = 1024 * 1024
	NODEJS_DIR_NAME = "node"
	PLAYWRIGHT_DIR_NAME = "playwright"
	SAVE_DIR_NAME = "screenShot"

	def __init__(self):
		self.m_mapValues = {}
		self.m_bCreated = False

	@staticmethod
	def getConfigPath():
		return os.path.join(PathUtil.getAppDir(), LauncherConfig.FILE_NAME)

	@staticmethod
	def getVersionFilePath():
		return os.path.join(PathUtil.getAppDir(), LauncherConfig.VERSION_FILE_NAME)

	@staticmethod
	def readLauncherVersion():
		strPath = LauncherConfig.getVersionFilePath()
		if not os.path.isfile(strPath):
			LauncherConfig.createVersionFile(strPath)
		with open(strPath, "r", encoding=LauncherConfig.VERSION_FILE_ENCODING) as oFile:
			strContent = oFile.read()
		return strContent.strip()

	@staticmethod
	def createVersionFile(strPath):
		with open(strPath, "w", encoding=LauncherConfig.VERSION_FILE_WRITE_ENCODING) as oFile:
			oFile.write(LauncherConfig.DEFAULT_VERSION)
		LauncherConfig.LOGGER.info("version file created with default %s : %s", LauncherConfig.DEFAULT_VERSION, strPath)

	@staticmethod
	def getDefaultValues():
		strAppDir = PathUtil.getAppDir()
		mapDefaults = {}
		mapDefaults[LauncherConfig.RESERVATION_SYSTEM] = LauncherConfig.DEFAULT_RESERVATION_SYSTEM
		mapDefaults[LauncherConfig.INSTALL_PATH] = strAppDir
		mapDefaults[LauncherConfig.LINK_REGST_IND] = LauncherConfig.YES
		mapDefaults[LauncherConfig.RESERVATION_USE] = LauncherConfig.NO
		mapDefaults[LauncherConfig.API_TOKEN] = ""
		mapDefaults[LauncherConfig.NODEJS_PATH] = os.path.join(strAppDir, LauncherConfig.NODEJS_DIR_NAME)
		mapDefaults[LauncherConfig.PLAYWRIGHT_PATH] = os.path.join(strAppDir, LauncherConfig.PLAYWRIGHT_DIR_NAME)
		mapDefaults[LauncherConfig.MINIMIZE_IND] = LauncherConfig.NO
		mapDefaults[LauncherConfig.SAVE_PATH] = os.path.join(strAppDir, LauncherConfig.SAVE_DIR_NAME)
		mapDefaults[LauncherConfig.RESERVATION_CHECK_TIME] = str(LauncherConfig.DEFAULT_RESERVATION_CHECK_TIME)
		mapDefaults[LauncherConfig.API_MAX_SIZE_MB] = str(LauncherConfig.DEFAULT_API_MAX_SIZE_MB)
		return mapDefaults

	def load(self):
		strPath = LauncherConfig.getConfigPath()
		mapDefaults = LauncherConfig.getDefaultValues()
		if not os.path.isfile(strPath):
			self.m_mapValues = mapDefaults
			self.m_bCreated = True
			self.save()
			LauncherConfig.LOGGER.info("config created with defaults : %s", strPath)
			return
		mapLoaded = PropertiesUtil.load(strPath)
		bChanged = False
		for strKey in LauncherConfig.KEY_ORDER:
			if strKey not in mapLoaded:
				mapLoaded[strKey] = mapDefaults[strKey]
				bChanged = True
		for strKey in LauncherConfig.AUTO_PATH_KEYS:
			if mapLoaded[strKey] != mapDefaults[strKey]:
				mapLoaded[strKey] = mapDefaults[strKey]
				bChanged = True
		self.m_mapValues = mapLoaded
		if bChanged:
			self.save()

	def save(self):
		PropertiesUtil.store(LauncherConfig.getConfigPath(), self.m_mapValues, LauncherConfig.KEY_ORDER,
							 LauncherConfig.FILE_HEADER)

	def isCreated(self):
		return self.m_bCreated

	def getValue(self, strKey):
		return self.m_mapValues.get(strKey, "")

	def setValue(self, strKey, strValue):
		self.m_mapValues[strKey] = strValue

	def copyValues(self):
		return dict(self.m_mapValues)

	def isYes(self, strKey):
		return StringUtil.equalsIgnoreCase(self.getValue(strKey), LauncherConfig.YES)

	def getReservationCheckMinutes(self):
		strValue = self.getValue(LauncherConfig.RESERVATION_CHECK_TIME)
		if StringUtil.isPositiveInteger(strValue):
			return int(strValue)
		return LauncherConfig.DEFAULT_RESERVATION_CHECK_TIME

	def getApiMaxSizeMb(self):
		strValue = self.getValue(LauncherConfig.API_MAX_SIZE_MB)
		if StringUtil.isPositiveInteger(strValue):
			return int(strValue)
		return LauncherConfig.DEFAULT_API_MAX_SIZE_MB

	def getApiMaxSizeBytes(self):
		return self.getApiMaxSizeMb() * LauncherConfig.BYTES_PER_MB
