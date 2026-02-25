import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QCoreApplication
from controller import acontroldialogctl, itemgroupboxctl,acalibrationdialogctl


class CalibrationDialog(acontroldialogctl.AControlDialog):

    def __init__(self, processor):
        super().__init__(processor)

    def setup_ui(self):
        super().setup_ui()
        self.setWindowTitle(
            QCoreApplication.translate("object", u"Calibration", None))
        info_list = self._processor.get_calibration_info()
        self._item_box = itemgroupboxctl.ItemGroupBox(info_list, columns=2)
        self.verticalLayout.insertWidget(0, self._item_box)


class OneCalibrationDialog(acalibrationdialogctl.ACalibrationDialog):

    def __init__(self, processor):
        super().__init__(processor)

    def setup_ui(self):
        super().setup_ui()
        self.setWindowTitle(
            QCoreApplication.translate("object", u"Calibration", None))
        info_list = self._processor.get_calibration_info()
        self._item_box = itemgroupboxctl.ItemGroupBox(info_list, columns=2)
        self.verticalLayout.insertWidget(0, self._item_box)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = CalibrationDialog(None)
    gui.show()
    sys.exit(app.exec())