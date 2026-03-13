import sys
from PySide6.QtWidgets import QApplication
from view.Ui_scrollgroupbox import *
from controller import ascrolltablegroupboxctl, tablegroupboxctl
from handler import confighandler as cfg

class GeneralTableInfoGroupBox(ascrolltablegroupboxctl.AScrollTableGroupBox):
    def __init__(self, processor, device_name):
        self.device_name = device_name
        super().__init__(processor)

    def setup_ui(self):
        super().setup_ui()
        self.setStyleSheet('QGroupBox{background:transparent}')
        info = self._processor.get_summarized_information_table_data(self.device_name)
        # headers = info.headers
        # rows = info.rows
        # items = info.items
        self._table_box = tablegroupboxctl.TableGroupBox(info)
        self._table_box.set_frame(False)
        self.verticalLayout_2.addWidget(self._table_box)
        self.retranslate_ui()

    def retranslate_ui(self):
        super().retranslate_ui()


    def poll_and_update_ui(self):
        if getattr(self._processor, "stop_poll", False):
            return
        # If the protocol requires an explicit poll for this page, it should
        # happen inside processor.get_summarized_information_table_data(...) or
        # in a dedicated poll_* call. Here we only refresh the displayed table.
        super().update_ui()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    # 修复：传入两个必填参数（processor, device_name）
    gui = GeneralTableInfoGroupBox(None, device_name="test_device")
    gui.show()
    # 测试：调用方法
    gui.poll_and_update_ui()
    sys.exit(app.exec())