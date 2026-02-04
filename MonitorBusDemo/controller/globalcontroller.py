import sys
from handler import confighandler as cfg
from controller import mainwindowctl, threephasemainwinctl, pcsmainwinctl, aiomainwinctl, brmainwinctl
from PySide6.QtWidgets import QApplication, QStyleFactory
import qtawesome as qta
from PySide6.QtCore import QCoreApplication, Qt

def show_the_tray_icon():
    # 注册使用自己的图标
    import ctypes
    myappid = 'mycompany.myproduct.subproduct.version' # arbitrary string
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)

def run():
    QCoreApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
    QCoreApplication.setAttribute(Qt.AA_UseHighDpiPixmaps)
    app = QApplication(sys.argv)
    QApplication.setStyle(QStyleFactory.create('Fusion'))
    show_the_tray_icon()
    # register legacy 'fa' prefix (Font Awesome 5 solid) so code using 'fa.xxx' works
    try:
        qta.load_font(
            'fa',
            'fontawesome5-solid-webfont-5.15.4.ttf',
            'fontawesome5-solid-webfont-charmap-5.15.4.json',
        )
    except Exception:
        # ignore font registration errors and let qtawesome fallback raise later
        pass
    while True:
        if cfg.get_device_name() == cfg.DEVICE_1_1:
            gui = mainwindowctl.MainWindow()
        elif cfg.get_device_name() == cfg.DEVICE_3_3:
            gui = threephasemainwinctl.MainWindow()
        elif cfg.get_device_name() == cfg.DEVICE_PCS:
            gui = pcsmainwinctl.MainWindow()
        elif cfg.get_device_name() == cfg.DEVICE_AIO:
            gui = aiomainwinctl.MainWindow()
        elif cfg.get_device_name() == cfg.DEVICE_BR:
            gui = brmainwinctl.MainWindow()
        else:
            sys.exit(-1)
        gui.show()
        app.exec()
