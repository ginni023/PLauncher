import logging
import tkinter as tk
from tkinter import ttk

from database.TestCommDAO import TestCommDAO
from runner.SystemSessionManager import SystemSessionManager
from ui.dialog.ChildDialog import ChildDialog
from ui.UiTheme import UiTheme
from util.DateUtil import DateUtil
from util.MetaValueUtil import MetaValueUtil
from util.StringUtil import StringUtil


class SystemEditDialog(ChildDialog):

	LOGGER = logging.getLogger(__name__)
	TITLE = "시스템 수정"
	WIDTH = 520
	HEIGHT = 250
	ENTRY_WIDTH = 46
	EXP_MIN_WIDTH = 10
	LABEL_NAME = "시스템명"
	LABEL_URL = "URL"
	LABEL_EXP_MIN = "세션 유효기간(분)"
	BUTTON_SAVE = "저장"
	BUTTON_CLOSE = "닫기"
	EXP_MIN_NO_LOGIN = "0"
	MESSAGE_SAVED = "저장되었습니다."
	MESSAGE_INVALID_EXP_MIN = "세션 유효기간은 1 이상의 숫자로 입력하세요."
	MESSAGE_NO_LOGIN = "로그인하지 않는 시스템(loginYn N)은 세션 유효기간을 바꿀 수 없습니다."
	MESSAGE_NOT_FOUND = "시스템 정보가 없어 저장하지 못했습니다."

	def __init__(self, oParent, oSystem, fnOnClose):
		ChildDialog.__init__(self, oParent, SystemEditDialog.TITLE, SystemEditDialog.WIDTH, SystemEditDialog.HEIGHT,
							 fnOnClose)
		self.m_oSystem = oSystem
		self.m_bLoginRequired = SystemEditDialog.isLoginRequired(oSystem)
		self.m_strOriginalExpMin = self._getInitialExpMin()
		strName = StringUtil.nvl(oSystem.getStrDisNm(), StringUtil.nvl(oSystem.getStrMetaKey(), ""))
		self.m_oNameVar = tk.StringVar(self, strName)
		self.m_oUrlVar = tk.StringVar(self, StringUtil.nvl(oSystem.getStrAliasNm(), ""))
		self.m_oExpMinVar = tk.StringVar(self, self.m_strOriginalExpMin)
		self.m_oMessageVar = tk.StringVar(self)
		self.m_oSaveButton = None
		self._buildForm()
		self._buildBottomArea()
		self.m_oExpMinVar.trace_add("write", self._onValueChanged)
		self._updateState()

	@staticmethod
	def isLoginRequired(oSystem):
		strLoginYn = MetaValueUtil.findItem(oSystem.getStrMetaValue(), SystemSessionManager.META_KEY_LOGIN_YN)
		return StringUtil.equalsIgnoreCase(strLoginYn, SystemSessionManager.LOGIN_YES)

	@staticmethod
	def getExpMinutes(oSystem):
		strExpMin = MetaValueUtil.findItem(oSystem.getStrMetaValue(), SystemSessionManager.META_KEY_EXP_MIN)
		if not StringUtil.isPositiveInteger(strExpMin):
			strExpMin = SystemSessionManager.DEFAULT_EXP_MIN
		return int(strExpMin)

	def _getInitialExpMin(self):
		if not self.m_bLoginRequired:
			return SystemEditDialog.EXP_MIN_NO_LOGIN
		return str(SystemEditDialog.getExpMinutes(self.m_oSystem))

	def _buildForm(self):
		oFrame = ttk.Frame(self, padding=ChildDialog.PADDING)
		oFrame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
		oFrame.columnconfigure(1, weight=1)
		self._buildReadOnlyField(oFrame, 0, SystemEditDialog.LABEL_NAME, self.m_oNameVar)
		self._buildReadOnlyField(oFrame, 1, SystemEditDialog.LABEL_URL, self.m_oUrlVar)
		oLabel = ttk.Label(oFrame, text=SystemEditDialog.LABEL_EXP_MIN)
		oLabel.grid(row=2, column=0, sticky=tk.W, padx=(0, 10), pady=5)
		oEntry = ttk.Entry(oFrame, textvariable=self.m_oExpMinVar, width=SystemEditDialog.EXP_MIN_WIDTH)
		oEntry.grid(row=2, column=1, sticky=tk.W, pady=5)
		if self.m_bLoginRequired:
			oEntry.focus_set()
		else:
			oEntry.configure(state=tk.DISABLED)
		oMessageLabel = ttk.Label(oFrame, textvariable=self.m_oMessageVar, foreground=UiTheme.getColor(UiTheme.COLOR_INFO))
		oMessageLabel.grid(row=3, column=0, columnspan=2, sticky=tk.W, pady=(10, 0))

	def _buildReadOnlyField(self, oFrame, nRow, strLabel, oVar):
		oLabel = ttk.Label(oFrame, text=strLabel)
		oLabel.grid(row=nRow, column=0, sticky=tk.W, padx=(0, 10), pady=5)
		oEntry = ttk.Entry(oFrame, textvariable=oVar, width=SystemEditDialog.ENTRY_WIDTH, state=tk.DISABLED)
		oEntry.grid(row=nRow, column=1, sticky=tk.EW, pady=5)

	def _buildBottomArea(self):
		oSeparator = ttk.Separator(self)
		oSeparator.pack(side=tk.TOP, fill=tk.X)
		oFrame = ttk.Frame(self, padding=ChildDialog.PADDING)
		oFrame.pack(side=tk.BOTTOM, fill=tk.X)
		oCloseButton = UiTheme.createButton(oFrame, SystemEditDialog.BUTTON_CLOSE, UiTheme.BUTTON_SECONDARY,
											self.closeDialog)
		oCloseButton.pack(side=tk.RIGHT)
		self.m_oSaveButton = UiTheme.createButton(oFrame, SystemEditDialog.BUTTON_SAVE, UiTheme.BUTTON_PRIMARY,
												  self._onSave)
		self.m_oSaveButton.pack(side=tk.RIGHT, padx=(0, 6))

	def _getExpMinInput(self):
		strValue = self.m_oExpMinVar.get()
		return strValue.strip()

	def _onValueChanged(self, *arrArgs):
		self.m_oMessageVar.set("")
		self._updateState()

	def _updateState(self):
		if not self.m_bLoginRequired:
			self.m_oMessageVar.set(SystemEditDialog.MESSAGE_NO_LOGIN)
			self.m_oSaveButton.configure(state=tk.DISABLED)
			return
		strExpMin = self._getExpMinInput()
		bValid = StringUtil.isPositiveInteger(strExpMin)
		if not bValid:
			self.m_oMessageVar.set(SystemEditDialog.MESSAGE_INVALID_EXP_MIN)
		if bValid and str(int(strExpMin)) != self.m_strOriginalExpMin:
			self.m_oSaveButton.configure(state=tk.NORMAL)
		else:
			self.m_oSaveButton.configure(state=tk.DISABLED)

	def _onSave(self):
		strExpMin = str(int(self._getExpMinInput()))
		oSaved = TestCommDAO.selectTestComm(self.m_oSystem)
		if oSaved is None:
			SystemEditDialog.LOGGER.warning("system edit : not found %s", self.m_oSystem.getStrMetaKey())
			self.m_oMessageVar.set(SystemEditDialog.MESSAGE_NOT_FOUND)
			return
		if not SystemEditDialog.isLoginRequired(oSaved):
			self.m_oMessageVar.set(SystemEditDialog.MESSAGE_NO_LOGIN)
			return
		oSaved.setStrMetaValue(SystemSessionManager.META_VALUE_LOGIN_PREFIX + strExpMin)
		oSaved.setStrSysRecdChgDt(DateUtil.getNowDateTime())
		nCount = TestCommDAO.updateTestComm(oSaved)
		SystemEditDialog.LOGGER.info("system edit : %s expMin %s -> %s (rows %d)", oSaved.getStrMetaKey(),
									 self.m_strOriginalExpMin, strExpMin, nCount)
		if nCount == 0:
			self.m_oMessageVar.set(SystemEditDialog.MESSAGE_NOT_FOUND)
			return
		self.m_oSystem = oSaved
		self.m_strOriginalExpMin = strExpMin
		self._updateState()
		self.m_oMessageVar.set(SystemEditDialog.MESSAGE_SAVED)
