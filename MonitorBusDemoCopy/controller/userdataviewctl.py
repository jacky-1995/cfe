import logging
from PySide6.QtWidgets import QWidget, QTableWidgetItem
from PySide6.QtCore import Slot
from view.userdataview_ui import Ui_UserDataView


class UserDataView(QWidget, Ui_UserDataView):
    def __init__(self, processor, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self._processor = processor
        self._init_signals()

    def _init_signals(self):
        try:
            self.btnRefresh.clicked.connect(self.refresh)
        except Exception:
            pass

    @Slot()
    def refresh(self):
        try:
            # 示例数据：由 processor 提供用户列表接口时使用真实数据
            users = []
            if self._processor and hasattr(self._processor, 'get_user_list'):
                users = self._processor.get_user_list()
            else:
                # 本地示例数据
                users = [
                    {"id": 1, "name": "Alice", "email": "alice@example.com"},
                    {"id": 2, "name": "Bob", "email": "bob@example.com"},
                ]

            self.tableUsers.setRowCount(0)
            for row, u in enumerate(users):
                self.tableUsers.insertRow(row)
                self.tableUsers.setItem(row, 0, QTableWidgetItem(str(u.get('id', ''))))
                self.tableUsers.setItem(row, 1, QTableWidgetItem(u.get('name', '')))
                self.tableUsers.setItem(row, 2, QTableWidgetItem(u.get('email', '')))
        except Exception as e:
            logging.exception(e)


if __name__ == '__main__':
    import sys
    from PySide6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    w = UserDataView(None)
    w.show()
    app.exec()
