from handler import jsonhandler
from util import crypt

# modify before release
SW_VERSION = "1.0.0"
SW_BUILT_TIME = '2024-03-20 16:15:46'
CFG_VERSION = "1.0.7"

KEY_CFG_VERSION = "version"

DEVICE_1_1 = u"SinglePhaseHybrid"
DEVICE_3_3 = u"ThreePhaseHybrid"

LANGUAGE_EN = u"English"
LANGUAGE_CN = u"Chinese"

LOG_FILE_STDOUT = "stdout"

ADMIN_MAGIC = "sBZf4saPppoxhNz8nmzkqGjxa4eOAI"
ADMIN_PW = "578666"
ADMIN_TOKEN_DEFAULT = ''

_DEF_CONF_FILE_NAME = 'ate-settings.json'

_obj = {
    KEY_CFG_VERSION: CFG_VERSION,
    "system": {
        "language": LANGUAGE_CN,
        "log.file": "monitorbus-ate-log.txt",
        "log.level": "DEBUG",
        "log.level.enum": "NOTSET,DEBUG,INFO,WARN,ERROR,CRITICAL",
        "operator": "",
        "configFile": "",
        "adminToken": ADMIN_TOKEN_DEFAULT,
        "fontSize": 12
    },
    "device": {
        "name": DEVICE_1_1,
        "port": "COM1",
        "baudrate": 9600,
        "slaveId": 17,
        "cmdMinMs": 1000,
        "cmdTimeoutMs": 3000,
        "tryTimes":3
    },
    "meter1": {
        "port": "COM2",
        "baudrate": 9600,
        "slaveId": 1,
        "cmdMinMs": 1000,
        "cmdTimeoutMs": 3000
    },
    "meter2": {
        "port": "COM3",
        "baudrate": 9600,
        "slaveId": 1,
        "cmdMinMs": 1000,
        "cmdTimeoutMs": 3000
    },
    "ate": {
        "sn": "",
        "module": "B09B0300",
        "fwVer": "",
        "ignoreItems": [],
        "standard": {
            "invTemp": {
                "min": 10.0,
                "max": 50.0
            },
            "buckBoostTemp": {
                "min": 10.0,
                "max": 50.0
            },
            "batVol": {
                "min": 390.0,
                "max": 410.0,
                "error": 0.01
            },
            "pvVol": {
                "min": 490.0,
                "max": 510.0,
                "error": 0.01
            },
            "busVol": {
                "min": 490.0,
                "max": 510.0,
                "error": 0.01
            },
            "acVol": {
                "min": 200.0,
                "max": 250.0,
                "error": 0.01
            },
            "pvCurr": {
                "min": 6.0,
                "max": 9.0,
                "timeoutS": 70,
                "error": 0.5
            },
            "batChargeCurr30": {
                "min": 5.0,
                "max": 10.0,
                "timeoutS": 70,
                "error": 0.5
            },
            "invChargePower30": {
                "min": 3000,
                "max": 4000,
                "timeoutS": 20,
                "error": 100
            },
            "batChargeCurr70": {
                "min": 15.0,
                "max": 20.0,
                "timeoutS": 70,
                "error": 0.5
            },
            "invChargePower70": {
                "min": 7000,
                "max": 8000,
                "timeoutS": 20,
                "error": 100
            },
            "batDischargeCurr30": {
                "min": 5.0,
                "max": 10.0,
                "timeoutS": 70,
                "error": 0.5
            },
            "invDischargePower30": {
                "min": 3000,
                "max": 4000,
                "timeoutS": 20,
                "error": 100
            },
            "batDischargeCurr70": {
                "min": 15.0,
                "max": 20.0,
                "timeoutS": 70,
                "error": 0.5
            },
            "invDischargePower70": {
                "min": 7000,
                "max": 8000,
                "timeoutS": 20,
                "error": 100
            },
            "epsVol": {
                "min": 225.0,
                "max": 235.0
            },
            "epsFreq": {
                "min": 49.5,
                "max": 50.5
            },
            "epsPower": {
                "min": 1350.0,
                "max": 1650.0,
                "error": 100.0
            },
            "liBatVol": {
                "min": 350.0,
                "max": 450.0
            },
            "liBatSoc": {
                "min": 45,
                "max": 50
            },
            "delaySBeforeOfflineMode": 2,
            "acidBatCurrent": 0x19
        }
    },
    "report": {
        "upload.enabled": True,
        "upload.url": "ftp://10.3.20.100/软件部/ATE测试",
        "upload.user": "anonymous",
        "upload.passwd": "",
        "upload.encoding": "gb2312",
    }
}

