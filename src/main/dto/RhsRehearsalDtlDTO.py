class RhsRehearsalDtlDTO:

	JSON_REHEARSAL_ID = "rehearsal_Id"
	JSON_EXE_SEQ = "exe_Seq"
	JSON_CASE_ORD = "case_Ord"
	JSON_CHORD_ID = "chord_Id"

	def __init__(self):
		self.m_strRehearsalId = None
		self.m_strExeSeq = None
		self.m_strCaseOrd = None
		self.m_strChordId = None

	@staticmethod
	def of(strRehearsalId, strExeSeq, strCaseOrd, strChordId):
		oDto = RhsRehearsalDtlDTO()
		oDto.setStrRehearsalId(strRehearsalId)
		oDto.setStrExeSeq(strExeSeq)
		oDto.setStrCaseOrd(strCaseOrd)
		oDto.setStrChordId(strChordId)
		return oDto

	@staticmethod
	def fromMap(mapData):
		if not isinstance(mapData, dict):
			return None
		oDto = RhsRehearsalDtlDTO()
		oDto.setStrRehearsalId(mapData.get(RhsRehearsalDtlDTO.JSON_REHEARSAL_ID))
		oDto.setStrExeSeq(mapData.get(RhsRehearsalDtlDTO.JSON_EXE_SEQ))
		oDto.setStrCaseOrd(mapData.get(RhsRehearsalDtlDTO.JSON_CASE_ORD))
		oDto.setStrChordId(mapData.get(RhsRehearsalDtlDTO.JSON_CHORD_ID))
		return oDto

	def getStrRehearsalId(self):
		return self.m_strRehearsalId

	def setStrRehearsalId(self, strValue):
		if strValue is None:
			self.m_strRehearsalId = None
		else:
			self.m_strRehearsalId = str(strValue)

	def getStrExeSeq(self):
		return self.m_strExeSeq

	def setStrExeSeq(self, strValue):
		if strValue is None:
			self.m_strExeSeq = None
		else:
			self.m_strExeSeq = str(strValue)

	def getStrCaseOrd(self):
		return self.m_strCaseOrd

	def setStrCaseOrd(self, strValue):
		if strValue is None:
			self.m_strCaseOrd = None
		else:
			self.m_strCaseOrd = str(strValue)

	def getStrChordId(self):
		return self.m_strChordId

	def setStrChordId(self, strValue):
		if strValue is None:
			self.m_strChordId = None
		else:
			self.m_strChordId = str(strValue)

	def toMap(self):
		mapData = {}
		mapData[RhsRehearsalDtlDTO.JSON_REHEARSAL_ID] = self.m_strRehearsalId
		mapData[RhsRehearsalDtlDTO.JSON_EXE_SEQ] = self.m_strExeSeq
		mapData[RhsRehearsalDtlDTO.JSON_CASE_ORD] = self.m_strCaseOrd
		mapData[RhsRehearsalDtlDTO.JSON_CHORD_ID] = self.m_strChordId
		return mapData
