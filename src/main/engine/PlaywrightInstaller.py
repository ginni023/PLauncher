import json
import logging
import os
import shutil
import subprocess

from engine.LauncherConfig import LauncherConfig
from engine.LauncherEnvironment import LauncherEnvironment
from util.FileUtil import FileUtil
from util.StringUtil import StringUtil


class PlaywrightInstaller:

	LOGGER = logging.getLogger(__name__)
	NODE_COMMAND = "node"
	NPM_CMD_NAME = "npm.cmd"
	PLAYWRIGHT_PACKAGE = "@playwright/test"
	PLAYWRIGHT_CLI_NAME = "cli.js"
	BROWSER_NAME = "chromium"
	NPM_INSTALL_ARGS = ("install", "--save-dev", "--no-audit", "--no-fund")
	PACKAGE_JSON_NAME = "ktopia-playwright"
	ENCODING = "utf-8"
	INSTALL_TIMEOUT_SECONDS = 1800
	CREATE_NO_WINDOW = 0x08000000
	ERROR_NO_NODE = "Node.js를 찾을 수 없습니다 (NODEJS_PATH 또는 PATH) : "
	ERROR_NO_NPM = "npm을 찾을 수 없습니다 : "
	ERROR_INSTALL_FAILED = "Playwright 설치 실패 : "
	ERROR_BROWSER_FAILED = "Playwright 브라우저 설치 실패 : "

	def __init__(self):
		raise TypeError("PlaywrightInstaller cannot be instantiated")

	@staticmethod
	def getNodeExePath(oConfig):
		strNodePath = LauncherEnvironment.getNodeExePath(oConfig)
		if os.path.isfile(strNodePath):
			return strNodePath
		strSystemNode = shutil.which(PlaywrightInstaller.NODE_COMMAND)
		if StringUtil.isEmpty(strSystemNode):
			raise ValueError(PlaywrightInstaller.ERROR_NO_NODE + strNodePath)
		return strSystemNode

	@staticmethod
	def getNpmCmdPath(oConfig):
		strNodePath = PlaywrightInstaller.getNodeExePath(oConfig)
		strNpmPath = os.path.join(os.path.dirname(strNodePath), PlaywrightInstaller.NPM_CMD_NAME)
		if not os.path.isfile(strNpmPath):
			raise ValueError(PlaywrightInstaller.ERROR_NO_NPM + strNpmPath)
		return strNpmPath

	@staticmethod
	def getPlaywrightDir(oConfig):
		return oConfig.getValue(LauncherConfig.PLAYWRIGHT_PATH)

	@staticmethod
	def getCliPath(oConfig):
		strPackagePath = LauncherEnvironment.getPlaywrightPackagePath(oConfig)
		return os.path.join(os.path.dirname(strPackagePath), PlaywrightInstaller.PLAYWRIGHT_CLI_NAME)

	@staticmethod
	def checkPlaywright(oConfig):
		if LauncherEnvironment.isPlaywrightInstalled(oConfig):
			PlaywrightInstaller.LOGGER.info("playwright installed : %s", PlaywrightInstaller.getPlaywrightDir(oConfig))
		else:
			PlaywrightInstaller.installPackage(oConfig)
		PlaywrightInstaller.installBrowser(oConfig)

	@staticmethod
	def installPackage(oConfig):
		strDir = PlaywrightInstaller.getPlaywrightDir(oConfig)
		PlaywrightInstaller.LOGGER.info("playwright not installed, install : %s", strDir)
		PlaywrightInstaller.makePackageJson(strDir)
		lstCommand = [PlaywrightInstaller.getNpmCmdPath(oConfig)]
		lstCommand.extend(PlaywrightInstaller.NPM_INSTALL_ARGS)
		lstCommand.append(PlaywrightInstaller.PLAYWRIGHT_PACKAGE)
		oResult = PlaywrightInstaller.runCommand(lstCommand, strDir)
		if oResult.returncode != 0 or not LauncherEnvironment.isPlaywrightInstalled(oConfig):
			raise RuntimeError(PlaywrightInstaller.ERROR_INSTALL_FAILED + oResult.stdout)
		PlaywrightInstaller.LOGGER.info("playwright package installed : %s", strDir)

	@staticmethod
	def installBrowser(oConfig):
		strDir = PlaywrightInstaller.getPlaywrightDir(oConfig)
		lstCommand = [PlaywrightInstaller.getNodeExePath(oConfig), PlaywrightInstaller.getCliPath(oConfig), "install",
					  PlaywrightInstaller.BROWSER_NAME]
		oResult = PlaywrightInstaller.runCommand(lstCommand, strDir)
		if oResult.returncode != 0:
			raise RuntimeError(PlaywrightInstaller.ERROR_BROWSER_FAILED + oResult.stdout)
		PlaywrightInstaller.LOGGER.info("playwright browser ready : %s", PlaywrightInstaller.BROWSER_NAME)

	@staticmethod
	def makePackageJson(strDir):
		strPath = os.path.join(strDir, LauncherEnvironment.PACKAGE_JSON_NAME)
		if FileUtil.existFile(strPath):
			return
		mapPackage = {}
		mapPackage["name"] = PlaywrightInstaller.PACKAGE_JSON_NAME
		mapPackage["private"] = True
		FileUtil.writeStringToFile(strPath, json.dumps(mapPackage, indent=2))
		PlaywrightInstaller.LOGGER.info("package.json created : %s", strPath)

	@staticmethod
	def runCommand(lstCommand, strDir):
		PlaywrightInstaller.LOGGER.info("command : %s (%s)", " ".join(lstCommand), strDir)
		os.makedirs(strDir, exist_ok=True)
		oResult = subprocess.run(lstCommand, cwd=strDir, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
								 encoding=PlaywrightInstaller.ENCODING, errors="replace",
								 timeout=PlaywrightInstaller.INSTALL_TIMEOUT_SECONDS,
								 creationflags=PlaywrightInstaller.CREATE_NO_WINDOW)
		PlaywrightInstaller.LOGGER.info("command exit %d : %s", oResult.returncode, oResult.stdout)
		return oResult
