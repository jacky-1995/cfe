import sys
from PySide6.QtWidgets import QApplication, QGroupBox
from PySide6.QtCore import QTimer
from bean.powerflow import Flow, IconStatus, BatIconStatus, FlowStatus
from bean import color
from controller import itemgroupboxctl
from view.Ui_flowgroupbox import *
from processor import processorfactory
from handler import confighandler as cfg


class FlowGroupBox(QGroupBox, Ui_GroupBoxFlow):

    def __init__(self, processor):
        super().__init__()
        self._processor = processor
        self._item_box = None
        self._s_b_gen = None
        self._s_g_gen = None
        self._s_h_gen = None
        self._b_h_gen = None
        self._g_h_gen = None
        self._g_b_gen = None
        self._b_g_gen = None
        self._b_chg_gen = None
        self._b_dchg_gen = None
        self._flow = None
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._on_timeout)
        self._timer.start(200)
        self.setup_ui()

    def setup_ui(self):
        self.setupUi(self)
        self.frame.setStyleSheet('border:none')
        text_color = 'color:{}'.format(color.TEXT_GREY)
        self.labelTextSolar.setStyleSheet(text_color)
        self.labelTextBat.setStyleSheet(text_color)
        self.labelTextHome.setStyleSheet(text_color)
        self.labelTextGrid.setStyleSheet(text_color)
        self.labelTextBatPercent.setStyleSheet(text_color)
        # status
        self._item_box = itemgroupboxctl.ItemGroupBox(
            self._processor.get_power_flow_info())
        self._item_box.set_frame(False)
        self._item_box.setFixedWidth(self.width() - 2)
        self.verticalLayout.addWidget(self._item_box)
        if cfg.get_device_name() == cfg.DEVICE_BR:
            self.labelBatPercent.hide()
            self.labelTextBatPercent.hide()
        self.retranslate_ui()

    def retranslate_ui(self):
        self.retranslateUi(self)
        self._item_box.retranslate_ui()

    def update_ui(self, flow: Flow = None):
        if flow == None:
            self._flow = self._processor.get_power_flow()
        else:
            self._flow = flow
        # status
        for id in self._item_box.id_list:
            self._item_box.update_ui(id, self._processor.pdu_get(id))

    def to_default(self):
        self.update_ui(Flow())
        self._item_box.to_default()

    def _on_timeout(self):
        if self._flow:
            self._update_ui(self._flow)
            self._flow = None
        if self._s_b_gen:
            self.labelSolarToBat.setPixmap(QPixmap(next(self._s_b_gen)))
        if self._s_g_gen:
            self.labelSolarToGrid.setPixmap(QPixmap(next(self._s_g_gen)))
        if self._s_h_gen:
            self.labelSolarToHome.setPixmap(QPixmap(next(self._s_h_gen)))
        if self._g_h_gen:
            self.labelHomeToGrid.setPixmap(QPixmap(next(self._g_h_gen)))
        if self._g_b_gen:
            self.labelBatToGrid.setPixmap(QPixmap(next(self._g_b_gen)))
        elif self._b_g_gen:
            self.labelBatToGrid.setPixmap(QPixmap(next(self._b_g_gen)))
        if self._b_h_gen:
            self.labelBatToHome.setPixmap(QPixmap(next(self._b_h_gen)))
        if self._b_chg_gen:
            self.labelBattery.setPixmap(QPixmap(next(self._b_chg_gen)))
        elif self._b_dchg_gen:
            self.labelBattery.setPixmap(QPixmap(next(self._b_dchg_gen)))

    def _update_ui(self, flow: Flow):
        # solar to battery
        if flow.solar_to_battery == FlowStatus.INACTIVE:
            self._s_b_gen = None
            self.labelSolarToBat.setPixmap(QPixmap(self._get_src("s-b-o")))
        elif flow.solar_to_battery == FlowStatus.ACTIVE:
            self._s_b_gen = None
            self.labelSolarToBat.setPixmap(QPixmap(self._get_src("s-b-0")))
        else:
            if not self._s_b_gen:
                self._s_b_gen = self._get_s_b_gen()
        # solar to grid
        if flow.solar_to_grid == FlowStatus.INACTIVE:
            self._s_g_gen = None
            self.labelSolarToGrid.setPixmap(QPixmap(self._get_src("s-g-o")))
        elif flow.solar_to_grid == FlowStatus.ACTIVE:
            self._s_g_gen = None
            self.labelSolarToGrid.setPixmap(QPixmap(self._get_src("s-g-0")))
        else:
            if not self._s_g_gen:
                self._s_g_gen = self._get_s_g_gen()
        # solar to home
        if flow.solar_to_home == FlowStatus.INACTIVE:
            self._s_h_gen = None
            self.labelSolarToHome.setPixmap(QPixmap(self._get_src("s-h-o")))
        elif flow.solar_to_home == FlowStatus.ACTIVE:
            self._s_h_gen = None
            self.labelSolarToHome.setPixmap(QPixmap(self._get_src("s-h-0")))
        else:
            if not self._s_h_gen:
                self._s_h_gen = self._get_s_h_gen()
        # battery to home
        if flow.battery_to_home == FlowStatus.INACTIVE:
            self._b_h_gen = None
            self.labelBatToHome.setPixmap(QPixmap(self._get_src("b-h-o")))
        elif flow.battery_to_home == FlowStatus.ACTIVE:
            self._b_h_gen = None
            self.labelBatToHome.setPixmap(QPixmap(self._get_src("b-h-0")))
        else:
            if not self._b_h_gen:
                self._b_h_gen = self._get_b_h_gen()
        # grid to home
        if flow.grid_to_home == FlowStatus.INACTIVE:
            self._g_h_gen = None
            self.labelHomeToGrid.setPixmap(QPixmap(self._get_src("h-g-o")))
        elif flow.grid_to_home == FlowStatus.ACTIVE:
            self._g_h_gen = None
            self.labelHomeToGrid.setPixmap(QPixmap(self._get_src("h-g-0")))
        else:
            if not self._g_h_gen:
                self._g_h_gen = self._get_g_h_gen()
        # grid to battery
        if flow.grid_to_battery == FlowStatus.INACTIVE:
            self._g_b_gen = None
            self._b_g_gen = None
            self.labelBatToGrid.setPixmap(QPixmap(self._get_src("b-g-o")))
        elif flow.grid_to_battery == FlowStatus.ACTIVE:
            self._g_b_gen = None
            self._b_g_gen = None
            self.labelBatToGrid.setPixmap(QPixmap(self._get_src("b-g-0")))
        elif flow.grid_to_battery == FlowStatus.FLOW:
            self._b_g_gen = None
            if not self._g_b_gen:
                self._g_b_gen = self._get_g_b_gen()
        else:
            self._g_b_gen = None
            if not self._b_g_gen:
                self._b_g_gen = self._get_g_b_gen(reverse=False)
        # battery
        if flow.battery == BatIconStatus.INACTIVE:
            self._b_chg_gen = None
            self._b_dchg_gen = None
            self.labelBattery.setPixmap(QPixmap(self._get_src("b-o")))
        elif flow.battery == BatIconStatus.ACTIVE:
            self._b_chg_gen = None
            self._b_dchg_gen = None
            self.labelBattery.setPixmap(QPixmap(self._get_src("b-0")))
        elif flow.battery == BatIconStatus.CHAREGE:
            self._b_dchg_gen = None
            if not self._b_chg_gen:
                self._b_chg_gen = self._get_b_gen()
        else:
            self._b_chg_gen = None
            if not self._b_dchg_gen:
                self._b_dchg_gen = self._get_b_gen(reverse=True)
        # solar
        if flow.solar == IconStatus.ACTIVE:
            self.labelSolar.setPixmap(QPixmap(self._get_src("s-a")))
        else:
            self.labelSolar.setPixmap(QPixmap(self._get_src("s-o")))
        # home
        if flow.home == IconStatus.ACTIVE:
            self.labelHome.setPixmap(QPixmap(self._get_src("h-a")))
        else:
            self.labelHome.setPixmap(QPixmap(self._get_src("h-o")))
        # grid
        if flow.grid == IconStatus.ACTIVE:
            self.labelGrid.setPixmap(QPixmap(self._get_src("g-a")))
        else:
            self.labelGrid.setPixmap(QPixmap(self._get_src("g-o")))
        # battery percent
        if '-' in flow.text_battery_percent:
            self.labelBatPercent.setPixmap(QPixmap(self._get_src("b-p-o")))
        else:
            percent = int(flow.text_battery_percent[:-1])
            if percent < 20:
                sufix = '1'
            elif percent >= 100:
                sufix = 'a'
            else:
                sufix = str(percent // 10)
            self.labelBatPercent.setPixmap(
                QPixmap(self._get_src("b-p-{}".format(sufix))))
        # text
        self.labelTextSolar.setText(flow.text_solar)
        self.labelTextHome.setText(flow.text_home)
        self.labelTextGrid.setText(flow.text_grid)
        self.labelTextBat.setText(flow.text_battery)
        self.labelTextBatPercent.setText(flow.text_battery_percent)

    def _get_b_gen(self, n_t=5, reverse=False):
        sufix = list(range(ord('0'), ord('3') + 1))
        return self._get_flow_generator('b', sufix, n_t, reverse)

    def _get_g_b_gen(self, n_t=1, reverse=True):
        sufix = list(range(ord('1'), ord('9')+1)) + \
            list(range(ord('a'), ord('g')+1))
        return self._get_flow_generator('b-g', sufix, n_t, reverse)

    def _get_b_h_gen(self, n_t=1, reverse=False):
        sufix = list(range(ord('1'), ord('7') + 1))
        return self._get_flow_generator('b-h', sufix, n_t, reverse)

    def _get_g_h_gen(self, n_t=1, reverse=True):
        sufix = list(range(ord('1'), ord('8') + 1))
        return self._get_flow_generator('h-g', sufix, n_t, reverse)

    def _get_s_b_gen(self, n_t=1, reverse=False):
        sufix = list(range(ord('1'), ord('9')+1)) + \
            list(range(ord('a'), ord('g')+1))
        return self._get_flow_generator('s-b', sufix, n_t, reverse)

    def _get_s_g_gen(self, n_t=1, reverse=False):
        sufix = list(range(ord('1'), ord('9')+1)) + \
            list(range(ord('a'), ord('g')+1))
        return self._get_flow_generator('s-g', sufix, n_t, reverse)

    def _get_s_h_gen(self, n_t=1, reverse=False):
        sufix = list(range(ord('1'), ord('7') + 1))
        return self._get_flow_generator('s-h', sufix, n_t, reverse)

    def _get_flow_generator(self, prefix: str, sufix: list, n_t: int,
                            reverse: bool):
        if reverse:
            sufix.reverse()
        while True:
            for i in sufix:
                count = n_t
                while count > 0:
                    yield self._get_src("{}-{}".format(prefix, chr(i)))
                    count -= 1

    def _get_src(self, name):
        return ":/src/resource/flow/{}.png".format(name)


if __name__ == "__main__":
    _processor = processorfactory.get_processor()
    app = QApplication(sys.argv)
    gui = FlowGroupBox(_processor)
    flow = Flow()
    flow.solar_to_battery = FlowStatus.FLOW
    flow.solar_to_home = FlowStatus.FLOW
    flow.solar_to_grid = FlowStatus.FLOW
    flow.battery_to_home = FlowStatus.FLOW
    flow.grid_to_home = FlowStatus.FLOW
    flow.grid_to_battery = FlowStatus.FLOW
    flow.battery_to_home = FlowStatus.FLOW
    flow.solar = IconStatus.ACTIVE
    flow.home = IconStatus.ACTIVE
    flow.battery = BatIconStatus.ACTIVE
    flow.grid = IconStatus.ACTIVE
    flow.text_battery_percent = "60%"
    flow.text_solar = "1000W"
    flow.text_grid = "2000W"
    flow.text_home = "800W"
    flow.text_battery = "10W"
    gui.update_ui(flow)
    gui.show()
    sys.exit(app.exec())
