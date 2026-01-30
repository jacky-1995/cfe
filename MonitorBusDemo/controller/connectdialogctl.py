import sys
from PySide6.QtWidgets import QApplication, QDialog
from view.Ui_connectdialog import *
from controller import resultdialogctl,serialgroupboxctl,devicegroupboxctl
from handler import confighandler as cfg


class ConnectDialog(QDialog, Ui_ConnectDialog):

    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.verticalLayout.insertWidget(0,devicegroupboxctl.DeviceGroupBox())
        self.verticalLayout.insertWidget(1,serialgroupboxctl.SerialBox())
        self.pushButtonApply.clicked.connect(self._on_apply_click)


    def _on_apply_click(self):
        if cfg.save():
            self.close()
        else:
            resultdialogctl.show(False)


if __name__ == "__main__":
    cfg.init()
    app = QApplication(sys.argv)
    gui = ConnectDialog()
    gui.show()
    sys.exit(app.exec())
