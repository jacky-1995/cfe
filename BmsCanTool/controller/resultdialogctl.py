import sys
import qtawesome as qta
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QDialog
from view.Ui_resultdialog import *
from bean import color
from handler import confighandler as cfg

FALSE_TIP_START_FIRST = u"Please start monitoring first."
FALSE_TIP_STOP_FIRST = u"Please stop first."


def show(result: bool, message: str = None, timeout=None):
    if timeout == None:
        timeout = cfg.get_prompt_timeout()
    dialog = ResultDialog(result, message=message, timeout=timeout)
    dialog.exec()


class ResultDialog(QDialog, Ui_ResultDialog):
    '''
        Set timeout = 0 to disable auto close
    '''

    def __init__(self, result: bool, message: str = None, timeout: int = 5):
        super().__init__()
        self.setupUi(self)
        if timeout > 0:
            self._timeout = timeout
            self.setWindowIcon(qta.icon('fa5s.clock'))
            self.setWindowTitle(str(self._timeout))
            self._timer = QTimer(self)
            self._timer.timeout.connect(self._on_timeout)
            self._timer.start(1000)#1s触发一次
        msg_icon = qta.IconWidget()
        msg_icon.setIconSize(QSize(24, 24))
        if result:
            msg_icon.setIcon(
                qta.icon('fa5s.check-circle', color=color.TEXT_SUCCESS))
            self.labelMessage.setText(
                QCoreApplication.translate("object", u"Operation successful!",
                                           None))
        else:
            msg_icon.setIcon(
                qta.icon('fa5s.times-circle', color=color.TEXT_DANGER))
            self.labelMessage.setText(
                QCoreApplication.translate("object", u"Operation failed!",
                                           None))
        if message != None:
            self.labelMessage.setText(message)
        self.horizontalLayoutMessage.insertWidget(0, msg_icon)
        self.pushButtonOk.clicked.connect(self.close)

    def showEvent(self, event):
        super(QDialog, self).showEvent(event)
        self.setFixedSize(self.width(), self.height())

    def set_timout(self, value):
        self._timeout = value

    def _on_timeout(self):
        self._timeout -= 1
        self.setWindowTitle(str(self._timeout))
        if self._timeout <= 0:
            self._timer.stop()
            self.close()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = ResultDialog(True,"OKKK", timeout=0)
    gui.show()
    sys.exit(app.exec())
