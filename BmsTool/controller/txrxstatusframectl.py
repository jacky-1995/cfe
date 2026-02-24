import sys
from PySide6.QtWidgets import QApplication, QFrame, QHBoxLayout, QLabel, QToolButton
import qtawesome as qta


class TxRxStatus(QFrame):

    def __init__(self, on_reset_click: callable = None):
        super().__init__()
        self._label_tx_count = None
        self._label_rx_count = None
        self._on_reset_click = on_reset_click
        self.setup_ui()

    def setup_ui(self):
        h_layout = QHBoxLayout(self)
        h_layout.setContentsMargins(0, 0, 9, 0)
        tx_icon = qta.IconWidget('fa5s.angle-right')
        self._label_tx_count = QLabel('0')
        rx_icon = qta.IconWidget('fa5s.angle-left')
        self._label_rx_count = QLabel('0')
        reset_btn = QToolButton()
        reset_btn.setIcon(qta.icon('mdi6.refresh'))
        if self._on_reset_click:
            reset_btn.clicked.connect(self._on_reset_click)
        h_layout.addWidget(tx_icon)
        h_layout.addWidget(self._label_tx_count)
        h_layout.addWidget(rx_icon)
        h_layout.addWidget(self._label_rx_count)
        h_layout.addWidget(reset_btn)

    def update_ui(self, tx_count, rx_count):
        self._label_tx_count.setText(str(tx_count))
        self._label_rx_count.setText(str(rx_count))

    def to_default(self):
        self.update_ui(0, 0)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = TxRxStatus()
    gui.show()
    sys.exit(app.exec())
