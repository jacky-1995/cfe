import sys
import time
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Signal
from processor import onephaseprocessor
from view.Ui_chipdebugdialog import *
from controller import resultdialogctl
import threading
from util import trans
from handler import confighandler as cfg
import struct


class ChipDebugDialog(QDialog, Ui_ChipDebugDialog):
    _error_signal = Signal(tuple)
    _ui_signal = Signal()
    _chip_value_signal = Signal(int)

    def __init__(self, processor: onephaseprocessor.Processor):
        super().__init__()
        self._processor = processor
        self._is_running = False
        self._thread = None
        self._chip_value = None
        self.setup_ui()

    def setup_ui(self):
        self.setupUi(self)
        self.comboBoxChip.addItems(['DSP', 'ARM'])
        self.pushButtonChip.clicked.connect(
            lambda: self._start(self._set_chip_select))
        self.pushButtonAddr.clicked.connect(
            lambda: self._start(self._set_chip_addr))
        self.checkBoxUnsigned.stateChanged.connect(self._on_check_changed)
        self.pushButton06.clicked.connect(
            lambda: self._start(self._set_06_cmd))
        self._error_signal.connect(self._on_error)
        self._ui_signal.connect(self.update_ui)
        self._chip_value_signal.connect(self._update_chip_value)

    def retranslate_ui(self):
        self.retranslateUi(self)

    def closeEvent(self, event):
        if self._is_running:
            event.ignore()
            resultdialogctl.show(False,
                                 message=resultdialogctl.FALSE_TIP_STOP_FIRST)
        else:
            super().closeEvent(event)

    def update_ui(self):
        self._set_running_status(False)

    def _update_chip_value(self, val: int):
        self.spinBoxChipValue.setValue(val)

    def _set_chip_select(self):
        result = self._processor.set_chip_select(
            self.comboBoxChip.currentIndex())
        self._error_signal.emit((result, ))
        self._ui_signal.emit()

    def _set_chip_addr(self):
        if self._processor.set_chip_addr(self.spinBoxAddr.value()):
            while True:
                value = self._processor.get_chip_value()
                if value != None:
                    if self.checkBoxUnsigned.isChecked():
                        value = trans.s16_to_u16(value)
                    self._chip_value_signal.emit(value)
                else:
                    self._error_signal.emit((False, ))
                    break
                if not self.checkBoxContinuous.isChecked():
                    self._error_signal.emit((True, ))
                    break
                time.sleep(0.1)
        else:
            self._error_signal.emit((False, ))
        self._ui_signal.emit()

    def _set_06_cmd(self):
        format_cmd = self._processor.get_formated_debug_cmd(*self._get_args())
        if self._processor.exec_debug_cmd(format_cmd):
            self._error_signal.emit((True, ))
        else:
            self._error_signal.emit((False, ))
        self._ui_signal.emit()

    def _set_running_status(self, status: bool, wait: bool = False):
        self._is_running = status
        if wait and not status:
            while self._thread.is_alive():
                QCoreApplication.processEvents()
                time.sleep(0.1)
        self.pushButtonChip.setEnabled(not status)
        self.pushButtonAddr.setEnabled(not status)
        self.pushButton06.setEnabled(not status)

    def _start(self, func: callable):
        if self._processor.is_running:
            self._set_running_status(True)
            self._thread = threading.Thread(target=func,
                                            daemon=True,
                                            name='chip-debug-dialog')
            self._thread.start()
        else:
            self._error_signal.emit(
                (False,
                 QCoreApplication.translate(
                     "object", resultdialogctl.FALSE_TIP_START_FIRST, None)))

    def _on_check_changed(self):
        if self.checkBoxUnsigned.isChecked():
            self.spinBoxChipValue.setValue(
                trans.s16_to_u16(self.spinBoxChipValue.value()))
        else:
            self.spinBoxChipValue.setValue(
                trans.u16_to_s16(self.spinBoxChipValue.value()))

    def _on_error(self, args):
        if len(args) == 2:
            resultdialogctl.show(args[0], message=args[1])
        else:
            resultdialogctl.show(args[0])

    def _get_args(self):
        slave = cfg.get_device_id()
        code = 6
        addr = self.spinBoxNo.value()
        count = 1
        data = self.spinBoxValue.value()
        data = struct.pack('>{}'.format('h' if data < 0x8000 else 'H'), data)
        return (slave, code, addr, count, data)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = ChipDebugDialog()
    gui.show()
    sys.exit(app.exec())
