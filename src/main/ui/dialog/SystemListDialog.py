import logging
import tkinter as tk
from tkinter import ttk

import ttkbootstrap as tb

from database.TestCommDAO import TestCommDAO
from runner.SystemSessionManager import SystemSessionManager
from ui.dialog.ChildDialog import ChildDialog
from ui.dialog.SystemEditDialog import SystemEditDialog
from ui.UiTheme import UiTheme
from util.DateUtil import DateUtil
from util.MetaValueUtil import MetaValueUtil
from util.StringUtil import StringUtil


class SystemListDialog(ChildDialog):

	LOGGER = logging.getLogger(__name__)
	TITLE = "UI 시스템 관리"
	WIDTH = 820
	HEIGHT = 440
	LABEL_COUNT = "전체 "
	LABEL_COUNT_SUFFIX = "건"
	BUTTON_CLOSE = "닫기"
	BUTTON_SETTING = "⚙ 설정"
	REGION_CELL = "cell"
	EXPIRE_NO_LOGIN = "로그인 없음"
	EXPIRE_NO_SESSION = "세션 없음"
	EXPIRE_EXPIRED = "시간이 만료되었습니다."
	EXPIRE_REMAIN_FORMAT = "%d시간 %d분 %d초 남았습니다"
	EXPIRE_MINUTES_PREFIX = " ("
	EXPIRE_MINUTES_SUFFIX = "분)"
	SECONDS_PER_MINUTE = 60
	SECONDS_PER_HOUR = 3600
	TICK_INTERVAL_MS = 1000

	COLUMN_NO = "no"
	COLUMN_NAME = "name"
	COLUMN_URL = "url"
	COLUMN_SETTING = "setting"
	COLUMN_EXPIRE = "expire"
	COLUMN_DEFS = (
		(COLUMN_NO, "No", 50, tk.CENTER),
		(COLUMN_NAME, "시스템명", 160, tk.W),
		(COLUMN_URL, "URL", 270, tk.W),
		(COLUMN_SETTING, "설정", 80, tk.CENTER),
		(COLUMN_EXPIRE, "유효기간", 220, tk.CENTER),
	)

	def __init__(self, oParent, fnOnClose):
		ChildDialog.__init__(self, oParent, SystemListDialog.TITLE, SystemListDialog.WIDTH, SystemListDialog.HEIGHT,
							 fnOnClose)
		self.m_oCountVar = tk.StringVar(self)
		self.m_oTree = None
		self.m_mapSystems = {}
		self.m_strTickId = None
		self._buildBottomArea()
		self._buildTable()
		self.refresh()
		self._scheduleTick()

	def closeDialog(self):
		if self.m_strTickId is not None:
			self.after_cancel(self.m_strTickId)
			self.m_strTickId = None
		ChildDialog.closeDialog(self)

	def refresh(self):
		lstSystems = TestCommDAO.selectTestCommList(SystemSessionManager.UPR_DIV_KEY_SYSTEM_INFO)
		arrSelection = self.m_oTree.selection()
		for strItemId in self.m_oTree.get_children():
			self.m_oTree.delete(strItemId)
		self.m_mapSystems = {}
		nNo = 1
		for oSystem in lstSystems:
			lstValues = [
				nNo,
				StringUtil.nvl(oSystem.getStrDisNm(), StringUtil.nvl(oSystem.getStrMetaKey(), "")),
				StringUtil.nvl(oSystem.getStrAliasNm(), ""),
				SystemListDialog.BUTTON_SETTING,
				self._getExpireText(oSystem),
			]
			strItemId = oSystem.getStrMetaKey()
			self.m_mapSystems[strItemId] = oSystem
			self.m_oTree.insert("", tk.END, iid=strItemId, values=lstValues, tags=(self._getExpireColorName(oSystem),))
			nNo += 1
		for strItemId in arrSelection:
			if self.m_oTree.exists(strItemId):
				self.m_oTree.selection_add(strItemId)
		self.m_oCountVar.set(SystemListDialog.LABEL_COUNT + str(len(lstSystems)) + SystemListDialog.LABEL_COUNT_SUFFIX)

	def _scheduleTick(self):
		self.m_strTickId = self.after(SystemListDialog.TICK_INTERVAL_MS, self._onTick)

	def _onTick(self):
		self.m_strTickId = None
		for strItemId in self.m_oTree.get_children():
			oSystem = self.m_mapSystems.get(strItemId)
			if oSystem is None:
				continue
			self.m_oTree.set(strItemId, SystemListDialog.COLUMN_EXPIRE, self._getExpireText(oSystem))
			self.m_oTree.item(strItemId, tags=(self._getExpireColorName(oSystem),))
		self._scheduleTick()

	@staticmethod
	def formatRemainTime(nTotalSeconds):
		nHours = nTotalSeconds // SystemListDialog.SECONDS_PER_HOUR
		nMinutes = (nTotalSeconds % SystemListDialog.SECONDS_PER_HOUR) // SystemListDialog.SECONDS_PER_MINUTE
		nSeconds = nTotalSeconds % SystemListDialog.SECONDS_PER_MINUTE
		return SystemListDialog.EXPIRE_REMAIN_FORMAT % (nHours, nMinutes, nSeconds)

	def _getExpireDateTime(self, oSystem):
		strSaveDt = MetaValueUtil.findItem(oSystem.getStrValueDesc(), SystemSessionManager.META_KEY_SESSION_SAVE_DT)
		oSaveDt = DateUtil.parseDateTime(strSaveDt)
		if oSaveDt is None:
			return None
		return DateUtil.addMinutes(oSaveDt, SystemEditDialog.getExpMinutes(oSystem))

	def _getExpireText(self, oSystem):
		if not SystemEditDialog.isLoginRequired(oSystem):
			return SystemListDialog.EXPIRE_NO_LOGIN
		strMinutes = SystemListDialog.EXPIRE_MINUTES_PREFIX + str(SystemEditDialog.getExpMinutes(oSystem)) + \
			SystemListDialog.EXPIRE_MINUTES_SUFFIX
		oExpireDt = self._getExpireDateTime(oSystem)
		if oExpireDt is None:
			return SystemListDialog.EXPIRE_NO_SESSION + strMinutes
		oNow = DateUtil.getNow()
		if oExpireDt > oNow:
			oRemain = oExpireDt - oNow
			nTotalSeconds = int(oRemain.total_seconds())
			return SystemListDialog.formatRemainTime(nTotalSeconds)
		return SystemListDialog.EXPIRE_EXPIRED

	def _getExpireColorName(self, oSystem):
		if not SystemEditDialog.isLoginRequired(oSystem):
			return UiTheme.COLOR_DEFAULT
		oExpireDt = self._getExpireDateTime(oSystem)
		if oExpireDt is None:
			return UiTheme.COLOR_DEFAULT
		if oExpireDt > DateUtil.getNow():
			return UiTheme.COLOR_SUCCESS
		return UiTheme.COLOR_DANGER

	def _buildTable(self):
		oFrame = ttk.Frame(self, padding=(ChildDialog.PADDING, ChildDialog.PADDING, ChildDialog.PADDING, 0))
		oFrame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
		lstColumnIds = []
		for arrDef in SystemListDialog.COLUMN_DEFS:
			lstColumnIds.append(arrDef[0])
		self.m_oTree = tb.Treeview(oFrame, columns=lstColumnIds, show="headings", selectmode=tk.BROWSE,
								   bootstyle=UiTheme.TABLE_STYLE)
		for arrDef in SystemListDialog.COLUMN_DEFS:
			self.m_oTree.heading(arrDef[0], text=arrDef[1])
			self.m_oTree.column(arrDef[0], width=arrDef[2], anchor=arrDef[3])
		UiTheme.configureColorTags(self.m_oTree)
		self.m_oTree.bind("<ButtonRelease-1>", self._onTreeClick)
		oScrollbar = ttk.Scrollbar(oFrame, orient=tk.VERTICAL, command=self.m_oTree.yview)
		self.m_oTree.configure(yscrollcommand=oScrollbar.set)
		self.m_oTree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
		oScrollbar.pack(side=tk.RIGHT, fill=tk.Y)

	def _buildBottomArea(self):
		oFrame = ttk.Frame(self, padding=ChildDialog.PADDING)
		oFrame.pack(side=tk.BOTTOM, fill=tk.X)
		oCountLabel = tb.Label(oFrame, textvariable=self.m_oCountVar, bootstyle=UiTheme.COLOR_DEFAULT)
		oCountLabel.pack(side=tk.LEFT)
		oCloseButton = UiTheme.createButton(oFrame, SystemListDialog.BUTTON_CLOSE, UiTheme.BUTTON_SECONDARY,
											self.closeDialog)
		oCloseButton.pack(side=tk.RIGHT)

	def _onTreeClick(self, oEvent):
		if self.m_oTree.identify_region(oEvent.x, oEvent.y) != SystemListDialog.REGION_CELL:
			return
		strColumn = self.m_oTree.identify_column(oEvent.x)
		strItemId = self.m_oTree.identify_row(oEvent.y)
		if StringUtil.isEmpty(strItemId) or strColumn != self._getSettingColumnId():
			return
		oSystem = self.m_mapSystems.get(strItemId)
		if oSystem is not None:
			self._openSetting(oSystem)

	def _getSettingColumnId(self):
		nIndex = 1
		for arrDef in SystemListDialog.COLUMN_DEFS:
			if arrDef[0] == SystemListDialog.COLUMN_SETTING:
				return "#" + str(nIndex)
			nIndex += 1
		return ""

	def _openSetting(self, oSystem):
		SystemListDialog.LOGGER.info("system setting click : %s", oSystem.getStrMetaKey())
		self.openChild(SystemEditDialog(self, oSystem, self._onEditClosed))

	def _onEditClosed(self, oDialog):
		self.refresh()
