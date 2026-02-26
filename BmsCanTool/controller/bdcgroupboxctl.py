import sys
from PySide6.QtWidgets import QApplication,QLabel,QHBoxLayout,QSpacerItem
from view.Ui_scrollgroupbox import *
from controller import ascrollitemgroupboxctl, itemgroupboxctl, bdcalarmgroupboxctl,bdcpencentgroupboxctl
from handler import confighandler as cfg
from bean.alarminfo import ALARM_TYPE
from processor import processorfactory


class BDCGroupBox(ascrollitemgroupboxctl.AScrollItemGroupBox):

    def __init__(self, processor, bdc_id):
        super().__init__(processor)
        self._item_box_list = []
        self._index = 0
        self._bdc_alarm_box = None
        self.setup_ui()
        self._bdc_id = bdc_id
        

    def setup_ui(self):
        super().setup_ui()
        self.setStyleSheet('QGroupBox{border:none}')
        self._item_box = itemgroupboxctl.ItemGroupBox(
            self._processor.get_bdc_info(), columns=4)
        self._item_box.set_frame(False)
        self.verticalLayout_2.addWidget(self._item_box)
        horizontal_layout = QHBoxLayout()
        self._bdc_alarm_box = bdcalarmgroupboxctl.BDCAlarmGroupbox(self._processor)
        self._bdc_alarm_box.setFixedWidth(self.width())
        self.title_label = QLabel(self)
        self.title_label.setText('Alarm')
        self._bdc_percent = bdcpencentgroupboxctl.BDCPencentGroupBox(self._processor)
        self.verticalLayout_2.addWidget(self.title_label)
        horizontal_layout.addWidget(self._bdc_alarm_box)
        horizontal_layout.addWidget(self._bdc_percent)
        self.horizontalSpacer = QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum)
        horizontal_layout.addItem(self.horizontalSpacer)
        self.verticalLayout_2.addLayout(horizontal_layout)
        self.retranslate_ui()

    def retranslate_ui(self):
        super().retranslate_ui()
        self._item_box.retranslate_ui()
        self._bdc_alarm_box.retranslate_ui()
        

    def default(self):
        self._bdc_percent.to_default()
        self._bdc_alarm_box.to_default()

    def poll_and_update_ui(self,index):
        if not self._processor.stop_poll:
            if self._processor.poll_bdc_info(self._bdc_id,index-1):
                self._ui_signal.emit()
                self._bdc_percent.update_ui()
                self._update_alarm()

    def _update_alarm(self):
        alarms = self._processor.get_bdc_alarm_info()
        if self._bdc_alarm_box.isVisible():
            self._bdc_alarm_box.update_ui(alarms)


if __name__ == "__main__":
    _processor = processorfactory.get_processor()
    app = QApplication(sys.argv)
    gui = BDCGroupBox(_processor,1)
    gui.show()
    sys.exit(app.exec())
