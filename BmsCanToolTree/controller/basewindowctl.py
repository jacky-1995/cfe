# handler/base_window.py
from PySide6.QtWidgets import QMessageBox, QMainWindow
from PySide6.QtGui import QCloseEvent

class BaseMainWindow(QMainWindow):
    """所有窗口的基类，包含关闭确认功能"""
    def closeEvent(self, event: QCloseEvent) -> None:
        reply = QMessageBox.question(
            self,
            '确认关闭',
            '确定要关闭窗口吗？',
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # 调用父类的closeEvent以执行默认关闭操作
            super().closeEvent(event)
        else:
            event.ignore()