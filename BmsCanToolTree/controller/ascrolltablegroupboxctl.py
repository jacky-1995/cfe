import sys
from PySide6.QtWidgets import QGroupBox
from PySide6.QtCore import Signal
from view.Ui_scrollgroupbox import *

class AScrollTableGroupBox(QGroupBox, Ui_ScrollGroupBox):
    _ui_signal = Signal()

    def __init__(self, processor):
        super().__init__()
        self._processor = processor
        # 修复：赋值为None（原代码直接赋值类，错误）
        self._table_box = None
        self.setup_ui()

    def setup_ui(self):
        self.setupUi(self)
        self.scrollArea.setStyleSheet('QScrollArea{border:none}')
        self.verticalLayout.setContentsMargins(0, 0, 0, 0)
        self.verticalLayout_2.setContentsMargins(0, 0, 0, 0)

    def retranslate_ui(self):
        pass


    # 修复：删除多余的 _table_box 参数（用实例自身的 self._table_box 即可）
    def update_ui(self):
        # refresh the table from latest processor snapshot
        # info = self._processor.get_summarized_information_table_data(self.device_name)
        # self._table_box.update_data(info.rows)

        """父类基础更新方法，子类可重写并自定义参数"""
        # 安全判断：避免未初始化时报错
        if self._table_box and hasattr(self._table_box, '_items_list'):
            for _item in self._table_box._items_list:
                # _items.update_data
                # self._table_box.update_data([])
                id = _item._id
                print(id,self._processor.pdu_get(id))