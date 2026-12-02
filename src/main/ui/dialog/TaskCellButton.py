import ttkbootstrap as tb


class TaskCellButton:

	PADDING = (4, 0)
	MARGIN_X = 6
	MARGIN_Y = 2

	def __init__(self, oTree, strItemId, strColumnKey, strText, strBootstyle, oTask, fnOnClick):
		self.m_oTree = oTree
		self.m_strItemId = strItemId
		self.m_strColumnKey = strColumnKey
		self.m_oTask = oTask
		self.m_fnOnClick = fnOnClick
		self.m_oButton = tb.Button(oTree, text=strText, bootstyle=strBootstyle, padding=TaskCellButton.PADDING,
								   takefocus=False, cursor="hand2", command=self._onClick)

	def place(self):
		if not self.m_oTree.exists(self.m_strItemId):
			self.m_oButton.place_forget()
			return
		arrBox = self.m_oTree.bbox(self.m_strItemId, self.m_strColumnKey)
		if not arrBox:
			self.m_oButton.place_forget()
			return
		nX = arrBox[0] + TaskCellButton.MARGIN_X
		nY = arrBox[1] + TaskCellButton.MARGIN_Y
		nWidth = arrBox[2] - TaskCellButton.MARGIN_X * 2
		nHeight = arrBox[3] - TaskCellButton.MARGIN_Y * 2
		self.m_oButton.place(x=nX, y=nY, width=nWidth, height=nHeight)

	def destroy(self):
		self.m_oButton.destroy()

	def _onClick(self):
		self.m_fnOnClick(self.m_oTask)
