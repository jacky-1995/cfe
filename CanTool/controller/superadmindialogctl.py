import sys
from PySide6.QtWidgets import QApplication, QDialog
from view.Ui_admindialog import *
from handler import confighandler as cfg
from controller import resultdialogctl


class SuperAdminDialog(QDialog, Ui_AdminDialog):

    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.pushButton.clicked.connect(self._on_apply)

    def showEvent(self, event):
        super(QDialog, self).showEvent(event)
        self.setFixedSize(self.width(), self.height())

    def _on_apply(self):
        if self.lineEditPw.text() == cfg.SUPER_ADMIN_PW:
            self.accept()
        else:
            resultdialogctl.show(
                False,
                QCoreApplication.translate(
                    "object", u"Wrong password, please try again.", None))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = SuperAdminDialog()
    gui.show()
    sys.exit(app.exec())