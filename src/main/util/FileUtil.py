import logging
import os


class FileUtil:

	LOGGER = logging.getLogger(__name__)
	DEFAULT_ENCODING = "utf-8-sig"
	ERROR_EMPTY_PATH = "파일 경로가 비어 있습니다."
	ERROR_NOT_FOUND = "파일이 없습니다 : "

	def __init__(self):
		raise TypeError("FileUtil cannot be instantiated")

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
