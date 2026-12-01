import datetime


class DateUtil:

	DATE_TIME_FORMAT = "%Y-%m-%d %H:%M:%S"
	TIMESTAMP_FORMAT = "%Y%m%d%H%M%S"

	def __init__(self):
		raise TypeError("DateUtil cannot be instantiated")

	@staticmethod
	def getNowDateTime():
		oNow = datetime.datetime.now()
		return oNow.strftime(DateUtil.DATE_TIME_FORMAT)

	@staticmethod
	def getNow():
		return datetime.datetime.now()

	@staticmethod
	def parseDateTime(strValue):
		if strValue is None:
			return None
		try:
			return datetime.datetime.strptime(strValue.strip(), DateUtil.DATE_TIME_FORMAT)
		except ValueError:
			return None

	@staticmethod
	def formatDateTime(oDateTime):
		return oDateTime.strftime(DateUtil.DATE_TIME_FORMAT)

	@staticmethod
	def addMinutes(oDateTime, nMinutes):
		return oDateTime + datetime.timedelta(minutes=nMinutes)

	@staticmethod
	def getNowTimestamp():
		oNow = datetime.datetime.now()
		return oNow.strftime(DateUtil.TIMESTAMP_FORMAT)
