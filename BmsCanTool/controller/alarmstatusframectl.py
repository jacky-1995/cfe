import sys
from PySide6.QtWidgets import QApplication, QFrame, QHBoxLayout, QLabel
import qtawesome as qta
from bean import color


class AlarmStatus(QFrame):
    def __init__(self, on_click: callable = None):
        super().__init__()
        self._on_click = on_click
        self._label_fault_count = None
        self._label_warn_count = None
        self._en_click = True
        self.setup_ui()

    def mousePressEvent(self, event):
        super().mousePressEvent(event)
        if self._en_click and self._on_click:
            self._on_click()

    def setup_ui(self):
        h_layout = QHBoxLayout(self)
        h_layout.setContentsMargins(0,0,0,0)
        fault_icon = qta.IconWidget('fa5s.times-circle', color=color.TEXT_DANGER)
        self._label_fault_count = QLabel('0')
        warn_icon = qta.IconWidget('fa5s.exclamation-triangle', color=color.TEXT_WARNING)
        self._label_warn_count = QLabel('0')
        h_layout.addWidget(fault_icon)
        h_layout.addWidget(self._label_fault_count)
        h_layout.addWidget(warn_icon)
        h_layout.addWidget(self._label_warn_count)

    def update_ui(self, fault_count, warn_count):
        self._label_fault_count.setText(str(fault_count))
        self._label_warn_count.setText(str(warn_count))

    def to_default(self):
        self.update_ui(0, 0)

    @property
    def enable_click(self):
        return self._en_click
    
    @enable_click.setter
    def enable_click(self,value):
        self._en_click = value
        


if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = AlarmStatus()
    gui.show()
    sys.exit(app.exec())
