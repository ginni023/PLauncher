import tkinter as tk
from tkinter import ttk

import ttkbootstrap as tb

from database.TestTaskDtlDAO import TestTaskDtlDAO
from task.code.TaskResult import TaskResult
from task.code.TaskStatus import TaskStatus
from task.code.TaskType import TaskType
from ui.dialog.ChildDialog import ChildDialog
from ui.dialog.ErrorDialog import ErrorDialog
from ui.UiTheme import UiTheme
from util.StringUtil import StringUtil


class TaskDetailDialog(ChildDialog):

	TITLE = "수행상세"
	WIDTH = 600
	HEIGHT = 440
	LABEL_COUNT = "전체 "
	LABEL_COUNT_SUFFIX = "건"
	LABEL_SEPARATOR = "  |  "
	LABEL_TASK_TYPE = "작업타입 : "
	LABEL_STATUS = "상태 : "
	LABEL_RESULT = "결과 : "
	LABEL_RUN_DATE = "수행시간 : "
	BUTTON_CLOSE = "닫기"
	BUTTON_ERROR = "오류"

	COLUMN_NO = "no"
	COLUMN_ACT = "act"
	COLUMN_RESULT = "result"
	COLUMN_DEFS = (
		(COLUMN_NO, "No", 50, tk.CENTER),
		(COLUMN_ACT, "동작내용", 380, tk.W),
		(COLUMN_RESULT, "결과", 110, tk.CENTER),
	)

	def __init__(self, oParent, oTask, fnOnClose):
		ChildDialog.__init__(self, oParent, TaskDetailDialog.TITLE, TaskDetailDialog.WIDTH, TaskDetailDialog.HEIGHT,
							 fnOnClose)
		self.m_oTask = oTask
		self.m_oNameVar = tk.StringVar(self)
		self.m_oSummaryVar = tk.StringVar(self)
		self.m_oCountVar = tk.StringVar(self)
		self.m_oTree = None
		self._buildInfoArea()
		self._buildBottomArea()
		self._buildTable()
		self.refresh()

	def refresh(self):
		self.m_oNameVar.set(self._getTaskName())
		self.m_oSummaryVar.set(self._buildSummary())
		for strItemId in self.m_oTree.get_children():
			self.m_oTree.delete(strItemId)
		lstDtls = TestTaskDtlDAO.selectTestTaskDtlList(self.m_oTask.getStrTaskId())
		nNo = 1
		for oDtl in lstDtls:
			arrValues = (nNo, StringUtil.nvl(oDtl.getStrActSbst(), ""), UiTheme.getDtlResultText(oDtl))
			strTagName = UiTheme.getDtlTagName(oDtl.getStrActState())
			self.m_oTree.insert("", tk.END, values=arrValues, tags=(strTagName,))
			nNo += 1
		self.m_oCountVar.set(TaskDetailDialog.LABEL_COUNT + str(len(lstDtls)) + TaskDetailDialog.LABEL_COUNT_SUFFIX)

	def getTaskId(self):
		return self.m_oTask.getStrTaskId()

	def setTask(self, oTask):
		self.m_oTask = oTask
		self.refresh()

	def _getTaskName(self):
		strName = self.m_oTask.getStrChordNm()
		if StringUtil.isEmpty(strName):
			strName = self.m_oTask.getStrChordId()
		return StringUtil.nvl(strName, "")

	def _buildSummary(self):
		lstItems = []
		lstItems.append(TaskDetailDialog.LABEL_TASK_TYPE + TaskType.getLabel(self.m_oTask.getStrTaskType()))
		lstItems.append(TaskDetailDialog.LABEL_STATUS + TaskStatus.getName(self.m_oTask.getStrTestStatus()))
		lstItems.append(TaskDetailDialog.LABEL_RESULT + TaskResult.getLabel(self.m_oTask.getStrTestResult()))
		lstItems.append(TaskDetailDialog.LABEL_RUN_DATE + StringUtil.nvl(self.m_oTask.getStrRunDate(), ""))
		return TaskDetailDialog.LABEL_SEPARATOR.join(lstItems)

	def _buildInfoArea(self):
		oFrame = ttk.Frame(self, padding=(ChildDialog.PADDING, ChildDialog.PADDING, ChildDialog.PADDING, 0))
		oFrame.pack(side=tk.TOP, fill=tk.X)
		oNameLabel = ttk.Label(oFrame, textvariable=self.m_oNameVar, font=UiTheme.FONT_BOLD)
		oNameLabel.pack(side=tk.TOP, anchor=tk.W)
		oSummaryLabel = tb.Label(oFrame, textvariable=self.m_oSummaryVar, bootstyle=UiTheme.COLOR_DEFAULT)
		oSummaryLabel.pack(side=tk.TOP, anchor=tk.W, pady=(4, 0))

	def _buildTable(self):
		oFrame = ttk.Frame(self, padding=(ChildDialog.PADDING, ChildDialog.PADDING, ChildDialog.PADDING, 0))
		oFrame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
		lstColumnIds = []
		for arrDef in TaskDetailDialog.COLUMN_DEFS:
			lstColumnIds.append(arrDef[0])
		self.m_oTree = tb.Treeview(oFrame, columns=lstColumnIds, show="headings", selectmode=tk.BROWSE,
								   bootstyle=UiTheme.TABLE_STYLE)
		for arrDef in TaskDetailDialog.COLUMN_DEFS:
			self.m_oTree.heading(arrDef[0], text=arrDef[1])
			self.m_oTree.column(arrDef[0], width=arrDef[2], anchor=arrDef[3])
		UiTheme.configureDtlTags(self.m_oTree)
		oScrollbar = ttk.Scrollbar(oFrame, orient=tk.VERTICAL, command=self.m_oTree.yview)
		self.m_oTree.configure(yscrollcommand=oScrollbar.set)
		self.m_oTree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
		oScrollbar.pack(side=tk.RIGHT, fill=tk.Y)

	def _buildBottomArea(self):
		oFrame = ttk.Frame(self, padding=ChildDialog.PADDING)
		oFrame.pack(side=tk.BOTTOM, fill=tk.X)
		oCountLabel = tb.Label(oFrame, textvariable=self.m_oCountVar, bootstyle=UiTheme.COLOR_DEFAULT)
		oCountLabel.pack(side=tk.LEFT)
		oCloseButton = UiTheme.createButton(oFrame, TaskDetailDialog.BUTTON_CLOSE, UiTheme.BUTTON_SECONDARY,
											self.closeDialog)
		oCloseButton.pack(side=tk.RIGHT)
		oErrorButton = UiTheme.createButton(oFrame, TaskDetailDialog.BUTTON_ERROR, UiTheme.BUTTON_OUTLINE_DANGER,
											self.openErrorDialog)
		oErrorButton.pack(side=tk.RIGHT, padx=(0, 6))

	def openErrorDialog(self):
		self.openChild(ErrorDialog(self, self.m_oTask, None))