_is_changed = False
_is_admin = None
_current_cfg_file = _DEF_CONF_FILE_NAME
_def_obj = None


def init():
    global _obj
    global _def_obj
    global _is_changed
    global _current_cfg_file
    json_obj = jsonhandler.get_obj_from_json(_DEF_CONF_FILE_NAME)
    if json_obj != None and json_obj.get(KEY_CFG_VERSION) == _obj.get(
            KEY_CFG_VERSION):
        _obj = json_obj
        _def_obj = _obj
        cfg_file_new = get_config_file()
        if len(cfg_file_new) != 0:
            json_obj = jsonhandler.get_obj_from_json(cfg_file_new)
            if json_obj != None and json_obj.get(KEY_CFG_VERSION) == _obj.get(
                    KEY_CFG_VERSION):
                _obj = json_obj
                _current_cfg_file = cfg_file_new
    else:
        save()
        _is_changed = False
        _def_obj = _obj
    return _obj


def save(change_flag=True, save_to_default: bool = False):
    global _def_obj
    global _current_cfg_file
    global _is_changed
    if _obj:
        if change_flag:
            _is_changed = True
        if save_to_default:
            return jsonhandler.save_obj_to_json(_def_obj, _DEF_CONF_FILE_NAME)
        return jsonhandler.save_obj_to_json(_obj, _current_cfg_file)


def is_changed():
    global _is_changed
    changed = _is_changed
    _is_changed = False
    return changed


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


def get_languages():
    return [LANGUAGE_EN]


def get_devices():
    return [DEVICE_1_1, DEVICE_3_3]


def get_language():
    return _obj['system']['language']


def set_language(value):
    _obj['system']['language'] = value


def get_config_file():
    return _def_obj['system']['configFile']


def get_current_config_file():
    return _current_cfg_file


def set_config_file(value):
    _def_obj['system']['configFile'] = value


def get_font_size():
    return _obj['system']['fontSize']


def get_log_file():
    return _obj['system']['log.file']


def get_log_level():
    return _obj['system']['log.level']


def get_operator():
    return _obj['system']['operator']


def set_operator(value):
    _obj['system']['operator'] = value


def get_device_name():
    return _obj['device']['name']


def set_device_name(value):
    _obj['device']['name'] = value


def get_device_port():
    return _obj['device']['port']


def set_device_port(value):
    _obj['device']['port'] = value


def get_device_baudrate():
    return _obj['device']['baudrate']


def set_device_baudrate(value):
    _obj['device']['baudrate'] = value


def get_device_id():
    return _obj['device']['slaveId']


def set_device_id(value):
    _obj['device']['slaveId'] = value


def get_cmd_min_ms():
    return _obj['device']['cmdMinMs']


def set_cmd_min_ms(value):
    _obj['device']['cmdMinMs'] = value


def get_cmd_timeout_ms():
    return _obj['device']['cmdTimeoutMs']

def get_cmd_try_times():
    return _obj['device']['tryTimes']


def set_cmd_timeout_ms(value):
    _obj['device']['cmdTimeoutMs'] = value


def get_meter1_port():
    return _obj['meter1']['port']


def set_meter1_port(value):
    _obj['meter1']['port'] = value


def get_meter1_baudrate():
    return _obj['meter1']['baudrate']


def set_meter1_baudrate(value):
    _obj['meter1']['baudrate'] = value


def get_meter1_id():
    return _obj['meter1']['slaveId']


def set_meter1_id(value):
    _obj['meter1']['slaveId'] = value


def get_meter2_port():
    return _obj['meter2']['port']


def set_meter2_port(value):
    _obj['meter2']['port'] = value


def get_meter2_baudrate():
    return _obj['meter2']['baudrate']


