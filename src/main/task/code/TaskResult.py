from util.StringUtil import StringUtil


class TaskResult:

	SUCCESS = "Y"
	FAIL = "N"
	LABELS = (
		(SUCCESS, "성공"),
		(FAIL, "실패"),
	)

	def __init__(self):
		raise TypeError("TaskResult cannot be instantiated")

	@staticmethod
	def getLabel(strResult):
		if StringUtil.isEmpty(strResult):
			return ""
		strTrimmed = strResult.strip()
		for arrLabel in TaskResult.LABELS:
			if StringUtil.equalsIgnoreCase(strTrimmed, arrLabel[0]):
				return arrLabel[1]
		return strResult
