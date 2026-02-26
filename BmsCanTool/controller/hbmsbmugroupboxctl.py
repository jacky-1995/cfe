import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Signal
from view.Ui_scrollgroupbox import *
from controller import itemgroupboxctl


class HBmsBmuGroupBox(QGroupBox, Ui_ScrollGroupBox):

    _ui_signal = Signal()

    def __init__(self, processor):
        super().__init__()
        self._processor = processor
        self._item_box_list = []
        self._index = 0
        self._is_need_setup_ui = False
        self._bams_count = 0
        self._bcu_count = 0
        self._bmu_count = 0
        self._vol_count = 0
        self._temp_count = 0
        self.setup_ui()

    def setup_ui(self):
        self.setupUi(self)
        self._ui_signal.connect(self.update_ui)
        self.scrollArea.setStyleSheet('QScrollArea{border:none}')
        self.verticalLayout.setContentsMargins(0, 0, 0, 0)
        self.verticalLayout_2.setContentsMargins(0, 0, 0, 0)
        self._setup_itembox()
        self.retranslate_ui()

    def retranslate_ui(self):
        self.retranslateUi(self)

    def update_ui(self):
        if self._is_need_setup_ui:
            self._is_need_setup_ui = False
            self._setup_itembox()
        else:
            for id in self._item_box_list[self._index].id_list:
                if isinstance(id, int):
                    if id < self._vol_count:
                        # cell voltage
                        self._item_box_list[self._index].update_ui(
                            id,
                            self._processor.get_hbms_vol_tuple()[id])
                    else:
                        # cell temp
                        self._item_box_list[self._index].update_ui(
                            id,
                            self._processor.get_hbms_temp_tuple()[id-30] / 10)
                else:
                    self._item_box_list[self._index].update_ui(
                        id, self._processor.pdu_get(id))    

    def to_default(self):
        for item_box in self._item_box_list:
            item_box.to_default()

    def poll_and_update_ui(self):
        if self._check_count():
            if self._bams_count == 0:
                bams_count = 1
            else:
                bams_count = self._bams_count
            for i in range(bams_count):
                for j in range(self._bcu_count):
                    for k in range(self._bmu_count):
                        if not self._processor.stop_poll:
                            if self._processor.poll_hbms_bmu(i+1, j, k):
                                self._index = i * self._bcu_count + j * self._bmu_count + k
                                self._ui_signal.emit()
                        else:
                            return

    def _setup_itembox(self):
        # clear
        for widget in self._item_box_list:
            self.verticalLayout_2.removeWidget(widget)
            widget.setParent(None)
            widget.setVisible(False)
        self._item_box_list.clear()
        # setup
        if self._bams_count == 0:
            for i in range(self._bcu_count):
                for j in range(self._bmu_count):
                    item = itemgroupboxctl.ItemGroupBox(
                        self._processor.get_hbms_bmu_info(
                            self._vol_count, self._temp_count),
                        columns=3)
                    item.set_frame(True, 'BCU{}-BMU{}'.format(i + 1, j + 1))
                    self._item_box_list.append(item)
                    self.verticalLayout_2.addWidget(item)
        else:
            for i in range(self._bams_count):
                for j in range(self._bcu_count):
                    for k in range(self._bmu_count):
                        item = itemgroupboxctl.ItemGroupBox(
                            self._processor.get_hbms_bmu_info(
                                self._vol_count, self._temp_count),
                            columns=3)
                        item.set_frame(
                            True,
                            'BAMS{}-BCU{}-BMU{}'.format(i + 1, j + 1, k + 1))
                        self._item_box_list.append(item)
                        self.verticalLayout_2.addWidget(item)

    def _check_count(self):
        if self._processor.poll_hbms_cfg():
            bams_count = self._processor.get_hbms_bams_count()
            bcu_count = self._processor.get_hbms_bcu_count()
            bmu_count = self._processor.get_hbms_bmu_count()
            vol_count = self._processor.get_hbms_vol_count()//bmu_count
            temp_count = self._processor.get_hbms_temp_count()//bmu_count
            if self._bams_count != bams_count or self._bcu_count != bcu_count or self._bmu_count != bmu_count or self._vol_count != vol_count or self._temp_count != temp_count:
                self._bams_count = bams_count
                self._bcu_count = bcu_count
                self._bmu_count = bmu_count
                self._vol_count = vol_count
                self._temp_count = temp_count
                self._is_need_setup_ui = True
                self._ui_signal.emit()
            return True
        return False


if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = HBmsBmuGroupBox(None)
    gui.show()
    sys.exit(app.exec())