def set_meter2_baudrate(value):
    _obj['meter2']['baudrate'] = value


def get_meter2_id():
    return _obj['meter2']['slaveId']


def set_meter2_id(value):
    _obj['meter2']['slaveId'] = value


def get_device_sn():
    return _obj['ate']['sn']


def set_device_sn(value: str):
    _obj['ate']['sn'] = value


def get_device_module():
    return _obj['ate']['module']


def set_device_module(value: str):
    _obj['ate']['module'] = value


def get_fw_ver():
    return _obj['ate']['fwVer']


def set_fw_ver(value: str):
    _obj['ate']['fwVer'] = value


def get_ignore_items() -> list:
    return _obj['ate']['ignoreItems']


def set_ignore_items(value: list):
    _obj['ate']['ignoreItems'] = value


def get_std_inv_temp_min():
    return _obj['ate']['standard']['invTemp']['min']


def get_std_inv_temp_max():
    return _obj['ate']['standard']['invTemp']['max']


def get_std_buck_boost_temp_min():
    return _obj['ate']['standard']['buckBoostTemp']['min']


def get_std_buck_boost_temp_max():
    return _obj['ate']['standard']['buckBoostTemp']['max']


def get_std_bat_vol_min():
    return _obj['ate']['standard']['batVol']['min']


def get_std_bat_vol_max():
    return _obj['ate']['standard']['batVol']['max']


def get_std_bat_vol_error():
    return _obj['ate']['standard']['batVol']['error']


def get_std_pv_vol_min():
    return _obj['ate']['standard']['pvVol']['min']


def get_std_pv_vol_max():
    return _obj['ate']['standard']['pvVol']['max']


def get_std_pv_vol_error():
    return _obj['ate']['standard']['pvVol']['error']


def get_std_bus_vol_min():
    return _obj['ate']['standard']['busVol']['min']


def get_std_bus_vol_max():
    return _obj['ate']['standard']['busVol']['max']


def get_std_bus_vol_error():
    return _obj['ate']['standard']['busVol']['error']


def get_std_ac_vol_min():
    return _obj['ate']['standard']['acVol']['min']


def get_std_ac_vol_max():
    return _obj['ate']['standard']['acVol']['max']


def get_std_ac_vol_error():
    return _obj['ate']['standard']['acVol']['error']


def get_std_pv_curr_min():
    return _obj['ate']['standard']['pvCurr']['min']


def get_std_pv_curr_max():
    return _obj['ate']['standard']['pvCurr']['max']


def get_std_pv_curr_timeout():
    return _obj['ate']['standard']['pvCurr']['timeoutS']


def get_std_pv_curr_error():
    return _obj['ate']['standard']['pvCurr']['error']


def get_std_bat_charge_curr_30_min():
    return _obj['ate']['standard']['batChargeCurr30']['min']


def get_std_bat_charge_curr_30_max():
    return _obj['ate']['standard']['batChargeCurr30']['max']


def get_std_bat_charge_curr_30_timeout():
    return _obj['ate']['standard']['batChargeCurr30']['timeoutS']


def get_std_bat_charge_curr_30_error():
    return _obj['ate']['standard']['batChargeCurr30']['error']


def get_std_inv_charge_power_30_min():
    return _obj['ate']['standard']['invChargePower30']['min']


def get_std_inv_charge_power_30_max():
    return _obj['ate']['standard']['invChargePower30']['max']


def get_std_inv_charge_power_30_timeout():
    return _obj['ate']['standard']['invChargePower30']['timeoutS']


def get_std_inv_charge_power_30_error():
    return _obj['ate']['standard']['invChargePower30']['error']


def get_std_bat_charge_curr_70_min():
    return _obj['ate']['standard']['batChargeCurr70']['min']


def get_std_bat_charge_curr_70_max():
    return _obj['ate']['standard']['batChargeCurr70']['max']


def get_std_bat_charge_curr_70_timeout():
    return _obj['ate']['standard']['batChargeCurr70']['timeoutS']


def get_std_bat_charge_curr_70_error():
    return _obj['ate']['standard']['batChargeCurr70']['error']


