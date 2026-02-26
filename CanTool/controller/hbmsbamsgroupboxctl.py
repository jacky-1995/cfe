import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Signal
from view.Ui_scrollgroupbox import *
from controller import itemgroupboxctl


class HBmsBamsGroupBox(QGroupBox, Ui_ScrollGroupBox):

    _ui_signal = Signal()

    def __init__(self, processor):
        super().__init__()
        self._processor = processor
        self._item_box_list = []
        self._index = 0
        self._is_need_setup_ui = False
        self.setup_ui()

    def setup_ui(self):
        self.setupUi(self)
        self._ui_signal.connect(self.update_ui)
        self.scrollArea.setStyleSheet('QScrollArea{border:none}')
        self.verticalLayout.setContentsMargins(0, 0, 0, 0)
        self.verticalLayout_2.setContentsMargins(0, 0, 0, 0)
        self._setup_itembox()
        self.retranslate_ui()

    def retranslate_ui(self):
        self.retranslateUi(self)

    def update_ui(self):
        if self._is_need_setup_ui:
            self._is_need_setup_ui = False
            self._setup_itembox()
        else:
            for id in self._item_box_list[self._index].id_list:
                self._item_box_list[self._index].update_ui(
                    id, self._processor.pdu_get(id))

    def to_default(self):
        for item_box in self._item_box_list:
            item_box.to_default()

    def poll_and_update_ui(self):
        if self._processor.poll_hbms_cfg():
            if self._processor.get_hbms_bams_count() != len(
                    self._item_box_list):
                self._is_need_setup_ui = True
                self._ui_signal.emit()
            for i in range(len(self._item_box_list)):
                if not self._processor.stop_poll:
                    if self._processor.poll_hbms_bams(i):
                        self._index = i
                        self._ui_signal.emit()
                else:
                    break

    def _setup_itembox(self):
        # clear
        for widget in self._item_box_list:
            self.verticalLayout_2.removeWidget(widget)
            widget.setParent(None)
            widget.setVisible(False)
        self._item_box_list.clear()
        # setup
        for i in range(self._processor.get_hbms_bams_count()):
            self._item_box_list.append(
                itemgroupboxctl.ItemGroupBox(
                    self._processor.get_hbms_bams_info(), columns=1))
            self._item_box_list[i].set_frame(True, 'BAMS{}'.format(i + 1))
            self.verticalLayout_2.addWidget(self._item_box_list[i])


if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = HBmsBamsGroupBox(None)
    gui.show()
    sys.exit(app.exec())
