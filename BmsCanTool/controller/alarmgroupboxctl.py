import sys
from PySide6.QtWidgets import QApplication, QGroupBox, QListWidgetItem
from PySide6.QtCore import QCoreApplication  # 新增导入，解决翻译功能的依赖
from view.Ui_alarmgroupbox import *
from bean.alarminfo import ALARM_TYPE, Alarm
from bean import color
import qtawesome as qta
from processor import processorfactory


class AlarmGroupbox(QGroupBox, Ui_GroupBoxAlarm):
    '''
        _data_dic={
            id:{
                'alarm':xxx,
                'widget':xxx
            }
        }

    '''

    def __init__(self, processor):
        super().__init__()
        self._processor = processor
        self._data_dic = {}
        self.setup_ui()
        self.update_ui()

    def setup_ui(self):
        self.setupUi(self)
        self.verticalLayout.setContentsMargins(0, 0, 0, 0)
        self.retranslate_ui()

    def retranslate_ui(self):
        self.retranslateUi(self)
        # 修正：遍历字典的value，直接获取{'alarm':xxx, 'widget':xxx}
        for item in self._data_dic.values():  # 关键修复：遍历.values()，单个变量接收value
            item['widget'].setText(
                QCoreApplication.translate("object", item['alarm'].info, None)
            )

    def update_ui(self, alarm_list=None):
        if alarm_list == None:
            alarm_list = self._processor.get_alarm_info()
        new_ids = set(item.id for item in alarm_list)
        ids = set(self._data_dic.keys())
        del_ids = ids.difference(new_ids)
        add_ids = new_ids.difference(ids)
        for id in del_ids:
            self._remove(id)
        for alarm in alarm_list:
            if alarm.id in add_ids:
                self._add(alarm)

    def to_default(self):
        ids = tuple(self._data_dic.keys())
        for id in ids:
            self._remove(id)

    def _add(self, alarm: Alarm):
        if alarm.type == ALARM_TYPE.FAULT:
            icon = qta.icon('fa5s.times-circle', color=color.TEXT_DANGER)
        elif alarm.type == ALARM_TYPE.WARNING:
            icon = qta.icon('fa5s.exclamation-triangle', color=color.TEXT_WARNING)
        elif alarm.type == ALARM_TYPE.HBMS_FAULT:
            icon = qta.icon('fa5s.times-circle', color=color.TEXT_HBMS_FAULT)
        else:
            icon = qta.icon('fa5s.info-circle', color=color.TEXT_INFO)
        item = QListWidgetItem(icon, alarm.info)
        self.listWidget.addItem(item)
        self._data_dic[alarm.id] = {'alarm': alarm, 'widget': item}

    def _remove(self, id):
        widget = self._data_dic.pop(id)['widget']
        self.listWidget.takeItem(self.listWidget.row(widget))


if __name__ == "__main__":
    alarm = Alarm(1, ALARM_TYPE.FAULT, "BUS over")
    alarm2 = Alarm(2, ALARM_TYPE.WARNING, "Line loss")
    alarm3 = Alarm(3, ALARM_TYPE.INFO, "Battery mode")
    app = QApplication(sys.argv)
    _processor = processorfactory.get_processor()
    gui = AlarmGroupbox(_processor)
    # gui.update_ui([alarm, alarm2])
    # gui.update_ui([alarm2, alarm3])
    gui._add(alarm)
    gui._add(alarm2)
    gui._add(alarm3)
    # gui._remove(1)
    gui.show()
    sys.exit(app.exec())
