import sys
from PySide6.QtWidgets import QApplication,QDialog
from view.Ui_aboutdialog import *
from handler import confighandler as cfg


class AboutDialog(QDialog, Ui_AboutDialog):

    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.labelVersion.setText(cfg.SW_VERSION)
        self.labelBuilt.setText(cfg.SW_BUILT_TIME)

    def showEvent(self, event):
        super(QDialog, self).showEvent(event)
        self.setFixedSize(self.width(), self.height())
        
if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = AboutDialog()
    gui.show()
    sys.exit(app.exec())