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
        canBaudRatePortsList = list(cancmdhandler.get_baud_rate().keys())
        canIndexList= [str(i) for i in range(0,9)]
        canDeviceModelList= ["BMS_16S_MOS"]
        canDeviceAddressList= [str(i) for i in range(0,32)]
        self.comboBoxCanModel.addItems(ports)
        self.comboBoxCanIndex.addItems(canIndexList)
        self.comboBoxDeviceModel.addItems(canDeviceModelList)
        self.comboBoxDeviceAddress.addItems(canDeviceAddressList)
        self.comboBoxCanBaudRate.addItems(canBaudRatePortsList)

        if cfg.get_can_model() in ports:
            self.comboBoxCanModel.setCurrentText(cfg.get_can_model())
        else:
            self._on_can_model_changed()

        # 补齐 Can Index
        if cfg.get_can_index() in canIndexList:
            self.comboBoxCanIndex.setCurrentText(cfg.get_can_index())
        else:
            self._on_can_index_changed()

            
        # 补齐 Can Device Model
        if cfg.get_can_device_model() in canDeviceModelList:
            self.comboBoxDeviceModel.setCurrentText(cfg.get_can_device_model())
        else:
            self._on_can_device_model_changed()


        # 补齐 Can Device Address
        if cfg.get_can_device_address() in canDeviceAddressList:
            self.comboBoxDeviceAddress.setCurrentText(cfg.get_can_device_address())
        else:
            self._on_can_device_address_changed()

    
        # 补齐 Can Device Address
        if cfg.get_can_baud_rate() in canBaudRatePortsList:
            self.comboBoxCanBaudRate.setCurrentText(cfg.get_can_baud_rate())
        else:
            self._on_can_baud_rate_changed()

        self.comboBoxCanModel.currentIndexChanged.connect(self._on_can_model_changed)
        self.comboBoxCanIndex.currentIndexChanged.connect(self._on_can_index_changed)
        self.comboBoxDeviceAddress.currentIndexChanged.connect(self._on_can_device_address_changed)
        self.comboBoxDeviceModel.currentIndexChanged.connect(self._on_can_device_model_changed)
        self.comboBoxCanBaudRate.currentIndexChanged.connect(self._on_can_baud_rate_changed)
        # self.comboBoxCanBaudRate.setCurrentText(canBaudRatePortsList[1])
        # self.comboBoxBaud.addItems(
        #     ['2400', '4800', '9600', '19200', '38400', '115200'])
        # self.comboBoxBaud.setCurrentText(
        #     str(cfg.get_can_baudrate()))
        # self.comboBoxBaud.setEnabled(False)
        # self.comboBoxDataBits.addItems(['7', '8'])
        # self.comboBoxDataBits.setCurrentText('8')
        # self.comboBoxDataBits.setEnabled(False)
        # self.comboBoxStopBits.setCurrentText('1')
        # self.comboBoxStopBits.setEnabled(False)
        # self.comboBoxParity.addItems(['None', 'Odd', 'Even', 'Space'])
        # self.comboBoxParity.setCurrentText('None')
        # self.comboBoxParity.setEnabled(False)



    def _on_can_model_changed(self):
        cfg.set_can_model(self.comboBoxCanModel.currentText())
        

    def _on_can_index_changed(self):
        cfg.set_can_index(self.comboBoxCanIndex.currentText())

    def _on_can_baud_rate_changed(self):
        cfg.set_can_baud_rate(self.comboBoxCanBaudRate.currentText())

    def _on_can_device_model_changed(self):
        cfg.set_can_device_model(self.comboBoxDeviceModel.currentText())

    def _on_can_device_address_changed(self):
        cfg.set_can_device_address(self.comboBoxDeviceAddress.currentText())



if __name__ == "__main__":
    cfg.init()
    app = QApplication(sys.argv)
    gui = CanBox()
    gui.show()
    sys.exit(app.exec())
