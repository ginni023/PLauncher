from dto.RhsRehearsalDtlDTO import RhsRehearsalDtlDTO


class RhsRehearsalDtlListDTO:

	JSON_REHEARSAL_DTL_LIST = "rhsRehearsalDtlListDTO"
	JSON_REHEARSAL_DTL = "rhsRehearsalDtlDTO"

	def __init__(self):
		self.m_lstRehearsalDtl = []

	@staticmethod
	def fromMap(mapData):
		oDto = RhsRehearsalDtlListDTO()
		if not isinstance(mapData, dict):
			return oDto
		mapDtlList = mapData.get(RhsRehearsalDtlListDTO.JSON_REHEARSAL_DTL_LIST)
		if not isinstance(mapDtlList, dict):
			return oDto
		lstDtl = mapDtlList.get(RhsRehearsalDtlListDTO.JSON_REHEARSAL_DTL)
		if not isinstance(lstDtl, list):
			return oDto
		for mapDtl in lstDtl:
			oDtl = RhsRehearsalDtlDTO.fromMap(mapDtl)
			if oDtl is not None:
				oDto.addRehearsalDtlDTO(oDtl)
		return oDto

	def getLstRehearsalDtl(self):
		return self.m_lstRehearsalDtl

	def setLstRehearsalDtl(self, lstValue):
		if lstValue is None:
			self.m_lstRehearsalDtl = []
		else:
			self.m_lstRehearsalDtl = list(lstValue)

	def addRehearsalDtlDTO(self, oRehearsalDtl):
		self.m_lstRehearsalDtl.append(oRehearsalDtl)

	def addRehearsalDtl(self, strRehearsalId, strExeSeq, strCaseOrd, strChordId):
		self.m_lstRehearsalDtl.append(RhsRehearsalDtlDTO.of(strRehearsalId, strExeSeq, strCaseOrd, strChordId))

	def toMap(self):
		lstDtl = []
		for oRehearsalDtl in self.m_lstRehearsalDtl:
			lstDtl.append(oRehearsalDtl.toMap())
		mapDtlList = {}
		mapDtlList[RhsRehearsalDtlListDTO.JSON_REHEARSAL_DTL] = lstDtl
		mapData = {}
		mapData[RhsRehearsalDtlListDTO.JSON_REHEARSAL_DTL_LIST] = mapDtlList
		return mapData
