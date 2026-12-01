from util.StringUtil import StringUtil


class MetaValueUtil:

	ITEM_SEPARATOR = ","
	KEY_VALUE_SEPARATOR = ":"

	def __init__(self):
		raise TypeError("MetaValueUtil cannot be instantiated")

	@staticmethod
	def findItem(strText, strKey):
		if StringUtil.isEmpty(strText):
			return ""
		lstItems = strText.split(MetaValueUtil.ITEM_SEPARATOR)
		for strItem in lstItems:
			lstKeyValue = strItem.split(MetaValueUtil.KEY_VALUE_SEPARATOR, 1)
			if len(lstKeyValue) != 2:
				continue
			strItemKey = lstKeyValue[0].strip()
			if StringUtil.equalsIgnoreCase(strItemKey, strKey):
				return lstKeyValue[1].strip()
		return ""
