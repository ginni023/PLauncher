import logging
import logging.handlers
import os
import sys
import threading

from util.PathUtil import PathUtil


class LogUtil:

	LOGGER = logging.getLogger(__name__)
	LOG_FILE_NAME = "ktopia.log"
	MAX_BYTES = 5 * 1024 * 1024
	BACKUP_COUNT = 5
	LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s : %(message)s"
	ENCODING = "utf-8"
	MESSAGE_UNCAUGHT = "uncaught error"
	MESSAGE_THREAD_UNCAUGHT = "uncaught error in thread : %s"
	FILE_ONLY_LOGGER_NAME = "fileOnly"
	FILE_ONLY_SEPARATOR = "."

	s_bInitialized = False

	def __init__(self):
		raise TypeError("LogUtil cannot be instantiated")

	@staticmethod
	def setup():
		if LogUtil.s_bInitialized:
			return
		oFormatter = logging.Formatter(LogUtil.LOG_FORMAT)
		oRootLogger = logging.getLogger()
		oRootLogger.setLevel(logging.INFO)
		oFileHandler = LogUtil._createFileHandler(oFormatter)
		oRootLogger.addHandler(oFileHandler)
		oFileOnlyLogger = logging.getLogger(LogUtil.FILE_ONLY_LOGGER_NAME)
		oFileOnlyLogger.propagate = False
		oFileOnlyLogger.addHandler(oFileHandler)
		if sys.stderr is not None:
			oConsoleHandler = logging.StreamHandler(sys.stderr)
			oConsoleHandler.setFormatter(oFormatter)
			oRootLogger.addHandler(oConsoleHandler)
		sys.excepthook = LogUtil._handleUncaught
		threading.excepthook = LogUtil._handleThreadUncaught
		LogUtil.s_bInitialized = True

	@staticmethod
	def getFileOnlyLogger(strName):
		return logging.getLogger(LogUtil.FILE_ONLY_LOGGER_NAME + LogUtil.FILE_ONLY_SEPARATOR + strName)

	@staticmethod
	def _createFileHandler(oFormatter):
		strLogDir = PathUtil.getLogDir()
		os.makedirs(strLogDir, exist_ok=True)
		strLogPath = os.path.join(strLogDir, LogUtil.LOG_FILE_NAME)
		oHandler = logging.handlers.RotatingFileHandler(
			strLogPath, maxBytes=LogUtil.MAX_BYTES, backupCount=LogUtil.BACKUP_COUNT, encoding=LogUtil.ENCODING)
		oHandler.setFormatter(oFormatter)
		return oHandler

	@staticmethod
	def _handleUncaught(oExceptionType, oException, oTraceback):
		if issubclass(oExceptionType, KeyboardInterrupt):
			sys.__excepthook__(oExceptionType, oException, oTraceback)
			return
		LogUtil.LOGGER.error(LogUtil.MESSAGE_UNCAUGHT, exc_info=(oExceptionType, oException, oTraceback))

	@staticmethod
	def _handleThreadUncaught(oArgs):
		if oArgs.thread is None:
			strThreadName = ""
		else:
			strThreadName = oArgs.thread.name
		LogUtil.LOGGER.error(LogUtil.MESSAGE_THREAD_UNCAUGHT, strThreadName,
							exc_info=(oArgs.exc_type, oArgs.exc_value, oArgs.exc_traceback))
