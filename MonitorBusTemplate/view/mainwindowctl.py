try:
    from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout
except Exception:
    QWidget = None


class MainWindow:
    def __init__(self):
        if QWidget is None:
            raise RuntimeError('PySide6 not available')
        self.w = QWidget()
        self.w.setWindowTitle('MonitorBusTemplate')
        layout = QVBoxLayout()
        layout.addWidget(QLabel('MonitorBusTemplate - simplified main window'))
        self.w.setLayout(layout)

    def show(self):
        if QWidget is None:
            print('GUI not available')
            return
        self.w.show()
