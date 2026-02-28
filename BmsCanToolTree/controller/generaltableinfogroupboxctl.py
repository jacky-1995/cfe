import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QCoreApplication
from view.Ui_scrollgroupbox import *
from controller import tablegroupboxctl, ascrolltablegroupboxctl
from protocol.onephaseprotocol import PDUID
from handler import confighandler as cfg

class GeneralTableInfoGroupBox(ascrolltablegroupboxctl.AScrollTableGroupBox):
    def __init__(self, processor, device_names, parent=None):
        # 先保存 device_names，确保在 setup_ui 调用前可用
        self.device_names = device_names
        # 再调用父类构造函数（父类会调用 setup_ui）
        super().__init__(processor)
        # 如果有 parent 需要设置，可以添加（但通常添加到布局时会自动设置）
        if parent is not None:
            self.setParent(parent)

    def setup_ui(self):
        super().setup_ui()
        self.setStyleSheet('QGroupBox{background:transparent}')

        # 根据 device_names 类型获取数据
        # if isinstance(self.device_names, str):
        #     headers, rows = self._processor.get_summarized_information_table_data(self.device_names)
        # else:  # 列表
        #     all_headers = None
        #     all_rows = []
        #     for dev in self.device_names:
        #         headers, rows = self._processor.get_summarized_information_table_data(dev)
        #         if all_headers is None:
        #             all_headers = headers
        #         all_rows.extend(rows)
        #     headers = all_headers if all_headers is not None else []
        #     rows = all_rows
        # , edit_columns=[0, 2]
        info = self._processor.get_summarized_information_table_data(self.device_names)
        self._table_box = tablegroupboxctl.TableGroupBox(info,edit_columns=[0,2])
        self._table_box.setTitle(QCoreApplication.translate("object", u"综合信息", None))
        self.verticalLayout_2.addWidget(self._table_box)

        self.retranslate_ui()

    def poll_and_update_ui(self):
        if not self._processor.stop_poll:
            if self._processor.pdu_set(PDUID.POLL_PARM_0_59):
                pass
            
            # # 根据 device_names 类型获取最新数据
            if isinstance(self.device_names, str):
                info = self._processor.get_summarized_information_table_data(self.device_names)
                rows = info.rows
            else:
                all_rows = []
                for dev in self.device_names:
                    info = self._processor.get_summarized_information_table_data(dev)
                    rows = info.rows
                    all_rows.extend(rows)
                rows = all_rows

            if hasattr(self, '_table_box'):
                self._table_box.update_data(rows)

    def retranslate_ui(self):
        super().retranslate_ui()
        # 如有需要可在此添加翻译

if __name__ == "__main__":
    app = QApplication(sys.argv)
    # 示例：传入两个设备名
    gui = GeneralTableInfoGroupBox(None, ["设备1", "设备2"])
    gui.show()
    sys.exit(app.exec())
    # # 单个设备
    # device_name = cfg.get_device_name()
    # general_info_box = generaltableinfogroupboxctl.GeneralTableInfoGroupBox(
    #     self._processor, device_name)

    # # 多个设备
    # device_names = ["设备A", "设备B", "设备C"]   # 或者从配置获取列表
    # general_info_box = generaltableinfogroupboxctl.GeneralTableInfoGroupBox(
    #     self._processor, device_names)