import sys
from PySide6.QtWidgets import QApplication, QLabel
from PySide6.QtCore import QTimer
from view.Ui_vlayoutdialog import *
from controller import alarmgroupboxctl
from handler import confighandler as cfg


class AlarmDialog(QDialog, Ui_VLayoutDialog):
    def __init__(self, processor):
        super().__init__()
        self._processor = processor
        self._alarm_box = None
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._on_timeout)
        self._timer.start(cfg.get_ui_refrash_ms())
        self.setup_ui()

    def setup_ui(self):
        self.setupUi(self)
        self.resize(500, 300)
        self._alarm_box = alarmgroupboxctl.AlarmGroupbox(self._processor)
        self._alarm_box.setTitle('')
        self._alarm_box.setStyleSheet('QGroupBox{border:none}')
        self.verticalLayout.addWidget(self._alarm_box)
        self.retranslate_ui()

    def retranslate_ui(self):
        self.retranslateUi(self)
        self.setWindowTitle(QCoreApplication.translate("object", u"Alarm", None))

    def _on_timeout(self):
        self._alarm_box.update_ui()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = AlarmDialog(QLabel('alarm'))
    gui.show()
    sys.exit(app.exec())
