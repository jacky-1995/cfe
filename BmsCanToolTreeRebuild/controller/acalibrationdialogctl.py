import logging
import sys
from PySide6.QtWidgets import QApplication, QDialog
from PySide6.QtCore import Signal
from view.Ui_calibrationdialog import *
from controller import itemgroupboxctl, resultdialogctl
import threading
import time
from protocol.onephaseprotocol import PDUID
from handler import confighandler as cfg


class ACalibrationDialog(QDialog, Ui_OneCalibrationDialog):
    _error_signal = Signal(tuple)
    _over_signal = Signal(tuple)
    _ui_signal = Signal()

    def __init__(self, processor):
        super().__init__()
        self._processor = processor
        self.id_dict = {PDUID.PARM_PVV_1_Adj_KEE_4097:PDUID.REAL_BASE_PV1_VOL_1,
                        PDUID.PARM_PVV_2_Adj_KEE_4098:PDUID.REAL_BASE_PV2_VOL_2,
                        PDUID.PARM_PV1_Curr_Adj_KEE_4104:PDUID.REAL_BASE_PV1_CURR_8,
                        PDUID.PARM_PV2_Curr_Adj_KEE_4105:PDUID.REAL_BASE_PV2_CURR_9,
                        PDUID.PARM_Bus_P_Adj_KEE_4099:PDUID.REAL_BASE_BUS_VOL_P_3,
                        PDUID.PARM_GridV_R_Adj_KEE_4101:PDUID.REAL_BASE_GRID_VOL_5,
                        PDUID.PARM_RCurr_Adj_KEE_4106:PDUID.REAL_BASE_GRID_EXPORT_CURR_10,
                        PDUID.PARM_INVP_DaJ_KEE_4120:PDUID.REAL_BASE_INV_OP_W_24,
                        PDUID.PARM_Bat_V_Adj_KEE_4146:PDUID.REAL_BASE_BAT_VOL_50,
                        PDUID.PARM_PV3_Volt_Adj_KEE_4121:PDUID.REAL_BASE_PV3_VOL_420,
                        PDUID.PARM_PV3_Curr_Adj_KEE_4122:PDUID.REAL_BASE_PV3_CURR_421,
                        PDUID.PARM_PV4_Volt_Adj_KEE_4123:PDUID.REAL_BASE_PV4_VOL_423,
                        PDUID.PARM_PV4_Curr_Adj_KEE_4124:PDUID.REAL_BASE_PV4_CURR_424,
                        PDUID.PARM_PV5_Volt_Adj_KEE_4125:PDUID.REAL_BASE_PV5_VOL_426,
                        PDUID.PARM_PV5_Curr_Adj_KEE_4126:PDUID.REAL_BASE_PV5_CURR_427,
                        PDUID.PARM_PV6_Volt_Adj_KEE_4127:PDUID.REAL_BASE_PV6_VOL_429,
                        PDUID.PARM_PV6_Curr_Adj_KEE_4128:PDUID.REAL_BASE_PV6_CURR_430,
                        }
        self._item_box: itemgroupboxctl.ItemGroupBox = None
        self._close_after_setting = False
        self._is_running = False
        self._thread_running = True
        self._close = False
        self._thread = threading.Thread(target=self.apply_func,
                                        daemon=True,
                                        name='calibration-dialog')
        self.setup_ui()
        self._thread.start()

    def setup_ui(self):
        self.setupUi(self)
        self.pushButtonRestore.clicked.connect(self.on_restore_click)
        self._over_signal.connect(self.on_setting_over)
        self._error_signal.connect(self._on_error)

    def closeEvent(self, event):
        self._thread_running = False
        if self._is_running:
            if cfg.get_device_name() == "AIO":
                self._close = True
            else:
                event.ignore()
                resultdialogctl.show(False,
                                    message=QCoreApplication.translate(
                                        "object",
                                        u"Please wait for the setup to finish.",
                                        None))
        else:
            super().closeEvent(event)

    def on_restore_click(self):
        self._start(self.run)

    def on_setting_over(self, args: tuple):
        self._is_running = False
        if len(args) == 2:
            resultdialogctl.show(args[0], message=args[1])
        else:
            resultdialogctl.show(args[0])
        self.setDisabled(False)
        if self._close_after_setting:
            self.close()

    def apply_func(self):
        while self._thread_running:
            if self._item_box.button_events:
                if self._processor.is_running:
                    self._processor.stop_poll = True
                    try:
                        result = True
                        for key, value in self._item_box.button_events.items():
                            original_value = self._processor.pdu_get(self.id_dict[key])
                            value = int(value/original_value*1024)
                            logging.debug("Calibration {} : {}".format(key, value))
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


    def run(self):
        result = True
        self._processor.stop_poll = True
        set_dic = {}
        error_info = []
        try:
            # set
            for key, value in self._item_box.get_values(no_dis=True).items():
                if self._close == False:
                    set_dic[key] = 1024
                    try:
                        self._processor.pdu_set(key, 1024)
                    except Exception as e:
                        logging.exception(e)
                else:
                    break
            # check
            self._processor.pdu_set(PDUID.POLL_PARM_4097_4139)
            self._processor.pdu_set(PDUID.POLL_PARM_4140_4146)
            self._processor.pdu_set_check(set_dic.keys())
            for key, value in set_dic.items():
                pdu_val = self._processor.pdu_get(key)
                if 1024 != pdu_val:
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

    def _on_error(self, args):
        if len(args) == 2:
            resultdialogctl.show(args[0], message=args[1])
        else:
            resultdialogctl.show(args[0])

    def _start(self, func: callable):
        if self._processor.is_running:
            self.setDisabled(True)
            self._is_running = True
            threading.Thread(target=func, daemon=True,
                             name='calibration-dialog').start()
        else:
            self._over_signal.emit(
                (False,
                 QCoreApplication.translate(
                     "object", resultdialogctl.FALSE_TIP_START_FIRST, None)))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = ACalibrationDialog(processor=None)
    gui.show()
    sys.exit(app.exec())
