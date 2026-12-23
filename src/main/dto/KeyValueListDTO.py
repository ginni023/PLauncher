from dto.KeyValueDTO import KeyValueDTO


class KeyValueListDTO:

	JSON_KEY_VALUE_LIST = "keyValueListDTO"
	JSON_KEY_VALUE = "keyValueDTO"

	def __init__(self):
		self.m_lstKeyValue = []

	@staticmethod
	def fromMap(mapData):
		oDto = KeyValueListDTO()
		if not isinstance(mapData, dict):
			return oDto
		mapKeyValueList = mapData.get(KeyValueListDTO.JSON_KEY_VALUE_LIST)
		if not isinstance(mapKeyValueList, dict):
			return oDto
		lstKeyValue = mapKeyValueList.get(KeyValueListDTO.JSON_KEY_VALUE)
		if not isinstance(lstKeyValue, list):
			return oDto
		for mapKeyValue in lstKeyValue:
			oKeyValue = KeyValueDTO.fromMap(mapKeyValue)
			if oKeyValue is not None:
				oDto.addKeyValueDTO(oKeyValue)
		return oDto

	def getLstKeyValue(self):
		return self.m_lstKeyValue

	def setLstKeyValue(self, lstValue):
		if lstValue is None:
			self.m_lstKeyValue = []
		else:
			self.m_lstKeyValue = list(lstValue)

	def addKeyValueDTO(self, oKeyValue):
		self.m_lstKeyValue.append(oKeyValue)

	def addKeyValue(self, strKey, strValue):
		self.m_lstKeyValue.append(KeyValueDTO.of(strKey, strValue))

	def getValue(self, strKey):
		for oKeyValue in self.m_lstKeyValue:
			if oKeyValue.getStrKey() == strKey:
				return oKeyValue.getStrValue()
		return None

	def toValueMap(self):
		mapValues = {}
		for oKeyValue in self.m_lstKeyValue:
			strValue = oKeyValue.getStrValue()
			if strValue is None:
				strValue = ""
			mapValues[oKeyValue.getStrKey()] = strValue
		return mapValues

	def toMap(self):
		lstKeyValue = []
		for oKeyValue in self.m_lstKeyValue:
			lstKeyValue.append(oKeyValue.toMap())
		mapKeyValueList = {}
		mapKeyValueList[KeyValueListDTO.JSON_KEY_VALUE] = lstKeyValue
		mapData = {}
		mapData[KeyValueListDTO.JSON_KEY_VALUE_LIST] = mapKeyValueList
		return mapData
