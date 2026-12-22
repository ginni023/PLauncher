class KeyValueUtil:

	KEY_VALUE_LIST = "keyValueListDTO"
	KEY_VALUE = "keyValueDTO"
	KEY = "key"
	VALUE = "value"

	def __init__(self):
		raise TypeError("KeyValueUtil cannot be instantiated")

	@staticmethod
	def parseKeyValueList(oData):
		mapData = {}
		if not isinstance(oData, dict):
			return mapData
		oKeyValueList = oData.get(KeyValueUtil.KEY_VALUE_LIST)
		if not isinstance(oKeyValueList, dict):
			return mapData
		lstKeyValue = oKeyValueList.get(KeyValueUtil.KEY_VALUE)
		if not isinstance(lstKeyValue, list):
			return mapData
		for oKeyValue in lstKeyValue:
			if not isinstance(oKeyValue, dict):
				continue
			oKey = oKeyValue.get(KeyValueUtil.KEY)
			if oKey is None:
				continue
			oValue = oKeyValue.get(KeyValueUtil.VALUE)
			if oValue is None:
				mapData[str(oKey)] = ""
			else:
				mapData[str(oKey)] = str(oValue)
		return mapData
