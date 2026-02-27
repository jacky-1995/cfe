import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QCoreApplication
from view.Ui_scrollgroupbox import *
from controller import tablegroupboxctl, ascrolltablegroupboxctl
from protocol.onephaseprotocol import PDUID
from handler import confighandler as cfg

# Scroll container is now defined in ascrolltablegroupboxctl.py

class SummarizedInformationTableInfoGroupBox(ascrolltablegroupboxctl.AScrollTableGroupBox):

    # inherit constructor from parent; parent will call overridden
    # setup_ui automatically so we don't need to reimplement __init__.

    def setup_ui(self):
        super().setup_ui()
        self.setStyleSheet('QGroupBox{background:transparent}')

        # only show table; original ItemGroupBox removed per request
        headers, rows = self._processor.get_summarized_information_table_data(
            cfg.get_device_name())
        self._table_box = tablegroupboxctl.TableGroupBox(headers, rows, edit_columns=[0, 2])
        self._table_box.setTitle(
            QCoreApplication.translate("object", u"综合信息", None))
        self.verticalLayout_2.addWidget(self._table_box)

        self.retranslate_ui()

    def retranslate_ui(self):
        super().retranslate_ui()
        # self.setTitle(
        #     QCoreApplication.translate("object",
        #                                u"Test Information", None))

    def poll_and_update_ui(self):
        if not self._processor.stop_poll:
            # poll parameters block 0-59 which includes PARM_TEST
            if self._processor.pdu_set(PDUID.POLL_PARM_0_59):
                pass
            # refresh table rows each cycle (example behaviour)
            headers, rows = self._processor.get_summarized_information_table_data(
                cfg.get_device_name())
            if hasattr(self, '_table_box'):
                self._table_box.update_data(rows)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = SummarizedInformationTableInfoGroupBox(None)
    gui.show()
    sys.exit(app.exec())