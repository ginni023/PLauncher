import logging
import os


class FileUtil:

	LOGGER = logging.getLogger(__name__)
	DEFAULT_ENCODING = "utf-8-sig"
	WRITE_ENCODING = "utf-8"
	ERROR_EMPTY_PATH = "파일 경로가 비어 있습니다."
	ERROR_NOT_FOUND = "파일이 없습니다 : "

	def __init__(self):
		raise TypeError("FileUtil cannot be instantiated")

	@staticmethod
	def existFile(strFilePath):
		if strFilePath is None or len(strFilePath.strip()) == 0:
			return False
		return os.path.isfile(strFilePath)

	@staticmethod
	def writeStringToFile(strFilePath, strContent, strEncoding=WRITE_ENCODING):
		if strFilePath is None or len(strFilePath.strip()) == 0:
			raise ValueError(FileUtil.ERROR_EMPTY_PATH)
		strDir = os.path.dirname(strFilePath)
		if len(strDir) > 0:
			os.makedirs(strDir, exist_ok=True)
		with open(strFilePath, "w", encoding=strEncoding, newline="") as oFile:
			oFile.write(strContent)
		FileUtil.LOGGER.info("write file : %s (%d chars)", strFilePath, len(strContent))
		return strFilePath

	@staticmethod
	def writeBytesToFile(strFilePath, byContent):
		if strFilePath is None or len(strFilePath.strip()) == 0:
			raise ValueError(FileUtil.ERROR_EMPTY_PATH)
		strDir = os.path.dirname(strFilePath)
		if len(strDir) > 0:
			os.makedirs(strDir, exist_ok=True)
		with open(strFilePath, "wb") as oFile:
			oFile.write(byContent)
		FileUtil.LOGGER.info("write file : %s (%d bytes)", strFilePath, len(byContent))
		return strFilePath

	@staticmethod
	def readFileToString(strFilePath, strEncoding=DEFAULT_ENCODING):
		if strFilePath is None or len(strFilePath.strip()) == 0:
			raise ValueError(FileUtil.ERROR_EMPTY_PATH)
		if not os.path.isfile(strFilePath):
			raise FileNotFoundError(FileUtil.ERROR_NOT_FOUND + strFilePath)
		with open(strFilePath, "r", encoding=strEncoding) as oFile:
			strContent = oFile.read()
		FileUtil.LOGGER.info("read file : %s (%d chars)", strFilePath, len(strContent))
		return strContent
