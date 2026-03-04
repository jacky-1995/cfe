import sys
import os
# 获取当前脚本所在目录
current_dir=os.path.dirname(os.path.abspath(__file__))
# 获取项目根目录（MonitorBusDemo）
project_root=os.path.dirname(current_dir)
# 将项目根目录加入Python搜索路径
sys.path.append(project_root)
from handler import jsonhandler
from util import crypt
# modify before release
SW_VERSION = "1.1.4"
SW_BUILT_TIME = '2026-02-10 14:15:54'
CFG_VERSION = "1.0.8"

KEY_CFG_VERSION = "version"

MODBUS = u"modbus"
CAN = u"can"

DEVICE_CAN_1 = u"Can1"
DEVICE_1_1 = u"SinglePhaseHybrid"
DEVICE_3_3 = u"ThreePhaseHybrid"
DEVICE_PCS = u"PCS"
DEVICE_AIO = u"AIO"
DEVICE_BR = u"BR"

DTC_DEFAULT = "SinglePhaseHybrid"

LANGUAGE_EN = u"English"
LANGUAGE_CN = u"Chinese"

LOG_FILE_STDOUT = "stdout"

ADMIN_MAGIC = "sBZf4saPppoxhNz8nmzkqGjxa4eOAI"
ADMIN_PW = "123456"
ADMIN_TOKEN_DEFAULT = ''
SUPER_ADMIN_MAGIC = "uafjknOkkla6FJ5sgsg"
SUPER_ADMIN_PW = "123456"
SUPER_ADMIN_TOKEN_DEFAULT = ''

_CONF_FILE_NAME = 'settings.json'

_obj = {
    KEY_CFG_VERSION: CFG_VERSION,
    "system": {
        "language": LANGUAGE_EN,
        "log.file": "monitorbus-log.txt",
        "log.file.tip": "File name or stdout",
        "log.level": "ERROR",
        "log.level.enum": "NOTSET,DEBUG,INFO,WARN,ERROR,CRITICAL",
        "promptTimeoutSec": 5,
        "adminToken": ADMIN_TOKEN_DEFAULT,
        "superadminToken": SUPER_ADMIN_TOKEN_DEFAULT
    },
    "device": {
        "name":DEVICE_1_1,
        "slaveId":17,
        "dtc": DTC_DEFAULT,
        "bms": [{
            "id": 0x32,
            "enabled": True
        }, {
            "id": 0x33,
            "enabled": True
        }, {
            "id": 0x34,
            "enabled": True
        }, {
            "id": 0x35,
            "enabled": True
        }, {
            "id": 0x36,
            "enabled": True
        }],
        "hbms": {
            "config": {
                "enabled": True
            },
            "bams": {
                "enabled": True
            },
            "bcu": {
                "enabled": True
            },
            "bmu": {
                "enabled": True
            }
        },
        "meter": [{
            "id": 0x01,
            "enabled": True
        }, {
            "id": 0x02,
            "enabled": True
        }, {
            "id": 0x03,
            "enabled": True
        }, {
            "id": 0x04,
            "enabled": True
        }, {
            "id": 0x05,
            "enabled": True
        }, {
            "id": 0x06,
            "enabled": True
        }, {
            "id": 0x07,
            "enabled": True
        }, {
            "id": 0x08,
            "enabled": True
        }],
        "parallel": [{
            "id": 0xB0,
            "enabled": True
        }, {
            "id": 0xB1,
            "enabled": True
        }, {
            "id": 0xB2,
            "enabled": True
        }, {
            "id": 0xB3,
            "enabled": False
        }, {
            "id": 0xB4,
            "enabled": False
        }, {
            "id": 0xB5,
            "enabled": False
        }],
        "lbms": [{
            "id": 0x31,
            "enabled": True
        }],
        "bdc1": {
            "enabled": True,
        },
        "bdc2": {
            "enabled": True,
        },
        "bdc3": {
            "enabled": True,
        },
        "bdc4": {
            "enabled": True,
        },
        "bdc5": {
            "enabled": True,
        },
        "bdc6": {
            "enabled": True,
        },
        "cmdMinMs":
        200,
        "cmdTimeoutMs":
        3000
    },
    "serial": {
        "port": "COM1",
        "baudrate": 9600
    },
    "communicationProtocol": {
        "communicationProtocolType": "can",
        "serial": {
            "port": "COM2",
            "baudrate": 9600
        },
        "can": {
            "model": "USBCAN1 (I+)",
            "baudrate": "500K",
            "index": "0",
            "device": {
                "model": "BMS_16S_MOS",
                "address": "0"
            }
        }
    },
    "ui": {
        "refrashMs": 500
    },
    "dataLog": {
        "enabled": True,
        "minIntervalS": 3
    },
    "bdcLog": {
        "enabled": False,
        "minIntervalS": 3
    }
}

