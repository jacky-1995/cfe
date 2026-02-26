import sys
from PySide6.QtWidgets import QApplication, QFrame, QHBoxLayout, QLineEdit, QToolButton, QSizePolicy
import qtawesome as qta
from PySide6.QtCore import Signal


class SearchStatus(QFrame):
    _ui_signal = Signal(tuple)

    def __init__(self, on_click: callable = None):
        super().__init__()
        self._on_click = on_click
        self._input = None
        self.setup_ui()

    def setup_ui(self):
        h_layout = QHBoxLayout(self)
        h_layout.setContentsMargins(0, 0, 9, 0)
        button = QToolButton()
        button.setIcon(qta.icon('mdi6.feature-search-outline'))
        if self._on_click:
            button.clicked.connect(self._on_click)
        self._input = QLineEdit()
        self._input.setMaxLength(14)
        self._input.setPlaceholderText(u"请输入序列号查询报告")
        # sizePolicy = QSizePolicy(QSizePolicy.Minimum, QSizePolicy.Fixed)
        # sizePolicy.setHorizontalStretch(0)
        # sizePolicy.setVerticalStretch(0)
        # sizePolicy.setHeightForWidth(self._input.sizePolicy().hasHeightForWidth())
        # self._input.setSizePolicy(sizePolicy)
        h_layout.addWidget(button)
        h_layout.addWidget(self._input)
        self._ui_signal.connect(self._update_ui)

    def get_input(self):
        return self._input.text()

    def set_ui_enabled(self, val: bool):
        self._ui_signal.emit((val == True,))

    def _update_ui(self, args):
        if len(args) > 0:
            self.setEnabled(args[0])


if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = SearchStatus()
    gui.show()
    sys.exit(app.exec())
