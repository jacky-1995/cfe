import sys
from PySide6.QtWidgets import QApplication, QGroupBox
from view.Ui_devicegroupbox import *
from handler import confighandler as cfg


class DeviceGroupBox(QGroupBox, Ui_DeviceGroupBox):

    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.comboBoxAddr.addItems(
            ["0x{:02X}".format(i) for i in range(1, 248)])
        self.comboBoxAddr.setCurrentText("0x{:02X}".format(
            cfg.get_device_id()))
        self.comboBoxAddr.currentIndexChanged.connect(self._on_addr_changed)
        self.spinBoxInterval.setMinimum(1000)
        self.spinBoxInterval.setMaximum(10000)
        self.spinBoxInterval.setValue(cfg.get_cmd_min_ms())
        self.spinBoxInterval.valueChanged.connect(self._on_interval_changed)

    def _on_addr_changed(self):
        cfg.set_device_id(int(self.comboBoxAddr.currentText(), 16))

    def _on_interval_changed(self):
        cfg.set_cmd_min_ms(self.spinBoxInterval.value())


if __name__ == "__main__":
    cfg.init()
    app = QApplication(sys.argv)
    gui = DeviceGroupBox()
    gui.show()
    sys.exit(app.exec())
