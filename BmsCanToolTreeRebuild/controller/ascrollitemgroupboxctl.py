import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Signal
from controller.itemgroupboxctl import ItemGroupBox
from view.Ui_scrollgroupbox import *


class AScrollItemGroupBox(QGroupBox, Ui_ScrollGroupBox):

    _ui_signal = Signal()

    def __init__(self, processor):
        super().__init__()
        self._processor = processor
        self._item_box: ItemGroupBox = None

    def setup_ui(self):
        self.setupUi(self)
        self._ui_signal.connect(self.update_ui)
        self.scrollArea.setStyleSheet('QScrollArea{border:none}')
        # self.scrollArea.viewport().setStyleSheet('background:transparent')
        self.verticalLayout.setContentsMargins(0, 0, 0, 0)
        self.verticalLayout_2.setContentsMargins(0, 0, 0, 0)

    def retranslate_ui(self):
        self.retranslateUi(self)

    def update_ui(self):
        self._item_box.update_from_processor(self._processor)

    def to_default(self):
        self._item_box.to_default()


"""
调试入口已移除；如需单控件调试请使用 tests/ 下独立脚本。
"""