import logging
import sys
from PySide6.QtWidgets import QApplication, QDialog
from PySide6.QtCore import Signal
from view.Ui_settingdialog import *
from controller import itemgroupboxctl, resultdialogctl
import threading


class ASettingDialog(QDialog, Ui_SettingDialog):
    _over_signal = Signal(tuple)
    _ui_signal = Signal()

    def __init__(self, processor):
        super().__init__()
        self._processor = processor
        self._item_box: itemgroupboxctl.ItemGroupBox = None
        self._close_after_setting = False
        self._is_running = False

    def setup_ui(self):
        self.setupUi(self)
        self.pushButtonApply.clicked.connect(self.on_apply_click)
        self.pushButtonOk.clicked.connect(self.on_ok_click)
        self.pushButtonRefresh.clicked.connect(self.on_refresh_click)
        self._over_signal.connect(self.on_setting_over)
        self._ui_signal.connect(self.update_ui)

    def closeEvent(self, event):
        if self._is_running:
            event.ignore()
            resultdialogctl.show(False,
                                 message=QCoreApplication.translate(
                                     "object",
                                     u"Please wait for the setup to finish.",
                                     None))
        else:
            super().closeEvent(event)

    def update_ui(self):
        try:
            for id in self._item_box.id_list:
                self._item_box.update_ui(id, self._processor.pdu_get(id))
        except Exception as e:
            logging.exception(e)

    def on_refresh_click(self):
        self._start(self.refresh)

    def on_apply_click(self):
        self._start(self.run)

    def on_ok_click(self):
        self._close_after_setting = True
        self.on_apply_click()

    def on_setting_over(self, args: tuple):
        self._is_running = False
        if len(args) == 2:
            resultdialogctl.show(args[0], message=args[1])
        else:
            resultdialogctl.show(args[0])
        self.setDisabled(False)
        if self._close_after_setting:
            self.close()

    def run(self):
        result = True
        self._processor.stop_poll = True
        set_dic = {}
        error_info = []
        try:
            # set
            for key, value in self._item_box.get_values(no_dis=True).items():
                pdu_val = self._processor.pdu_get(key)
                if value != pdu_val:
                    logging.debug("set {} : [new] {} , [old] {}".format(
                        key, value, pdu_val))
                    if pdu_val == None:
                        result = False
                        error_info.append(self._item_box.get_label(key))
                    else:
                        set_dic[key] = value
                        try:
                            self._processor.pdu_set(key, value)
                        except Exception as e:
                            logging.exception(e)
            # check
            self._processor.pdu_set_check(set_dic.keys())
            for key, value in set_dic.items():
                pdu_val = self._processor.pdu_get(key)
                if value != pdu_val:
                    error_info.append(self._item_box.get_label(key))
                    result = False
        except Exception as e:
            logging.exception(e)
            result = False
        self._processor.stop_poll = False
        if not result:
            # update ui
            self._ui_signal.emit()
            error_info = QCoreApplication.translate(
                "object", u'Failed items: ', None) + ', '.join(error_info)
        else:
            error_info = None
        self._over_signal.emit((result, error_info))

    def refresh(self):
        self._processor.stop_poll = True
        self._processor.pdu_set_check(self._item_box.id_list)
        self._ui_signal.emit()
        self._processor.stop_poll = False
        self._is_running = False
        self.setDisabled(False)

    def _start(self, func: callable):
        if self._processor.is_running:
            self.setDisabled(True)
            self._is_running = True
            threading.Thread(target=func, daemon=True,
                             name='setting-dialog').start()
        else:
            self._over_signal.emit(
                (False,
                 QCoreApplication.translate(
                     "object", resultdialogctl.FALSE_TIP_START_FIRST, None)))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = ASettingDialog(processor=None)
    gui.show()
    sys.exit(app.exec())
