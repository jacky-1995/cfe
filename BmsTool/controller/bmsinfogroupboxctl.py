import sys
from PySide6.QtWidgets import QApplication
from view.Ui_scrollgroupbox import *
from controller import ascrollitemgroupboxctl, itemgroupboxctl
from handler import confighandler as cfg

class BmsInfoGroupBox(ascrollitemgroupboxctl.AScrollItemGroupBox):

    def __init__(self, processor, salve_id):
        super().__init__(processor)
        self._slave_id = salve_id
        self.setup_ui()

    def setup_ui(self):
        super().setup_ui()
        self.setStyleSheet('QGroupBox{border:none}')
        self._item_box = itemgroupboxctl.ItemGroupBox(
            self._processor.get_bms_info(is_admin=cfg.is_admin_token()), columns=3)
        self._item_box.set_frame(False)
        self.verticalLayout_2.addWidget(self._item_box)
        self.retranslate_ui()

    def retranslate_ui(self):
        super().retranslate_ui()
        self._item_box.retranslate_ui()

    def poll_and_update_ui(self):
        if not self._processor.stop_poll:
            if self._processor.poll_real_bms(self._slave_id):
                self._ui_signal.emit()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = BmsInfoGroupBox(None)
    gui.show()
    sys.exit(app.exec())