_is_changed = False
_is_admin = None
_is_super_admin = None


def init():
    global _obj
    global _is_changed
    json_obj = jsonhandler.get_obj_from_json(_CONF_FILE_NAME)
    if json_obj != None and json_obj.get(KEY_CFG_VERSION) == _obj.get(
            KEY_CFG_VERSION):
        _obj = json_obj
    else:
        save()
        _is_changed = False
    return _obj


def save(change_flag=True):
    global _is_changed
    if _obj:
        if change_flag:
            _is_changed = True
        return jsonhandler.save_obj_to_json(_obj, _CONF_FILE_NAME)


def is_changed():
    global _is_changed
    changed = _is_changed
    _is_changed = False
    return changed


def get_languages():
    return [LANGUAGE_EN,LANGUAGE_CN]


def get_devices():
    return [DEVICE_1_1, DEVICE_3_3, DEVICE_PCS, DEVICE_AIO, DEVICE_BR]


def is_admin_token():
    global _is_admin
    if _is_admin == None:
        _is_admin = _obj['system']['adminToken'] == crypt.get_sha256(
            ADMIN_MAGIC + ADMIN_PW)
    return _is_admin


def set_admin_token(val: bool):
    global _is_admin
    if val:
        _obj['system']['adminToken'] = crypt.get_sha256(ADMIN_MAGIC + ADMIN_PW)
    else:
        _obj['system']['adminToken'] = ADMIN_TOKEN_DEFAULT
    _is_admin = val

def is_super_admin_token():
    global _is_super_admin
    if _is_super_admin == None:
        _is_super_admin = _obj['system']['superadminToken'] == crypt.get_sha256(
            SUPER_ADMIN_MAGIC + SUPER_ADMIN_PW)
    return _is_super_admin


def set_super_admin_token(val: bool):
    global _is_super_admin
    if val:
        _obj['system']['superadminToken'] = crypt.get_sha256(SUPER_ADMIN_MAGIC+ SUPER_ADMIN_PW)
    else:
        _obj['system']['superadminToken'] = SUPER_ADMIN_TOKEN_DEFAULT
    _is_super_admin = val


def get_language():
    return _obj['system']['language']


def set_language(value):
    _obj['system']['language'] = value


def get_log_file():
    return _obj['system']['log.file']


def get_log_level():
    return _obj['system']['log.level']


def get_prompt_timeout():
    return _obj['system']['promptTimeoutSec']



def get_serial_port():
    return _obj['communicationProtocol']['serial']['port']


def set_serial_port(value):
    _obj['communicationProtocol']['serial']['port'] = value


def get_device_name():
    return _obj['device']['name']

def set_device_name(value):
    _obj['device']['name'] = value

def get_dtc_name():
    return _obj['device']['dtc']

def set_dtc_name(value):
    _obj['device']['dtc'] = value

def get_serial_baudrate():
    return _obj['communicationProtocol']['serial']['baudrate']

def set_serial_baudrate(value):
    _obj['communicationProtocol']['serial']['baudrate'] = value

def get_device_id():
    return _obj['device']['slaveId']


def set_device_id(value):
    _obj['device']['slaveId'] = value


def get_bms_list():
    return _obj['device']['bms']


def get_bms_id(meter):
    return meter['id']


def is_bms_enabled(meter):
    return meter["enabled"]


def set_bms_enabled(bms, val: bool):
    '''bms: id or bms object'''
    if isinstance(bms, int):
        for item in _obj['device']['bms']:
            if bms == item["id"]:
                item["enabled"] = val == True
    else:
        bms["enabled"] = val == True


def is_hbms_config_enabled():
    return _obj['device']["hbms"]["config"]["enabled"]


def set_hbms_config_enabled(val: bool):
    _obj['device']["hbms"]["config"]["enabled"] = val == True


def is_hbms_bams_enabled():
    return _obj['device']["hbms"]["bams"]["enabled"]


def set_hbms_bams_enabled(val: bool):
    _obj['device']["hbms"]["bams"]["enabled"] = val == True


def is_hbms_bcu_enabled():
    return _obj['device']["hbms"]["bcu"]["enabled"]


def set_hbms_bcu_enabled(val: bool):
    _obj['device']["hbms"]["bcu"]["enabled"] = val == True


def is_hbms_bmu_enabled():
    return _obj['device']["hbms"]["bmu"]["enabled"]


def set_hbms_bmu_enabled(val: bool):
    _obj['device']["hbms"]["bmu"]["enabled"] = val == True


def get_meter_list():
    return _obj['device']['meter']


def get_meter_id(meter):
    return meter['id']


def is_meter_enabled(meter):
    return meter["enabled"]


def set_meter_enabled(meter, val: bool):
    '''meter: id or meter object'''
    if isinstance(meter, int):
        for item in _obj['device']['meter']:
            if meter == item["id"]:
                item["enabled"] = val == True
    else:
        meter["enabled"] = val == True

