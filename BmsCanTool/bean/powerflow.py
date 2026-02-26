from enum import Enum, auto


class IconStatus(Enum):
    INACTIVE = auto()
    ACTIVE = auto()


class FlowStatus(Enum):
    INACTIVE = auto()
    ACTIVE = auto()
    FLOW = auto()
    FLOW_REVERSED = auto()


class BatIconStatus(Enum):
    INACTIVE = auto()
    ACTIVE = auto()
    CHAREGE = auto()
    DISCHARGE = auto()


class Flow:

    def __init__(self) -> None:
        self._s_b = FlowStatus.INACTIVE
        self._s_g = FlowStatus.INACTIVE
        self._s_h = FlowStatus.INACTIVE
        self._b_h = FlowStatus.INACTIVE
        self._g_h = FlowStatus.INACTIVE
        self._g_b = FlowStatus.INACTIVE
        self._s = IconStatus.INACTIVE
        self._h = IconStatus.INACTIVE
        self._g = IconStatus.INACTIVE
        self._b = BatIconStatus.INACTIVE
        self._t_s = '-W'
        self._t_h = '-W'
        self._t_g = '-W'
        self._t_b = '-W'
        self._t_b_p = '-%'

    @property
    def solar_to_battery(self):
        return self._s_b

    @solar_to_battery.setter
    def solar_to_battery(self, value: FlowStatus):
        self._s_b = value

    @property
    def solar_to_grid(self):
        return self._s_g

    @solar_to_grid.setter
    def solar_to_grid(self, value: FlowStatus):
        self._s_g = value

    @property
    def solar_to_home(self):
        return self._s_h

    @solar_to_home.setter
    def solar_to_home(self, value: FlowStatus):
        self._s_h = value

    @property
    def battery_to_home(self):
        return self._b_h

    @battery_to_home.setter
    def battery_to_home(self, value: FlowStatus):
        self._b_h = value

    @property
    def grid_to_home(self):
        return self._g_h

    @grid_to_home.setter
    def grid_to_home(self, value: FlowStatus):
        self._g_h = value

    @property
    def grid_to_battery(self):
        return self._g_b

    @grid_to_battery.setter
    def grid_to_battery(self, value: FlowStatus):
        self._g_b = value

    @property
    def solar(self):
        return self._s

    @solar.setter
    def solar(self, value: IconStatus):
        self._s = value

    @property
    def home(self):
        return self._h

    @home.setter
    def home(self, value: IconStatus):
        self._h = value

    @property
    def grid(self):
        return self._g

    @grid.setter
    def grid(self, value: IconStatus):
        self._g = value

    @property
    def battery(self):
        return self._b

    @battery.setter
    def battery(self, value: BatIconStatus):
        self._b = value

    @property
    def text_solar(self):
        return self._t_s

    @text_solar.setter
    def text_solar(self, value: str):
        self._t_s = value

    @property
    def text_home(self):
        return self._t_h

    @text_home.setter
    def text_home(self, value: str):
        self._t_h = value

    @property
    def text_grid(self):
        return self._t_g

    @text_grid.setter
    def text_grid(self, value: str):
        self._t_g = value

    @property
    def text_battery(self):
        return self._t_b

    @text_battery.setter
    def text_battery(self, value: str):
        self._t_b = value

    @property
    def text_battery_percent(self):
        return self._t_b_p

    @text_battery_percent.setter
    def text_battery_percent(self, value: str):
        self._t_b_p = value

    @property
    def text_bdc_percent(self):
        return self._t_b_p

    @text_bdc_percent.setter
    def text_bdc_percent(self, value: str):
        self._t_b_p = value
