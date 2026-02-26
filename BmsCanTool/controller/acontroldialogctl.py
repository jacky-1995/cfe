import logging
import sys
from PySide6.QtWidgets import QApplication, QDialog
from PySide6.QtCore import Signal
from controller import itemgroupboxctl, resultdialogctl
from view.Ui_vlayoutdialog import *
import threading
import time


class AControlDialog(QDialog, Ui_VLayoutDialog):
    _error_signal = Signal(tuple)
    _ui_signal = Signal()

    def __init__(self, processor):
        super().__init__()
        self._is_running = True
        self._processor = processor
        self._item_box: itemgroupboxctl.ItemGroupBox = None
        self._thread = threading.Thread(target=self.run,
                                        daemon=True,
                                        name='control-dialog')
        self.setup_ui()
        self._thread.start()

    def setup_ui(self):
        self.setupUi(self)
        self._error_signal.connect(self._on_error)
        self._ui_signal.connect(self.update_ui)

    def update_ui(self):
        try:
            for id in self._item_box.id_list:
                self._item_box.update_ui(id, self._processor.pdu_get(id))
        except Exception as e:
            logging.exception(e)

    def closeEvent(self, event):
        self._is_running = False
        while self._thread.is_alive():
            QCoreApplication.processEvents()
            time.sleep(0.1)

    def run(self):
        self.refresh()
        while self._is_running:
            if self._item_box.button_events:
                if self._processor.is_running:
                    self._processor.stop_poll = True
                    try:
                        result = True
                        for key, value in self._item_box.button_events.items():
                            logging.debug("Control {} : {}".format(key, value))
                            if not isinstance(value, tuple):
                                value = (value, )
                            if not self._processor.pdu_set(key, *value):
                                result = False
                    except Exception as e:
                        logging.exception(e)
                        result = False
                    self._processor.stop_poll = False
                    self._error_signal.emit((result, ))
                else:
                    self._error_signal.emit(
                        (False,
                         QCoreApplication.translate(
                             "object", resultdialogctl.FALSE_TIP_START_FIRST,
                             None)))
                self._item_box.button_events = None
            time.sleep(0.1)

    def _on_error(self, args):
        if len(args) == 2:
            resultdialogctl.show(args[0], message=args[1])
        else:
            resultdialogctl.show(args[0])

    def refresh(self):
        self.setDisabled(True)
        self._processor.stop_poll = True
        self._processor.pdu_set_check(self._item_box.id_list)
        self._ui_signal.emit()
        self._processor.stop_poll = False
        self.setDisabled(False)


if __name__ == "__main__":
    pass
