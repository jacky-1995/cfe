import logging
import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Signal
from processor import onephaseprocessor
from view.Ui_debugdialog import *
from handler import confighandler as cfg, timehandler
from controller import resultdialogctl
import threading
import time


class DebugDialog(QDialog, Ui_DebugDialog):
    _error_signal = Signal(tuple)
    _ui_signal = Signal()

    def __init__(self, processor: onephaseprocessor.Processor):
        super().__init__()
        self._processor = processor
        self._is_running = False
        self._thread = None
        self._data_list = []
        self.setup_ui()

    def setup_ui(self):
        self.setupUi(self)
        # device address
        self.spinBoxDevAddr.setMinimum(1)
        self.spinBoxDevAddr.setMaximum(247)
        self.spinBoxDevAddr.setValue(int(cfg.get_device_id()))
        # register address
        self.spinBoxRegAddr.setMinimum(0)
        self.spinBoxRegAddr.setMaximum(65535)
        # register count
        self.spinBoxRegCount.setMinimum(1)
        self.spinBoxRegCount.setMaximum(124)
        # data
        self.lineEditData.setPlaceholderText("12 ab(0x12ab)")
        # interval
        self.spinBoxInterval.setMinimum(0)
        self.spinBoxInterval.setMaximum(65535)
        self.spinBoxInterval.setValue(int(cfg.get_cmd_min_ms()))
        # send
        self.pushButtonSend.clicked.connect(self._on_send)
        # stop
        self.pushButtonStop.clicked.connect(self._on_stop)
        self.textEditOutput.setAcceptRichText(True)
        self._error_signal.connect(self._on_error)
        self._ui_signal.connect(self.update_ui)
        self.retranslate_ui()

    def retranslate_ui(self):
        self.retranslateUi(self)
        # function code
        self.comboBoxFuncCode.addItem(
            QCoreApplication.translate("object",
                                       u"Read Holding Registers(0x03)", None))
        self.comboBoxFuncCode.addItem(
            QCoreApplication.translate("object",
                                       u"Read Input Registers(0x04)", None))
        self.comboBoxFuncCode.addItem(
            QCoreApplication.translate("object",
                                       u"Write Single Register(0x06)", None))
        self.comboBoxFuncCode.addItem(
            QCoreApplication.translate("object",
                                       u"Write Multiple Registers(0x10)",
                                       None))
        

    def closeEvent(self, event):
        if self._is_running:
            event.ignore()
            resultdialogctl.show(False,
                                 message=resultdialogctl.FALSE_TIP_STOP_FIRST)
        else:
            super().closeEvent(event)

    def update_ui(self):
        for info in self._data_list:
            self.textEditOutput.append(info)
        self._data_list.clear()

    def run(self):
        last_cmd_time = 0
        is_need_sleep = False
        cmd_interval = self.spinBoxInterval.value()
        self._processor.stop_poll = True
        while self._is_running:
            if not last_cmd_time or last_cmd_time + 0.001 * cmd_interval <= time.time(
            ):
                if is_need_sleep:
                    time.sleep(0.1)
                else:
                    is_need_sleep = True
                last_cmd_time = time.time()
                try:
                    format_cmd = self._processor.get_formated_debug_cmd(
                        *self._get_args())
                    if format_cmd:
                        self._data_list.append(self._get_formated_log(format_cmd, is_rx=False))
                        self._ui_signal.emit()
                        result = self._processor.exec_debug_cmd(format_cmd)
                        self._data_list.append(self._get_formated_log(result))
                        self._ui_signal.emit()
                    else:
                        self._error_signal.emit(
                            (False,
                             QCoreApplication.translate(
                                 "object",
                                 u"Data is not in the correct format.", None)))
                        self._set_running_status(False)
                except Exception as e:
                    logging.exception(e)
                    self._error_signal.emit((False,))
                    self._set_running_status(False)
                if not self.checkBoxContinuous.isChecked():
                    self._set_running_status(False)
            else:
                time.sleep(0.1)
                is_need_sleep = False
        self._processor.stop_poll = False

    def _set_running_status(self, status: bool, wait: bool = False):
        self._is_running = status
        if wait and not status:
            while self._thread.is_alive():
                QCoreApplication.processEvents()
                time.sleep(0.1)
        self.groupBoxSet.setEnabled(not status)
        self.pushButtonSend.setEnabled(not status)
        self.pushButtonStop.setEnabled(status)

    def _on_send(self):
        if self._processor.is_running:
            self._set_running_status(True)
            self._thread = threading.Thread(target=self.run,
                                            daemon=True,
                                            name='debug-dialog')
            self._thread.start()
        else:
            self._error_signal.emit(
                (False,
                 QCoreApplication.translate("object",
                                            resultdialogctl.FALSE_TIP_START_FIRST,
                                            None)))

    def _on_stop(self):
        self._set_running_status(False, wait=True)

    def _on_error(self, args):
        if len(args) == 2:
            resultdialogctl.show(args[0], message=args[1])
        else:
            resultdialogctl.show(args[0])

    def _get_args(self):
        slave = self.spinBoxDevAddr.value()
        code = int(self.comboBoxFuncCode.currentText().strip()[-5:-1], 16)
        addr = self.spinBoxRegAddr.value()
        count = self.spinBoxRegCount.value()
        data = self.lineEditData.text()
        try:
            data = bytes.fromhex(data)
        except:
            data = None
        return (slave, code, addr, count, data)

    def _get_formated_log(self, msg: str, is_rx: bool = True):
        head = "[{} {}]:".format(timehandler.get_hhmmssfff(),
                                 "RX" if is_rx else "TX", msg)
        return "{} {}".format(head, msg)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = DebugDialog()
    gui.show()
    sys.exit(app.exec())