def get_std_inv_charge_power_70_min():
    return _obj['ate']['standard']['invChargePower70']['min']


def get_std_inv_charge_power_70_max():
    return _obj['ate']['standard']['invChargePower70']['max']


def get_std_inv_charge_power_70_timeout():
    return _obj['ate']['standard']['invChargePower70']['timeoutS']


def get_std_inv_charge_power_70_error():
    return _obj['ate']['standard']['invChargePower70']['error']


def get_std_bat_discharge_curr_30_min():
    return _obj['ate']['standard']['batDischargeCurr30']['min']


def get_std_bat_discharge_curr_30_max():
    return _obj['ate']['standard']['batDischargeCurr30']['max']


def get_std_bat_discharge_curr_30_timeout():
    return _obj['ate']['standard']['batDischargeCurr30']['timeoutS']


def get_std_bat_discharge_curr_30_error():
    return _obj['ate']['standard']['batDischargeCurr30']['error']


def get_std_inv_discharge_power_30_min():
    return _obj['ate']['standard']['invDischargePower30']['min']


def get_std_inv_discharge_power_30_max():
    return _obj['ate']['standard']['invDischargePower30']['max']


def get_std_inv_discharge_power_30_timeout():
    return _obj['ate']['standard']['invDischargePower30']['timeoutS']


def get_std_inv_discharge_power_30_error():
    return _obj['ate']['standard']['invDischargePower30']['error']


def get_std_bat_discharge_curr_70_min():
    return _obj['ate']['standard']['batDischargeCurr70']['min']


def get_std_bat_discharge_curr_70_max():
    return _obj['ate']['standard']['batDischargeCurr70']['max']


def get_std_bat_discharge_curr_70_timeout():
    return _obj['ate']['standard']['batDischargeCurr70']['timeoutS']


def get_std_bat_discharge_curr_70_error():
    return _obj['ate']['standard']['batDischargeCurr70']['error']


def get_std_inv_discharge_power_70_min():
    return _obj['ate']['standard']['invDischargePower70']['min']


def get_std_inv_discharge_power_70_max():
    return _obj['ate']['standard']['invDischargePower70']['max']


def get_std_inv_discharge_power_70_timeout():
    return _obj['ate']['standard']['invDischargePower70']['timeoutS']


def get_std_inv_discharge_power_70_error():
    return _obj['ate']['standard']['invDischargePower70']['error']


def get_std_eps_vol_min():
    return _obj['ate']['standard']['epsVol']['min']


def get_std_eps_vol_max():
    return _obj['ate']['standard']['epsVol']['max']


def get_std_eps_freq_min():
    return _obj['ate']['standard']['epsFreq']['min']


def get_std_eps_freq_max():
    return _obj['ate']['standard']['epsFreq']['max']


def get_std_eps_power_min():
    return _obj['ate']['standard']['epsPower']['min']


def get_std_eps_power_max():
    return _obj['ate']['standard']['epsPower']['max']


def get_std_eps_power_error():
    return _obj['ate']['standard']['epsPower']['error']


def get_std_li_bat_vol_min():
    return _obj['ate']['standard']['liBatVol']['min']


def get_std_li_bat_vol_max():
    return _obj['ate']['standard']['liBatVol']['max']


def get_std_li_bat_soc_min():
    return _obj['ate']['standard']['liBatSoc']['min']


def get_std_li_bat_soc_max():
    return _obj['ate']['standard']['liBatSoc']['max']


def get_std_delay_s_before_offline_mode():
    return _obj['ate']['standard']['delaySBeforeOfflineMode']


def get_std_acid_bat_current():
    return _obj['ate']['standard']['acidBatCurrent']


def is_report_upload_enabled():
    return _obj['report']['upload.enabled']


def get_report_upload_url():
    return _obj['report']['upload.url']


def get_report_upload_user():
    return _obj['report']['upload.user']


def get_report_upload_passwd():
    return _obj['report']['upload.passwd']


def get_report_upload_encoding():
    return _obj['report']['upload.encoding']


if __name__ == "__main__":
    _DEF_CONF_FILE_NAME = "D:\workspcae-python\ShineBusPlus\settings.json"
    print(init())
