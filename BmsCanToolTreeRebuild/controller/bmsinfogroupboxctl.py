import sys
from PySide6.QtWidgets import QApplication
from view.Ui_scrollgroupbox import *
from controller import ascrollitemgroupboxctl, itemgroupboxctl
from handler import confighandler as cfg
from controller import tablegroupboxctl

class BmsInfoGroupBox(ascrollitemgroupboxctl.AScrollItemGroupBox):

    def __init__(self, processor, salve_id):
        super().__init__(processor)
        self._slave_id = salve_id
        self.setup_ui()

    def setup_ui(self):
        super().setup_ui()
        self.setStyleSheet('QGroupBox{border:none}')
        info = self._processor.get_bms_info()
        # ``info`` is now a TableInfo instance; TableGroupBox accepts
        # either the bean directly or headers/rows separately.
        self._table_box = tablegroupboxctl.TableGroupBox(info)
        self._table_box.set_frame(False)
        self.verticalLayout_2.addWidget(self._table_box)
        self.retranslate_ui()

    def retranslate_ui(self):
        super().retranslate_ui()
        self._table_box.retranslate_ui()

    def poll_and_update_ui(self):
        if not self._processor.stop_poll:
            if self._processor.poll_real_bms(self._slave_id):
                info = self._processor.get_bms_info()
                self._table_box.update_data(info.rows)
                # emit the signal so any listeners are notified (the
                # base class `update_ui` is intentionally overridden
                # below to be a no-op since it expects ``_item_box``).
                # self._ui_signal.emit()


    def update_ui(self):
        # overridden to avoid the parent implementation that operates
        # on ``_item_box``.  updates are already handled in
        # ``poll_and_update_ui``.
        pass

    def to_default(self):
        # clear the table contents
        self._table_box.update_data([])

if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = BmsInfoGroupBox(None)
    gui.show()
    sys.exit(app.exec())
