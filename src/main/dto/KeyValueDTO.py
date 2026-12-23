class KeyValueDTO:

	JSON_KEY = "key"
	JSON_VALUE = "value"

	def __init__(self):
		self.m_strKey = None
		self.m_strValue = None

	@staticmethod
	def of(strKey, strValue):
		oDto = KeyValueDTO()
		oDto.setStrKey(strKey)
		oDto.setStrValue(strValue)
		return oDto

	@staticmethod
	def fromMap(mapData):
		if not isinstance(mapData, dict):
			return None
		oKey = mapData.get(KeyValueDTO.JSON_KEY)
		if oKey is None:
			return None
		oDto = KeyValueDTO()
		oDto.setStrKey(oKey)
		oDto.setStrValue(mapData.get(KeyValueDTO.JSON_VALUE))
		return oDto

	def getStrKey(self):
		return self.m_strKey

	def setStrKey(self, strValue):
		if strValue is None:
			self.m_strKey = None
		else:
			self.m_strKey = str(strValue)

	def getStrValue(self):
		return self.m_strValue

	def setStrValue(self, strValue):
		if strValue is None:
			self.m_strValue = None
		else:
			self.m_strValue = str(strValue)

	def toMap(self):
		mapData = {}
		mapData[KeyValueDTO.JSON_KEY] = self.m_strKey
		mapData[KeyValueDTO.JSON_VALUE] = self.m_strValue
		return mapData
