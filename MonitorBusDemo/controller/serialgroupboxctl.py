import sys
from PySide6.QtWidgets import QApplication, QGroupBox
from view.Ui_serialgroupbox import *
from handler import serialcmdhandler
from handler import confighandler as cfg


class SerialBox(QGroupBox, Ui_SerialGroupBox):

    def __init__(self):
        super().__init__()
        self.setupUi(self)
        ports = serialcmdhandler.get_ports()
        # add virtual simulator port option
        if "SIM" not in ports:
            ports.insert(0, "SIM")
        self.comboBoxPort.addItems(ports)
        if cfg.get_serial_port() in ports:
            self.comboBoxPort.setCurrentText(cfg.get_serial_port())
        else:
            cfg.set_serial_port(self.comboBoxPort.currentText())
        self.comboBoxPort.currentIndexChanged.connect(self._on_port_changed)
        self.comboBoxBaud.addItems(
            ['2400', '4800', '9600', '19200', '38400', '115200'])
        self.comboBoxBaud.setCurrentText(
            str(cfg.get_serial_baudrate()))
        self.comboBoxBaud.setEnabled(False)
        self.comboBoxDataBits.addItems(['7', '8'])
        self.comboBoxDataBits.setCurrentText('8')
        self.comboBoxDataBits.setEnabled(False)
        self.comboBoxStopBits.addItems(['0', '1', '1.5', '2'])
        self.comboBoxStopBits.setCurrentText('1')
        self.comboBoxStopBits.setEnabled(False)
        self.comboBoxParity.addItems(['None', 'Odd', 'Even', 'Space'])
        self.comboBoxParity.setCurrentText('None')
        self.comboBoxParity.setEnabled(False)

    def _on_port_changed(self):
        cfg.set_serial_port(self.comboBoxPort.currentText())


if __name__ == "__main__":
    cfg.init()
    app = QApplication(sys.argv)
    gui = SerialBox()
    gui.show()
    sys.exit(app.exec())
