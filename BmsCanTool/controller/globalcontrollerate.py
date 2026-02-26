import sys
from handler import confighandlerate as cfg
from controller import mainwindowctlate
from PySide6.QtWidgets import QApplication, QStyleFactory
from PySide6.QtCore import QCoreApplication, Qt
from util import log


def run():
    QCoreApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
    QCoreApplication.setAttribute(Qt.AA_UseHighDpiPixmaps)
    app = QApplication(sys.argv)
    QApplication.setStyle(QStyleFactory.create('Fusion'))
    while True:
        cfg.init()
        font = app.font()
        # font.setFamily('Segoe UI')
        font.setPointSize(cfg.get_font_size())
        app.setFont(font)
        log.init(cfg)
        if cfg.get_device_name() == cfg.DEVICE_3_3:
            gui = mainwindowctlate.MainWindow()
        else:
            sys.exit(-1)
        gui.show()
        app.exec()
