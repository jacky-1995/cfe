import sys
from PySide6.QtWidgets import QApplication
from view.Ui_scrollgroupbox import *
from controller import ascrollitemgroupboxctl, itemgroupboxctl
from handler import confighandler as cfg


class BaseInfoGroupBox(ascrollitemgroupboxctl.AScrollItemGroupBox):

    def __init__(self, processor):
        super().__init__(processor)
        self.setup_ui()

    def setup_ui(self):
        super().setup_ui()
        self.setStyleSheet('QGroupBox{background:transparent}')
        self._item_box = itemgroupboxctl.ItemGroupBox(
            self._processor.get_real_base_info(cfg.get_device_name()), columns=3)
        self._item_box.set_frame(False)
        self.verticalLayout_2.addWidget(self._item_box)
        self.retranslate_ui()

    def retranslate_ui(self):
        super().retranslate_ui()
        self.setTitle(
            QCoreApplication.translate("object",
                                       u"Running Information", None))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = BaseInfoGroupBox(None)
    gui.show()
    sys.exit(app.exec())