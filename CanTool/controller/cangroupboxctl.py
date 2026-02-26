import sys
from PySide6.QtWidgets import QApplication, QGroupBox
from view.Ui_cangroupbox import *
from handler import cancmdhandler
from handler import confighandler as cfg


class CanBox(QGroupBox, Ui_CanGroupBox):

    def __init__(self):
        super().__init__()
        self.setupUi(self)
        ports = cancmdhandler.get_ports()
        self.comboBoxCanModel.addItems(ports)
        if cfg.get_can_model() in ports:
            self.comboBoxCanModel.setCurrentText(cfg.get_can_model())
        else:
            cfg.set_can_model(self.comboBoxCanModel.currentText())
        self.comboBoxCanModel.currentIndexChanged.connect(self._on_can_model_changed)
        # self.comboBoxBaud.addItems(
        #     ['2400', '4800', '9600', '19200', '38400', '115200'])
        # self.comboBoxBaud.setCurrentText(
        #     str(cfg.get_can_baudrate()))
        # self.comboBoxBaud.setEnabled(False)
        # self.comboBoxDataBits.addItems(['7', '8'])
        # self.comboBoxDataBits.setCurrentText('8')
        # self.comboBoxDataBits.setEnabled(False)
        self.comboBoxCanIndex.addItems([str(i) for i in range(0,9)])
        self.comboBoxDeviceAddress.addItems([str(i) for i in range(0,32)])
        # self.comboBoxStopBits.setCurrentText('1')
        # self.comboBoxStopBits.setEnabled(False)
        # self.comboBoxParity.addItems(['None', 'Odd', 'Even', 'Space'])
        # self.comboBoxParity.setCurrentText('None')
        # self.comboBoxParity.setEnabled(False)

    def _on_can_model_changed(self):
        cfg.set_can_model(self.comboBoxCanModel.currentText())
        
    def _on_port_changed(self):
        pass
        # cfg.set_can_port(self.comboBoxPort.currentText())


if __name__ == "__main__":
    cfg.init()
    app = QApplication(sys.argv)
    gui = CanBox()
    gui.show()
    sys.exit(app.exec())
