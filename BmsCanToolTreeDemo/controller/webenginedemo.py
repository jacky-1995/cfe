import sys
from PySide6.QtWidgets import QApplication, QMainWindow
from PySide6.QtWebEngineWidgets import *


class WebEngineDemo(QMainWindow):

    def __init__(self):
        super().__init__()
        self.browser = QWebEngineView()
        url = "https://www.baidu.com"
        # url = "qrc:src/resource/flow.html"
        # url = "file:xxx.html"
        self.browser.load(url)
        self.setCentralWidget(self.browser)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = WebEngineDemo()
    gui.show()
    sys.exit(app.exec())