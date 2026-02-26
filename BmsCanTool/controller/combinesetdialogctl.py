import logging
import sys
from PySide6.QtWidgets import QApplication, QDialog, QSpinBox, QDoubleSpinBox
from PySide6.QtCore import Signal
from view.Ui_combinesetdialog import *
from controller import resultdialogctl
import threading
from handler import confighandler as cfg


class CombineSetDialog(QDialog, Ui_CombineSetDialog):
    _over_signal = Signal(tuple)
    _ui_signal = Signal()

    def __init__(self, processor):
        super().__init__()
        self._processor = processor
        self._close_after_setting = False
        self._is_running = False
        self.setup_ui()

    def setup_ui(self):
        self.setupUi(self)
        if cfg.get_device_name() == cfg.DEVICE_PCS:
            self.label_5.setVisible(False)
            self.pushButtonBackflow.setVisible(False)
            self.comboBoxBackFlow.setVisible(False)
            self.comboBoxModel.addItems([
                self._processor.MODEL_DIC[i]
                for i in list(self._processor.MODEL_DIC.keys())[-2:]
            ])   
        elif cfg.get_device_name() == cfg.DEVICE_3_3:
            self.comboBoxModel.addItems([
                self._processor.MODEL_DIC[i]
                for i in list(self._processor.MODEL_DIC.keys())[0:6]
            ])
        self.comboBoxCertificate.addItems([
            self._processor.CERTIFICATE_DIC[i]
            for i in self._processor.CERTIFICATE_DIC.keys()
        ])
        on_off = ["Off", "On"]
        self.comboBoxIso.addItems(on_off)
        self.comboBoxGfci.addItems(on_off)
        self.comboBoxBackFlow.addItems(on_off)
        self.comboBoxCustomer.addItems(on_off)
        self.comboBoxOption.addItems([
            "Cap Reactive Power Percent", "Indu Reactive Power Percent",
            "Indu PF Set", "Cap PF Set", "PF=1"
        ])
        self.spinbox = QSpinBox()
        self.double_spinbox = QDoubleSpinBox()
        self._select(0)
        self.comboBoxOption.currentIndexChanged.connect(
            lambda: self._select(self.comboBoxOption.currentIndex()))
        self.pushButtonModel.clicked.connect(
            lambda: self._start(self._set_module))
        self.pushButtonCert.clicked.connect(
            lambda: self._start(self._set_module))
        self.pushButtonIso.clicked.connect(
            lambda: self._start(self._set_iso_flag))
        self.pushButtonGfci.clicked.connect(
            lambda: self._start(self._set_gfci_flag))
        self.pushButtonBackflow.clicked.connect(
            lambda: self._start(self._set_backflow_flag))
        self.pushButtonCustomer.clicked.connect(
            lambda: self._start(self._set_customer_flag))
        self.pushButtonOption.clicked.connect(
            lambda: self._start(self._set_option))
        self.pushButtonRefresh.clicked.connect(
            lambda: self._start(self._refresh))
        self._over_signal.connect(self.on_setting_over)
        self._ui_signal.connect(self.update_ui)
        self._start(self._refresh)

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
            if cfg.get_device_name() == cfg.DEVICE_PCS:
                self.comboBoxModel.setCurrentIndex(self._processor.get_model()-6)
            elif cfg.get_device_name() == cfg.DEVICE_3_3:
                self.comboBoxModel.setCurrentIndex(self._processor.get_model())
            self.comboBoxCertificate.setCurrentIndex(
                self._processor.get_certification())
            self.comboBoxIso.setCurrentIndex(self._processor.get_iso_flag())
            self.comboBoxGfci.setCurrentIndex(self._processor.get_gfci_flag())
            self.comboBoxBackFlow.setCurrentIndex(
                self._processor.get_backflow_flag())
            self.comboBoxCustomer.setCurrentIndex(
                self._processor.get_customer_flag())
        except Exception as e:
            logging.exception(e)

    def on_setting_over(self, args: tuple):
        self._is_running = False
        if len(args) == 2:
            resultdialogctl.show(args[0], message=args[1])
        else:
            resultdialogctl.show(args[0])
        self.setDisabled(False)
        if self._close_after_setting:
            self.close()
    
    # def _set_model(self):
    #     result = False
    #     self._processor.stop_poll = True
    #     try:
    #         if cfg.get_device_name() == cfg.DEVICE_PCS:
    #             if self._processor.set_model(self.comboBoxModel.currentIndex()+6):
    #                 result = True
    #         elif cfg.get_device_name() == cfg.DEVICE_3_3:
    #             if self._processor.set_model(self.comboBoxModel.currentIndex()):
    #                 result = True
    #     except Exception as e:
    #         logging.exception(e)
    #     self._processor.stop_poll = False
    #     if not result:
    #         # update ui
    #         self._ui_signal.emit()
    #     self._over_signal.emit((result, ))

    # def _set_certification(self):
    #     result = False
    #     self._processor.stop_poll = True
    #     try:
    #         if cfg.get_device_name() == cfg.DEVICE_PCS:
    #             if self._processor.set_certification(self.comboBoxCertificate.currentIndex()):
    #                 result = True
    #         elif cfg.get_device_name() == cfg.DEVICE_3_3:
    #             if self._processor.set_certification(self.comboBoxCertificate.currentIndex()):
    #                 result = True
    #     except Exception as e:
    #         logging.exception(e)
    #     self._processor.stop_poll = False
    #     if not result:
    #         # update ui
    #         self._ui_signal.emit()
    #     self._over_signal.emit((result, ))

    def _set_module(self):
        result = False
        self._processor.stop_poll = True
        try:
            if cfg.get_device_name() == cfg.DEVICE_PCS:
                if self._processor.set_model(self.comboBoxModel.currentIndex()+6):
                    if self._processor.set_certification(
                            self.comboBoxCertificate.currentIndex()):
                        result = True
            elif cfg.get_device_name() == cfg.DEVICE_3_3:
                if self._processor.set_model(self.comboBoxModel.currentIndex()):
                    if self._processor.set_certification(
                            self.comboBoxCertificate.currentIndex()):
                        result = True
        except Exception as e:
            logging.exception(e)
        self._processor.stop_poll = False
        if not result:
            # update ui
            self._ui_signal.emit()
        self._over_signal.emit((result, ))

    def _set_iso_flag(self):
        result = False
        self._processor.stop_poll = True
        try:
            if self._processor.set_iso_flag(self.comboBoxIso.currentIndex()):
                result = True
        except Exception as e:
            logging.exception(e)
        self._processor.stop_poll = False
        if not result:
            # update ui
            self._ui_signal.emit()
        self._over_signal.emit((result, ))

    def _set_gfci_flag(self):
        result = False
        self._processor.stop_poll = True
        try:
            if self._processor.set_gfci_flag(self.comboBoxGfci.currentIndex()):
                result = True
        except Exception as e:
            logging.exception(e)
        self._processor.stop_poll = False
        if not result:
            # update ui
            self._ui_signal.emit()
        self._over_signal.emit((result, ))

    def _set_backflow_flag(self):
        result = False
        self._processor.stop_poll = True
        try:
            if self._processor.set_backflow_flag(
                    self.comboBoxBackFlow.currentIndex()):
                result = True
        except Exception as e:
            logging.exception(e)
        self._processor.stop_poll = False
        if not result:
            # update ui
            self._ui_signal.emit()
        self._over_signal.emit((result, ))

    def _set_customer_flag(self):
        result = False
        self._processor.stop_poll = True
        try:
            if self._processor.set_customer_flag(
                    self.comboBoxCustomer.currentIndex()):
                result = True
        except Exception as e:
            logging.exception(e)
        self._processor.stop_poll = False
        if not result:
            # update ui
            self._ui_signal.emit()
        self._over_signal.emit((result, ))

    def _set_option(self):
        result = False
        self._processor.stop_poll = True
        try:
            index = self.comboBoxOption.currentIndex()
            if index == 0:
                result = self._processor.set_indu_percent(self.spinbox.value())
            elif index == 1:
                result = self._processor.set_cap_percent(self.spinbox.value())
            elif index == 2:
                result = self._processor.set_indu_pf(
                    self.double_spinbox.value())
            elif index == 3:
                result = self._processor.set_cap_pf(
                    self.double_spinbox.value())
            else:
                result = self._processor.set_pf_1()
        except Exception as e:
            logging.exception(e)
        self._processor.stop_poll = False
        if not result:
            # update ui
            self._ui_signal.emit()
        self._over_signal.emit((result, ))

    def _refresh(self):
        self._processor.poll_module()
        self._ui_signal.emit()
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

    def _show_spinbox(self, value: bool or None):
        if value == None:
            self.spinbox.setVisible(False)
            self.double_spinbox.setVisible(False)
            self.gridLayout.removeWidget(self.spinbox)
            self.gridLayout.removeWidget(self.double_spinbox)
            self.spinbox.setParent(None)
            self.double_spinbox.setParent(None)
        elif value:
            self.double_spinbox.setVisible(False)
            self.gridLayout.removeWidget(self.double_spinbox)
            self.double_spinbox.setParent(None)
            self.gridLayout.addWidget(self.spinbox, 8, 1)
            self.spinbox.setVisible(True)
        else:
            self.spinbox.setVisible(False)
            self.gridLayout.removeWidget(self.spinbox)
            self.spinbox.setParent(None)
            self.gridLayout.addWidget(self.double_spinbox, 8, 1)
            self.double_spinbox.setVisible(True)

    def _select(self, index):
        if index == 0 or index == 1:
            self.spinbox.setMinimum(0)
            self.spinbox.setMaximum(60)
            self._show_spinbox(True)
        elif index == 2 or index == 3:
            self.double_spinbox.setMinimum(0.8)
            self.double_spinbox.setMaximum(1.0)
            self.double_spinbox.setSingleStep(0.1)
            self.double_spinbox.setDecimals(1)
            self._show_spinbox(False)
        else:
            self._show_spinbox(None)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = CombineSetDialog(processor=None)
    gui.show()
    sys.exit(app.exec())
