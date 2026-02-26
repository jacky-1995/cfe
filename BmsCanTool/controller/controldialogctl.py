import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QCoreApplication
from controller import itemgroupboxctl
from controller.acontroldialogctl import AControlDialog


class ControlDialog(AControlDialog):

    def __init__(self, processor):
        super().__init__(processor)

    def setup_ui(self):
        super().setup_ui()
        self.setWindowTitle(
            QCoreApplication.translate("ControlDialog", u"Control", None))
        info_list = self._processor.get_control_info()
        self._item_box = itemgroupboxctl.ItemGroupBox(info_list)
        self.verticalLayout.insertWidget(0, self._item_box)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = ControlDialog(processor=None)
    gui.show()
    sys.exit(app.exec())