def get_parallel_list():
    return _obj['device']['parallel']

def get_parallel_id(parallel):
    return parallel['id']

def is_parallel_enabled(parallel):
    return parallel["enabled"]

def set_parallel_enabled(parallel, val: bool):
    '''parallel: id or parallel object'''
    if isinstance(parallel, int):
        for item in _obj['device']['parallel']:
            if parallel == item["id"]:
                item["enabled"] = val == True
    else:
        parallel["enabled"] = val == True

def get_lbms_list():
    return _obj['device']['lbms']


def get_lbms_id(lbms):
    return lbms['id']


def is_lbms_enabled(lbms):
    return lbms["enabled"]

def set_lbms_enabled(lbms, val: bool):
    '''lbms: id or lbms object'''
    if isinstance(lbms, int):
        for item in _obj['device']['lbms']:
            if lbms == item["id"]:
                item["enabled"] = val == True
    else:
        lbms["enabled"] = val == True


def get_cmd_min_ms():
    return _obj['device']['cmdMinMs']


def set_cmd_min_ms(value):
    _obj['device']['cmdMinMs'] = value


def get_cmd_timeout_ms():
    return _obj['device']['cmdTimeoutMs']


def set_cmd_timeout_ms(value):
    _obj['device']['cmdTimeoutMs'] = value


def get_ui_refrash_ms():
    return _obj['ui']['refrashMs']


def set_ui_refrash_ms(value):
    _obj['ui']['refrashMs'] = value


def is_data_log_enabled():
    return _obj['dataLog']["enabled"]


def set_data_log_enabled(val: bool):
    _obj['dataLog']['enabled'] = val


def get_data_log_min_interval_s():
    return _obj['dataLog']['minIntervalS']


def set_data_log_min_interval_s(val: int):
    _obj['bdcLog']['minIntervalS'] = val

def is_bdc_log_enabled():
    return _obj['bdcLog']["enabled"]


def set_bdc_log_enabled(val: bool):
    _obj['bdcLog']['enabled'] = val


def get_bdc_log_min_interval_s():
    return _obj['bdcLog']['minIntervalS']


def set_bdc_log_min_interval_s(val: int):
    _obj['bdcLog']['minIntervalS'] = val

def is_bdc1_enabled():
    return _obj['device']['bdc1']["enabled"]

def set_bdc1_enabled(val: bool):
    _obj['device']['bdc1']['enabled'] = val

def is_bdc2_enabled():
    return _obj['device']['bdc2']["enabled"]

def set_bdc2_enabled(val: bool):
    _obj['device']['bdc2']['enabled'] = val

def is_bdc3_enabled():
    return _obj['device']['bdc3']["enabled"]

def set_bdc3_enabled(val: bool):
    _obj['device']['bdc3']['enabled'] = val

def is_bdc4_enabled():
    return _obj['device']['bdc4']["enabled"]

def set_bdc4_enabled(val: bool):
    _obj['device']['bdc4']['enabled'] = val

def is_bdc5_enabled():
    return _obj['device']['bdc5']["enabled"]

def set_bdc5_enabled(val: bool):
    _obj['device']['bdc5']['enabled'] = val

def is_bdc6_enabled():
    return _obj['device']['bdc6']["enabled"]

def set_bdc6_enabled(val: bool):
    _obj['device']['bdc6']['enabled'] = val

# CAN相关配置
def get_can_model():
    return _obj['communicationProtocol']['can']['model']

def get_can_channel():
    return _obj['communicationProtocol']['can']['index']

def get_can_index():
    return _obj['communicationProtocol']['can']['index']

def get_can_device_model():
    return _obj['communicationProtocol']['can']['device']['model']

def get_can_device_address():
    return _obj['communicationProtocol']['can']['device']['address']

def get_can_baud_rate():
    return _obj['communicationProtocol']['can']['baudrate']

def set_can_model(value):
    _obj['communicationProtocol']['can']['model'] = value

def set_can_index(value):
    _obj['communicationProtocol']['can']['index'] = value

def set_can_baud_rate(value):
    _obj['communicationProtocol']['can']['baudrate'] = value

def set_can_device_model(value):
    _obj['communicationProtocol']['can']['device']['model'] = value

def set_can_device_address(value):
    _obj['communicationProtocol']['can']['device']['address'] = value

def get_communication_protocol():
    return _obj['communicationProtocol']['communicationProtocolType']

def set_communication_protocol(value):
    _obj['communicationProtocol']['communicationProtocolType'] = value

if __name__ == "__main__":
    _CONF_FILE_NAME = "D:\jacky\CFE\MonitorBusDemo\settings.json"
    # print(init())
    # print(get_serial_port())
    # set_serial_port("COM2")
    # print(get_serial_port())
    save()
