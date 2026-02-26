from enum import Enum, auto

REV_ALARM_NUM = 300

ID_FAULT_START = 1000
ID_WARNING_START = 2000
ID_INFO_START = 3000
ID_HBMS_FAULT_START = 4000
ID_BDC_FAULT_START = 5000
# reserve REV_ALARM_NUM for system alarm
ID_DEV_FAULT_START = ID_FAULT_START + REV_ALARM_NUM
ID_DEV_WARNING_START = ID_WARNING_START + REV_ALARM_NUM
ID_DEV_INFO_START = ID_INFO_START + REV_ALARM_NUM
ID_DEV_HBMS_FAULT_START = ID_HBMS_FAULT_START + REV_ALARM_NUM
ID_DEV_BDC_FAULT_START = ID_BDC_FAULT_START + REV_ALARM_NUM


class ALARM_TYPE(Enum):
    FAULT = auto()
    WARNING = auto()
    INFO = auto()
    HBMS_FAULT = auto()


class Alarm:

    def __init__(self,
                 id,
                 type: ALARM_TYPE = ALARM_TYPE.FAULT,
                 info: str = '') -> None:
        self._id = id
        self._type = type
        self._info = info

    @property
    def id(self):
        return self._id

    @property
    def type(self):
        return self._type

    @property
    def info(self):
        return self._info
