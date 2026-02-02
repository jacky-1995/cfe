try:
    from PySide6.QtWidgets import QApplication, QLabel
except Exception:
    QApplication = None


def launch():
    if QApplication is None:
        print("[maingui] PySide6 not available, skipping GUI.")
        return
    app = QApplication([])
    w = QLabel("MonitorBusTemplate GUI")
    w.show()
    app.exec()
