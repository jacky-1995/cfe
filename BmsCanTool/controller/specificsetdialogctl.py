import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QCoreApplication
from controller import asettingdialogctl, itemgroupboxctl


class SpecificSetDialog(asettingdialogctl.ASettingDialog):

    def __init__(self, processor):
        super().__init__(processor)
        self.setup_ui()
        self.on_refresh_click()

    def setup_ui(self):
        super().setup_ui()
        self.setWindowTitle(
            QCoreApplication.translate("object", u"Specific Setting", None))
        info_list = self._processor.get_specific_setting_info()
        self._item_box = itemgroupboxctl.ItemGroupBox(info_list, columns=3)
        self.verticalLayout.insertWidget(0, self._item_box)
        self.update_ui()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = SpecificSetDialog(None)
    gui.show()
    sys.exit(app.exec())