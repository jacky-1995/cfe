import sys
from PySide6.QtWidgets import QApplication
from view.Ui_scrollgroupbox import *
from controller import ascrollitemgroupboxctl, itemgroupboxctl


class HBmsCfgGroupBox(ascrollitemgroupboxctl.AScrollItemGroupBox):

    def __init__(self, processor):
        super().__init__(processor)
        self.setup_ui()

    def setup_ui(self):
        super().setup_ui()
        self.setStyleSheet('QGroupBox{border:none}')
        self._item_box = itemgroupboxctl.ItemGroupBox(
            self._processor.get_hbms_cfg_info(), columns=1)
        self._item_box.set_frame(False)
        self.verticalLayout_2.addWidget(self._item_box)
        self.retranslate_ui()

    def retranslate_ui(self):
        super().retranslate_ui()
        self._item_box.retranslate_ui()

    def poll_and_update_ui(self):
        if not self._processor.stop_poll:
            if self._processor.poll_hbms_cfg():
                self._ui_signal.emit()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = HBmsCfgGroupBox(None)
    gui.show()
    sys.exit(app.exec())
