import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtWebEngineWidgets import *
from view.Ui_demodialog import *


class DemoDialog(QDialog, Ui_DemoDialog):
    def __init__(self):
        super().__init__()
        self.setupUi(self)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = DemoDialog()
    gui.show()
    sys.exit(app.exec())