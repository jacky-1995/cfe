import logging,re
from bean.powerflow import BatIconStatus, Flow, IconStatus, FlowStatus
from processor import ainverterprocessor
from handler import acmdhandler, timehandler
from protocol.canprotocol import Protocol, PDUID, find_pduid_pos,extend_enum
from bean.iteminfo import DEF_VAL_TEXT, ItemInfo, VTYPE, DEF_BUTTON_TEXT,DATETIME_F_HH_MM,DEF_BUTTON_TEXT_RESTORE
from bean.alarminfo import ID_DEV_FAULT_START, ID_DEV_WARNING_START, REV_ALARM_NUM, ID_DEV_HBMS_FAULT_START,ID_DEV_BDC_FAULT_START, Alarm, ALARM_TYPE
from handler import confighandler as cfg
from util import trans,file
from bidict import bidict
from bean.unit import *
from controller import baseinfogroupboxctl
from enum import Enum
from dataclasses import dataclass
from typing import List, Any



THRESHOLD_V_BAT = 38
THRESHOLD_P_GRID_EXPORT = 50

AT_STATUS_RUNNING = u"Running"
AT_STATUS_OK = u"OK"

AT_STATUS_FAIL = u"Fail"
DEF_SN_10 = '9876543210'
DEF_SN_14 = '00000000000000'
def extract_trailing_numbers(input_data):
    """
    提取字符串或枚举成员名称末尾由下划线连接的数字序列
    
    Args:
        input_data (str or Enum): 待处理的字符串或枚举成员，例如 "POLL_PARM_0_59" 或 PDUID.POLL_PARM_0_59
        
    Returns:
        str or None: 返回提取到的数字序列（如 "0_59"），未匹配到则返回 None
    """
    # 1. 判断输入类型：如果是枚举，取其 name；如果是字符串，直接使用
    if isinstance(input_data, Enum):
        target_str = input_data.name
    elif isinstance(input_data, str):
        target_str = input_data
    else:
        raise TypeError("输入类型必须是 字符串(str) 或 枚举成员(Enum)")

    # 2. 正则匹配逻辑
    num_pattern = re.compile(r'_(\d+(?:_\d+)*)$')
    match = num_pattern.search(target_str)
    
    return match.group(1) if match else None


@dataclass
class TableData:
    headers: List[str]
    rows: List[List[Any]]
    items: List[Any]
    device_name:str

class Processor(ainverterprocessor.Processor):

    def __init__(self,
                 handler: acmdhandler.Handler = None,
                 protocol: Protocol = None) -> None:
        super().__init__(handler, protocol)
        self._at_step_dic = self._get_at_step_dic()
        self._decimals_dic = self._get_decimals_dic()
        self._translate_dic = self._get_translate_dic()
        self._bidic = self._get_bidic()
        self._special_dic = self._get_special_dic()
        self._alarm_dic = self._get_alarm_dic()
        self._mutiple_cmd_dic = self._get_mutiple_cmd_dic()
        self.ON_OFF_LIST = [u"Off", u"On"]

    def pdu_get(self, id, sn: str = None):
        value = super().pdu_get(id, sn)
        try:
            if id in self._decimals_dic:
                return value / pow(10, self._decimals_dic[id])
                # if id == PDUID.REAL_BASE_INV_AC_CURR_PORT_58:
                #     if self.check_is_ct_type():
                #         self._decimals_dic[id] = 1
                #     else:
                #         self._decimals_dic[id] = 2
            elif id in self._translate_dic:
                return self._translate_dic[id][value]
            elif id in self._bidic:
                return self._bidic[id][value]
            elif id in self._special_dic:
                return self._special_dic[id]["get"](value)
            else:
                pass
        except:
            pass
        return value

    def pdu_set(self, id, *args, index=0):
        '''index is for args'''
        if id in self._decimals_dic:
            value = int(args[index] * pow(10, self._decimals_dic[id]))
        elif id in self._bidic:
            value = self._bidic[id].inverse[args[index]]
        elif id in self._special_dic:
            value = self._special_dic[id]["set"](args[index])
        else:
            if len(args) > index:
                value = args[index]
            else:
                value = args
        if not isinstance(value, tuple):
            value = (value, )
        # cmd can in mutiple dic and others
        if id in self._mutiple_cmd_dic:
            for i, mid in enumerate(self._mutiple_cmd_dic[id]):
                if not self.pdu_set(mid, *value, index=i):
                    return False
                    # pass
            return True
        return super().pdu_set(id, *value)

    def exec_debug_cmd(self, cmd: str):
        result = self.exec_simple_cmd(bytes.fromhex(cmd))
        return result.hex(sep=' ')

    def set_sn(self, value: str):
        if len(value) == 10:
            return self.pdu_set(PDUID.PARM_BASE_INV_SN_13_17, value)
        else:
            if self.pdu_set(PDUID.PARM_BASE_INV_SN_13_17, DEF_SN_10):
                return self.pdu_set(PDUID.PARM_INV_SN_180_186, value)
        return False

    def get_sn(self):
        if self.pdu_set(PDUID.POLL_PARM_0_59):
            sn = self.pdu_get(PDUID.PARM_BASE_INV_SN_13_17)
            if sn == DEF_SN_10:
                if self.pdu_set(PDUID.POLL_PARM_180_239):
                    sn = self.pdu_get(PDUID.PARM_INV_SN_180_186)
                    if sn == DEF_SN_14 or sn == None:
                        sn = DEF_SN_10
            return sn
        return None

    def set_com_address(self, value: int):
        return self.pdu_set(PDUID.PARM_HMI_COM_ADDR_30, value)

    def set_on_off(self, is_on: bool = True):
        return self.pdu_set(PDUID.PARM_RM_ON_OFF_53, 1 if is_on else 0)

    def set_sys_time(self, *args):
        return self.pdu_set(PDUID.VIRTUAL_SYS_TIME, *args)

    def get_sys_time(self):
        if self.pdu_set(PDUID.POLL_PARM_0_59):
            return self.pdu_get(PDUID.PARM_HMI_SYS_TIME_35_40)
        return None

    def poll_real_bms(self, slave_id):
        return super().pdu_set(PDUID.POLL_REAL_BMS_60_119, slave_id)

    def poll_real_meter(self, slave_id):
        if super().pdu_set(PDUID.POLL_REAL_METER_60_119, slave_id):
            if super().pdu_set(PDUID.POLL_PRODUCT_METER_60_119, slave_id):
                return True
        return False

    def poll_meter_info(self, slave_id):
        super().pdu_set(PDUID.POLL_REAL_METER_60_119, slave_id)

    def get_meter2_power(self):
        return self.pdu_get(PDUID.REAL_METER2_ACTIVE_W_68)
    
    def get_meter3_power(self):
        return self.pdu_get(PDUID.REAL_METER3_ACTIVE_W_68)
    
    def poll_meter2_power(self):
        return super().pdu_set(PDUID.POLL_REAL_METER2_68, 2)
    
    def poll_meter3_power(self):
        return super().pdu_set(PDUID.POLL_REAL_METER3_68, 3)
    
    def poll_parallel_info(self, parallel_id):
        return super().pdu_set(PDUID.POLL_REAL_PARALLEL_INFO_60_119, parallel_id)
    
    def poll_bdc_info(self, bdc_id ,bdc_index):
        reg_start = 240 + 240 * bdc_index
        if super().pdu_set(PDUID.POLL_REAL_BDC_INFO_240_299, bdc_id ,reg_start):
            return super().pdu_set(PDUID.POLL_REAL_BDC_INFO_300_359,
                                   bdc_id, reg_start + 60)
    
    def poll_lbms_bcu(self, lbms_id):
        return super().pdu_set(PDUID.POLL_REAL_LBMS_BCU_INFO_60_119, lbms_id)

    def poll_real_auto_test(self):
        super().pdu_set(PDUID.POLL_REAL_180_239)

    def set_chip_select(self, value: int):
        return self.pdu_set(PDUID.PARM_BASE_CHIP_SELECT_23, value)

    def set_chip_addr(self, value: int):
        return self.pdu_set(PDUID.PARM_BASE_VAR_ADDR_24, value)

    def get_chip_value(self):
        if super().pdu_set(PDUID.POLL_PARM_0_59):
            return self.pdu_get(PDUID.PARM_BASE_VAR_VAL_25)
        return None

    def set_en_auto_test(self, value: bool):
        return self.pdu_set(PDUID.PARM_SP_EN_AUTO_TEST_127, value)

    def get_formated_debug_cmd(self, *args):
        cmd = self.get_formated_cmd(PDUID.DEBUG, *args)
        #print(cmd.hex(sep=' '))
        if cmd:
            return cmd.hex(sep=' ')

    def poll_hbms_cfg(self):
        return super().pdu_set(PDUID.POLL_REAL_HBMS_CFG_60_119, 0xA0)

    def poll_hbms_bams(self, index):
        return super().pdu_set(PDUID.POLL_REAL_HBMS_BAMS_60_119, 0x90 + index)

    def poll_hbms_bcu(self, bams_index, bcu_index):
        reg_start = 60 + 240 * bams_index
        if super().pdu_set(PDUID.POLL_REAL_HBMS_BCU_60_119, 0x70 + bcu_index,
                           reg_start):
            return super().pdu_set(PDUID.POLL_REAL_HBMS_BCU_120_179,
                                   0x70 + bcu_index, reg_start + 60)

    def poll_hbms_bmu(self, bams_index, bcu_index, bmu_index):
        reg_start = 60 + 120 * bams_index * bcu_index
        return super().pdu_set(PDUID.POLL_REAL_HBMS_BMU_60_119,
                               0x50 + bmu_index, reg_start)
    
    def get_meter_data(self):
        return self.pdu_get(PDUID.PARM_BASE_EN_METER_7)

    def get_hbms_vol_tuple(self):
        return self.pdu_get(PDUID.REAL_HBMS_BMU_CELL_VOL_60_89)
    
    def get_hbms_temp_tuple(self):
        return self.pdu_get(PDUID.REAL_HBMS_BMU_CELL_TEMP_90_113)

    def get_hbms_bams_count(self):
        count = self.pdu_get(PDUID.REAL_HBMS_CFG_HEAP_NUM_60)
        return 0 if count == None else count

    def get_hbms_bcu_count(self):
        count = self.pdu_get(PDUID.REAL_HBMS_CFG_PACK_NUM_61)
        return 0 if count == None else count

    def get_hbms_bmu_count(self):
        count = self.pdu_get(PDUID.REAL_HBMS_CFG_PACK_MOD_NUM_62)
        return 0 if count == None else count

    def get_hbms_vol_count(self):
        count = self.pdu_get(PDUID.REAL_HBMS_CFG_MOD_CELL_VOL_NUM_63)
        return 0 if count == None else count

    def get_hbms_temp_count(self):
        count = self.pdu_get(PDUID.REAL_HBMS_CFG_MOD_TEMP_NUM_64)
        return 0 if count == None else count
    
    # def check_is_ct_type(self):
    #     return self.pdu_get(PDUID.PARM_BASE_EN_METER_7) == 0

    def get_meter2_en_id(self):
        return(trans.get_bits(self.pdu_get(PDUID.PARM_BASE_EN_METER_7), 1, 1) == 1)
    
    def get_meter3_en_id(self):
        return(trans.get_bits(self.pdu_get(PDUID.PARM_BASE_EN_METER_7), 2, 1) == 1)

    def log_data(self):
        self.log_item_info(*self.get_real_base_info(cfg.get_device_name()),
                           *self.get_power_flow_info())
        
    def log_bdc(self):
        self.log_item_info_bdc(*self.get_bdc_info())


    def get_real_base_info(self, machine_type: str = cfg.get_device_name()):
        '''return: [ItemInfo]'''
        items = []
        # Device_Type = self.pdu_get(PDUID.PARM_BASE_DTC_0)
        # base
        items.append(ItemInfo(PDUID.NULL, u"System Info", type=VTYPE.TITLE))
        items.append(ItemInfo(PDUID.PARM_BASE_MODULE_LOW_2_CAPCITY, u"Model"))
        items.append(
            ItemInfo(PDUID.PARM_BASE_MODULE_LOW_2_SAFETY, u"Certification"))
        items.append(ItemInfo(PDUID.PARM_BASE_INV_SN_13_17, u"Serial Number", length=10))
        items.append(ItemInfo(PDUID.PARM_PT_SW_VER_84_86, u"Software Version"))
        items.append(ItemInfo(PDUID.VIRTUAL_FW_VER, u"Firmware Version"))
        items.append(ItemInfo(PDUID.REAL_BASE_ARM_FW_VER_400_403, u"Chip1 Software Version"))
        items.append(ItemInfo(PDUID.REAL_BASE_AC_DSP_FW_VER_404_407, u"Chip2 Software Version"))
        items.append(ItemInfo(PDUID.REAL_BASE_DC_DSP_FW_VER_408_411, u"Chip3 Software Version"))
        items.append(ItemInfo(PDUID.REAL_BASE_CHIP4_VER_412_415, u"Chip4 Software Version"))
        items.append(ItemInfo(PDUID.REAL_BASE_CHIP5_VER_416_419, u"Chip5 Software Version"))
        if(machine_type == cfg.DEVICE_AIO):
            items.append(ItemInfo(PDUID.REAL_BASE_PV_SOFT_VER_444_447, u"PV Software Version"))
        items.append(
            ItemInfo(PDUID.PARM_BASE_BAT_SN_8_12, u"BAT Serial Number"))
        items.append(ItemInfo(PDUID.PARM_BASE_BMS_VER_18, u"BMS FW Version"))
        items.append(ItemInfo(PDUID.REAL_BASE_PARALLEL_TYPE_29, u"Parallel output mode"))
        # grid
        items.append(ItemInfo(PDUID.NULL, u"Grid Info", type=VTYPE.TITLE))
        items.append(
            ItemInfo(PDUID.REAL_BASE_GRID_VOL_5, u"Grid Voltage", unit=UNIT_V))
        items.append(
            ItemInfo(PDUID.REAL_BASE_INV_AC_CURR_PORT_58,
                     u"Grid Export Current",
                     unit=UNIT_A))
        items.append(
            ItemInfo(PDUID.REAL_BASE_GRID_FREQ_13,
                     u"AC Frequency",
                     unit=UNIT_HZ))
        items.append(
            ItemInfo(PDUID.REAL_BASE_GRID_W_30, u"Grid Power", unit=UNIT_W))
        items.append(
            ItemInfo(PDUID.REAL_BASE_GRID_VA_43,
                     u"Grid PAC Apparent Power",
                     unit=UNIT_VA))
        # inter
        items.append(ItemInfo(PDUID.NULL, u"Inter Info", type=VTYPE.TITLE))
        items.append(
            ItemInfo(PDUID.REAL_BASE_INV_OP_W_24,
                     u"AC Output Power",
                     unit=UNIT_W))
        items.append(
            ItemInfo(PDUID.REAL_BASE_GRID_EXPORT_CURR_10,
                     u"AC Port Current",
                     unit=UNIT_A))
        items.append(
            ItemInfo(PDUID.REAL_BASE_BUS_VOL_P_3, u"BUS Voltage", unit=UNIT_V))
        # items.append(
        #     ItemInfo(PDUID.REAL_BASE_BUS_VOL_N_4,
        #              u"N BUS Voltage",
        #              unit=UNIT_V))
        items.append(
            ItemInfo(PDUID.REAL_BASE_BUS_VOL_15, u"H BUS Voltage",
                     unit=UNIT_V))
        items.append(
            ItemInfo(PDUID.REAL_BASE_INV_TEMP_41,
                     u"Inv Temperature",
                     unit=UNIT_CELSIUS))
        items.append(
            ItemInfo(PDUID.REAL_BASE_CHG_TEMP_55,
                     u"DC H side temp",
                     unit=UNIT_CELSIUS))
        # print(Device_Type == "PROECO")
        # if(Device_Type == "Gen3Plus"):
        #     items.append(ItemInfo(PDUID.REAL_BASE_AMBIENT_TEMP_23,
        #                 u"Ambient Temperature",
        #                 unit=UNIT_CELSIUS))
        # elif(Device_Type == "PROECO"):
        items.append(ItemInfo(PDUID.REAL_BASE_AMBIENT_TEMP_23,
                        u"Ambient temp/DC L side temp",
                        unit=UNIT_CELSIUS))
        if cfg.get_device_name() == cfg.DEVICE_AIO:
            items.append(ItemInfo(PDUID.REAL_MPPT_NTC1_241,
                        u"MPPT_NTC1",
                        unit=UNIT_CELSIUS))
            items.append(ItemInfo(PDUID.REAL_MPPT_NTC2_242,
                        u"MPPT_NTC2",
                        unit=UNIT_CELSIUS))
        # else:
        #     pass
        #items.append(ItemInfo(PDUID.NULL, "", type=VTYPE.TITLE))
        # fault
        items.append(
            ItemInfo(PDUID.NULL, "System Status Word Info", type=VTYPE.TITLE))
        items.append(
            ItemInfo(PDUID.REAL_FAULT_MSG_217,
                     u"Special/Gird Side Abnormal Message"))
        items.append(
            ItemInfo(PDUID.REAL_FAULT_MSG_218, u"Grid Side Abnormal Message"))
        items.append(
            ItemInfo(PDUID.REAL_FAULT_MSG_219,
                     u"Grid/EPS Side Abnormal Message"))
        items.append(
            ItemInfo(PDUID.REAL_FAULT_MSG_220,
                     u"Battery Side Abnormal Message"))
        items.append(
            ItemInfo(PDUID.REAL_FAULT_MSG_221, u"PV Side Abnormal Message"))
        items.append(
            ItemInfo(PDUID.REAL_FAULT_MSG_222, u"System Fault Message"))
        items.append(
            ItemInfo(PDUID.REAL_FAULT_MSG_223, u"System Fault Message"))
        items.append(
            ItemInfo(PDUID.REAL_FAULT_MSG_224, u"Other Warning Message"))
        items.append(
            ItemInfo(PDUID.REAL_FAULT_MSG_215, u"Parallel Fault Message"))
        # other
        items.append(ItemInfo(PDUID.NULL, u"Other Info", type=VTYPE.TITLE))
        # items.append(
        #     ItemInfo(PDUID.REAL_BASE_INV_PF_OP_16,
        #              u"Inverter Power Factor Output"))
        items.append(
            ItemInfo(PDUID.REAL_BASE_EPS_BACKUP_W_31,
                     u"Offgrid Power",
                     unit=UNIT_W))
        # items.append(
        #     ItemInfo(PDUID.REAL_BASE_RUN_TIME_TTL_47_48,
        #              u"Total Running Time",
        #              unit=UNIT_S))
        items.append(ItemInfo(PDUID.PARM_BASE_USB_TYPE_22, u"USB Type"))
        # load
        items.append(ItemInfo(PDUID.NULL, u"Load Info", type=VTYPE.TITLE))
        items.append(
            ItemInfo(PDUID.REAL_BASE_LOAD_W_42, u"Load Power", unit=UNIT_W))
        items.append(
            ItemInfo(PDUID.REAL_BASE_OP_VOL_53, u"Output Voltage",
                     unit=UNIT_V))
        items.append(
            ItemInfo(PDUID.REAL_BASE_OP_FREQ_54,
                     u"Output Frequency",
                     unit=UNIT_HZ))
        # pv
        items.append(ItemInfo(PDUID.NULL, u"PV Info", type=VTYPE.TITLE))
        items.append(
            ItemInfo(PDUID.REAL_BASE_PV1_VOL_1, u" PV1 Voltage", unit=UNIT_V))
        items.append(
            ItemInfo(PDUID.REAL_BASE_PV1_CURR_8, u"PV1 Current", unit=UNIT_A))
        items.append(
            ItemInfo(PDUID.REAL_BASE_PV1_W_18, u"PV1 Power", unit=UNIT_W))
        items.append(
            ItemInfo(PDUID.REAL_BASE_PV2_VOL_2, u"PV2 Voltage", unit=UNIT_V))
        items.append(
            ItemInfo(PDUID.REAL_BASE_PV2_CURR_9, u"PV2 Current", unit=UNIT_A))
        items.append(
            ItemInfo(PDUID.REAL_BASE_PV2_W_20, u"PV2 Power", unit=UNIT_W))
        if(machine_type == cfg.DEVICE_AIO):
            items.append(
                ItemInfo(PDUID.REAL_BASE_PV3_VOL_420, u"PV3 Voltage", unit=UNIT_V))
            items.append(
                ItemInfo(PDUID.REAL_BASE_PV3_CURR_421, u"PV3 Current", unit=UNIT_A))
            items.append(
                ItemInfo(PDUID.REAL_BASE_PV3_W_422, u"PV3 Power", unit=UNIT_W))
            items.append(
                ItemInfo(PDUID.REAL_BASE_PV4_VOL_423, u"PV4 Voltage", unit=UNIT_V))
            items.append(
                ItemInfo(PDUID.REAL_BASE_PV4_CURR_424, u"PV4 Current", unit=UNIT_A))
            items.append(
                ItemInfo(PDUID.REAL_BASE_PV4_W_425, u"PV4 Power", unit=UNIT_W))
            items.append(
                ItemInfo(PDUID.REAL_BASE_PV5_VOL_426, u"PV5 Voltage", unit=UNIT_V))
            items.append(
                ItemInfo(PDUID.REAL_BASE_PV5_CURR_427, u"PV5 Current", unit=UNIT_A))
            items.append(
                ItemInfo(PDUID.REAL_BASE_PV5_W_428, u"PV5 Power", unit=UNIT_W))
            items.append(
                ItemInfo(PDUID.REAL_BASE_PV6_VOL_429, u"PV6 Voltage", unit=UNIT_V))
            items.append(
                ItemInfo(PDUID.REAL_BASE_PV6_CURR_430, u"PV6 Current", unit=UNIT_A))
            items.append(
                ItemInfo(PDUID.REAL_BASE_PV6_W_431, u"PV6 Power", unit=UNIT_W))
            items.append(
                ItemInfo(PDUID.REAL_BASE_EXTERNAL_PV1_VOL_432, u"External PV1 Voltage", unit=UNIT_V))
            items.append(
                ItemInfo(PDUID.REAL_BASE_EXTERNAL_PV1_CURR_433, u"External PV1 Current", unit=UNIT_A))
            items.append(
                ItemInfo(PDUID.REAL_BASE_EXTERNAL_PV1_W_434, u"External PV1 Power", unit=UNIT_W))
            items.append(
                ItemInfo(PDUID.REAL_BASE_EXTERNAL_PV2_VOL_435, u"External PV2 Voltage", unit=UNIT_V))
            items.append(
                ItemInfo(PDUID.REAL_BASE_EXTERNAL_PV2_CURR_436, u"External PV2 Current", unit=UNIT_A))
            items.append(
                ItemInfo(PDUID.REAL_BASE_EXTERNAL_PV2_W_437, u"External PV2 Power", unit=UNIT_W))
            
        # battery
        items.append(ItemInfo(PDUID.NULL, u"Battery Info", type=VTYPE.TITLE))
        if cfg.get_device_name() == cfg.DEVICE_BR:
            items.append(
            ItemInfo(PDUID.REAL_BASE_BAT_W_52, u"Battery Power", unit=UNIT_W))
        else:
            items.append(
                ItemInfo(PDUID.REAL_BASE_BAT_VOL_50,
                        u"Battery Voltage",
                        unit=UNIT_V))
            items.append(
                ItemInfo(PDUID.REAL_BASE_BAT_CURR_51,
                        u"Battery Current",
                        unit=UNIT_A))
            items.append(
                ItemInfo(PDUID.REAL_BASE_BAT_W_52, u"Battery Power", unit=UNIT_W))
            items.append(
                ItemInfo(PDUID.REAL_BASE_BAT_PERCENT_59,
                        u"Battery Percentage",
                        unit=UNIT_PERCENT))
            items.append(
                ItemInfo(PDUID.REAL_BASE_BAT_TEMP_56,
                        u"Battery Temperature",
                        unit=UNIT_CELSIUS))
        # energy today
        items.append(
            ItemInfo(PDUID.NULL, u"Energy Today Info", type=VTYPE.TITLE))
        items.append(
            ItemInfo(PDUID.REAL_BASE_PV1_KWH_17,
                     u"PV1 Energy Today",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_PV2_KWH_19,
                     u"PV2 Energy Today",
                     unit=UNIT_KWH))
        if(machine_type == cfg.DEVICE_AIO):
            items.append(
                ItemInfo(PDUID.REAL_BASE_PV3_KWH_438,u"PV3 Energy Today",unit=UNIT_KWH))
            items.append(
                ItemInfo(PDUID.REAL_BASE_PV4_KWH_439,u"PV4 Energy Today",unit=UNIT_KWH))
            items.append(
                ItemInfo(PDUID.REAL_BASE_PV5_KWH_440,u"PV5 Energy Today",unit=UNIT_KWH))
            items.append(
                ItemInfo(PDUID.REAL_BASE_PV6_KWH_441,u"PV6 Energy Today",unit=UNIT_KWH))
            items.append(
            ItemInfo(PDUID.REAL_BASE_EXTERNAL_PV1_KWH_442,
                     u"External PV1 Energy Today",
                     unit=UNIT_KWH))
            items.append(
                ItemInfo(PDUID.REAL_BASE_EXTERNAL_PV2_KWH_443,
                        u"External PV2 Energy Today",
                        unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_GRID_KWH_OUT_25,
                     u"Export Energy Today",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_GRID_KWH_IN_26,
                     u"Import Energy Today",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_CHG_KWH_36,
                     u"Charge Energy Today",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_DCHG_KWH_37,
                     u"Discharge Energy Today",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_INV_OUT_KWH_44,
                     u"Inverter Energy Out Today",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_AC_CHG_KWH_35,
                     u"AC Charge Energy Today",
                     unit=UNIT_KWH))
        # energy total
        items.append(
            ItemInfo(PDUID.NULL, u"Energy Total Info", type=VTYPE.TITLE))
        items.append(
            ItemInfo(PDUID.REAL_BASE_PV_kWH_11_12,
                     u"PV Energy Total",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_GRID_KWH_TTL_21_22,
                     u"Export Energy Total",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_GRID_KWH_IN_TTL_32_33,
                     u"Import Energy Total",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_BAT_DCHG_KWH_6_7,
                     u"Battery Charge Discharge Energy Total",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_BAT_CHARGE_KWH_TTL_194_195,
                     u"Battery Charge Energy Total",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_BAT_DISCHARGE_KWH_TTL_196_197,
                     u"Battery Discharge Energy Total",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_INV_OUT_KWH_TTL_45_46,
                     u"Inverter Energy Out Total",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_AC_CHG_KWH_TTL_27_28,
                     u"AC Charge Energy Total",
                     unit=UNIT_KWH))
        # for align
        # items.append(ItemInfo(PDUID.NULL, "", type=VTYPE.TITLE))
        return items
    # 生成测试页面的组件
    def get_test_base_info(self, machine_type: str = cfg.get_device_name()):
        '''return: [ItemInfo]'''
        items = []
        items.append(ItemInfo(PDUID.NULL, u"Test Info", type=VTYPE.TITLE))
        # items.append(ItemInfo(PDUID.PARM_BASE_MODULE_LOW_2_SAFETY, u"随便写写"))
        items.append(ItemInfo(PDUID.PARM_TEST, u"随便写写", is_dynamic=True))
        return items
    
    # ------------------------------------------------------------------
    # helper for new table widget requirement
    @classmethod
    def make_table_from_items(cls, processor, items,device_name, include_pos: bool = True, max_rows: int = 0):
        '''Produce ``(headers, rows)`` from a sequence of ``ItemInfo``.

        ``processor`` is used to read values via ``pdu_get``; callers
        should pass the actual ``Processor`` instance (``self``) when
        invoking.  ``max_rows`` caps the number of data rows returned.
        This method is a classmethod to allow reuse in other controllers
        without duplicating formatting logic.
        '''
        headers = [u"Name", u"Address", u"Value", u"Unit", u"Max", u"Min"]
        rows = []
        count = 0

        for it in items:
            if it.id is None or it.id == PDUID.NULL:
                continue
            try:
                val = processor.pdu_get(it.id)
            except Exception:
                val = None

            # 初始化 disp 为 '0'（如果需要字符串类型）或 0（数值类型），根据你的实际使用场景选择
            # 推荐用字符串 '0'，因为正常逻辑下 disp 是字符串格式（如 "12.34"、"56"）
            disp = '0'  # 核心：初始值直接设为目标值，而非临时 0
            if val is not None:
                try:
                    if getattr(it, 'decimals', 0):
                        # 有小数位配置时，按格式处理
                        disp = f"{val / (10 ** it.decimals):.{it.decimals}f}"
                    else:
                        # 无小数位配置时，转为字符串
                        disp = str(val)
                except Exception:
                    # 处理过程中出现异常（如数值计算错误），强制设为 '0'
                    disp = '0'

            # 若 val 为 None，不进入 if 分支，disp 保持初始的 '0'
                # if it.unit:
                #     disp = f"{disp} {it.unit}"
            addr = ''
            if include_pos:
                addr = it.address
                # try:
                #     pos = find_pduid_pos(it.id)
                #     addr = str(pos) if pos is not None else ''
                # except Exception:
                #     addr = ''
            rows.append([it.label, addr, disp, it.unit, it.max_val, it.min_val])
            # count += 1
            # if count >= max_rows:
            #     break
        return TableData(headers=headers, rows=rows, items=items ,device_name=device_name)

    def get_test_table_data(self, machine_type: str = cfg.get_device_name()):
        '''return: (headers, rows) derived from a few real-base items.'''
        try:
            items = self.get_real_base_info(machine_type)
        except Exception:
            items = []
        return Processor.make_table_from_items(self, items)

    # 随机抽选函数
    def random_select_items(self,items: list[ItemInfo], select_count: int) -> list[ItemInfo]:
        import random
        """
        从 ItemInfo 列表中随机抽选指定数量的元素
        
        Args:
            items: ItemInfo 列表
            select_count: 要抽取的数量
        
        Returns:
            随机选中的 ItemInfo 列表
        """
        # 处理边界情况：如果抽取数量大于列表长度，返回全部元素
        if select_count >= len(items):
            return items.copy()
        # 随机抽取指定数量的元素（不重复）
        return random.sample(items, select_count)
    
    # 获取通用树的item
    def get_summarized_information_table_data(self, machine_type: str = cfg.get_device_name()):
        '''return: [ItemInfo]'''
        items = []
        # Device_Type = self.pdu_get(PDUID.PARM_BASE_DTC_0)
        # base
        # items.append(ItemInfo(PDUID.NULL, u"System Info", type=VTYPE.TITLE, unit=UNIT_V))
        items.append(ItemInfo(PDUID.SUMMARIZED_INFORMATION_SN_1, u"SN", unit=UNIT_V))
        items.append(
            ItemInfo(PDUID.SUMMARIZED_INFORMATION_HW_2, u"HW", unit=UNIT_V))
        items.append(ItemInfo(PDUID.SUMMARIZED_INFORMATION_SW_3, u"SW", unit=UNIT_V, length=10))
        items.append(ItemInfo(PDUID.SUMMARIZED_INFORMATION_SYSRUNTIME_4, u"SysRunTime", unit=UNIT_V))
        items.append(ItemInfo(PDUID.SUMMARIZED_INFORMATION_DEVADDR_5, u"DevAddr", unit=UNIT_V))
        items = self.random_select_items(items, 3)
        info = Processor.make_table_from_items(self, items,machine_type)
        return info

    def get_summarized_information_table_data2(self, machine_type: str = cfg.get_device_name()):
        parser = file.CanConfigTableFileParser(csv_file=r'D:\jacky\CFE\CanTest\ConfigTable\BMUSampData16s.csv')
        data = parser._parse_csv()
        data = self.random_select_items(data, 20)
        items = []
        # 1. 先收集所有需要生成的新名字
        new_enum_names = []
        parsed_entries = [] # 暂存解析好的数据

        for entry in data:
            try:
                addr = int(entry.get('Address', 0))
            except (ValueError, KeyError, TypeError):
                continue

            label = entry.get('参数名称', "Unknown")
            name = entry.get('Name', 'Unknown')
            
            # 生成唯一的枚举名
            enum_name = f"{name}_{addr}_{addr}"
            
            # 暂存数据
            parsed_entries.append({
                'addr': addr,
                'label': label,
                'name': name,
                'enum_name': enum_name,
                'entry': entry
            })
            new_enum_names.append(enum_name)

        # 2. 一次性扩展枚举类（关键修改：只扩展一次）
        ExtendedPDUID = extend_enum(PDUID, new_enum_names)

        # 3. 利用扩展后的枚举类创建 ItemInfo
        for info in parsed_entries:
            entry = info['entry']
            
            # 处理单位
            unit = entry.get('Unit', '')
            if unit == 'null': unit = ''
            
            # 处理最值
            try: max_val = float(entry['Max']) if entry.get('Max') else None
            except: max_val = None
            try: min_val = float(entry['Min']) if entry.get('Min') else None
            except: min_val = None

            # 关键修改：从新的枚举类中获取成员实例
            pduid_member = ExtendedPDUID[info['enum_name']]
            
            # print(f"Success: {pduid_member.name} (Value: {pduid_member.value})")
            item = ItemInfo(pduid_member, info['name'], unit=unit, max_val=max_val, min_val=min_val,address=info['addr'])
            items.append(item)
        
        info = Processor.make_table_from_items(self, items,machine_type)
        return info

    def get_power_flow_info(self):
        '''return: [ItemInfo]'''
        items = []
        items.append(
            ItemInfo(PDUID.REAL_BASE_INV_COUNTDOWN_38,
                     u"Countdown Timer",
                     unit=UNIT_S,
                     length=10))
        items.append(ItemInfo(PDUID.REAL_BASE_MODE_49, u"System Mode"))
        items.append(ItemInfo(PDUID.REAL_BASE_INV_STATUS_0,
                              u"Inverter Status"))
        items.append(
            ItemInfo(PDUID.REAL_BASE_CHG_DCHG_STATUS_14, u"Battery Status"))
        return items

    def get_power_flow(self):
        '''
        p_pv: uint
        p_bat: int,+:discharging; -:charging
        p_grid: int,+:power export to grid; -:import
        p_load: uint
        '''
        p_meter2 = None
        p_meter3 = None
        flow = Flow()
        try:
            if self.get_meter2_en_id():
                p_meter2 = self.get_meter2_power() 
            if self.get_meter3_en_id():         
                p_meter3 = self.get_meter3_power()
            if p_meter2 == None:
                p_meter2 = 0
            if p_meter3 == None:
                p_meter3 = 0
            if(self.protocol._machine_type == cfg.DEVICE_AIO):
                p_external_pv1 = self.pdu_get(PDUID.REAL_BASE_EXTERNAL_PV1_W_434)
                p_external_pv2 = self.pdu_get(PDUID.REAL_BASE_EXTERNAL_PV2_W_437)
                if p_external_pv1 == None:
                    p_external_pv1 = 0
                if p_external_pv2 == None:
                    p_external_pv2 = 0
                if (self.pdu_get(PDUID.REAL_BASE_PV1_W_18)!=None and self.pdu_get(PDUID.REAL_BASE_PV2_W_20)!=None and
                     self.pdu_get(PDUID.REAL_BASE_PV3_W_422)!=None and self.pdu_get(PDUID.REAL_BASE_PV4_W_425)!=None and 
                     self.pdu_get(PDUID.REAL_BASE_PV5_W_428)!=None and self.pdu_get(PDUID.REAL_BASE_PV6_W_431)!=None):
                    p_pv = (self.pdu_get(PDUID.REAL_BASE_PV1_W_18) + self.pdu_get(PDUID.REAL_BASE_PV2_W_20) + 
                            self.pdu_get(PDUID.REAL_BASE_PV3_W_422) + self.pdu_get(PDUID.REAL_BASE_PV4_W_425) +
                            self.pdu_get(PDUID.REAL_BASE_PV5_W_428) + self.pdu_get(PDUID.REAL_BASE_PV6_W_431) +
                            p_external_pv1 + p_external_pv2)
                else:
                    p_pv = self.pdu_get(PDUID.REAL_BASE_PV1_W_18) + self.pdu_get(PDUID.REAL_BASE_PV2_W_20)+ p_external_pv1 + p_external_pv2
            else:
                p_pv = self.pdu_get(PDUID.REAL_BASE_PV1_W_18) + self.pdu_get(PDUID.REAL_BASE_PV2_W_20) + p_meter2 + p_meter3
                if(p_pv < 0):
                    p_pv = 0
            p_load = self.pdu_get(PDUID.REAL_BASE_LOAD_W_42)
            p_grid = self.pdu_get(PDUID.REAL_BASE_GRID_W_30)
            P_grid_import = abs(p_grid) if p_grid < 0 else 0
            p_grid_export = p_grid if p_grid > 0 else 0
            p_bat = self.pdu_get(PDUID.REAL_BASE_BAT_W_52)
            p_charge = abs(p_bat) if p_bat < 0 else 0
            p_discharge = p_bat if p_bat > 0 else 0
            is_solar = p_pv > 0
            is_home = p_load > 0
            is_grid = p_grid != 0
            is_charging = p_charge > 0
            is_discharging = p_discharge > 0
            is_bat = self.pdu_get(PDUID.REAL_BASE_BAT_VOL_50) > THRESHOLD_V_BAT
            # self._s
            if is_solar:
                flow.solar = IconStatus.ACTIVE
            # self._h
            if is_home:
                flow.home = IconStatus.ACTIVE
            # self._g
            if is_grid:
                flow.grid = IconStatus.ACTIVE
            # self._b
            if is_discharging:
                flow.battery = BatIconStatus.DISCHARGE
            elif is_charging:
                flow.battery = BatIconStatus.CHAREGE
            elif is_bat:
                flow.battery = BatIconStatus.ACTIVE
            else:
                flow.battery = BatIconStatus.INACTIVE
            # self._s_b
            if is_solar and is_bat:
                flow.solar_to_battery = FlowStatus.ACTIVE
                # if generating and battery is charging, some solar will always be going to battery
                if is_charging:
                    flow.solar_to_battery = FlowStatus.FLOW
            # self._s_g
            if is_solar and is_grid:
                flow.solar_to_grid = FlowStatus.ACTIVE
                # if generating and exporting, if export amount is more than threshold, assume solar to grid
                if p_grid_export > THRESHOLD_P_GRID_EXPORT:
                    flow.solar_to_grid = FlowStatus.FLOW
            # self._s_h
            if is_solar and is_home:
                flow.solar_to_home = FlowStatus.ACTIVE
                # if generating and demand is not being fully covered by grid, solar will be meeting demand
                if p_load > P_grid_import:
                    flow.solar_to_home = FlowStatus.FLOW
            # self._b_h
            if is_bat and is_home:
                flow.battery_to_home = FlowStatus.ACTIVE
                # if discharging and demand exceeds generation, battery is being discharged to load
                if p_discharge > 0 and p_load > p_pv:
                    flow.battery_to_home = FlowStatus.FLOW
            # self._g_h
            if is_grid and is_home:
                flow.grid_to_home = FlowStatus.ACTIVE
                # if importing and demand > 0, import will be meeting demand
                if P_grid_import > 0 and p_load > 0:
                    flow.grid_to_home = FlowStatus.FLOW
            # self._g_b
            if is_grid and is_bat:
                flow.grid_to_battery = FlowStatus.ACTIVE
                # if importing, battery is charging and battery charge amount is greater than solar amount, battery is being charged by grid
                if p_charge > 0 and P_grid_import > p_load:
                    flow.grid_to_battery = FlowStatus.FLOW
                # if discharging, exporting and export amount exceeds threshold
                elif p_discharge > 0 and p_grid_export > THRESHOLD_P_GRID_EXPORT:
                    flow.grid_to_battery = FlowStatus.FLOW_REVERSED
            # self._t_s = '-W'
            flow.text_solar = "{}W".format(p_pv)
            # self._t_h = '-W'
            flow.text_home = "{}W".format(p_load)
            # self._t_g = '-W'
            flow.text_grid = "{}W".format(p_grid)
            # self._t_b = '-W'
            flow.text_battery = "{}W".format(p_bat)
            self._t_b_p = '-%'
            flow.text_battery_percent = "{}%".format(
                self.pdu_get(PDUID.REAL_BASE_BAT_PERCENT_59))
            PARM_BASE_MODULE_LOW_2_CAPCITY
        except Exception as e:
            logging.exception(e)
        return flow
    
    def get_bdc_percent(self):
        try:
            flow = Flow()
            self._t_b_p = '-%'
            flow.text_bdc_percent = "{}%".format(
                self.pdu_get(PDUID.REAL_IBM_BAT_SOC2_286))
        except Exception as e:
            logging.exception(e)
        return flow

    def get_lbms_bcu_info(self, is_admin: bool = False):
            '''Return a :class:`bean.tableinfo.TableInfo` describing the
            LBMS/BCU values.

            Historically this method produced a list of :class:`ItemInfo`
            instances for rendering in an ``ItemGroupBox``; the current
            code switched to using ``TableInfo`` since the UI now presents
            the data in a grid.  ``is_admin`` is retained for API
            compatibility but is currently ignored.
            '''
            rows = [
                [u"Bat charge current",
                extract_trailing_numbers(PDUID.REAL_LBMS_BCU_REQUEST_CHG_CURR_62),
                self.pdu_get(PDUID.REAL_LBMS_BCU_REQUEST_CHG_CURR_62),
                UNIT_MAH,0,100],
                [u"Bat discharge current",
                extract_trailing_numbers(PDUID.REAL_LBMS_BCU_REQUEST_DISCHG_CURR_63),
                self.pdu_get(PDUID.REAL_LBMS_BCU_REQUEST_DISCHG_CURR_63),
                UNIT_MAH,0,100],
            ]
            return TableInfo(rows=rows)

    def get_bms_info(self, is_admin: bool = False):
        '''Return a :class:`bean.tableinfo.TableInfo` describing the
        BMS (Battery Management System) values.

        This method was updated to return TableInfo (consistent with get_lbms_bcu_info)
        instead of a list of ItemInfo instances. `is_admin` controls whether
        advanced/admin-only BMS parameters are included in the table.
        '''
        # 构建表格行数据，每行格式：[描述文本, PDUID数字, 数值(通过pdu_get获取), 单位]
        rows = [
            # 16个电芯电压数据
            [u"Cell 1 Voltage",
            extract_trailing_numbers(PDUID.REAL_BMS_CELL1_VOL_60),
            self.pdu_get(PDUID.REAL_BMS_CELL1_VOL_60),
            UNIT_MV],
            [u"Cell 2 Voltage",
            extract_trailing_numbers(PDUID.REAL_BMS_CELL2_VOL_61),
            self.pdu_get(PDUID.REAL_BMS_CELL2_VOL_61),
            UNIT_MV],
            [u"Cell 3 Voltage",
            extract_trailing_numbers(PDUID.REAL_BMS_CELL3_VOL_62),
            self.pdu_get(PDUID.REAL_BMS_CELL3_VOL_62),
            UNIT_MV],
            [u"Cell 4 Voltage",
            extract_trailing_numbers(PDUID.REAL_BMS_CELL4_VOL_63),
            self.pdu_get(PDUID.REAL_BMS_CELL4_VOL_63),
            UNIT_MV],
            [u"Cell 5 Voltage",
            extract_trailing_numbers(PDUID.REAL_BMS_CELL5_VOL_64),
            self.pdu_get(PDUID.REAL_BMS_CELL5_VOL_64),
            UNIT_MV],
            [u"Cell 6 Voltage",
            extract_trailing_numbers(PDUID.REAL_BMS_CELL6_VOL_65),
            self.pdu_get(PDUID.REAL_BMS_CELL6_VOL_65),
            UNIT_MV],
            [u"Cell 7 Voltage",
            extract_trailing_numbers(PDUID.REAL_BMS_CELL7_VOL_66),
            self.pdu_get(PDUID.REAL_BMS_CELL7_VOL_66),
            UNIT_MV],
            [u"Cell 8 Voltage",
            extract_trailing_numbers(PDUID.REAL_BMS_CELL8_VOL_67),
            self.pdu_get(PDUID.REAL_BMS_CELL8_VOL_67),
            UNIT_MV],
            [u"Cell 9 Voltage",
            extract_trailing_numbers(PDUID.REAL_BMS_CELL9_VOL_68),
            self.pdu_get(PDUID.REAL_BMS_CELL9_VOL_68),
            UNIT_MV],
            [u"Cell 10 Voltage",
            extract_trailing_numbers(PDUID.REAL_BMS_CELL10_VOL_69),
            self.pdu_get(PDUID.REAL_BMS_CELL10_VOL_69),
            UNIT_MV],
            [u"Cell 11 Voltage",
            extract_trailing_numbers(PDUID.REAL_BMS_CELL11_VOL_70),
            self.pdu_get(PDUID.REAL_BMS_CELL11_VOL_70),
            UNIT_MV],
            [u"Cell 12 Voltage",
            extract_trailing_numbers(PDUID.REAL_BMS_CELL12_VOL_71),
            self.pdu_get(PDUID.REAL_BMS_CELL12_VOL_71),
            UNIT_MV],
            [u"Cell 13 Voltage",
            extract_trailing_numbers(PDUID.REAL_BMS_CELL13_VOL_72),
            self.pdu_get(PDUID.REAL_BMS_CELL13_VOL_72),
            UNIT_MV],
            [u"Cell 14 Voltage",
            extract_trailing_numbers(PDUID.REAL_BMS_CELL14_VOL_73),
            self.pdu_get(PDUID.REAL_BMS_CELL14_VOL_73),
            UNIT_MV],
            [u"Cell 15 Voltage",
            extract_trailing_numbers(PDUID.REAL_BMS_CELL15_VOL_74),
            self.pdu_get(PDUID.REAL_BMS_CELL15_VOL_74),
            UNIT_MV],
            [u"Cell 16 Voltage",
            extract_trailing_numbers(PDUID.REAL_BMS_CELL16_VOL_75),
            self.pdu_get(PDUID.REAL_BMS_CELL16_VOL_75),
            UNIT_MV],
            # 电芯温度数据
            [u"Cell 1-4 Temperature",
            extract_trailing_numbers(PDUID.REAL_BMS_CELL1_TEMP_76),
            self.pdu_get(PDUID.REAL_BMS_CELL1_TEMP_76),
            UNIT_CELSIUS],
            [u"Cell 5-8 Temperature",
            extract_trailing_numbers(PDUID.REAL_BMS_CELL2_TEMP_77),
            self.pdu_get(PDUID.REAL_BMS_CELL2_TEMP_77),
            UNIT_CELSIUS],
            [u"Cell 9-12 Temperature",
            extract_trailing_numbers(PDUID.REAL_BMS_CELL3_TEMP_78),
            self.pdu_get(PDUID.REAL_BMS_CELL3_TEMP_78),
            UNIT_CELSIUS],
            [u"Cell 13-16 Temperature",
            extract_trailing_numbers(PDUID.REAL_BMS_CELL4_TEMP_79),
            self.pdu_get(PDUID.REAL_BMS_CELL4_TEMP_79),
            UNIT_CELSIUS],
        ]
        
        # 管理员权限下添加额外的BMS数据
        if is_admin:
            admin_rows = [
                [u"Voltage Sum (Total Of All Cells)",
                extract_trailing_numbers(PDUID.REAL_BMS_VOL_TTL_80),
                self.pdu_get(PDUID.REAL_BMS_VOL_TTL_80),
                UNIT_MV],
                [u"MOSFET Temperature BMS",
                extract_trailing_numbers(PDUID.REAL_BMS_MSFT_TEMP_81),
                self.pdu_get(PDUID.REAL_BMS_MSFT_TEMP_81),
                UNIT_CELSIUS],
                [u"Voltage Out",
                extract_trailing_numbers(PDUID.REAL_BMS_VOL_OUT_82_83),
                self.pdu_get(PDUID.REAL_BMS_VOL_OUT_82_83),
                UNIT_MV],
                [u"Battery Full Capacity",
                extract_trailing_numbers(PDUID.REAL_BMS_FULL_CAP_84_85),
                self.pdu_get(PDUID.REAL_BMS_FULL_CAP_84_85),
                UNIT_AH],
                [u"Battery Capacity",
                extract_trailing_numbers(PDUID.REAL_BMS_DESIGN_CAP_86_87),
                self.pdu_get(PDUID.REAL_BMS_DESIGN_CAP_86_87),
                UNIT_AH],
                [u"Battery Remaining Capacity",
                extract_trailing_numbers(PDUID.REAL_BMS_REMAIN_CAP_88_89),
                self.pdu_get(PDUID.REAL_BMS_REMAIN_CAP_88_89),
                UNIT_AH],
                [u"Battery Status 1-2",
                extract_trailing_numbers(PDUID.REAL_BMS_STATUS12_90),
                self.pdu_get(PDUID.REAL_BMS_STATUS12_90),
                ""],  # 无单位
                [u"Battery Status 3-4",
                extract_trailing_numbers(PDUID.REAL_BMS_STATUS34_91),
                self.pdu_get(PDUID.REAL_BMS_STATUS34_91),
                ""],  # 无单位
                [u"Battery Status 5-6",
                extract_trailing_numbers(PDUID.REAL_BMS_STATUS56_92),
                self.pdu_get(PDUID.REAL_BMS_STATUS56_92),
                ""],  # 无单位
                [u"Battery Status 7",
                extract_trailing_numbers(PDUID.REAL_BMS_STATUS7_93),
                self.pdu_get(PDUID.REAL_BMS_STATUS7_93),
                ""],  # 无单位
                [u"Warning 1,2",
                extract_trailing_numbers(PDUID.REAL_BMS_WARNING_94),
                self.pdu_get(PDUID.REAL_BMS_WARNING_94),
                ""],  # 无单位
                [u"Battery Current",
                extract_trailing_numbers(PDUID.REAL_BMS_BAT_CURR_95),
                self.pdu_get(PDUID.REAL_BMS_BAT_CURR_95),
                ""],  # 无单位（可根据实际情况补充，如UNIT_A）
                [u"Number Of Full Cycles",
                extract_trailing_numbers(PDUID.REAL_BMS_BAT_CYCLE_96),
                self.pdu_get(PDUID.REAL_BMS_BAT_CYCLE_96),
                ""],  # 无单位
                [u"Number Of Battery Cells In Pack",
                extract_trailing_numbers(PDUID.REAL_BMS_CELL_NUM_97),
                self.pdu_get(PDUID.REAL_BMS_CELL_NUM_97),
                ""],  # 无单位
                [u"BMS Firmware Version",
                extract_trailing_numbers(PDUID.REAL_BMS_FW_98),
                self.pdu_get(PDUID.REAL_BMS_FW_98),
                ""],  # 无单位
                [u"Battery SOC",
                extract_trailing_numbers(PDUID.REAL_BMS_CHG_PER_100),
                self.pdu_get(PDUID.REAL_BMS_CHG_PER_100),
                UNIT_PERCENT],
                [u"Temperature Max Value",
                extract_trailing_numbers(PDUID.REAL_BMS_TMP_MAX_103),
                self.pdu_get(PDUID.REAL_BMS_TMP_MAX_103),
                UNIT_CELSIUS],
                [u"Temperature Min Value",
                extract_trailing_numbers(PDUID.REAL_BMS_TMP_MIN_104),
                self.pdu_get(PDUID.REAL_BMS_TMP_MIN_104),
                UNIT_CELSIUS],
                [u"Battery Discharge Energy Total",
                extract_trailing_numbers(PDUID.REAL_BMS_DCHG_KWH_105),
                self.pdu_get(PDUID.REAL_BMS_DCHG_KWH_105),
                UNIT_KWH],
                [u"Battery Charge Energy Total",
                extract_trailing_numbers(PDUID.REAL_BMS_CHG_KWH_106),
                self.pdu_get(PDUID.REAL_BMS_CHG_KWH_106),
                UNIT_KWH],
                [u"Slave SN",
                extract_trailing_numbers(PDUID.REAL_BMS_SN_110_114),
                self.pdu_get(PDUID.REAL_BMS_SN_110_114),
                ""],  # 无单位
                [u"USB stick In Battery",
                extract_trailing_numbers(PDUID.REAL_BMS_USB_STICK_115),
                self.pdu_get(PDUID.REAL_BMS_USB_STICK_115),
                ""],  # 无单位
            ]
            rows.extend(admin_rows)
        
        # 返回TableInfo对象，和get_lbms_bcu_info保持一致
        return TableInfo(rows=rows)

    

    def get_meter_info(self):
        '''return: [ItemInfo]'''
        items = []
        items.append(
            ItemInfo(PDUID.NULL, u"Running Information", type=VTYPE.TITLE))
        items.append(ItemInfo(PDUID.REAL_METER_L1_VOL_60, u"L1 Voltage",
                              unit=UNIT_V))
        items.append(ItemInfo(PDUID.REAL_METER_L2_VOL_61, u"L2 Voltage",
                              unit=UNIT_V))
        items.append(ItemInfo(PDUID.REAL_METER_L3_VOL_62, u"L3 Voltage",
                              unit=UNIT_V))
        items.append(
            ItemInfo(PDUID.REAL_METER_L1_CURR_63, u"L1 Current", unit=UNIT_A))
        items.append(
            ItemInfo(PDUID.REAL_METER_L2_CURR_64, u"L2 Current", unit=UNIT_A))
        items.append(
            ItemInfo(PDUID.REAL_METER_L3_CURR_65, u"L3 Current", unit=UNIT_A))
        items.append(
            ItemInfo(PDUID.REAL_METER_L1_ACTIVE_W_68,
                     u"L1 Active Power",
                     unit=UNIT_W))
        items.append(
            ItemInfo(PDUID.REAL_METER_L2_ACTIVE_W_69,
                     u"L2 Active Power",
                     unit=UNIT_W))
        items.append(
            ItemInfo(PDUID.REAL_METER_L3_ACTIVE_W_70,
                     u"L3 Active Power",
                     unit=UNIT_W))
        items.append(
            ItemInfo(PDUID.REAL_METER_TOTAL_ACTIVE_W_71,
                     u"Total Active Power",
                     unit=UNIT_W))
        items.append(
            ItemInfo(PDUID.REAL_METER_REACTIVE_W_72,
                     u"Reactive Power",
                     unit=UNIT_W))
        items.append(
            ItemInfo(PDUID.REAL_METER_APPARENT_VA_76,
                     u"Apparent Power",
                     unit=UNIT_VA))
        items.append(ItemInfo(PDUID.REAL_METER_PF_80, u"Power Factor"))
        items.append(
            ItemInfo(PDUID.REAL_METER_FREQ_84, u"Frequency", unit=UNIT_HZ))
        items.append(
            ItemInfo(PDUID.REAL_METER_IMPORT_KWH_TTL_85,
                     u"Total Import Energy",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_METER_EXPORT_KWH_TTL_87,
                     u"Total Export Energy",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.NULL, u"Product Information", type=VTYPE.TITLE))
        items.append(ItemInfo(PDUID.PRODUCT_METER_SN_60_61, u"Serial Number"))
        items.append(
            ItemInfo(PDUID.PRODUCT_METER_FACTORY_CODE_62_63, u"Factory Code"))
        items.append(ItemInfo(PDUID.PRODUCT_METER_TYPE_CODE_64, u"Type Code"))
        items.append(
            ItemInfo(PDUID.PRODUCT_METER_HW_VER_65, u"Hardware Version"))
        items.append(
            ItemInfo(PDUID.PRODUCT_METER_SW_VER_66, u"Software Version"))
        items.append(ItemInfo(PDUID.PRODUCT_METER_MODBUS_ID_67, u"Modbus ID"))
        items.append(ItemInfo(PDUID.PRODUCT_METER_BAUD_RATE_68, u"Baud Rate"))
        items.append(ItemInfo(PDUID.NULL, '', type=VTYPE.TITLE))
        return items

    def get_real_auto_test_info(self):
        '''return: [ItemInfo]'''
        items = []
        items.append(ItemInfo(PDUID.PARM_BASE_INV_SN_13_17, u"Serial Number", length=10))
        items.append(ItemInfo(PDUID.PARM_BASE_MODULE_1_2, u"Module"))
        items.append(ItemInfo(PDUID.PARM_PT_SW_VER_84_86, u"Software Version"))
        items.append(ItemInfo(PDUID.VIRTUAL_FW_VER, u"Firmware Version"))
        items.append(ItemInfo(PDUID.REAL_AT_PROCESS_225_H, u"Test Status"))
        items.append(ItemInfo(PDUID.REAL_AT_STEP_225_L, u"Process"))
        # items.append(ItemInfo(PDUID.REAL_AT_RESULT_226, u"Result"))
        # items.append(ItemInfo(PDUID.REAL_AT_STEP_STOP_227, u"Stop Step"))
        items.append(ItemInfo(PDUID.REAL_AT_STATUS_228, u"Process Status"))
        items.append(
            ItemInfo(PDUID.REAL_AT_V_F_DEF_229,
                     u"Protection Value",
                     unit=UNIT_HZ if self._is_at_freq else UNIT_V,
                     is_dynamic=True))
        items.append(
            ItemInfo(PDUID.REAL_AT_V_F_TREAT_233,
                     u"Trigger Value",
                     unit=UNIT_HZ if self._is_at_freq else UNIT_V,
                     is_dynamic=True))
        items.append(
            ItemInfo(PDUID.REAL_AT_V_F_232,
                     u"Test Value",
                     unit=UNIT_HZ if self._is_at_freq else UNIT_V,
                     is_dynamic=True))
        items.append(
            ItemInfo(PDUID.REAL_AT_V_F_NOW_231,
                     u"Actual Value",
                     unit=UNIT_HZ if self._is_at_freq else UNIT_V,
                     is_dynamic=True))
        items.append(
            ItemInfo(PDUID.REAL_AT_TIME_DEF_230,
                     u"Protection Time",
                     unit=UNIT_MS))
        items.append(
            ItemInfo(PDUID.REAL_AT_TIME_TREAT_234,
                     u"Trigger Time",
                     unit=UNIT_MS))
        return items
    
    def get_hbms_bams_info(self):
        '''return: [ItemInfo]'''
        items = []
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_SW_VER_60_63,
                     u"Software Version"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_SERICAL_NUM_64_70,
                     u"Serical Number"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_PACK_NUM_71,
                    u"Pack Number"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_PACK_ONELINE_NUM_72,
                     u"Pack Online Number"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_RELAY_STATUS_WORD_73_74,
                     u"Relay Status Word"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_FAULT_STATUS_WORD_75,
                     u"Fault Status Word"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_WARNING_STATUS_WORD_76,
                     u"Warning Status Word"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_PROTECT_STATUS_WORD_77,
                     u"Protect Status Word"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_BUS_PORT_VOL_78,
                     u"Bus Port Voltage"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_LOAD_PORT_VOL_79,
                     u"Load Port Voltage"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_BUS_PORT_CURRENT_80,
                     u"Bus Port Current"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_DEBUG_DATA_81,
                     u"Debug Data"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_DISCHG_ENABLE_82,
                     u"DisChg Enable"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_ALLOW_MIN_DISCHG_VOL_83,
                     u"Allow Min DisChg Voltage"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_ALLOW_MIN_CHG_VOL_84,
                     u"Allow Min Chg Voltage"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_ALLOW_MAX_DISCHG_CURRENT_85,
                     u"Allow Max DisChg Current"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_ALLOW_MAX_CHG_CURRENT_86,
                     u"Allow Max Chg Current"))
        return items

    def get_parallel_info(self, machine_type: str = cfg.get_device_name()):
        '''return: [ItemInfo]'''
        items = []
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_PARAMERTER_SET1_66,
                     u"Parameter1"))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_PARAMERTER_SET2_67,
                     u"Parameter2(ChgCurrMax)"))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_PARAMERTER_SET3_68,
                     u"Parameter3(DischgCurrMax)"))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_PARAMERTER_SET4_69,
                     u"Parameter4"))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_PARAMERTER_SET5_70,
                     u"Parameter5(BmsSatus)"))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_PARAMERTER_SET6_71,
                     u"Parameter6(BmsError)"))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_PARAMERTER_SET7_72,
                     u"Parameter7"))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_WORK_MODE_73,
                     u"Work Mode"))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_LINE_VOLT_74,
                     u"Grid voltage",
                     unit=UNIT_V,
                     decimals=1))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_LINE_FREQ_75,
                     u"Grid frequency",
                     unit=UNIT_HZ,
                     decimals=2))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_INV_STATUS_76,
                     u"Inverter status",
                     enabled=True))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_BAT_VOLT_77,
                     u"Bat voltage",
                     unit=UNIT_V,
                     decimals=1))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_BAT_CURR_78,
                     u"Bat current",
                     unit=UNIT_A,
                     decimals=1))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_LOAD_PERCENT_79,
                     u"Load percent",
                     unit=UNIT_PERCENT,
                     min_val=0,
                     max_val=100,
                     decimals=2))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_INV_POWER_80,
                     u"Inverter power",
                     unit=UNIT_W))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_LOAD_ACTIVE_POWER_81,
                     u"Load active power",
                     unit=UNIT_W))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_LOAD_REACTIVE_POWER_82,
                     u"Load reactive power",
                     unit=UNIT_VAR))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_INV_VOLT_83,
                     u"Inverter voltage",
                     unit=UNIT_V,
                     decimals=1))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_INV_FREQ_84,
                     u"Inverter frequency",
                     unit=UNIT_HZ,
                     decimals=1))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_BMS_BAT_VOLT_85,
                     u"BMS voltage",
                     enabled=True,
                     unit=UNIT_V,
                     decimals=1))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_BMS_BAT_CURR_86,
                     u"BMS current",
                     unit=UNIT_A,
                     decimals=1))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_BB_WORK_MODE_87,
                    u"Boost Buck Woke Mode",))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_APPARENT_POWER_88,
                    u"Load Apparentpower",
                    unit=UNIT_VA))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_MAX_CHARGE_POWER_89,
                    u"Max Charge Power",
                    unit=UNIT_W))
        items.append(
                ItemInfo(PDUID.REAL_PARALLEL_MAX_DISCHARGE_POWER_90,
                        u"Max Discharge Power",
                        unit=UNIT_W))
        items.append(
                ItemInfo(PDUID.REAL_PARALLEL_PV_POWER_SUM_91,
                        u"PV Power Sum",
                        unit=UNIT_W))
        items.append(ItemInfo(PDUID.NULL, "", type=VTYPE.TITLE))
        items.append(ItemInfo(PDUID.NULL, "", type=VTYPE.TITLE))
        items.append(ItemInfo(PDUID.NULL, u"Parameter1",type=VTYPE.TITLE))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_PARAMERTER_SET1_66_0,
                     u"ParameterChange"))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_PARAMERTER_SET1_66_1,
                     u"UPSFuncEn"))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_PARAMERTER_SET1_66_2,
                     u"EPSFuncEn"))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_PARAMERTER_SET1_66_3_4,
                     u"OutputPriority"))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_PARAMERTER_SET1_66_5_6,
                     u"BatteryType"))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_PARAMERTER_SET1_66_7,
                     u"BackflowAntiEn"))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_PARAMERTER_SET1_66_8,
                     u"AntiIslandEn"))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_PARAMERTER_SET1_66_9,
                     u"OutputFreq",
                     unit=UNIT_HZ))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_PARAMERTER_SET1_66_10_12,
                     u"OPMode"))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_PARAMERTER_SET1_66_13,
                     u"MeterEn"))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_PARAMERTER_SET1_66_14,
                     u"SystemFreq",
                     unit=UNIT_HZ))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_PARAMERTER_SET1_66_15,
                     u"BatWorkMode"))
        items.append(ItemInfo(PDUID.NULL, u"Parameter4",type=VTYPE.TITLE))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_PARAMERTER_SET4_69_0_8,
                     u"BmsAh",
                     unit=UNIT_AH))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_PARAMERTER_SET4_69_9_15,
                     u"SOC",
                     unit=UNIT_PERCENT))
        items.append(ItemInfo(PDUID.NULL, u"Parameter7",type=VTYPE.TITLE))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_PARAMERTER_SET7_72_0_7,
                     u"Certification"))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_PARAMERTER_SET7_72_8,
                     u"Enable AC Charge"))
        items.append(
            ItemInfo(PDUID.REAL_PARALLEL_PARAMERTER_SET7_72_9,
                     u"Enable Battery Discharge"))
        items.append(ItemInfo(PDUID.NULL, "", type=VTYPE.TITLE))
        items.append(ItemInfo(PDUID.NULL, "", type=VTYPE.TITLE))
        items.append(ItemInfo(PDUID.NULL, "", type=VTYPE.TITLE))
        return items
    
    def get_bdc_info(self):
        '''return: [ItemInfo]'''
        items = []
        items.append(
            ItemInfo(PDUID.REAL_IBM_SERIAL_ID_240_244,
                     u"Serial ID"))
        items.append(
            ItemInfo(PDUID.VIRTUAL_HARD_DSP_VER,
                     u"Hard Version/DSP Version"))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BMS_VERSION_335_338,
                     u"BMS Version"))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BUS_VOLT_246,
                     u"Bus Voltage",
                     unit=UNIT_V,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BUS2_VOLT_247,
                     u"Bus2 Voltage",
                     unit=UNIT_V,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_VOLT_248,
                     u"Battery Voltage",
                     unit=UNIT_V,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BB_CURR_249,
                     u"Battery Current",
                     unit=UNIT_A,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BB_POWER_250,
                     u"Battery Power",
                     unit=UNIT_W,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BB_HEAT_SINK_TEMP_251,
                     u"BuckBoost Temperature",
                     unit=UNIT_CELSIUS,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_LLC1_SINK_TEMP_252,
                     u"LLC1 Temperature",
                     unit=UNIT_CELSIUS,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_LLC2_SINK_TEMP_253,
                     u"LLC2 Temperature",
                     unit=UNIT_CELSIUS,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BDC_WORK_MODE_254_0_7,
                     u"System Mode"))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BDC_WORK_MODE_254_8_11,
                     u"Battery Status"))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BDC_WORK_MODE_254_12,
                     u"Battery Activation Mode"))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BDC_FAULT1_255,
                     u"BDC Fault1"))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BDC_FAULT2_256,
                     u"BDC Fault2"))
        items.append(
            ItemInfo(PDUID.REAL_IBM_PROHIBIT_CTRL_FLAG_270,
                     u"Prohibit Control Flag"))
        items.append(
            ItemInfo(PDUID.REAL_IBM_REQUEST_CHG_CURRENT_271,
                     u"Request Charge Current",
                     unit=UNIT_A,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_REQUEST_DISCHG_CURRENT_272,
                     u"Request Discharge Current",
                     unit=UNIT_A,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_HOT_REQ_STA_273_0_3,
                     u"Voltage Gear",
                     unit=UNIT_V))
        items.append(
            ItemInfo(PDUID.REAL_IBM_HOT_REQ_STA_273_4,
                     u"Hot Request Status",
                     enum_val=self.ON_OFF_LIST))
        items.append(
            ItemInfo(PDUID.REAL_IBM_SYS_STATUS1_STATUS2_274,
                     u"System Status1/Status2"))
        items.append(
            ItemInfo(PDUID.REAL_IBM_M3_VERSION_275,
                     u"M3 Version"))
        # items.append(
        #     ItemInfo(PDUID.REAL_IBM_BMS_VERSION_276,
        #              u"BMS Version"))
        items.append(
            ItemInfo(PDUID.REAL_IBM_U_DISK_JUDGMENT_277,
                     u"USB Disk Judgment"))
        items.append(
            ItemInfo(PDUID.REAL_IBM_DSG_CAPACITY_278,
                     u"Design Capacity",
                     unit=UNIT_AH,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_FULL_CAPACITY_279,
                     u"Full Capacity",
                     unit=UNIT_AH,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_REMAIN_CAPACITY_280,
                     u"Remain Capacity",
                     unit=UNIT_AH,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_V_SUM_281,
                     u"Voltage Sum",
                     unit=UNIT_V,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_V_BAT_282,
                     u"Voltage Sample",
                     unit=UNIT_V,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_IM_AVG_283,
                     u"Battery Current",
                     unit=UNIT_A,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_DOD_SOC_284,
                     u"Dod Soc",
                     unit=UNIT_PERCENT,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_SOC1_285,
                     u"Soc1(Real)",
                     unit=UNIT_PERCENT,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_SOC2_286,
                     u"Soc2(Display)",
                     unit=UNIT_PERCENT,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_SOH_287,
                     u"Soh",
                     unit=UNIT_PERCENT,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_CYCLE_288,
                     u"Cycle"))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_STATUS1_STATUS2_289,
                     u"Status1/Status2"))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_STATUS3_STATUS4_290,
                     u"Status3/Status4"))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_STATUS5_STATUS6_291,
                     u"Status5/Status6"))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_STATUS7_292,
                     u"Status7"))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_WARNING1_WARNING2_293,
                     u"Warning1/Warning2"))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_WARNING3_294,
                     u"Warning3"))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_V_G0_295,
                     u"Voltage G[0]",
                     unit=UNIT_MV,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_V_G1_296,
                     u"Voltage G[1]",
                     unit=UNIT_MV,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_V_G2_297,
                     u"Voltage G[2]",
                     unit=UNIT_MV,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_V_G3_298,
                     u"Voltage G[3]",
                     unit=UNIT_MV,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_V_G4_299,
                     u"Voltage G[4]",
                     unit=UNIT_MV,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_V_G5_300,
                     u"Voltage G[5]",
                     unit=UNIT_MV,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_TEMP0_301,
                     u"Temperature[0]",
                     unit=UNIT_CELSIUS,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_TEMP1_302,
                     u"Temperature[1]",
                     unit=UNIT_CELSIUS,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_TEMP2_303,
                     u"Temperature[2]",
                     unit=UNIT_CELSIUS,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_TEMP3_304,
                     u"Temperature[3]",
                     unit=UNIT_CELSIUS,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_TEMP4_305,
                     u"Temperature[4]",
                     unit=UNIT_CELSIUS,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_TEMP5_306,
                     u"Temperature[5]",
                     unit=UNIT_CELSIUS,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_SOC0_307,
                     u"Soc[0]",
                     unit=UNIT_PERCENT,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_SOC1_308,
                     u"Soc[1]",
                     unit=UNIT_PERCENT,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_SOC2_309,
                     u"Soc[2]",
                     unit=UNIT_PERCENT,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_SOC3_310,
                     u"Soc[3]",
                     unit=UNIT_PERCENT,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_SOC4_311,
                     u"Soc[4]",
                     unit=UNIT_PERCENT,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_SOC5_312,
                     u"Soc[5]",
                     unit=UNIT_PERCENT,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_SOH0_313,
                     u"Soh[0]",
                     unit=UNIT_PERCENT,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_SOH1_314,
                     u"Soh[1]",
                     unit=UNIT_PERCENT,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_SOH2_315,
                     u"Soh[2]",
                     unit=UNIT_PERCENT,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_SOH3_316,
                     u"Soh[3]",
                     unit=UNIT_PERCENT,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_SOH4_317,
                     u"Soh[4]",
                     unit=UNIT_PERCENT,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_SOH5_318,
                     u"Soh[5]",
                     unit=UNIT_PERCENT,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_R0_319,
                     u"R[0]",
                     unit=UNIT_MΩ,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_R1_320,
                     u"R[1]",
                     unit=UNIT_MΩ,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_R2_321,
                     u"R[2]",
                     unit=UNIT_MΩ,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_R3_322,
                     u"R[3]",
                     unit=UNIT_MΩ,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_R4_323,
                     u"R[4]",
                     unit=UNIT_MΩ,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAT_R5_324,
                     u"R[5]",
                     unit=UNIT_MΩ,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BAL_TYPE_325,
                     u"Balance Type"))
        items.append(
            ItemInfo(PDUID.REAL_IBM_BALANCE_VALUE_FLAG_326,
                     u"Balance Value Flag"))
        items.append(
            ItemInfo(PDUID.REAL_IBM_SOE_DAY_CHG_327,
                     u"Soe Day Charge",
                     unit=UNIT_KWH,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_SOE_DAY_DISCHG_328,
                     u"Soe Day Discharge",
                     unit=UNIT_KWH,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_SOE_CHG_329,
                     u"Soe Charge",
                     unit=UNIT_KWH,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_SOE_DISCHG_330,
                     u"Soe Discharge",
                     unit=UNIT_KWH,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_SOE_TOTAL_CHG_331_332,
                     u"Soe Total Charge",
                     unit=UNIT_KWH,))
        items.append(
            ItemInfo(PDUID.REAL_IBM_SOE_TOTAL_DISCHG_333_334,
                     u"Soe Total DisCharge",
                     unit=UNIT_KWH,))
        return items

    def get_hbms_cfg_info(self):
        '''return: [ItemInfo]'''
        items = []
        items.append(ItemInfo(PDUID.REAL_HBMS_CFG_HEAP_NUM_60, u"BAMS Number"))
        items.append(ItemInfo(PDUID.REAL_HBMS_CFG_PACK_NUM_61, u"BCU Number"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_CFG_PACK_MOD_NUM_62, u"BMU Number"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_CFG_MOD_CELL_VOL_NUM_63,
                     u"Number Of Cells In A Module"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_CFG_MOD_TEMP_NUM_64,
                     u"Number Of Cell Temperature In A Module"))
        return items

    def get_hbms_bams_info(self):
        '''return: [ItemInfo]'''
        items = []
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_SW_VER_60_63,
                     u"Software Version"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_SERICAL_NUM_64_70,
                     u"Serical Number"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_PACK_NUM_71,
                    u"Pack Number"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_PACK_ONELINE_NUM_72,
                     u"Pack Online Number"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_RELAY_STATUS_WORD_73_74,
                     u"Relay Status Word"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_FAULT_STATUS_WORD_75,
                     u"Fault Status Word"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_WARNING_STATUS_WORD_76,
                     u"Warning Status Word"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_PROTECT_STATUS_WORD_77,
                     u"Protect Status Word"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_BUS_PORT_VOL_78,
                     u"Bus Port Voltage"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_LOAD_PORT_VOL_79,
                     u"Load Port Voltage"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_BUS_PORT_CURRENT_80,
                     u"Bus Port Current"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_DEBUG_DATA_81,
                     u"Debug Data"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_DISCHG_ENABLE_82,
                     u"DisChg Enable"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_ALLOW_MIN_DISCHG_VOL_83,
                     u"Allow Min DisChg Voltage"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_ALLOW_MIN_CHG_VOL_84,
                     u"Allow Min Chg Voltage"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_ALLOW_MAX_DISCHG_CURRENT_85,
                     u"Allow Max DisChg Current"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BAMS_HEAP_ALLOW_MAX_CHG_CURRENT_86,
                     u"Allow Max Chg Current"))
        return items

    def get_hbms_bcu_info(self):
        '''return: [ItemInfo]'''
        items = []
        items.append(
            ItemInfo(PDUID.VIRTUAL_HBMS_BCU_SW_VER,
                     u"Software Version",
                     length=12))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_CUR_MOD_NUM_64,
                     u"Number Of Modules In A Cluster"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_CELL_NUM_65,
                     u"Number Of Cells In A Module"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_MOD_TEMP_66,
                     u"Number Of Cell Temperatures In A Module"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_CELL_NUM_67,
                     u"Cluster Cell Voltage Number"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_TEMP_NUM_68,
                     u"Cluster Cell Temperature Number"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_R_L_ONLINE_NUM_69_H,
                     u"Number Of Positive AFEs"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_R_L_ONLINE_NUM_69_L,
                     u"Number Of Negative AFEs"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_JOB_STATE_70, u"Running Status"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_BREAKER_STATE_71,
                     u"Main Gate Status Word"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_CTL_STATE_72,
                     u"Main Gate Control Status Word"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_BUS_VOL_73,
                     u"Total Battery Voltage",
                     unit=UNIT_V))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_LOAD_VOL_74,
                     u"Total Load Voltage",
                     unit=UNIT_V))
        # items.append(
        #     ItemInfo(PDUID.REAL_HBMS_BCU_NEG_BUS_VOL_75,
        #              u"Pack Negative Bus Voltage",
        #              unit=UNIT_V))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_BUS_CURR_76,
                     u"Total Current",
                     unit=UNIT_A))
        # items.append(ItemInfo(PDUID.REAL_HBMS_BCU_BAT_77_78, u"BAT Value"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_POWER_79,
                     u"Total Battery Power",
                     unit=UNIT_KW))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_SOC_80_H, u"SOC", unit=UNIT_PERCENT))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_SOC_80_L, u"Pack Debug Register1"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_SOH_81, u"SOH", unit=UNIT_PERCENT))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_CHG_ADD_POWER_82_83,
                     u"Accumulated Charging Energy",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_DCHG_ADD_POWER_84_85,
                     u"Cumulative Discharge Energy",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_CHG_ADD_AH_86_87,
                     u"Accumulated Charge Capacity",
                     unit=UNIT_AH))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_DCHG_ADD_AH_88_89,
                     u"Cumulative Discharge Capacity",
                     unit=UNIT_AH))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_CUR_Allow_CHG_POWER_90_91,
                     u"This Time Charging Energy",
                     unit=UNIT_WH))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_CUR_Allow_DCHG_POWER_92_93,
                     u"This Time Discharging Energy",
                     unit=UNIT_WH))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_CUR_Allow_CHG_CAP_94_95,
                     u"This Time Charging Capacity",
                     unit=UNIT_AH))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_CUR_Allow_DCHG_CAP_96_97,
                     u"This Time Disharging Capacity",
                     unit=UNIT_AH))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_SYS_CAP_98,
                     u"Battery Capacity",
                     unit=UNIT_AH))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_REMAIN_CAP_99,
                     u"Remaining Battery Capacity",
                     unit=UNIT_AH))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_CYCLE_ADD_TIMES_100,
                     u"Number Of Charge And Discharge Cycles"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_DCHG_STATE_101,
                     u"Charge/Discharge Status Enable Bit"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_MIN_DCHG_VOL_102,
                     u"Minimum Allowable Discharge Voltage",
                     unit=UNIT_V))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_MIN_CHG_VOL_103,
                     u"Maximum Allowable Charge Voltage",
                     unit=UNIT_V))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_MIN_DCHG_CURR_104,
                     u"Maximum Allowable Discharge Current",
                     unit=UNIT_A))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_MIN_CHG_CURR_105,
                     u"Maximum Allowable Charge Current",
                     unit=UNIT_A))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_FAN_SPEED_STATE_106_H,
                     u"Cluster Fan Wind Speed",
                     unit=UNIT_PERCENT))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_FAN_SPEED_STATE_106_L,
                     u"Module Fan Switch Status Word"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_FAN_FAULT_107,
                     u"Module Fan Fault Status Word"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_BALENCE_108_109,
                     u"Module Balancing Enable Status Word"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_POS_RES_110, u"Debug Register1"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_NEG_RES_111, u"Debug register2"))
        # items.append(
        #     ItemInfo(PDUID.REAL_HBMS_BCU_DC_RES_112,
        #              u"Pack Discharging Inter Resistance",
        #              unit=UNIT_OHM))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_SELF_CHECK_113,
                     u"Cluster Self-checking Status Word"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_WARN_114_115,
                     u"Cluster Warning Status Word"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_PROTECT_116_117,
                     u"Cluster Protection Status Word"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_FAULT_118_119,
                     u"Cluster Fault Status Word"))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_CELL_MAX_VOL_120,
                     u"Maximum Cell Voltage",
                     unit=UNIT_MV))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_MAX_VOL_MOD_NO_121,
                     u"Module Number Of The Maximum Cell Voltage"))
        items.append(
            ItemInfo(
                PDUID.REAL_HBMS_BCU_MAX_VOL_CELL_NO_122,
                u"The Number Of The Cell In The Module With The Maximum Cell Voltage"
            ))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_MIN_VOL_NO_123,
                     u"Minimum Cell Voltage",
                     unit=UNIT_MV))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_124,
                     u"Module Number Of The Minimum Cell Voltage"))
        items.append(
            ItemInfo(
                PDUID.REAL_HBMS_BCU_125,
                u"The Number Of The Cell In The Module With The Minimum Cell Voltage"
            ))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_126,
                     u"Maximum Cell Temperature",
                     unit=UNIT_CELSIUS))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_127,
                     u"Module Number Of The Maximum Cell Temperature"))
        items.append(
            ItemInfo(
                PDUID.REAL_HBMS_BCU_128,
                u"The Number Of The Cell In The Module With The Maximum Cell Temperature"
            ))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_129,
                     u"Minimum Cell Temperature",
                     unit=UNIT_CELSIUS))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_130,
                     u"Module Number Of The Minimum  Cell Temperature"))
        items.append(
            ItemInfo(
                PDUID.REAL_HBMS_BCU_131,
                u"The Number Of The Cell In The Module With The Minimum Cell Temperature"
            ))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_132,
                     u"Maximum Copper Bar Temperature",
                     unit=UNIT_CELSIUS))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_133,
                     u"Maximum Copper Bar Temperature",
                     unit=UNIT_CELSIUS))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_134,
                     u"Cluster Cell Voltage Difference",
                     unit=UNIT_MV))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_135,
                     u"Cluster Cell Temperature Difference",
                     unit=UNIT_CELSIUS))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_136,
                     u"Cluster Average Voltage",
                     unit=UNIT_MV))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_137,
                     u"Cluster Average Temperature",
                     unit=UNIT_CELSIUS))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BCU_SN_138_142,
                     u"Cluster Serial Number",
                     length=10))
        return items

    def get_hbms_bmu_info(self, vol_count, temp_count):
        '''return: [ItemInfo]'''
        items = []
        for i in range(vol_count):
            items.append(
                ItemInfo(i, u"Module Cell Voltage" + str(i + 1), unit=UNIT_MV))
        for i in range(temp_count):
            items.append(
                ItemInfo(i + 30,
                         u"Module Cell Temperature" + str(i + 1),
                         unit=UNIT_CELSIUS))
        items.append(
            ItemInfo(PDUID.REAL_HBMS_BMU_SN_114_118,
                     u"Module Serial Number",
                     length=10))
        return items

    def get_energy_info(self):
        '''return: current_month:int, energy:list'''
        current_month = 12
        energy = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]
        return (current_month, energy)

    def get_alarm_info(self):
        '''return: [AlarmInfo]'''
        items = []
        try:
            items += self._get_alarm(PDUID.REAL_BASE_FAULT_39_40,
                                     self._get_fault_id)
            items += self._get_alarm(PDUID.REAL_FAULT_MSG_217_224,
                                     self._get_sys_fault_id)
            items += self._get_alarm(PDUID.REAL_FAULT_MSG_215,
                                     self._get_parallel_fault_id,_len = 16)
            items += self._get_alarm(PDUID.REAL_BASE_WARNING_57,
                                     self._get_warning_id)
            if cfg.get_device_name() == "AIO":
                items += self._get_alarm(PDUID.REAL_HBMS_BCU_FAULT_114_119,
                                        self._get_hbms_fault_id)
        except Exception as e:
            logging.exception(e)
        return items
    
    def get_bdc_alarm_info(self):
        '''return: [AlarmInfo]'''
        items = []
        try:
            items += self._get_alarm(PDUID.REAL_IBM_BDC_FAULT_255_256,
                                     self._get_bdc_fault_id,switch_bytes=True)
        except Exception as e:
            logging.exception(e)
        return items

    def get_control_info(self):
        '''return: [ItemInfo]'''
        items = []
        items.append(
            ItemInfo(PDUID.VIRTUAL_SYS_TIME,
                     u"Sync Monitor Time To Device",
                     type=VTYPE.NULL,
                     enabled=True,
                     button_text=DEF_BUTTON_TEXT))
        # items.append(
        #     ItemInfo(PDUID.PARM_OT_RESET_ENERGY_162,
        #              u"Reset Energy Data (User Information)",
        #              type=VTYPE.NULL,
        #              value=1,
        #              enabled=True,
        #              button_text=DEF_BUTTON_TEXT))
        items.append(
            ItemInfo(PDUID.PARM_RM_ON_OFF_53,
                     u"Inverter Switch",
                     type=VTYPE.ENUM,
                     enabled=True,
                     enum_val=self.ON_OFF_LIST,
                     button_text=DEF_BUTTON_TEXT))
        items.append(
            ItemInfo(PDUID.PARM_OT_RESET_SETTINGS_163,
                     u"Restart Inverter",
                     type=VTYPE.ENUM,
                     enabled=True,
                     enum_val=[u"Reset", u"Restart"],
                     button_text=DEF_BUTTON_TEXT))
        items.append(
            ItemInfo(PDUID.PARM_OT_EN_ACT_BAT_PV_AC_175,
                     u"Activate Battery",
                     type=VTYPE.ENUM,
                     enabled=True,
                     enum_val=self.ON_OFF_LIST,
                     button_text=DEF_BUTTON_TEXT))
        # items.append(
        #     ItemInfo(PDUID.PARM_OT_DEBUG_INV_176,
        #              u"Debug Inverter",
        #              type=VTYPE.ENUM,
        #              enabled=True,
        #              enum_val=[u"Error Cleared", u"Error Not Cleared"],
        #              button_text=DEF_BUTTON_TEXT))
        items.append(
            ItemInfo(PDUID.VIRTUAL_INDU_PF_SET,
                     u"Indu PF Set",
                     type=VTYPE.RANGE,
                     enabled=True,
                     min_val=0.80,
                     max_val=1.00,
                     step_val=0.01,
                     decimals=2,
                     button_text=DEF_BUTTON_TEXT))
        items.append(
            ItemInfo(PDUID.VIRTUAL_CAP_PF_SET,
                     u"Cap PF Set",
                     type=VTYPE.RANGE,
                     enabled=True,
                     min_val=0.80,
                     max_val=1.00,
                     step_val=0.01,
                     decimals=2,
                     button_text=DEF_BUTTON_TEXT))
        return items

    def get_calibration_info(self):
        '''return: [ItemInfo]'''
        items = []
        items.append(
            ItemInfo(PDUID.PARM_PVV_1_Adj_KEE_4097,
                     u"PV1 Volt",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=0.0,
                     max_val=1000.0,
                     step_val=0.1,
                     decimals=1,
                     button_text=DEF_BUTTON_TEXT))
        items.append(
            ItemInfo(PDUID.PARM_PVV_2_Adj_KEE_4098,
                     u"PV2 Volt",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=0.0,
                     max_val=1000.0,
                     step_val=0.1,
                     decimals=1,
                     button_text=DEF_BUTTON_TEXT))
        if cfg.get_device_name() == "AIO":
            items.append(
                ItemInfo(PDUID.PARM_PV3_Volt_Adj_KEE_4121,
                        u"PV3 Volt",
                        type=VTYPE.RANGE,
                        unit=UNIT_V,
                        enabled=True,
                        min_val=0.0,
                        max_val=1000.0,
                        step_val=0.1,
                        decimals=1,
                        button_text=DEF_BUTTON_TEXT))
            items.append(
                ItemInfo(PDUID.PARM_PV4_Volt_Adj_KEE_4123,
                        u"PV4 Volt",
                        type=VTYPE.RANGE,
                        unit=UNIT_V,
                        enabled=True,
                        min_val=0.0,
                        max_val=1000.0,
                        step_val=0.1,
                        decimals=1,
                        button_text=DEF_BUTTON_TEXT))
            items.append(
                ItemInfo(PDUID.PARM_PV5_Volt_Adj_KEE_4125,
                        u"PV5 Volt",
                        type=VTYPE.RANGE,
                        unit=UNIT_V,
                        enabled=True,
                        min_val=0.0,
                        max_val=1000.0,
                        step_val=0.1,
                        decimals=1,
                        button_text=DEF_BUTTON_TEXT))
            items.append(
                ItemInfo(PDUID.PARM_PV6_Volt_Adj_KEE_4127,
                        u"PV6 Volt",
                        type=VTYPE.RANGE,
                        unit=UNIT_V,
                        enabled=True,
                        min_val=0.0,
                        max_val=1000.0,
                        step_val=0.1,
                        decimals=1,
                        button_text=DEF_BUTTON_TEXT))
        items.append(
            ItemInfo(PDUID.PARM_PV1_Curr_Adj_KEE_4104,
                     u"PV1 Current",
                     type=VTYPE.RANGE,
                     unit=UNIT_A,
                     enabled=True,
                     min_val=0.00,
                     max_val=30.00,
                     step_val=0.01,
                     decimals=2,
                     button_text=DEF_BUTTON_TEXT))
        items.append(
            ItemInfo(PDUID.PARM_PV2_Curr_Adj_KEE_4105,
                     u"PV2 Current",
                     type=VTYPE.RANGE,
                     unit=UNIT_A,
                     enabled=True,
                     min_val=0.00,
                     max_val=30.00,
                     step_val=0.01,
                     decimals=2,
                     button_text=DEF_BUTTON_TEXT))
        if cfg.get_device_name() == "AIO":
            items.append(
                ItemInfo(PDUID.PARM_PV3_Curr_Adj_KEE_4122,
                        u"PV3 Current",
                        type=VTYPE.RANGE,
                        unit=UNIT_A,
                        enabled=True,
                        min_val=0.00,
                        max_val=30.00,
                        step_val=0.01,
                        decimals=2,
                        button_text=DEF_BUTTON_TEXT))
            items.append(
                ItemInfo(PDUID.PARM_PV4_Curr_Adj_KEE_4124,
                        u"PV4 Current",
                        type=VTYPE.RANGE,
                        unit=UNIT_A,
                        enabled=True,
                        min_val=0.00,
                        max_val=30.00,
                        step_val=0.01,
                        decimals=2,
                        button_text=DEF_BUTTON_TEXT))
            items.append(
                ItemInfo(PDUID.PARM_PV5_Curr_Adj_KEE_4126,
                        u"PV5 Current",
                        type=VTYPE.RANGE,
                        unit=UNIT_A,
                        enabled=True,
                        min_val=0.00,
                        max_val=30.00,
                        step_val=0.01,
                        decimals=2,
                        button_text=DEF_BUTTON_TEXT))
            items.append(
                ItemInfo(PDUID.PARM_PV6_Curr_Adj_KEE_4128,
                        u"PV6 Current",
                        type=VTYPE.RANGE,
                        unit=UNIT_A,
                        enabled=True,
                        min_val=0.00,
                        max_val=30.00,
                        step_val=0.01,
                        decimals=2,
                        button_text=DEF_BUTTON_TEXT))
        items.append(
            ItemInfo(PDUID.PARM_Bus_P_Adj_KEE_4099,
                     u"Bus Volt",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=0.0,
                     max_val=1000.0,
                     step_val=0.1,
                     decimals=1,
                     button_text=DEF_BUTTON_TEXT))
        items.append(
            ItemInfo(PDUID.PARM_GridV_R_Adj_KEE_4101,
                     u"Grid Volt",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=0.00,
                     max_val=600.0,
                     step_val=0.1,
                     decimals=1,
                     button_text=DEF_BUTTON_TEXT))
        items.append(
            ItemInfo(PDUID.PARM_RCurr_Adj_KEE_4106,
                     u"Inverter Current",
                     type=VTYPE.RANGE,
                     unit=UNIT_A,
                     enabled=True,
                     min_val=0.00,
                     max_val=50.00,
                     step_val=0.01,
                     decimals=2,
                     button_text=DEF_BUTTON_TEXT))
        items.append(
            ItemInfo(PDUID.PARM_INVP_DaJ_KEE_4120,
                     u"Inverter Power",
                     type=VTYPE.RANGE,
                     unit=UNIT_W,
                     enabled=True,
                     min_val=0,
                     max_val=15000,
                     button_text=DEF_BUTTON_TEXT))
        items.append(
            ItemInfo(PDUID.PARM_Bat_V_Adj_KEE_4146,
                     u"Battery Volt",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=0.0,
                     max_val=600.0,
                     step_val=0.1,
                     decimals=1,
                     button_text=DEF_BUTTON_TEXT))
        # items.append(
        #     ItemInfo(PDUID.VIRTUAL_SYS_TIME,
        #              u"Restore Default Settings",
        #              type=VTYPE.NULL,
        #              enabled=True,
        #              button_text=DEF_BUTTON_TEXT_RESTORE))
        return items

    def get_basic_setting_info(self):
        '''return: [ItemInfo]'''
        items = []
        items.append(ItemInfo(PDUID.PARM_BASE_DTC_0, u"DTC"))
        # items.append(
        #     ItemInfo(PDUID.PARM_BASE_MODULE_1_2,
        #              u"Inverter Model",
        #              type=VTYPE.RANGE,
        #              enabled=True,
        #              min_val=0,
        #              max_val=0x7fffffff,
        #              step_val=1))
        # items.append(
        #     ItemInfo(PDUID.PARM_BASE_MODULE_HIGH_1,
        #              u"Inverter Model High",
        #              type=VTYPE.RANGE,
        #              enabled=True,
        #              min_val=0,
        #              max_val=0xffff,
        #              step_val=1))
        # items.append(
        #     ItemInfo(PDUID.PARM_BASE_MODULE_LOW_2,
        #              u"Inverter Model Low",
        #              type=VTYPE.RANGE,
        #              enabled=True,
        #              min_val=0,
        #              max_val=0xffff,
        #              step_val=1))
        items.append(
            ItemInfo(PDUID.PARM_BASE_MODULE_LOW_2_CAPCITY_FOR_SET,
                     u"Model",
                     type=VTYPE.ENUM,
                     enabled=True,
                     enum_val=[
                         self._translate_dic[
                             PDUID.PARM_BASE_MODULE_LOW_2_CAPCITY][i]
                         for i in self._translate_dic[
                             PDUID.PARM_BASE_MODULE_LOW_2_CAPCITY].keys()
                     ]))
        items.append(
            ItemInfo(
                PDUID.PARM_BASE_MODULE_LOW_2_SAFETY_FOR_SET,
                u"Certification",
                type=VTYPE.ENUM,
                enabled=True,
                enum_val=[
                    self._translate_dic[PDUID.PARM_BASE_MODULE_LOW_2_SAFETY][i]
                    for i in self._translate_dic[
                        PDUID.PARM_BASE_MODULE_LOW_2_SAFETY].keys()
                ]))
        # items.append(
        #     ItemInfo(PDUID.PARM_BASE_IN_OUT_SPEC_3, u"Tracker & Output"))
        # items.append(ItemInfo(PDUID.PARM_BASE_LOAD_SPEC_4_5, u"Load Specific"))
        items.append(
            ItemInfo(PDUID.PARM_BASE_EN_METER_7,
                     u"Enable Meter",
                     type=VTYPE.RANGE,
                     enabled=True,
                     min_val=0,
                     max_val=255))
        items.append(
            ItemInfo(PDUID.PARM_BASE_INV_SN_13_17,
                     u"Serial Number",
                     type=VTYPE.TEXT_EDIT,
                     enabled=True,
                     length=10))
        # items.append(
        #     ItemInfo(PDUID.PARM_BASE_EN_BAT_CHG_LIMIT_20,
        #              u"Battery Charge Upper Limit",
        #              type=VTYPE.BOOL,
        #              enabled=True))
        # items.append(
        #     ItemInfo(PDUID.PARM_BASE_VAR_ADDR_24,
        #              u"Variable Address",
        #              type=VTYPE.RANGE,
        #              enabled=True,
        #              min_val=0,
        #              max_val=65535))
        # items.append(ItemInfo(PDUID.PARM_BASE_VAR_VAL_25, u"Variable Value"))
        items.append(
            ItemInfo(PDUID.PARM_BASE_FREQ_MODE_28,
                     u"Frequency Mode",
                     type=VTYPE.ENUM,
                     enabled=True,
                     enum_val=["50Hz", "60Hz"]))
        items.append(
            ItemInfo(PDUID.PARM_BASE_BAT_CALI_STAGE_29,
                     u"Battery SOC Calibration",
                     type=VTYPE.ENUM,
                     enabled=True,
                     enum_val=[
                         u"Off", u"Discharge", u"Set Lower Limit", u"Charge",
                         u"Set Upper Limit", u"Balance", u"Set Full Capacity",
                         u"Finish"
                     ]))
        items.append(
            ItemInfo(PDUID.PARM_BASE_MODULE_HIGH_1_GFCI,
                     u"GFCI",
                     type=VTYPE.ENUM,
                     enabled=True,
                     enum_val=["Off", "On"]))
        items.append(
            ItemInfo(PDUID.PARM_BASE_MODULE_HIGH_1_DCI,
                     u"DCI",
                     type=VTYPE.ENUM,
                     enabled=True,
                     enum_val=["Off", "On"]))
        return items

    def get_hmi_setting_info(self):
        '''return: [ItemInfo]'''
        items = []
        items.append(
            ItemInfo(PDUID.PARM_HMI_COM_ADDR_30,
                     u"Communication Address",
                     type=VTYPE.RANGE,
                     enabled=True,
                     min_val=1,
                     max_val=255))
        # items.append(
        #     ItemInfo(PDUID.PARM_HMI_LANGUAGE_31,
        #              u"Language",
        #              type=VTYPE.RANGE,
        #              enabled=True,
        #              min_val=0,
        #              max_val=4))
        # items.append(ItemInfo(PDUID.PARM_HMI_LCD_CONTRAST_32, u"LCD Contrast"))
        items.append(
            ItemInfo(PDUID.PARM_HMI_USER_TYPE_33,
                     u"User Type",
                     type=VTYPE.ENUM,
                     enabled=True,
                     enum_val=[
                         u"No User", u"Lantrun", u"SS", u"JMHING", u"PRIME",
                         u"Catch", u"ESA", '7'
                     ]))
        # items.append(ItemInfo(PDUID.PARM_HMI_MODBUS_VER_34, u"MODBUS Version"))
        items.append(
            ItemInfo(PDUID.PARM_HMI_SYS_TIME_35_40,
                     u"System Time",
                     type=VTYPE.DATETIME,
                     enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_HMI_DRM_EN_41,
                     u"DRM Enable",
                     type=VTYPE.ENUM,
                     enum_val=self.ON_OFF_LIST,
                     enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_HMI_CT_ADJUST_42,
                     u"Adjust CT/Meter Current Direction",
                     type=VTYPE.ENUM,
                     enabled=True,
                     enum_val=[u"Positive", u"Negative", u"2", u"3"]))
        # items.append(
        #     ItemInfo(PDUID.PARM_HMI_ADJ_METER_FINISH_43,
        #              u"Adjust Meter Direct Finish Flag",
        #              type=VTYPE.RANGE,
        #              enabled=True,
        #              min_val=0))
        items.append(
            ItemInfo(PDUID.PARM_HMI_METER_TYPE_47,
                     u"Meter Type",
                     type=VTYPE.ENUM,
                     enabled=True,
                     enum_val=[u"CT/EM418", u"EM115"]))
        items.append(
            ItemInfo(PDUID.PARM_HMI_EM115_CT_DIR_48,
                     u"EM115 Direction",
                     type=VTYPE.ENUM,
                     enabled=True,
                     enum_val=[u"Positive", u"Negative"]))
        items.append(
            ItemInfo(PDUID.PARM_HMI_EM418_DIR_49,
                     u"EM418 Direction",
                     type=VTYPE.ENUM,
                     enabled=True,
                     enum_val=[u"Positive", u"Negative"]))

        return items

    def get_remote_setting_info(self,is_super_admin,machine_type):
        '''return: [ItemInfo]'''
        items = []
        items.append(
            ItemInfo(PDUID.PARM_OT_EN_0_SWITCH_177,
                     u"UPS Enable",
                     type=VTYPE.ENUM,
                     enum_val=self.ON_OFF_LIST,
                     enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_RM_ACT_P_RATE_50,
                     u"Active Power Percent",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_RM_REACT_P_RATE_51,
                     u"Reactive Power Percent",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=60))
        items.append(
            ItemInfo(PDUID.PARM_RM_BAT_TYPE_54,
                     u"Auto Battery Type",
                     type=VTYPE.ENUM,
                     enabled=True,
                     enum_val=[u"Lead Acid", u"Lithium"]))
        items.append(
            ItemInfo(PDUID.PARM_RM_BAT_CAP_55,
                     u"Battery Design Capacity",
                     type=VTYPE.RANGE,
                     unit=UNIT_AH,
                     enabled=True,
                     min_val=0,
                     max_val=10000))
        items.append(
            ItemInfo(PDUID.PARM_RM_BMS_COM_MODE_340,
                     u"BMS Communication Mode",
                     type=VTYPE.ENUM,
                     enabled=True,
                     enum_val=[u"CAN", u"RS485"]))
        items.append(
            ItemInfo(PDUID.PARM_RC_RESET_BMS_COMMAND_201,
                     u"Reset BMS Command",
                     type=VTYPE.ENUM,
                     enum_val=self.ON_OFF_LIST,
                     enabled=True))
        # items.append(
        #     ItemInfo(PDUID.PARM_RM_EN_AUTO_JUDGE_BAT_TYPE_58,
        #              u"Enable Auto Read Battery Type",
        #              type=VTYPE.BOOL,
        #              enabled=True))
        return items

    def get_protect_setting_info(self):
        '''return: [ItemInfo]'''
        items = []
        # items.append(
        #     ItemInfo(PDUID.PARM_PT_PV_IP_START_VOL_60,
        #              u"PV Input Start Voltage",
        #              type=VTYPE.RANGE,
        #              unit=UNIT_VDC,
        #              enabled=True,
        #              min_val=80.0,
        #              max_val=1000.0,
        #              step_val=0.1,
        #              decimals=1))
        items.append(
            ItemInfo(PDUID.PARM_PT_INV_COUNTDOWN_START_61,
                     u"Inverter Countdown Start Time",
                     type=VTYPE.RANGE,
                     unit=UNIT_S,
                     enabled=True,
                     min_val=0,
                     max_val=600))
        items.append(
            ItemInfo(PDUID.PARM_PT_RESTART_DELAY_62,
                     u"Restart Delay Time",
                     type=VTYPE.RANGE,
                     unit=UNIT_S,
                     enabled=True,
                     min_val=0,
                     max_val=900))
        items.append(
            ItemInfo(PDUID.PARM_PT_AC_VOL_LOW_63,
                     u"Grid Volt Low Limit 1",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=0,
                     max_val=6553.5,
                     step_val=0.1,
                     decimals=1))
        items.append(
            ItemInfo(PDUID.PARM_PT_AC_VOL_HIGH_64,
                     u"Grid Volt High Limit 1",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=0,
                     max_val=6553.5,
                     step_val=0.1,
                     decimals=1))
        items.append(
            ItemInfo(PDUID.PARM_PT_AC_FREQ_LOW_65,
                     u"Grid Freq Low Limit 1",
                     type=VTYPE.RANGE,
                     unit=UNIT_HZ,
                     enabled=True,
                     min_val=0,
                     max_val=655.35,
                     step_val=0.01,
                     decimals=2))
        items.append(
            ItemInfo(PDUID.PARM_PT_AC_FREQ_HIGH_66,
                     u"Grid Freq High Limit 1",
                     type=VTYPE.RANGE,
                     unit=UNIT_HZ,
                     enabled=True,
                     min_val=0,
                     max_val=655.35,
                     step_val=0.01,
                     decimals=2))
        items.append(
            ItemInfo(PDUID.PARM_PT_AC_VOL_LOW_TIME_67,
                     u"Grid Volt Low Limit Time 1",
                     type=VTYPE.RANGE,
                     unit=UNIT_CYCLE,
                     enabled=True,
                     min_val=1,
                     max_val=50000))
        items.append(
            ItemInfo(PDUID.PARM_PT_AC_VOL_HIGH_TIME_68,
                     u"Grid Volt High Limit Time 1",
                     type=VTYPE.RANGE,
                     unit=UNIT_CYCLE,
                     enabled=True,
                     min_val=1,
                     max_val=50000))
        items.append(
            ItemInfo(PDUID.PARM_PT_AC_FREQ_LOW_TIME_69,
                     u"Grid Freq Low Limit Time 1",
                     type=VTYPE.RANGE,
                     unit=UNIT_CYCLE,
                     enabled=True,
                     min_val=1,
                     max_val=50000))
        items.append(
            ItemInfo(PDUID.PARM_PT_AC_FREQ_HIGH_TIME_70,
                     u"Grid Freq High Limit Time 1",
                     type=VTYPE.RANGE,
                     unit=UNIT_CYCLE,
                     enabled=True,
                     min_val=1,
                     max_val=50000))
        items.append(
            ItemInfo(PDUID.PARM_PT_AC_VOL_LOW2_71,
                     u"Grid Volt Low Limit 2",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=0,
                     max_val=6553.5,
                     decimals=1,
                     step_val=0.1))
        items.append(
            ItemInfo(PDUID.PARM_PT_AC_VOL_HIGH2_72,
                     u"Grid Volt High Limit 2",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=0,
                     max_val=6553.5,
                     step_val=0.1,
                     decimals=1))
        items.append(
            ItemInfo(PDUID.PARM_PT_AC_FREQ_LOW2_73,
                     u"Grid Freq Low Limit 2",
                     type=VTYPE.RANGE,
                     unit=UNIT_HZ,
                     enabled=True,
                     min_val=0,
                     max_val=655.35,
                     decimals=2,
                     step_val=0.01))
        items.append(
            ItemInfo(PDUID.PARM_PT_AC_FREQ_HIGH2_74,
                     u"Grid Freq High Limit 2",
                     type=VTYPE.RANGE,
                     unit=UNIT_HZ,
                     enabled=True,
                     min_val=0,
                     max_val=655.35,
                     decimals=2,
                     step_val=0.01))
        items.append(
            ItemInfo(PDUID.PARM_PT_AC_VOL_LOW_TIME2_75,
                     u"Grid Volt Low Limit Time 2",
                     type=VTYPE.RANGE,
                     unit=UNIT_CYCLE,
                     enabled=True,
                     min_val=1,
                     max_val=50000))
        items.append(
            ItemInfo(PDUID.PARM_PT_AC_VOL_HIGH_TIME2_76,
                     u"Grid Volt High Limit Time 2",
                     type=VTYPE.RANGE,
                     unit=UNIT_CYCLE,
                     enabled=True,
                     min_val=1,
                     max_val=50000))
        items.append(
            ItemInfo(PDUID.PARM_PT_AC_FREQ_LOW_TIME2_77,
                     u"Grid Freq Low Limit Time 2",
                     type=VTYPE.RANGE,
                     unit=UNIT_CYCLE,
                     enabled=True,
                     min_val=1,
                     max_val=50000))
        items.append(
            ItemInfo(PDUID.PARM_PT_AC_FREQ_HIGH_TIME2_78,
                     u"Grid Freq High Limit Time 2",
                     type=VTYPE.RANGE,
                     unit=UNIT_CYCLE,
                     enabled=True,
                     min_val=1,
                     max_val=50000))
        items.append(
            ItemInfo(PDUID.PARM_PT_AC_VOL_LOW_CONNECT_79,
                     u"Grid Low Volt Recovery",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=1,
                     max_val=655.35,
                     decimals=1,
                     step_val=0.1))
        items.append(
            ItemInfo(PDUID.PARM_PT_AC_VOL_HIGH_CONNECT_80,
                     u"Grid High Volt Recovery",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=1,
                     max_val=6553.5,
                     decimals=1,
                     step_val=0.1))
        items.append(
            ItemInfo(PDUID.PARM_PT_AC_FREQ_LOW_CONNECT_81,
                     u"Grid Low Freq Recovery",
                     type=VTYPE.RANGE,
                     unit=UNIT_HZ,
                     enabled=True,
                     min_val=1,
                     max_val=655.35,
                     decimals=2,
                     step_val=0.01))
        items.append(
            ItemInfo(PDUID.PARM_PT_AC_FREQ_HIGH_CONNECT_82,
                     u"Grid High Freq Recovery",
                     type=VTYPE.RANGE,
                     unit=UNIT_HZ,
                     enabled=True,
                     min_val=1,
                     max_val=655.35,
                     decimals=2,
                     step_val=0.01))
        items.append(
            ItemInfo(PDUID.PARM_PT_VOL_10MIN_83,
                     u"Grid 10 min Protect",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=0.0,
                     max_val=300.0,
                     step_val=0.1,
                     decimals=1))
        items.append(
            ItemInfo(PDUID.PARM_PT_BAT_UNDER_VOL_97,
                     u"Battery Under Voltage",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=0,
                     max_val=655.00,
                     decimals=2,
                     step_val=0.01))
        items.append(
            ItemInfo(PDUID.PARM_PT_BAT_OVER_VOL_98,
                     u"Battery Over Voltage",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=0,
                     max_val=655.00,
                     decimals=2,
                     step_val=0.01))
        items.append(
            ItemInfo(PDUID.PARM_PT_BAT_CHARGE_LIMIT_POWER_99,
                     u"Battery Charge Limit Power",
                     type=VTYPE.RANGE,
                     unit=UNIT_W,
                     enabled=True,
                     min_val=100,
                     max_val=65500
                     ))
        items.append(
            ItemInfo(PDUID.PARM_PT_BAT_DISCHARGE_LIMIT_POWER_100,
                     u"Battery Discharge Limit Power",
                     type=VTYPE.RANGE,
                     unit=UNIT_W,
                     enabled=True,
                     min_val=100,
                     max_val=65500
                     ))
        items.append(
            ItemInfo(PDUID.PARM_PT_IMPORT_CUR_LIMIT_101,
                     u"Import Current Limitation",
                     type=VTYPE.RANGE,
                     unit=UNIT_A,
                     enabled=True,
                     min_val=1,
                     max_val=65535
                     ))
        items.append(
            ItemInfo(PDUID.PARM_PT_IMPORT_CUR_LIMIT_ENABLE_102,
                     u"Import Current Limit Enable",
                     type=VTYPE.ENUM,
                     enum_val=self.ON_OFF_LIST,
                     enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_PT_BAT_LOW_FORCE_CHG_108,
                     u"Battery Force Charge Time",
                     type=VTYPE.RANGE,
                     unit=UNIT_MIN,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_PT_BMS_TYPE_109,
                     u"BMS Type",
                     type=VTYPE.ENUM,
                     enabled=True,
                     enum_val=[u"Off", u"Read BMS"]))
        # items.append(
        #     ItemInfo(PDUID.PARM_PT_BAT_RESERVE_110,
        #              u"Battery Reserve/Usable",
        #              type=VTYPE.RANGE,
        #              unit=UNIT_PERCENT,
        #              enabled=True,
        #              min_val=0,
        #              max_val=200))
        # items.append(
        #     ItemInfo(
        #         PDUID.PARM_PT_BAT_CHG_111,
        #         u"Battery Charge Limit",
        #         type=VTYPE.RANGE,
        #         unit=UNIT_C,
        #         enabled=True,
        #         min_val=0,
        #         max_val=250 * 0.5,
        #         step_val=0.5,
        #         decimals=1,
        #     ))
        # items.append(
        #     ItemInfo(PDUID.PARM_PT_BAT_DCHG_112,
        #              u"Battery Discharge Limit",
        #              type=VTYPE.RANGE,
        #              unit=UNIT_C,
        #              enabled=True,
        #              min_val=0,
        #              max_val=250 * 0.5,
        #              step_val=0.5,
        #              decimals=1))
        items.append(
            ItemInfo(PDUID.PARM_PT_EN_BUZZER_113,
                     u"Buzzer Enable",
                     type=VTYPE.ENUM,
                     enabled=True,
                     enum_val=self.ON_OFF_LIST))
        items.append(
            ItemInfo(PDUID.PARM_PT_DCHG_MINI_114,
                     u"Discharge Minimum SOC",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_PT_EN_ISLAND_CHK_115,
                     u"Enable Island check",
                     type=VTYPE.ENUM,
                     enum_val=self.ON_OFF_LIST,
                     enabled=True))
        # items.append(
        #     ItemInfo(PDUID.PARM_PT_BAT_CHG_UP_TO_116,
        #              u"Battery Charge Up To",
        #              type=VTYPE.RANGE,
        #              unit=UNIT_PERCENT,
        #              enabled=True,
        #              min_val=0,
        #              max_val=100))
        return items

    def get_specific_setting_info(self):
        '''return: [ItemInfo]'''
        items = []
        items.append(
            ItemInfo(PDUID.PARM_SP_EN_LOW_VOL_FAULT_124,
                     u"LVRT Enable",
                     type=VTYPE.ENUM,
                     enum_val=self.ON_OFF_LIST,
                     enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_SP_EN_FREQ_DERATIN_125,
                     u"Enable Frequency Derating",
                     type=VTYPE.ENUM,
                     enabled=True,
                     enum_val=[
                         u"Off", u"Over Frequency Load Reduction",
                         u"Under Frequency Loading", u"All"
                     ]))
        items.append(
            ItemInfo(PDUID.PARM_SP_PF_CMD_STATE_129,
                     u"PF Cmd In Memory",
                     type=VTYPE.ENUM,
                     enum_val=self.ON_OFF_LIST,
                     enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_SP_LOCAL_CMD_TEST_121,
                     u"Local Command Test",
                     type=VTYPE.RANGE,
                     enabled=True,
                     min_val=0,
                     max_val=255))
        items.append(
            ItemInfo(PDUID.PARM_SP_PF_MODEL_122,
                     u"Power Factor Model",
                     type=VTYPE.ENUM,
                     enabled=True,
                     enum_val=[
                         u"PF=1", u"PF by Set", u"Default PF Line",
                         u"User PF Line",
                         u"Under Excited (Inda) Reactive Power",
                         u"Over Excited(Capa) Reactive Power", u"Q(v)model",
                         u"Static QU Capacitive Enable",
                         u"Static QU Inductive Enable"
                     ]))
        items.append(
            ItemInfo(PDUID.PARM_RM_OP_PF_52,
                     u"Power Factor Set",
                     type=VTYPE.RANGE,
                     enabled=True,
                     min_val=0,
                     max_val=20000))
        items.append(
            ItemInfo(PDUID.PARM_SP_FREQ_LOAD_RATE_123,
                     u"Over Freq Load Rate",
                     type=VTYPE.RANGE,
                     enabled=True,
                     min_val=20,
                     max_val=100))
        # items.append(
        #     ItemInfo(PDUID.PARM_SP_EN_CEI_6KW_126,
        #              u"Enable CEI_6KW Flag",
        #              type=VTYPE.BOOL,
        #              enabled=True))
        # PARM_SP_EN_AUTO_TEST_127 move to auto test dialog
        # items.append(
        #     ItemInfo(PDUID.PARM_SP_EN_SPI_128,
        #              u"Enable System Protection Interface",
        #              type=VTYPE.BOOL,
        #              enabled=True))
        # items.append(
        #     ItemInfo(PDUID.PARM_SP_PF_L1_LOAD_PER_130,
        #              u"PF Limit Line Point 1 Load",
        #              type=VTYPE.RANGE,
        #              unit=UNIT_PERCENT,
        #              enabled=True,
        #              min_val=0,
        #              max_val=300))
        # items.append(
        #     ItemInfo(PDUID.PARM_SP_PF_L1_PF_131,
        #              u"PF Limit Line Point 1 PF",
        #              type=VTYPE.RANGE,
        #              enabled=True,
        #              min_val=0,
        #              max_val=50000))
        # items.append(
        #     ItemInfo(PDUID.PARM_SP_PF_L2_LOAD_PER_132,
        #              u"PF Limit Line Point 2 Load",
        #              type=VTYPE.RANGE,
        #              unit=UNIT_PERCENT,
        #              enabled=True,
        #              min_val=0,
        #              max_val=300))
        # items.append(
        #     ItemInfo(PDUID.PARM_SP_PF_L2_PF_133,
        #              u"PF Limit Line Point 2 PF",
        #              type=VTYPE.RANGE,
        #              enabled=True,
        #              min_val=0,
        #              max_val=50000))
        # items.append(
        #     ItemInfo(PDUID.PARM_SP_PF_L3_LOAD_PER_134,
        #              u"PF Limit Line Point 3 Load",
        #              type=VTYPE.RANGE,
        #              unit=UNIT_PERCENT,
        #              enabled=True,
        #              min_val=0,
        #              max_val=300))
        # items.append(
        #     ItemInfo(PDUID.PARM_SP_PF_L3_PF_135,
        #              u"PF Limit Line Point 3 PF",
        #              type=VTYPE.RANGE,
        #              enabled=True,
        #              min_val=0,
        #              max_val=50000))
        # items.append(
        #     ItemInfo(PDUID.PARM_SP_PF_L4_LOAD_PER_136,
        #              u"PF Limit Line Point 4 Load",
        #              type=VTYPE.RANGE,
        #              unit=UNIT_PERCENT,
        #              enabled=True,
        #              min_val=0,
        #              max_val=300))
        # items.append(
        #     ItemInfo(PDUID.PARM_SP_PF_L4_PF_137,
        #              u"PF Limit Line Point 4 PF",
        #              type=VTYPE.RANGE,
        #              enabled=True,
        #              min_val=0,
        #              max_val=50000))
        items.append(
            ItemInfo(PDUID.PARM_SP_V1S_138,
                     u"CEI021 V1S Q(v)",
                     type=VTYPE.RANGE,
                     enabled=True,
                     min_val=0,
                     max_val=3000))
        items.append(
            ItemInfo(PDUID.PARM_SP_V2S_139,
                     u"CEI021 V2S Q(v)",
                     type=VTYPE.RANGE,
                     enabled=True,
                     min_val=0,
                     max_val=3000))
        items.append(
            ItemInfo(PDUID.PARM_SP_V1L_140,
                     u"CEI021 V1L Q(v)",
                     type=VTYPE.RANGE,
                     enabled=True,
                     min_val=0,
                     max_val=3000))
        items.append(
            ItemInfo(PDUID.PARM_SP_V2L_141,
                     u"CEI021 V2L Q(v)",
                     type=VTYPE.RANGE,
                     enabled=True,
                     min_val=0,
                     max_val=3000))
        items.append(
            ItemInfo(PDUID.PARM_SP_Q_LOCK_IN_POWER_142,
                     u"Q(v) Lock In Active Power Of CEI021",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_SP_Q_LOCK_OUT_POWER_143,
                     u"Q(v) Lock Out Active Power Of CEI021",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_SP_LOCK_IN_AC_144,
                     u"Lock Out Grid Voltage Of CEI021 PF Line",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=0,
                     max_val=300.0,
                     step_val=0.1,
                     decimals=1))
        items.append(
            ItemInfo(PDUID.PARM_SP_LOCK_OUT_AC_145,
                     u"Lock Out Grid Voltage Of CEI021 PF Line",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=0,
                     max_val=300.0,
                     step_val=0.1,
                     decimals=1))
        items.append(
            ItemInfo(PDUID.PARM_OT_RECONNECT_LOAD_SLOPE_302,
                     u"Reconnection Loading Slope",
                     type=VTYPE.RANGE,
                     enabled=True,
                     min_val=10,
                     max_val=30000))
        items.append(
            ItemInfo(PDUID.PARM_OT_GRID_CONNECT_LOAD_SLOPE_306,
                     u"Grid-connected Loading Slope",
                     type=VTYPE.RANGE,
                     enabled=True,
                     min_val=10,
                     max_val=30000))
        items.append(
            ItemInfo(PDUID.PARM_OT_OVER_FREQ_LOAD_DROP_DELAY_300,
                     u"Over Frequency Load Drop Delay",
                     type=VTYPE.RANGE,
                     enabled=True,
                     min_val=0,
                     max_val=30000))
        items.append(
            ItemInfo(PDUID.PARM_OT_UNDER_FREQ_LOAD_DROP_DELAY_312,
                     u"Under Frequency Load Drop Delay",
                     type=VTYPE.RANGE,
                     enabled=True,
                     min_val=0,
                     max_val=30000))
        items.append(
            ItemInfo(PDUID.PARM_OT_EN_BAT_CABLES_CHK_179,
                     u"Enable Cutoff Frequency",
                     type=VTYPE.ENUM,
                     enum_val=self.ON_OFF_LIST,
                     enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_OT_OVER_FREQ_LOAD_DROP_RE_DELAY_303,
                     u"Over Frequency Load Drop Recovery Delay",
                     type=VTYPE.RANGE,
                     enabled=True,
                     min_val=0,
                     max_val=30000))
        items.append(
            ItemInfo(PDUID.PARM_OT_QU_CURVE_DELAY_301,
                     u"QU Curve Delay",
                     type=VTYPE.RANGE,
                     enabled=True,
                     min_val=0,
                     max_val=30000))
        items.append(
            ItemInfo(PDUID.PARM_OT_AC_0_CURR_LOW_VOL_315,
                     u"Zero Current Low Voltage",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=0,
                     max_val=320.0,
                     step_val=0.1,
                     decimals=1))
        items.append(
            ItemInfo(PDUID.PARM_OT_AC_0_CURR_HIGH_VOL_316,
                     u"Zero Current High Voltage",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=0,
                     max_val=320.0,
                     step_val=0.1,
                     decimals=1))
        items.append(
            ItemInfo(PDUID.PARM_OT_OVER_F_LOAD_DERATE_P_321,
                     u"Over F Load Derate Ponit",
                     type=VTYPE.RANGE,
                     unit=UNIT_HZ,
                     enabled=True,
                     min_val=50.20,
                     max_val=62.00,
                     step_val=0.01,
                     decimals=2))
        items.append(
            ItemInfo(PDUID.PARM_OT_UNDER_F_LOAD_DERATE_P_326,
                     u"Under F Load Derate Ponit",
                     type=VTYPE.RANGE,
                     unit=UNIT_HZ,
                     enabled=True,
                     min_val=46.00,
                     max_val=60.00,
                     step_val=0.01,
                     decimals=2))
        items.append(
            ItemInfo(
                PDUID.PARM_OT_UNDER_F_UNDER_RATE_E_E_327,
                u"Fre Under Rate E E",
                type=VTYPE.RANGE,
                #  unit=UNIT_V,
                enabled=True,
                min_val=17,
                max_val=100))
        items.append(
            ItemInfo(
                PDUID.PARM_OT_OVER_F_DERATE_STOP_P_328,
                u"Over F Derate Stop Point",
                type=VTYPE.RANGE,
                #  unit=UNIT_V,
                enabled=True,
                min_val=5000,
                max_val=5200))
        return items

    def get_other_setting_info(self):
        '''return: [ItemInfo]'''
        items = []

        items.append(
            ItemInfo(PDUID.PARM_OT_PV_MODEL_SELECT_305,
                     u"PV Input Mode",
                     type=VTYPE.ENUM,
                     enabled=True,
                     enum_val=[
                         u"Two Independent", u"One Drag Two", u"Two Independent",
                         u"PV1 Input", u"PV2 Input"
                     ]))
        items.append(
            ItemInfo(PDUID.PARM_OT_OFF_GRID_RATED_VOL_307,
                     u"Off-grid Rated Voltage",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=1.0,
                     max_val=3000.0,
                     step_val=0.1,
                     decimals=1))
        items.append(
            ItemInfo(PDUID.PARM_OT_BAT_RATING_308,
                     u"Battery Rating Power",
                     type=VTYPE.ENUM,
                     unit=UNIT_W,
                     enabled=True,
                     enum_val=[
                         "1000", "2000", "2500", "3000", "3600", "4000",
                         "5000", "6000", "7000", "7500", "8000"
                     ]))
        items.append(
            ItemInfo(PDUID.PARM_OT_BAT_CHG_CURR_GO_UP_309,
                     u"Battery Charging Current Goes Up",
                     type=VTYPE.RANGE,
                     unit=UNIT_A,
                     enabled=True,
                     min_val=10,
                     max_val=180,
                     step_val=10))
        items.append(
            ItemInfo(PDUID.PARM_OT_ENERGY_PRI_311,
                     u"Energy Management Priority",
                     type=VTYPE.ENUM,
                     enabled=True,
                     enum_val=[
                         u"Load Priority", u"Battery Is Preferred",
                         u"Power Grid Priority"
                     ]))
        items.append(
            ItemInfo(PDUID.PARM_OT_BAT_CHG_PER_313,
                     u"Battery Charged Power",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=1,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_OT_BAT_DCHG_PER_314,
                     u"Battery Discharge Power",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=1,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_OT_EN_EPS_317,
                     u"EPS Enable",
                     type=VTYPE.RANGE,
                     enabled=True,
                     min_val=0,
                     max_val=32767))
        items.append(
            ItemInfo(PDUID.PARM_BAT_PARA_MODE_198,
                     u"Bat Parallel Mode",
                     type=VTYPE.ENUM,
                     enabled=True,
                     enum_val=[
                         u"single", u"merge"
                     ]))
        items.append(
            ItemInfo(PDUID.PARM_PARA_OUTPUT_MODE_199,
                     u"INV Parallel Mode",
                     type=VTYPE.ENUM,
                     enabled=True,
                     enum_val=[
                         u"single", u"parallel"
                     ]))
        items.append(
            ItemInfo(PDUID.PARM_OT_LORA_SETTING_103,
                     u"Lora Setting",
                     type=VTYPE.ENUM,
                     enum_val=self.ON_OFF_LIST,
                     enabled=True))

        return items

    def get_charge_setting_info(self,machine_type: str = cfg.get_device_name()):
        '''return: [ItemInfo]'''
        items = []
        items.append(
            ItemInfo(PDUID.PARM_BASE_BAT_MODE_27,
                     u"Battery Mode",
                     type=VTYPE.ENUM,
                     enabled=True,
                     enum_val=[u"Export", u"Self Consumption"]))
        if(cfg.get_dtc_name() == "PROECO") or (cfg.get_dtc_name() == "Gen3Plus"):
            items.append(
                ItemInfo(PDUID.PARM_GENERATOR_ENABLE_343,
                        u"Generator Enable",
                        type=VTYPE.ENUM,
                        enum_val=self.ON_OFF_LIST,
                        enabled=True))
            items.append(
                ItemInfo(PDUID.PARM_GENERATOR_START_SOC_344,
                        u"Generator Start SOC",
                        type=VTYPE.RANGE,
                        unit=UNIT_PERCENT,
                        enabled=True,
                        min_val=5,
                        max_val=25))
            items.append(
                ItemInfo(PDUID.PARM_GENERATOR_STOP_SOC_345,
                        u"Generator Stop SOC",
                        type=VTYPE.RANGE,
                        unit=UNIT_PERCENT,
                        enabled=True,
                        min_val=20,
                        max_val=100))
            items.append(
                ItemInfo(PDUID.PARM_GENERATOR_CHARGE_POWER_346,
                        u"Generator Charge Power",
                        type=VTYPE.RANGE,
                        unit=UNIT_PERCENT,
                        enabled=True,
                        min_val=0,
                        max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_OT_EN_G100_EXPORT_178,
                     u"Export Limit Enable",
                     type=VTYPE.ENUM,
                     enum_val=self.ON_OFF_LIST,
                     enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_BASE_EXPORT_LIMIT_26,
                     u"Export Limitation",
                     type=VTYPE.RANGE,
                     enabled=True,
                     min_val=0,
                     max_val=60000))
        items.append(
            ItemInfo(PDUID.PARM_PT_EN_AC_CHG_96,
                     u"Enable AC Charge",
                     type=VTYPE.ENUM,
                     enum_val=self.ON_OFF_LIST,
                     enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_RM_EN_BAT_DCHG_59,
                     u"Enable Battery Discharge",
                     type=VTYPE.ENUM,
                     enum_val=self.ON_OFF_LIST,
                     enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_PT_AC_CHG1_START_94,
                     u"Charger Time Start 1",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_PT_AC_CHG1_END_95,
                     u"Charger Time End 1",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_CHG_SOC1_242,
                     u"Charger SOC 1",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_OT_CHG_TIME_START2_243,
                     u"Charger Time Start 2",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_CHG_TIME_END2_244,
                     u"Charger Time End 2",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_CHG_SOC2_245,
                     u"Charger SOC 2",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_OT_CHG_TIME_START3_246,
                     u"Charger Time Start 3",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_CHG_TIME_END3_247,
                     u"Charger Time End 3",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_CHG_SOC3_248,
                     u"Charger SOC 3",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_OT_CHG_TIME_START4_249,
                     u"Charger Time Start 4",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_CHG_TIME_END4_250,
                     u"Charger Time End 4",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_CHG_SOC4_251,
                     u"Charger SOC 4",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_OT_CHG_TIME_START5_252,
                     u"Charger Time Start 5",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_CHG_TIME_END5_253,
                     u"Charger Time End 5",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_CHG_SOC5_254,
                     u"Charger SOC 5",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_OT_CHG_TIME_START6_255,
                     u"Charger Time Start 6",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_CHG_TIME_END6_256,
                     u"Charger Time End 6",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_CHG_SOC6_257,
                     u"Charger SOC 6",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_OT_CHG_TIME_START7_258,
                     u"Charger Time Start 7",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_CHG_TIME_END7_259,
                     u"Charger Time End 7",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_CHG_SOC7_260,
                     u"Charger SOC 7",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_OT_CHG_TIME_START8_261,
                     u"Charger Time Start 8",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_CHG_TIME_END8_262,
                     u"Charger Time End 8",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_CHG_SOC8_263,
                     u"Charger SOC 8",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_OT_CHG_TIME_START9_264,
                     u"Charger Time Start 9",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_CHG_TIME_END9_265,
                     u"Charger Time End 9",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_CHG_SOC9_266,
                     u"Charger SOC 9",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_OT_CHG_TIME_START10_267,
                     u"Charger Time Start 10",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_CHG_TIME_END10_268,
                     u"Charger Time End 10",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_CHG_SOC10_269,
                     u"Charger SOC 10",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_RM_DCHG1_START_TIME_56,
                     u"Discharger Time Start 1",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_RM_DCHG1_END_TIME_57,
                     u"Discharger Time End 1",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_DCHG_SOC1_272,
                     u"Discharger SOC 1",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_HMI_DCHG2_START_TIME_44,
                     u"Discharger Time Start 2",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_HMI_DCHG2_END_TIME_45,
                     u"Discharger Time End 2",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_DCHG_SOC2_275,
                     u"Discharger SOC 2",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_OT_DCHG_TIME_START3_276,
                     u"Discharger Time Start 3",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_DCHG_TIME_END3_277,
                     u"Discharger Time End 3",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_DCHG_SOC3_278,
                     u"Discharger SOC 3",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_OT_DCHG_TIME_START4_279,
                     u"Discharger Time Start 4",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_DCHG_TIME_END4_280,
                     u"Discharger Time End 4",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_DCHG_SOC4_281,
                     u"Discharger SOC 4",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_OT_DCHG_TIME_START5_282,
                     u"Discharger Time Start 5",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_DCHG_TIME_END5_283,
                     u"Discharger Time End 5",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_DCHG_SOC5_284,
                     u"Discharger SOC 5",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_OT_DCHG_TIME_START6_285,
                     u"Discharger Time Start 6",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_DCHG_TIME_END6_286,
                     u"Discharger Time End 6",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_DCHG_SOC6_287,
                     u"Discharger SOC 6",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_OT_DCHG_TIME_START7_288,
                     u"Discharger Time Start 7",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_DCHG_TIME_END7_289,
                     u"Discharger Time End 7",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_DCHG_SOC7_290,
                     u"Discharger SOC 7",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_OT_DCHG_TIME_START8_291,
                     u"Discharger Time Start 8",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_DCHG_TIME_END8_292,
                     u"Discharger Time End 8",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_DCHG_SOC8_293,
                     u"Discharger SOC 8",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_OT_DCHG_TIME_START9_294,
                     u"Discharger Time Start 9",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_DCHG_TIME_END9_295,
                     u"Discharger Time End 9",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_DCHG_SOC9_296,
                     u"Discharger SOC 9",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_OT_DCHG_TIME_START10_297,
                     u"Discharger Time Start 10",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_DCHG_TIME_END10_298,
                     u"Discharger Time End 10",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_OT_DCHG_SOC10_299,
                     u"Discharger SOC 10",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        return items

    @property
    def is_at_step_last(self):
        return self.pdu_get(PDUID.REAL_AT_STEP_225_L) == self._at_step_dic[max(
            self._at_step_dic)]

    @property
    def is_at_status_ok(self):
        return self.pdu_get(PDUID.REAL_AT_STATUS_228) == AT_STATUS_OK

    @property
    def is_at_status_fail(self):
        return self.pdu_get(PDUID.REAL_AT_STATUS_228) == AT_STATUS_FAIL

    @property
    def alarm_dic(self):
        return self._alarm_dic

    @property
    def is_at_status_running(self):
        return self.pdu_get(PDUID.REAL_AT_STATUS_228) == AT_STATUS_RUNNING

    @property
    def _is_at_freq(self):
        value = self.pdu_get(PDUID.REAL_AT_STEP_225_L)
        if value != None and 'Frequency' in value:
            return True
        else:
            return False

    def _set_flag(self, id, value: int, bit: int):
        val = self.pdu_get(id)
        if val != None:
            if value:
                val = trans.set_bit(val, bit)
            else:
                val = trans.clear_bit(val, bit)
            return self.pdu_set(id, val)
        return False

    def _get_flag(self, id, bit: int):
        val = self.pdu_get(id)
        if val != None:
            val = trans.get_bit(val, bit)
        return val

    def _get_at_step_dic(self):
        return {
            0: u"Stop",
            1: u"59.S2 1.15Un Volt",
            2: u"27.S1 0.85Un Volt",
            3: u"81>S2 Frequency",
            4: u"81<S2 Frequency",
            5: u"59.S1 1.10Un Volt",
            6: u"27.S2 0.15Un Volt",
            7: u"81>S1 Frequency",
            8: u"81<S1 Frequency"
        }

    def _get_at_value(self, value):
        if self._is_at_freq:
            return value / 100
        return value / 10

    def _get_fw_version(self, value):
        return 'A{}-D{}'.format(self.pdu_get(PDUID.PARM_BASE_ARM_VER_21),
                                self.pdu_get(PDUID.PARM_BASE_DSP_VER_19))
    
    def _get_ibm_hard_dsp_version(self, value):
        if trans.get_bit(self.pdu_get(PDUID.REAL_IBM_HARDVERSION_DSPVERSION_245_L), 7):
            return 'Hard_{}-MB_D1_{}'.format(self.pdu_get(PDUID.REAL_IBM_HARDVERSION_DSPVERSION_245_H),
                                    self.pdu_get(PDUID.REAL_IBM_HARDVERSION_DSPVERSION_245_L)&0x7f)
        else:
            return 'Hard_{}-mb_d1_{}'.format(self.pdu_get(PDUID.REAL_IBM_HARDVERSION_DSPVERSION_245_H),
                                    self.pdu_get(PDUID.REAL_IBM_HARDVERSION_DSPVERSION_245_L))

    def _get_ib_fw_version(self, value):
        return '{}'.format(self.pdu_get(PDUID.REAL_IBM_BMS_VERSION_335_338))

    def _get_hbms_fw_version(self, value):
        return '{}{}{}{}{}'.format(
            self.pdu_get(PDUID.REAL_HBMS_BCU_SW_VER_60_61),
            *self.pdu_get(PDUID.REAL_HBMS_BCU_SW_VER_62_63))

    def _get_usb_type(self, value):
        if value == 0x02:
            return 'USB_CDCC'
        elif value == 0x08:
            return 'USB_MSC'
        else:
            return 'USB_NO'
        
    def _get_parallel_outputmode_id(self, value):
        parallel_outputmode = self.pdu_get(PDUID.REAL_BASE_PARALLEL_TYPE_High_29)
        parallel_id = str(self.pdu_get(PDUID.REAL_BASE_PARALLEL_TYPE_Low_29)+1)
        if parallel_outputmode == 1:
            return 'Slave %s'%(parallel_id.zfill(2))
        elif parallel_outputmode == 2:
            return 'Master %s'%(parallel_id.zfill(2))
        else:
            return 'New %s'%(parallel_id.zfill(2))

    def _get_indu_pf_set(self, value):
        val = self.pdu_get(PDUID.PARM_RM_OP_PF_52) / 10000 - 1.00
        return val

    def _get_cap_pf_set(self, value):
        val = 1.00 - (self.pdu_get(PDUID.PARM_RM_OP_PF_52)) / 10000
        return val
    
    def _get_arm_fw_version(self):
        if self.pdu_set(PDUID.POLL_REAL_400_419):
            ver = self.pdu_get(PDUID.REAL_BASE_ARM_FW_VER_400_403)
            if ver != None:
                return ver
        
    def _get_ac_dsp_fw_version(self):
        if self.pdu_set(PDUID.POLL_REAL_400_419):
            ver = self.pdu_get(PDUID.REAL_BASE_AC_DSP_FW_VER_404_407)
            if ver != None:
                return ver
        
    def _get_dc_dsp_fw_version(self):
        if self.pdu_set(PDUID.POLL_REAL_400_419):
            ver = self.pdu_get(PDUID.REAL_BASE_DC_DSP_FW_VER_408_411)
            if ver != None:
                return ver
            
    def _get_chip4_version(self):
        if self.pdu_set(PDUID.POLL_REAL_400_419):
            ver = self.pdu_get(PDUID.REAL_BASE_CHIP4_VER_412_415)
            if ver != None:
                return ver
            
    def _get_chip5_version(self):
        if self.pdu_set(PDUID.POLL_REAL_400_419):
            ver = self.pdu_get(PDUID.REAL_BASE_CHIP5_VER_416_419)
            if ver != None:
                return ver
            
    def _get_pv_soft_version(self):
        if self.pdu_set(PDUID.POLL_REAL_420_479):
            ver = self.pdu_get(PDUID.REAL_BASE_PV_SOFT_VER_444_447)
            if ver != None:
                return ver
            
    def set_one_bat_vol_adj(self, value):
        return self.pdu_set(PDUID.PARM_Bat_V_Adj_KEE_4146, value)

    def set_one_pv1_vol_adj(self, value):
        return self.pdu_set(PDUID.PARM_PVV_1_Adj_KEE_4097, value)

    def set_one_pv2_vol_adj(self, value):
        return self.pdu_set(PDUID.PARM_PVV_2_Adj_KEE_4098, value)

    def set_one_pv1_curr_adj(self, value):
        return self.pdu_set(PDUID.PARM_PV1_Curr_Adj_KEE_4104, value)

    def set_one_pv2_curr_adj(self, value):
        return self.pdu_set(PDUID.PARM_PV2_Curr_Adj_KEE_4105, value)

    def set_one_bat_dischg_power_adj(self, value):
        return self.pdu_set(PDUID.PARM_wBat_DisPower_Adj_KEE_4384, value)
    
    def set_one_bat_chg_power_adj(self, value):
        return self.pdu_set(PDUID.PARM_wBat_ChgPower_Adj_KEE_4382, value)
    
    def set_one_inv_power_adj(self, value):
        return self.pdu_set(PDUID.PARM_INVP_DaJ_KEE_4120, value)

    def set_one_bus_vol_adj(self, value):
        return self.pdu_set(PDUID.PARM_Bus_P_Adj_KEE_4099, value)

    def set_one_ac_vol_adj(self, value):
        return self.pdu_set(PDUID.PARM_GridV_R_Adj_KEE_4101, value)
    
    def get_inv_dtc(self):
        return self.pdu_get(PDUID.PARM_BASE_DTC_0)

    def _get_fault_id(self, offset: int):
        return ID_DEV_FAULT_START + offset

    def _get_sys_fault_id(self, offset: int):
        return ID_DEV_FAULT_START + REV_ALARM_NUM + offset
    
    def _get_parallel_fault_id(self, offset: int):
        return ID_DEV_FAULT_START + REV_ALARM_NUM + REV_ALARM_NUM + offset

    def _get_warning_id(self, offset: int):
        return ID_DEV_WARNING_START + offset
    
    def _get_hbms_fault_id(self, offset: int):
        return ID_DEV_HBMS_FAULT_START + offset
    
    def _get_bdc_fault_id(self, offset: int):
        return ID_DEV_BDC_FAULT_START + offset

    def _get_alarm(self,
                   pduid: PDUID,
                   gen_id_callback: callable,
                   switch_bytes: bool = False,
                   _len :int = 8):
        items = []
        alarms = trans.bit_str_from_int(self.pdu_get(pduid),
                                        per_len=_len,
                                        switch=switch_bytes)
        for i, val in enumerate(alarms):
            if val == '1':
                id = gen_id_callback(i)
                if id in self._alarm_dic:
                    items.append(self._alarm_dic[id])
        return items

    def _get_dtc(self, value):
        kind = value & 0xf000
        SiglePhaseHybrid_type = value & 0xff00
        if kind == 0x0000:
            return u"SiglePhaseInverter"
        elif kind == 0x1000:
            return u"ThreePhaseInverter"
        elif kind == 0x2000:
            if SiglePhaseHybrid_type == 0x2000:
                return u"GEN1/2/3"
            elif SiglePhaseHybrid_type == 0x2100:
                return u"PROECO"
            elif SiglePhaseHybrid_type == 0x2200:
                return u"Gen3Plus"
            elif SiglePhaseHybrid_type == 0x2300:
                return u"GIV-PV-G3"
            else:
                return u"SiglePhaseHybrid"
        elif kind == 0x3000:
            return u"SiglePhaseAcCouple"
        elif kind == 0x4000:
            return u"ThreePhaseHybrid"
        elif kind == 0x5000:
            if value == 0x5100:
                return u"EMS-Ac Couple"
            else:
                return u"EMS-PCS"
        elif kind == 0x6000:
            return u"ThreePhaseAcCouple"
        elif kind == 0x7000:
            return u"Gateway"
        elif kind == 0x8000:
            return u"AIO"
        else:
            pass
        return "0x{:04x}".format(value)

    def _get_alarm_dic(self):
        alarms = (
            # fault
            Alarm(self._get_fault_id(0), info=u"Inverter NTC Fault"),
            Alarm(self._get_fault_id(1), info=u"Grid Frequency Fault"),
            Alarm(self._get_fault_id(2), info=u"Grid Voltage Fault"),
            Alarm(self._get_fault_id(3), info=u"PV Over Voltage"),
            Alarm(self._get_fault_id(4), info=u"DCI High"),
            Alarm(self._get_fault_id(5), info=u"Current Leak High"),
            Alarm(self._get_fault_id(6), info=u"PV Isolation Fault"),
            Alarm(self._get_fault_id(7), info=u"No Utility"),
            Alarm(self._get_fault_id(8), info=u"Inverter Current Fault"),
            Alarm(self._get_fault_id(9), info=u"Bus Over Voltage"),
            Alarm(self._get_fault_id(10), info=u"DSP Communication Fault"),
            Alarm(self._get_fault_id(11), info=u"Hall Sensor Fault"),
            Alarm(self._get_fault_id(12), info=u"GFCI Fault"),
            Alarm(self._get_fault_id(13), info=u"Inverter Voltage Fault"),
            Alarm(self._get_fault_id(14), info=u"Relay Fault"),
            Alarm(self._get_fault_id(15), info=u"Inverter Frequency Fault"),
            # 16 17 18 19 20 21
            Alarm(self._get_fault_id(22), info=u"EEPROM Fault"),
            Alarm(self._get_fault_id(23), info=u"Consistent Fault"),
            Alarm(self._get_fault_id(24), info=u"ARM Communication Fault"),
            Alarm(self._get_fault_id(25), info=u"Grid Port Monitor Com Fail"),
            # 26 27
            Alarm(self._get_fault_id(28), info=u"BackUp Overload Fault"),
            # 29 30 31
            # sys fault
            # byte 0
            Alarm(self._get_sys_fault_id(0), info=u"BDC OCP Fault TZ"),
            Alarm(self._get_sys_fault_id(1), info=u"BDC OCP Fault ISR"),
            #3
            Alarm(self._get_sys_fault_id(3), info=u"INV OCP Fault TZ"),
            Alarm(self._get_sys_fault_id(4), info=u"Bus Voltage High ISR"),
            Alarm(self._get_sys_fault_id(5), info=u"Bus2 Voltage High ISR"),
            # 6
            Alarm(self._get_sys_fault_id(7), info=u"Battery Voltage High ISR"),
            # byte 1
            Alarm(self._get_sys_fault_id(8), info=u"Grid Frequency Outrange"),
            #9 10
            Alarm(self._get_sys_fault_id(11), info=u"Grid Voltage Outrange"),
            # 12 13 14
            Alarm(self._get_sys_fault_id(15), info=u"Grid Zero-cross Loss"),
            # byte 2
            # 16 17 18 19 20
            Alarm(self._get_sys_fault_id(21), info=u"Paralle Grid Fault"),
            Alarm(self._get_sys_fault_id(22), info=u"GFCI Damage"),
            Alarm(self._get_sys_fault_id(23), info=u"Gateway COM Fault"),
            # byte 3
            Alarm(self._get_sys_fault_id(24), info=u"No AC Connection"),
            # 25 26 27 28 29 30
            Alarm(self._get_sys_fault_id(31), info=u"INV OCP Fault ISR"),
            # byte 4
            Alarm(self._get_sys_fault_id(32), info=u"Grid-connected  V/F OutRange"),
            # 33
            Alarm(self._get_sys_fault_id(34), info=u"Backflow Time Out"),
            Alarm(self._get_sys_fault_id(35), info=u"Over Load Fault"),
            # 36
            Alarm(self._get_sys_fault_id(37), info=u"Grid Voltage Unbalance"),
            # 38 39
            # byte 5
            # 40
            Alarm(self._get_sys_fault_id(41), info=u"DCV High"),
            Alarm(self._get_sys_fault_id(42), info=u"EPS Voltage High"),
            Alarm(self._get_sys_fault_id(43), info=u"EPS Over Load"),
            Alarm(self._get_sys_fault_id(44), info=u"EPS Bus Voltage Low"),
            Alarm(self._get_sys_fault_id(45), info=u"EPS_Negative Power Fault"),
            Alarm(self._get_sys_fault_id(46), info=u"Para Load Abnormal Fault"),
            Alarm(self._get_sys_fault_id(47), info=u"EPS Voltage Low"),
            # byte 6
            Alarm(self._get_sys_fault_id(48), info=u"Para Bat Side Wrong Fault"),
            Alarm(self._get_sys_fault_id(49), info=u"Bat Voltage High"),
            Alarm(self._get_sys_fault_id(50), info=u"Soft Start Fail"),
            Alarm(self._get_sys_fault_id(51), info=u"BUS2 Voltage Abnomal"),
            Alarm(self._get_sys_fault_id(52), info=u"Battery Act Exit"),
            Alarm(self._get_sys_fault_id(53), info=u"Battery Voltage Low"),
            Alarm(self._get_sys_fault_id(54), info=u"Battery Open"),
            Alarm(self._get_sys_fault_id(55), info=u"Battery reversed"),
            # byte 7
            Alarm(self._get_sys_fault_id(56), info=u"BMS Power Forbid"),
            Alarm(self._get_sys_fault_id(57), info=u"Leadacid Bat NTC Open"),
            Alarm(self._get_sys_fault_id(58), info=u"Battery Sleep"),
            # 59 60
            Alarm(self._get_sys_fault_id(61), info=u"Bat Match Fault"),
            Alarm(self._get_sys_fault_id(62), info=u"BMS COM Fault"),
            Alarm(self._get_sys_fault_id(63), info=u"BMS Error"),
            # byte 8
            Alarm(self._get_sys_fault_id(64), info=u"PV Over Current Fault"),
            Alarm(self._get_sys_fault_id(65), info=u"PV Heatsink Over Temperature"),
            Alarm(self._get_sys_fault_id(66), info=u"PV Voltage Low"),
            Alarm(self._get_sys_fault_id(67), info=u"PV2 Bus Soft Warn"),
            Alarm(self._get_sys_fault_id(68), info=u"PV NTC Open Fault"),
            Alarm(self._get_sys_fault_id(69), info=u"PV OCP Fault TZ"),
            #70
            Alarm(self._get_sys_fault_id(71), info=u"PV OCP Fault ISR"),
            # byte 9
            # 72 73 74 75 76 77 78 79
            # byte 10
            Alarm(self._get_sys_fault_id(80), info=u"INV Over Temperature"),
            Alarm(self._get_sys_fault_id(81), info=u"BuckBoost Over Temperature"),
            Alarm(self._get_sys_fault_id(82), info=u"Boost Over Temperature"),
            Alarm(self._get_sys_fault_id(83), info=u"PV Voltage High"),
            Alarm(self._get_sys_fault_id(84), info=u"Bus Voltage High"),
            Alarm(self._get_sys_fault_id(85), info=u"NTC Open"),
            Alarm(self._get_sys_fault_id(86), info=u"PV Isolation Low"),
            Alarm(self._get_sys_fault_id(87), info=u"DCI High"),
            # byte 11
            Alarm(self._get_sys_fault_id(88), info=u"PV2 Short Fault"),
            Alarm(self._get_sys_fault_id(89), info=u"PV1 Short Fault"),
            Alarm(self._get_sys_fault_id(90), info=u"FW Unmatch"),
            Alarm(self._get_sys_fault_id(91), info=u"Bus Voltage Unbalance"),
            Alarm(self._get_sys_fault_id(92), info=u"Relay Fault"),
            Alarm(self._get_sys_fault_id(93), info=u"Init Model Fault"),
            Alarm(self._get_sys_fault_id(94), info=u"Auot Test Fault"),
            Alarm(self._get_sys_fault_id(95), info=u"EPS Output Short Fault"),
            # byte 12
            Alarm(self._get_sys_fault_id(96), info=u"Para System Fualt"),
            Alarm(self._get_sys_fault_id(97),info=u"GFCI High"),
            #Alarm(self._get_sys_fault_id(98), info=u"Master Force SPF ault"),
            Alarm(self._get_sys_fault_id(99), info=u"OCP Times Excessive"),
            Alarm(self._get_sys_fault_id(100), info=u"Internal Com Fault2"),
            Alarm(self._get_sys_fault_id(101), info=u"Internal Com Fault1"),
            Alarm(self._get_sys_fault_id(102), info=u"Exter Device Faulty"),
            Alarm(self._get_sys_fault_id(103), info=u"NE Detect Fault"),
            # byte 13
            Alarm(self._get_sys_fault_id(104), info=u"Arc Fault"),
            # 105
            Alarm(self._get_sys_fault_id(106), info=u"Hardware Unmatch"),
            Alarm(self._get_sys_fault_id(107), info=u"Fan Fault"),
            Alarm(self._get_sys_fault_id(108), info=u"Internal Over Temp"),
            Alarm(self._get_sys_fault_id(109), info=u"EPS Connected Grid"),
            Alarm(self._get_sys_fault_id(110), info=u"Gird Consistent Fault"),
            Alarm(self._get_sys_fault_id(111), info=u"Internal Com Fault3"),
            # byte 14
            Alarm(self._get_sys_fault_id(112), type=ALARM_TYPE.WARNING, info=u"Over Load"),
            Alarm(self._get_sys_fault_id(113), type=ALARM_TYPE.WARNING, info=u"Battery Over Temperature"),
            # 114
            Alarm(self._get_sys_fault_id(115), type=ALARM_TYPE.WARNING, info=u"AFCIComLoss"),
            Alarm(self._get_sys_fault_id(116), type=ALARM_TYPE.WARNING, info=u"EMSComLoss"),
            Alarm(self._get_sys_fault_id(117), type=ALARM_TYPE.WARNING, info=u"Meter Comm Loss"),
            # 118
            Alarm(self._get_sys_fault_id(119), type=ALARM_TYPE.WARNING, info=u"CT LN Reversed"),
            # byte 15
            Alarm(self._get_sys_fault_id(120), type=ALARM_TYPE.WARNING, info=u"SPD Warning"),
            Alarm(self._get_sys_fault_id(121), type=ALARM_TYPE.WARNING, info=u"Fan Warning"),
            Alarm(self._get_sys_fault_id(122), type=ALARM_TYPE.WARNING, info=u"NTC Open Warning"),
            Alarm(self._get_sys_fault_id(123), type=ALARM_TYPE.WARNING, info=u"Bat Low Power"),
            Alarm(self._get_sys_fault_id(124), type=ALARM_TYPE.WARNING, info=u"Battery Week"),
            Alarm(self._get_sys_fault_id(125), type=ALARM_TYPE.WARNING, info=u"BMS Warning"),
            Alarm(self._get_sys_fault_id(126), type=ALARM_TYPE.WARNING, info=u"Battery Need Charge"),
            Alarm(self._get_sys_fault_id(127), type=ALARM_TYPE.WARNING, info=u"Battery Full"),
            #parallel fault
            # byte 17
            # 136 137
            Alarm(self._get_parallel_fault_id(2), info=u"Parallel EPS Voltage Different"),
            Alarm(self._get_parallel_fault_id(3), info=u"Parallel Fault"),
            Alarm(self._get_parallel_fault_id(4), info=u"Parallel HightFreSYNLineLoss"),
            Alarm(self._get_parallel_fault_id(5), info=u"Parallel LowFreSYNLineLoss"),
            Alarm(self._get_parallel_fault_id(6), info=u"Parallel Can COM Loss"),
            Alarm(self._get_parallel_fault_id(7), info=u"Parallel HOST Line Loss"),
            # byte 16
            Alarm(self._get_parallel_fault_id(8), info=u"Parallel Load Percent Different"),
            Alarm(self._get_parallel_fault_id(9), info=u"Parallel Parameter Different"),
            Alarm(self._get_parallel_fault_id(10), info=u"Parallel Output Setting Different"),
            Alarm(self._get_parallel_fault_id(11), info=u"Parallel Grid Frequency Different"),
            Alarm(self._get_parallel_fault_id(12), info=u"Parallel Grid Voltage Different"),
            Alarm(self._get_parallel_fault_id(13), info=u"Parallel Battery Voltage Different"),
            Alarm(self._get_parallel_fault_id(14), info=u"Parallel Output Voltage Different"),
            Alarm(self._get_parallel_fault_id(15), info=u"Parallel Version Different"),
            # warning
            Alarm(self._get_warning_id(0),
                  type=ALARM_TYPE.WARNING,
                  info=u"BMS Charger Under Temperature"),
            Alarm(self._get_warning_id(1),
                  type=ALARM_TYPE.WARNING,
                  info=u"BMS Discharger Under Temperature"),
            Alarm(self._get_warning_id(2),
                  type=ALARM_TYPE.WARNING,
                  info=u"BMS Charger Over Temperature"),
            Alarm(self._get_warning_id(3),
                  type=ALARM_TYPE.WARNING,
                  info=u"BMS Discharger Over Temperature"),
            Alarm(self._get_warning_id(4),
                  type=ALARM_TYPE.WARNING,
                  info=u"BMS Under Voltage"),
            Alarm(self._get_warning_id(5),
                  type=ALARM_TYPE.WARNING,
                  info=u"BMS Over Voltage"),
            Alarm(self._get_warning_id(6),
                  type=ALARM_TYPE.WARNING,
                  info=u"BMS Discharger Short Current"),
            Alarm(self._get_warning_id(7),
                  type=ALARM_TYPE.WARNING,
                  info=u"BMS Discharger Over Current"),
            Alarm(self._get_warning_id(8),
                  type=ALARM_TYPE.WARNING,
                  info=u"CHGDIS Module Temperture Fault"),
            Alarm(self._get_warning_id(9),
                  type=ALARM_TYPE.WARNING,
                  info=u"Bat Temperture Fault"),
            Alarm(self._get_warning_id(10),
                  type=ALARM_TYPE.WARNING,
                  info=u"BMS COM Fail"),
            Alarm(self._get_warning_id(11),
                  type=ALARM_TYPE.WARNING,
                  info=u"Check connection on battery"),
            Alarm(self._get_warning_id(12),
                  type=ALARM_TYPE.WARNING,
                  info=u"Bat Soft Start Fault"),
            Alarm(self._get_warning_id(13),
                  type=ALARM_TYPE.WARNING,
                  info=u"Bat Voltage Low"),
            Alarm(self._get_warning_id(14),
                  type=ALARM_TYPE.WARNING,
                  info=u"Bat Voltage High"),
            Alarm(self._get_warning_id(15),
                  type=ALARM_TYPE.WARNING,
                  info=u"Eectricity Meter Com Fail"),
            # hbms fault
            # Packn_WaringStateWord
            Alarm(self._get_hbms_fault_id(31), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Monomer overpressure"),
            Alarm(self._get_hbms_fault_id(30), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Cell undervoltage"),
            Alarm(self._get_hbms_fault_id(29), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Total pressure overvoltage"),
            Alarm(self._get_hbms_fault_id(28), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:The total voltage is undervoltage"),
            Alarm(self._get_hbms_fault_id(27), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Module overvoltage"),
            Alarm(self._get_hbms_fault_id(26), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:The module is undervoltaged"),
            Alarm(self._get_hbms_fault_id(25), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Charging overcurrent"),
            Alarm(self._get_hbms_fault_id(24), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Discharge overcurrent"),
            Alarm(self._get_hbms_fault_id(23), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Charge over temperature"),
            Alarm(self._get_hbms_fault_id(22), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Charging is under-temperature"),
            Alarm(self._get_hbms_fault_id(21), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Discharge overtemperature"),
            Alarm(self._get_hbms_fault_id(20), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Under-discharge temperature"),
            Alarm(self._get_hbms_fault_id(19), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Too large differential pressure"),
            Alarm(self._get_hbms_fault_id(18), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Too large temperature difference"),
            Alarm(self._get_hbms_fault_id(17), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Communication with PCS timed out"),
            Alarm(self._get_hbms_fault_id(16), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:The voltage acquisition timed out"),
            #15 14 13
            Alarm(self._get_hbms_fault_id(12), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:The temperature collection timed out"),
            Alarm(self._get_hbms_fault_id(11), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Fault masking error"),
            Alarm(self._get_hbms_fault_id(10), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:The current collection is abnormal"),
            Alarm(self._get_hbms_fault_id(9), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Slave communication  lost"),
            Alarm(self._get_hbms_fault_id(8), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:The total pressure collect  abnormally"),
            # 7 6 5 4 3 2 1 0
            # Packn_ProtectStateWord
            Alarm(self._get_hbms_fault_id(63), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Monomer overpressure"),
            Alarm(self._get_hbms_fault_id(62), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Cell undervoltage"),
            Alarm(self._get_hbms_fault_id(61), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Total pressure overvoltage"),
            Alarm(self._get_hbms_fault_id(60), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:The total voltage is undervoltage"),
            Alarm(self._get_hbms_fault_id(59), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Module overvoltage"),
            Alarm(self._get_hbms_fault_id(58), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:The module is undervoltaged"),
            Alarm(self._get_hbms_fault_id(57), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Charging overcurrent"),
            Alarm(self._get_hbms_fault_id(56), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Discharge overcurrent"),
            Alarm(self._get_hbms_fault_id(55), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Charge over temperature"),
            Alarm(self._get_hbms_fault_id(54), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Charging is under-temperature"),
            Alarm(self._get_hbms_fault_id(53), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Discharge overtemperature"),
            Alarm(self._get_hbms_fault_id(52), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Under-discharge temperature"),
            Alarm(self._get_hbms_fault_id(51), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Too large differential pressure"),
            Alarm(self._get_hbms_fault_id(50), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Too large temperature difference"),
            Alarm(self._get_hbms_fault_id(49), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Hardware discharge overcurrent"),
            Alarm(self._get_hbms_fault_id(48), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Hardware charging overcurrent"), 
            # 47 46 45 44 43 42
            Alarm(self._get_hbms_fault_id(41), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Fast overvoltage protection"),
            Alarm(self._get_hbms_fault_id(40), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Rapid temperature rise protection"),
            # 39 38 37 36 35 34 33 32
            # Packn_SysFaultStateWord
            Alarm(self._get_hbms_fault_id(95), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Insulation fault protection"),
            Alarm(self._get_hbms_fault_id(94), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Parameter loading failed"),
            Alarm(self._get_hbms_fault_id(93), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Precharge failed"),
            Alarm(self._get_hbms_fault_id(92), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:The precharge timed out"),
            Alarm(self._get_hbms_fault_id(91), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:The wiring harness is connected incorrectly"),
            Alarm(self._get_hbms_fault_id(90), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Harness disconnect error"),
            Alarm(self._get_hbms_fault_id(89), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:The cell temperature acquisition timed out"),
            Alarm(self._get_hbms_fault_id(88), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:The cell voltage acquisition timed out"),
            #Alarm(self._get_hbms_fault_id(87), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:obligate"),
            Alarm(self._get_hbms_fault_id(86), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:The ADC temperature acquisition of the MCU timed out"),
            Alarm(self._get_hbms_fault_id(85), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Total acquisition timeout"),
            Alarm(self._get_hbms_fault_id(84), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Positive relay adhesion"),
            Alarm(self._get_hbms_fault_id(83), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Negative relay adhesion"),
            Alarm(self._get_hbms_fault_id(82), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:The disconnector is not closed"),
            #Alarm(self._get_hbms_fault_id(81), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:obligate"),
            Alarm(self._get_hbms_fault_id(80), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Acquisition board configuration parameters"),
            #79
            Alarm(self._get_hbms_fault_id(78), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:The cell voltage acquisition is abnormal"),
            Alarm(self._get_hbms_fault_id(77), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Abnormal cell temperature acquisition"),
            #Alarm(self._get_hbms_fault_id(76), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:obligate"),
            Alarm(self._get_hbms_fault_id(75), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:The reference voltage acquisition is abnormal"),
            Alarm(self._get_hbms_fault_id(74), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:The total pressure acquisition is abnormal"),
            Alarm(self._get_hbms_fault_id(73), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:Excessive voltage protection at the load side"),
            Alarm(self._get_hbms_fault_id(72), type=ALARM_TYPE.HBMS_FAULT, info=u"BMS:The throttling does not respond"),
            #71 70 69 68 67 66 65 64
            #BDC Fault
            Alarm(self._get_bdc_fault_id(0), type=ALARM_TYPE.FAULT, info=u"CHGDIS Module Temperature Fault"),
            Alarm(self._get_bdc_fault_id(1), type=ALARM_TYPE.FAULT, info=u"Bat Temperature Fault"),
            Alarm(self._get_bdc_fault_id(2), type=ALARM_TYPE.FAULT, info=u"BMS COM Fail"),
            #3
            Alarm(self._get_bdc_fault_id(4), type=ALARM_TYPE.FAULT, info=u"Bat Soft Start Fault"),
            Alarm(self._get_bdc_fault_id(5), type=ALARM_TYPE.FAULT, info=u"Bat Voltage Low"),
            Alarm(self._get_bdc_fault_id(6), type=ALARM_TYPE.FAULT, info=u"Bat Voltage High"),
            #7
            # 8 9 10 11 12 13 14 15
            Alarm(self._get_bdc_fault_id(16), type=ALARM_TYPE.FAULT, info=u"ParaBatSideWrongFault"),
            Alarm(self._get_bdc_fault_id(17), type=ALARM_TYPE.FAULT, info=u"BatVoltHigh"),
            Alarm(self._get_bdc_fault_id(18), type=ALARM_TYPE.FAULT, info=u"SoftStartFail"),
            Alarm(self._get_bdc_fault_id(19), type=ALARM_TYPE.FAULT, info=u"BUS2Abnoma"),
            Alarm(self._get_bdc_fault_id(20), type=ALARM_TYPE.FAULT, info=u"BatteryActExit"),
            Alarm(self._get_bdc_fault_id(21), type=ALARM_TYPE.FAULT, info=u"BatVoltLow"),
            Alarm(self._get_bdc_fault_id(22), type=ALARM_TYPE.FAULT, info=u"BatTerminalOpen"),
            Alarm(self._get_bdc_fault_id(23), type=ALARM_TYPE.FAULT, info=u"BatTerminalReverse"),
            Alarm(self._get_bdc_fault_id(24), type=ALARM_TYPE.FAULT, info=u"BmsPowerForbid"),
            Alarm(self._get_bdc_fault_id(25), type=ALARM_TYPE.FAULT, info=u"BatNTCOpen"),
            Alarm(self._get_bdc_fault_id(26), type=ALARM_TYPE.FAULT, info=u"BatSleep"),
            #27 28
            Alarm(self._get_bdc_fault_id(29), type=ALARM_TYPE.FAULT, info=u"BatMatchFault"),
            Alarm(self._get_bdc_fault_id(30), type=ALARM_TYPE.FAULT, info=u"BMS Comm Fault"),
            Alarm(self._get_bdc_fault_id(31), type=ALARM_TYPE.FAULT, info=u"BMSError"),
        )
        return {item.id: item for item in alarms}

    def _get_decimals_dic(self):
        return {
            PDUID.PARM_PT_PV_IP_START_VOL_60: 1,
            PDUID.PARM_PT_AC_VOL_LOW_63: 1,
            PDUID.PARM_PT_AC_VOL_HIGH_64: 1,
            PDUID.PARM_PT_AC_FREQ_LOW_65: 2,
            PDUID.PARM_PT_AC_FREQ_HIGH_66: 2,
            PDUID.PARM_PT_AC_VOL_LOW2_71: 1,
            PDUID.PARM_PT_AC_VOL_HIGH2_72: 1,
            PDUID.PARM_PT_AC_FREQ_LOW2_73: 2,
            PDUID.PARM_PT_AC_FREQ_HIGH2_74: 2,
            PDUID.PARM_PT_AC_VOL_LOW_CONNECT_79: 1,
            PDUID.PARM_PT_AC_VOL_HIGH_CONNECT_80: 1,
            PDUID.PARM_PT_AC_FREQ_LOW_CONNECT_81: 2,
            PDUID.PARM_PT_AC_FREQ_HIGH_CONNECT_82: 2,
            PDUID.PARM_PT_VOL_10MIN_83: 1,
            PDUID.PARM_PT_BAT_UNDER_VOL_97: 2,
            PDUID.PARM_PT_BAT_OVER_VOL_98: 2,
            PDUID.PARM_SP_LOCK_IN_AC_144: 1,
            PDUID.PARM_SP_LOCK_OUT_AC_145: 1,
            PDUID.PARM_OT_OFF_GRID_RATED_VOL_307: 1,
            PDUID.PARM_OT_AC_0_CURR_LOW_VOL_315: 1,
            PDUID.PARM_OT_AC_0_CURR_HIGH_VOL_316: 1,
            PDUID.PARM_OT_OVER_F_LOAD_DERATE_P_321: 2,
            PDUID.PARM_OT_UNDER_F_LOAD_DERATE_P_326: 2,
            PDUID.REAL_BASE_PV1_VOL_1: 1,
            PDUID.REAL_BASE_PV2_VOL_2: 1,
            PDUID.REAL_BASE_PV3_VOL_420: 1,
            PDUID.REAL_BASE_PV3_CURR_421: 1,
            PDUID.REAL_BASE_PV3_KWH_438: 1,
            PDUID.REAL_BASE_PV4_VOL_423: 1,
            PDUID.REAL_BASE_PV4_CURR_424: 1,
            PDUID.REAL_BASE_PV4_KWH_439: 1,
            PDUID.REAL_BASE_PV5_VOL_426: 1,
            PDUID.REAL_BASE_PV5_CURR_427: 1,
            PDUID.REAL_BASE_PV5_KWH_440: 1,
            PDUID.REAL_BASE_PV6_VOL_429: 1,
            PDUID.REAL_BASE_PV6_CURR_430: 1,
            PDUID.REAL_BASE_PV6_KWH_441: 1,
            PDUID.REAL_BASE_EXTERNAL_PV1_VOL_432: 1,
            PDUID.REAL_BASE_EXTERNAL_PV1_CURR_433: 1,
            PDUID.REAL_BASE_EXTERNAL_PV1_KWH_442: 1,
            PDUID.REAL_BASE_EXTERNAL_PV2_VOL_435: 1,
            PDUID.REAL_BASE_EXTERNAL_PV2_CURR_436: 1,
            PDUID.REAL_BASE_EXTERNAL_PV2_KWH_443: 1,
            PDUID.REAL_BASE_BUS_VOL_P_3: 1,
            PDUID.REAL_BASE_BUS_VOL_N_4: 1,
            PDUID.REAL_BASE_GRID_VOL_5: 1,
            PDUID.REAL_BASE_BAT_DCHG_KWH_6_7: 1,
            PDUID.REAL_BASE_PV1_CURR_8: 1,
            PDUID.REAL_BASE_PV2_CURR_9: 1,
            PDUID.REAL_BASE_GRID_EXPORT_CURR_10: 1,
            PDUID.REAL_BASE_PV_kWH_11_12: 1,
            PDUID.REAL_BASE_GRID_FREQ_13: 2,
            PDUID.REAL_BASE_BUS_VOL_15: 1,
            PDUID.REAL_BASE_PV1_KWH_17: 1,
            PDUID.REAL_BASE_PV2_KWH_19: 1,
            PDUID.REAL_BASE_GRID_KWH_TTL_21_22: 1,
            PDUID.REAL_BASE_AMBIENT_TEMP_23: 1,
            PDUID.REAL_BASE_GRID_KWH_OUT_25: 1,
            PDUID.REAL_BASE_GRID_KWH_IN_26: 1,
            PDUID.REAL_BASE_AC_CHG_KWH_TTL_27_28: 1,
            PDUID.REAL_BASE_GRID_KWH_IN_TTL_32_33: 1,
            PDUID.REAL_BASE_AC_CHG_KWH_35: 1,
            PDUID.REAL_BASE_CHG_KWH_36: 1,
            PDUID.REAL_BASE_DCHG_KWH_37: 1,
            PDUID.REAL_BASE_INV_TEMP_41: 1,
            PDUID.REAL_BASE_INV_OUT_KWH_44: 1,
            PDUID.REAL_BASE_INV_OUT_KWH_TTL_45_46: 1,
            PDUID.REAL_BASE_BAT_VOL_50: 2,
            PDUID.REAL_BASE_BAT_CURR_51: 2,
            PDUID.REAL_BASE_OP_VOL_53: 1,
            PDUID.REAL_BASE_OP_FREQ_54: 2,
            PDUID.REAL_BASE_CHG_TEMP_55: 1,
            PDUID.REAL_BASE_BAT_TEMP_56: 1,
            PDUID.REAL_BASE_INV_AC_CURR_PORT_58: 2,
            PDUID.REAL_BMS_CELL1_TEMP_76: 1,
            PDUID.REAL_BMS_CELL2_TEMP_77: 1,
            PDUID.REAL_BMS_CELL3_TEMP_78: 1,
            PDUID.REAL_BMS_CELL4_TEMP_79: 1,
            PDUID.REAL_BMS_MSFT_TEMP_81: 1,
            PDUID.REAL_BMS_FULL_CAP_84_85: 2,
            PDUID.REAL_BMS_DESIGN_CAP_86_87: 2,
            PDUID.REAL_BMS_REMAIN_CAP_88_89: 2,
            PDUID.REAL_BMS_BAT_CAP_101_102: 1,
            PDUID.REAL_BMS_TMP_MAX_103: 1,
            PDUID.REAL_BMS_TMP_MIN_104: 1,
            PDUID.REAL_BMS_DCHG_KWH_105: 1,
            PDUID.REAL_BMS_CHG_KWH_106: 1,
            PDUID.REAL_METER_L1_VOL_60: 1,
            PDUID.REAL_METER_L2_VOL_61: 1,
            PDUID.REAL_METER_L3_VOL_62: 1,
            PDUID.REAL_METER_L1_CURR_63: 2,
            PDUID.REAL_METER_L2_CURR_64: 2,
            PDUID.REAL_METER_L3_CURR_65: 2,
            PDUID.REAL_METER_FREQ_84: 2,
            PDUID.REAL_METER_IMPORT_KWH_TTL_85: 1,
            PDUID.REAL_METER_EXPORT_KWH_TTL_87: 1,
            PDUID.REAL_HBMS_BCU_BUS_VOL_73: 1,
            PDUID.REAL_HBMS_BCU_LOAD_VOL_74: 1,
            PDUID.REAL_HBMS_BCU_NEG_BUS_VOL_75: 1,
            PDUID.REAL_HBMS_BCU_BUS_CURR_76: 1,
            PDUID.REAL_HBMS_BCU_POWER_79: 1,
            PDUID.REAL_HBMS_BCU_CHG_ADD_POWER_82_83: 1,
            PDUID.REAL_HBMS_BCU_DCHG_ADD_POWER_84_85: 1,
            PDUID.REAL_HBMS_BCU_CHG_ADD_AH_86_87: 1,
            PDUID.REAL_HBMS_BCU_DCHG_ADD_AH_88_89: 1,
            PDUID.REAL_HBMS_BCU_CUR_Allow_CHG_POWER_90_91: 1,
            PDUID.REAL_HBMS_BCU_CUR_Allow_DCHG_POWER_92_93: 1,
            PDUID.REAL_HBMS_BCU_CUR_Allow_CHG_CAP_94_95: 1,
            PDUID.REAL_HBMS_BCU_CUR_Allow_DCHG_CAP_96_97: 1,
            PDUID.REAL_HBMS_BCU_SYS_CAP_98: 1,
            PDUID.REAL_HBMS_BCU_REMAIN_CAP_99: 1,
            PDUID.REAL_HBMS_BCU_MIN_DCHG_VOL_102: 1,
            PDUID.REAL_HBMS_BCU_MIN_CHG_VOL_103: 1,
            PDUID.REAL_HBMS_BCU_MIN_DCHG_CURR_104: 1,
            PDUID.REAL_HBMS_BCU_MIN_CHG_CURR_105: 1,
            PDUID.REAL_HBMS_BCU_126: 1,
            PDUID.REAL_HBMS_BCU_129: 1,
            PDUID.REAL_HBMS_BCU_132: 1,
            PDUID.REAL_HBMS_BCU_133: 1,
            PDUID.REAL_HBMS_BCU_135: 1,
            PDUID.REAL_HBMS_BCU_137: 1,
            PDUID.REAL_PARALLEL_LINE_VOLT_74: 1,
            PDUID.REAL_PARALLEL_LINE_FREQ_75: 2,
            PDUID.REAL_PARALLEL_BAT_VOLT_77: 1,
            PDUID.REAL_PARALLEL_BAT_CURR_78: 2,
            PDUID.REAL_PARALLEL_INV_VOLT_83: 1,
            PDUID.REAL_PARALLEL_INV_FREQ_84: 2,
            PDUID.REAL_PARALLEL_BMS_BAT_VOLT_85: 1,
            PDUID.REAL_PARALLEL_BMS_BAT_CURR_86: 2,
            PDUID.REAL_BASE_BAT_CHARGE_KWH_TTL_194_195: 1,
            PDUID.REAL_BASE_BAT_DISCHARGE_KWH_TTL_196_197: 1,
            PDUID.REAL_MPPT_NTC1_241: 1,
            PDUID.REAL_MPPT_NTC2_242: 1,
            PDUID.REAL_IBM_BUS_VOLT_246: 1,
            PDUID.REAL_IBM_BUS2_VOLT_247: 1,
            PDUID.REAL_IBM_BAT_VOLT_248: 1,
            PDUID.REAL_IBM_BB_CURR_249: 2,
            PDUID.REAL_IBM_BB_HEAT_SINK_TEMP_251: 1,
            PDUID.REAL_IBM_LLC1_SINK_TEMP_252: 1,
            PDUID.REAL_IBM_LLC2_SINK_TEMP_253: 1,
            PDUID.REAL_IBM_REQUEST_CHG_CURRENT_271: 2,
            PDUID.REAL_IBM_REQUEST_DISCHG_CURRENT_272: 2,
            PDUID.REAL_IBM_DSG_CAPACITY_278: 1,
            PDUID.REAL_IBM_FULL_CAPACITY_279: 1,
            PDUID.REAL_IBM_REMAIN_CAPACITY_280: 1,
            PDUID.REAL_IBM_BAT_V_SUM_281: 1,
            PDUID.REAL_IBM_BAT_V_BAT_282: 1,
            PDUID.REAL_IBM_BAT_IM_AVG_283: 1,
            PDUID.REAL_IBM_BAT_TEMP0_301: 1,
            PDUID.REAL_IBM_BAT_TEMP1_302: 1,
            PDUID.REAL_IBM_BAT_TEMP2_303: 1,
            PDUID.REAL_IBM_BAT_TEMP3_304: 1,
            PDUID.REAL_IBM_BAT_TEMP4_305: 1,
            PDUID.REAL_IBM_BAT_TEMP5_306: 1,
            PDUID.REAL_IBM_BAT_R0_319: 3,
            PDUID.REAL_IBM_BAT_R1_320: 3,
            PDUID.REAL_IBM_BAT_R2_321: 3,
            PDUID.REAL_IBM_BAT_R3_322: 3,
            PDUID.REAL_IBM_BAT_R4_323: 3,
            PDUID.REAL_IBM_BAT_R5_324: 3,
            PDUID.REAL_IBM_SOE_DAY_CHG_327: 1,
            PDUID.REAL_IBM_SOE_DAY_DISCHG_328: 1,
            PDUID.REAL_IBM_SOE_CHG_329: 1,
            PDUID.REAL_IBM_SOE_DISCHG_330: 1,
        }

    def _get_translate_dic(self):
        bool_common = {0: u"Yes", 1: "No"}
        return {
            PDUID.REAL_BASE_INV_STATUS_0: {
                0: u"Waiting",
                1: u"Normal",
                2: u"Warning",
                3: u"Fault",
                4: u"Flash(FW Update)"
            },
            PDUID.PARM_BASE_MODULE_LOW_2_SAFETY: {
                0: u"VDE0126",
                1: u"VDE0126",
                2: u"EN50549",
                3: u"AS4777_A",
                4: u"CEI021",
                5: u"Mauri",
                6: u"XINA1",
                7: u"N4105",
                8: u"G98",
                9: u"Netherlands",
                10: u"CQC",
                11: u"Poland",
                12: u"G99",
                13: u"Belgium",
                14: u"CQC_1",
                15: u"NIreland",
                16: u"G98_NI",
                17: u"G99_NI",
                18: u"NRS_097",
                19: u"NewZealand",
                20: u"AS4777_B",
                21: u"AS4777_C",
                22: u"Sweden",
                23: u"Finland",
                24: u"Denmark1",
                25: u"Romanian",
                26: u"Czech",
                27: u"Spain",
                28: u"Denmark2",
            },
            PDUID.PARM_BASE_MODULE_LOW_2_CAPCITY: {
                10: u"1K",
                20: u"2K",
                30: u"3K",
                36: u"3.6K",
                46: u"4.6K",
                50: u"5K",
                60: u"6K",
                70: u"7K",
                80: u"8K",
                100: u"10K",
                120: u"12K",
            },
            PDUID.REAL_BASE_CHG_DCHG_STATUS_14: {
                0: u"Standby",
                1: u"Charging",
                2: u"Charging",
                3: u"Charging",
                4: u"Charging",
                5: U"Discharging",
                6: u"Fault",
                7: u"Open"
            },
            # PDUID.REAL_BASE_PARALLEL_TYPE_29: {
            #     0: u"New",
            #     1: u"Slave",
            #     2: u"Master"
            # },
            PDUID.REAL_BASE_MODE_49: {
                0: u"Offline",
                1: u"Grid Tied"
            },
            PDUID.REAL_AT_PROCESS_225_H: {
                0: u"Stop",
                1: u"Wating",
                2: u"Testing"
            },
            PDUID.REAL_AT_STEP_225_L: self._at_step_dic,
            PDUID.REAL_AT_STEP_STOP_227: self._at_step_dic,
            PDUID.REAL_AT_STATUS_228: {
                0: u"Waiting",
                1: AT_STATUS_RUNNING,
                2: AT_STATUS_OK,
                3: u"Stop",
                4: AT_STATUS_FAIL,
                5: u"All OK"
            },
            PDUID.REAL_PARALLEL_WORK_MODE_73: {
                0: u"WaitMode",
                1: u"SelfCheckMode",
                2: u"LocalFaultMode",
                3: u"SysFaultMode",
                4: u"FlashMode",
                5: U"PVBatOnlineMode",
                6: u"BatOnlineMode",
                7: u"PVBatOfflineMode",
                8: u"BatOfflineMode",
                9: u"ByPassMode"
            },
            PDUID.REAL_PARALLEL_BB_WORK_MODE_87: {
                0: u"WaitMode",
                1: u"SelfCheckMode",
                2: u"LocalFaultMode",
                3: u"SysFaultMode",
                4: u"FlashMode",
                5: U"PVBatOnlineMode",
                6: u"BatOnlineMode",
                7: u"PVBatOfflineMode",
                8: u"BatOfflineMode",
                9: u"ByPassMode"
            },
            PDUID.REAL_IBM_PROHIBIT_CTRL_FLAG_270: {
                0: u"0",
                1: u"Forbid Charging",
                2: u"Forbid Discharging",
                4: u"Forbid Heating Film",
            },
            PDUID.REAL_IBM_BAL_TYPE_325: {
                0: u"0",
                1: u"Pressure Balance",
                2: u"Tolerance balance",
                3: u"Balanced testing",
            },
            PDUID.REAL_IBM_U_DISK_JUDGMENT_277: {
                0: u"No USB Stick",
                8: u"Has USB Stick",
            },
        }

    def _get_bidic(self):
        bool_common = bidict({0: False, 1: True})
        return {
            PDUID.PARM_BASE_EN_BAT_CHG_LIMIT_20:
            bool_common,
            PDUID.PARM_OT_BAT_RATING_308:
            bidict({
                1000: 0,
                2000: 1,
                2500: 2,
                3000: 3,
                3600: 4,
                4000: 5,
                5000: 6,
                6000: 7,
                7000: 8,
                7500: 9,
                8000: 10,
            }),
            PDUID.PARM_RM_EN_AUTO_JUDGE_BAT_TYPE_58:
            bool_common,
            PDUID.PARM_SP_PF_MODEL_122:
            bidict({
                0: 0,
                1: 1,
                2: 2,
                3: 3,
                4: 4,
                5: 5,
                6: 6,
                8: 7,
                9: 8
            }),
            # PDUID.PARM_SP_EN_FREQ_DERATIN_125:
            # bool_common,
            PDUID.PARM_SP_EN_CEI_6KW_126:
            bool_common,
            PDUID.PARM_SP_EN_AUTO_TEST_127:
            bool_common,
            PDUID.PARM_SP_EN_SPI_128:
            bool_common,
            PDUID.PARM_OT_RESET_SETTINGS_163:
            bidict({
                1: 0,
                100: 1
            }),
            PDUID.PARM_OT_LORA_SETTING_103:
            bool_common,
        }
    
    def _special_bin_dic(self, bit_len=16):
        return {"get": lambda value: "0b{:0{}b}".format(value,bit_len)}

    @property
    def _special_hex_dic(self):
        return {"get": lambda value: "0x{:04x}".format(value)}

    @property
    def _special_module_dic(self):
        return {
            "get": lambda value: "0x{:08x}".format(value),
            "set": lambda value: ((value >> 16) & 0xffff, value & 0xffff)
        }

    @property
    def _special_hh_mm_dic(self):
        return {
            "get": lambda value:
            (2000, 1, 1, *trans.get_hh_mm_from_int(value), 0),
            "set": lambda value: trans.get_int_from_hh_mm(value[3], value[4])
        }

    def _get_virtual_sn(self, value):
        sn = self.pdu_get(PDUID.PARM_BASE_INV_SN_13_17)
        if sn == DEF_SN_10:
            sn = self.pdu_get(PDUID.PARM_INV_SN_180_186)
            if sn == DEF_SN_14 or sn == None:
                sn = DEF_SN_10
        return sn

    def _set_virtual_sn(self, value):
        if len(value) == 10:
            return (value, DEF_SN_14)
        elif len(value) == 14:
            return (DEF_SN_10, value)
        return None
    
    def _get_bit_dic(self, id: PDUID, bit: int):
        return {
            "get":
            lambda value: trans.get_bit(self.pdu_get(id), bit),
            "set":
            lambda value: trans.set_bit(self.pdu_get(id), bit)
            if value else trans.clear_bit(self.pdu_get(id), bit)
        }

    def _get_bits_dic(self, id: PDUID, start_bit: int, num_bits: int):  
        return {  
            "get":  
            lambda value: trans.get_bits(self.pdu_get(id), start_bit, num_bits),  
            "set":  
            lambda value: trans.set_bits(self.pdu_get(id), start_bit, num_bits, value)  
        }

    def _get_special_dic(self):
        HotReqSta_0_3_DIC = {
            0: u"Standby",
            1: u"Normal",
            2: u"Fault",
            3: u"Upgrade"
        }
        BDCWorkMode_0_7_DIC = {
            0: u"Standby",
            1: u"Normal",
            2: u"Fault",
            3: u"Upgrade"
        }
        BDCWorkMode_8_11_DIC = {
            0: u"Standby",
            1: u"Charge",
            2: u"Discharge",
            3: u"Fault",
            4: u"Open"
        }
        Parameter1_3_4_DIC = {
            0: u"Load priority",
            1: u"Bat priority",
            2: u"Grid priority"
        }
        Parameter1_5_6_DIC = {
            0: u"Lead Acid",
            1: u"Lithium"
        }
        Parameter1_10_12_DIC = {
            0: u"single",
            1: u"parallel",
            2: u"3P1",
            3: u"3P2",
            4: u"3P3"
        }
        Parameter1_15_DIC = {
            0: u"single",
            1: u"merge",
        }
        half_dic = {
            "get": lambda value: (value * 0.5),
            "set": lambda value: int(value * 2)
        }
        On_Off_List = {
            0: u"Off",
            1: u"On",
        }
        Freq_List = {
            0: u"50",
            1: u"60",
        }
        Cetif_List= {
                0: u"VDE0126",
                1: u"VDE0126",
                2: u"EN50549",
                3: u"AS4777_A",
                4: u"CEI021",
                5: u"Mauri",
                6: u"XINA1",
                7: u"N4105",
                8: u"G98",
                9: u"Netherlands",
                10: u"CQC",
                11: u"Poland",
                12: u"G99",
                13: u"Belgium",
                14: u"CQC_1",
                15: u"NIreland",
                16: u"G98_NI",
                17: u"G99_NI",
                18: u"NRS_097",
                19: u"NewZealand",
                20: u"AS4777_B",
                21: u"AS4777_C",
                22: u"Sweden",
                23: u"Finland",
                24: u"Denmark1",
                25: u"Romanian",
                26: u"Czech",
                27: u"Spain",
                28: u"Denmark2",
            }
        
        at_dic = {"get": self._get_at_value}

        vol_gear_dic = {"get": lambda value: (value+18)}

        temp_dic = {"get": lambda value: (value+27.3)}

        return {
            PDUID.PARM_BASE_MODULE_HIGH_1_GFCI: self._get_bit_dic(PDUID.PARM_BASE_MODULE_HIGH_1, 1),
            PDUID.PARM_BASE_MODULE_HIGH_1_DCI: self._get_bit_dic(PDUID.PARM_BASE_MODULE_HIGH_1, 2),
            PDUID.PARM_BASE_MODULE_LOW_2_CAPCITY_FOR_SET: {
                "get":
                lambda value: {
                    j: i
                    for i, j in enumerate(self._translate_dic[
                        PDUID.PARM_BASE_MODULE_LOW_2_CAPCITY].keys())
                }.get(value),
                "set":
                lambda value:
                ((self.pdu_get(PDUID.PARM_BASE_MODULE_LOW_2_SAFETY_FOR_SET) <<
                  8) & 0xffff) + (({
                      i: j
                      for i, j in enumerate(self._translate_dic[
                          PDUID.PARM_BASE_MODULE_LOW_2_CAPCITY].keys())
                  }.get(value)) & 0xff)
            },
            PDUID.PARM_BASE_MODULE_LOW_2_SAFETY_FOR_SET: {
                "get":
                lambda value: value,
                "set":
                lambda value: ((value << 8) & 0xffff) + (({
                    i: j
                    for i, j in enumerate(self._translate_dic[
                        PDUID.PARM_BASE_MODULE_LOW_2_CAPCITY].keys())
                }.get(
                    self.pdu_get(PDUID.PARM_BASE_MODULE_LOW_2_CAPCITY_FOR_SET))
                ) & 0xff)
            },
            PDUID.PARM_BASE_MODULE_1_2: self._special_module_dic,
            PDUID.PARM_BASE_INV_SN_13_17: {
                "get":
                lambda value: value,
                "set":
                lambda value:
                (value[0:2], value[2:4], value[4:6], value[6:8], value[8:])
            },
            PDUID.PARM_INV_SN_180_186: {
                "get":
                lambda value: value,
                "set":
                lambda value: (value[0:2], value[2:4], value[4:6], value[6:8],
                               value[8:10], value[10:12], value[12:])
            },
            PDUID.VIRTUAL_SN: {
                "get": self._get_virtual_sn,
                "set": self._set_virtual_sn
            },
            PDUID.VIRTUAL_SYS_TIME: {
                "get": lambda value: timehandler.get_yymmddhhmmss_tuple(),
                "set": lambda value: timehandler.get_yymmddhhmmss_tuple()
            },
            PDUID.VIRTUAL_FW_VER: {
                "get": self._get_fw_version
            },
            PDUID.VIRTUAL_HBMS_BCU_SW_VER: {
                "get": self._get_hbms_fw_version
            },
            PDUID.PARM_BASE_USB_TYPE_22: {
                "get": self._get_usb_type
            },
            PDUID.REAL_BASE_PARALLEL_TYPE_29: {
                "get": self._get_parallel_outputmode_id
            },
            PDUID.PARM_HMI_SYS_TIME_35_40: {
                "get": lambda value: (value[0] + 2000, *value[1:]),
                "set": lambda value: (value[0] - 2000, *value[1:])
            },
            PDUID.REAL_BASE_RUN_TIME_TTL_47_48: half_dic,
            PDUID.PARM_PT_BAT_CHG_111: half_dic,
            PDUID.PARM_PT_BAT_DCHG_112: half_dic,
            PDUID.PARM_BASE_DTC_0: {
                "get": self._get_dtc
            },
            PDUID.REAL_AT_V_F_DEF_229: at_dic,
            PDUID.REAL_AT_V_F_NOW_231: at_dic,
            PDUID.REAL_AT_V_F_232: at_dic,
            PDUID.REAL_AT_V_F_TREAT_233: {
                "get":
                lambda value: DEF_VAL_TEXT
                if self.is_at_status_running else self._get_at_value(value)
            },
            PDUID.REAL_AT_TIME_TREAT_234: {
                "get":
                lambda value: DEF_VAL_TEXT
                if self.is_at_status_running else value
            },
            PDUID.VIRTUAL_INDU_PF_SET: {
                "get": self._get_indu_pf_set,
                "set": lambda value: (int(10000 * (1 + value)), 1)
            },
            PDUID.VIRTUAL_CAP_PF_SET: {
                "get": self._get_cap_pf_set,
                "set": lambda value: (int(10000 * (1 - value)), 1)
            },
            PDUID.REAL_BASE_ARM_FW_VER_400_403: {
                "get": self._get_arm_fw_version
            },
            PDUID.REAL_BASE_AC_DSP_FW_VER_404_407: {
                "get": self._get_ac_dsp_fw_version
            },
            PDUID.REAL_BASE_DC_DSP_FW_VER_408_411: {
                "get": self._get_dc_dsp_fw_version
            },
            PDUID.REAL_BASE_CHIP4_VER_412_415: {
                "get": self._get_chip4_version
            },
            PDUID.REAL_BASE_CHIP5_VER_416_419: {
                "get": self._get_chip5_version
            },
            PDUID.REAL_BASE_PV_SOFT_VER_444_447:{
                "get": self._get_pv_soft_version
            },
            PDUID.VIRTUAL_CALIBRATION: {
                "set":
                lambda value:
                (1024, 1024, 1024, 1024, 1024, 1024, 1024, 1024, 1024)
            },
            PDUID.VIRTUAL_HARD_DSP_VER: {
                "get": self._get_ibm_hard_dsp_version
            },
            PDUID.REAL_IBM_BMS_VERSION_335_338: {
                "get": self._get_ib_fw_version
            },
            PDUID.REAL_HBMS_BCU_R_L_ONLINE_NUM_69: self._special_hex_dic,
            PDUID.REAL_HBMS_BCU_JOB_STATE_70: self._special_hex_dic,
            PDUID.REAL_HBMS_BCU_BREAKER_STATE_71: self._special_hex_dic,
            PDUID.REAL_HBMS_BCU_CTL_STATE_72: self._special_hex_dic,
            PDUID.REAL_HBMS_BCU_FAN_SPEED_STATE_106_L: self._special_hex_dic,
            PDUID.REAL_HBMS_BCU_FAN_FAULT_107: self._special_hex_dic,
            PDUID.REAL_HBMS_BCU_BALENCE_108_109: self._special_hex_dic,
            PDUID.REAL_HBMS_BCU_SELF_CHECK_113: self._special_hex_dic,
            PDUID.REAL_HBMS_BCU_WARN_114_115: self._special_hex_dic,
            PDUID.REAL_HBMS_BCU_PROTECT_116_117: self._special_hex_dic,
            PDUID.REAL_HBMS_BCU_FAULT_118_119: self._special_hex_dic,
            PDUID.PARM_PT_AC_CHG1_START_94:self._special_hh_mm_dic,
            PDUID.PARM_PT_AC_CHG1_END_95:self._special_hh_mm_dic,
            PDUID.PARM_OT_CHG_TIME_START2_243:self._special_hh_mm_dic,
            PDUID.PARM_OT_CHG_TIME_END2_244:self._special_hh_mm_dic,
            PDUID.PARM_OT_CHG_TIME_START3_246:self._special_hh_mm_dic,
            PDUID.PARM_OT_CHG_TIME_END3_247:self._special_hh_mm_dic,
            PDUID.PARM_OT_CHG_TIME_START4_249:self._special_hh_mm_dic,
            PDUID.PARM_OT_CHG_TIME_END4_250:self._special_hh_mm_dic,
            PDUID.PARM_OT_CHG_TIME_START5_252:self._special_hh_mm_dic,
            PDUID.PARM_OT_CHG_TIME_END5_253:self._special_hh_mm_dic,
            PDUID.PARM_OT_CHG_TIME_START6_255:self._special_hh_mm_dic,
            PDUID.PARM_OT_CHG_TIME_END6_256:self._special_hh_mm_dic,
            PDUID.PARM_OT_CHG_TIME_START7_258:self._special_hh_mm_dic,
            PDUID.PARM_OT_CHG_TIME_END7_259:self._special_hh_mm_dic,
            PDUID.PARM_OT_CHG_TIME_START8_261:self._special_hh_mm_dic,
            PDUID.PARM_OT_CHG_TIME_END8_262:self._special_hh_mm_dic,
            PDUID.PARM_OT_CHG_TIME_START9_264:self._special_hh_mm_dic,
            PDUID.PARM_OT_CHG_TIME_END9_265:self._special_hh_mm_dic,
            PDUID.PARM_OT_CHG_TIME_START10_267:self._special_hh_mm_dic,
            PDUID.PARM_OT_CHG_TIME_END10_268:self._special_hh_mm_dic,
            PDUID.PARM_RM_DCHG1_START_TIME_56:self._special_hh_mm_dic,
            PDUID.PARM_RM_DCHG1_END_TIME_57:self._special_hh_mm_dic,
            PDUID.PARM_HMI_DCHG2_START_TIME_44:self._special_hh_mm_dic,
            PDUID.PARM_HMI_DCHG2_END_TIME_45:self._special_hh_mm_dic,
            PDUID.PARM_OT_DCHG_TIME_START3_276:self._special_hh_mm_dic,
            PDUID.PARM_OT_DCHG_TIME_END3_277:self._special_hh_mm_dic,
            PDUID.PARM_OT_DCHG_TIME_START4_279:self._special_hh_mm_dic,
            PDUID.PARM_OT_DCHG_TIME_END4_280:self._special_hh_mm_dic,
            PDUID.PARM_OT_DCHG_TIME_START5_282:self._special_hh_mm_dic,
            PDUID.PARM_OT_DCHG_TIME_END5_283:self._special_hh_mm_dic,
            PDUID.PARM_OT_DCHG_TIME_START6_285:self._special_hh_mm_dic,
            PDUID.PARM_OT_DCHG_TIME_END6_286:self._special_hh_mm_dic,
            PDUID.PARM_OT_DCHG_TIME_START7_288:self._special_hh_mm_dic,
            PDUID.PARM_OT_DCHG_TIME_END7_289:self._special_hh_mm_dic,
            PDUID.PARM_OT_DCHG_TIME_START8_291:self._special_hh_mm_dic,
            PDUID.PARM_OT_DCHG_TIME_END8_292:self._special_hh_mm_dic,
            PDUID.PARM_OT_DCHG_TIME_START9_294:self._special_hh_mm_dic,
            PDUID.PARM_OT_DCHG_TIME_END9_295:self._special_hh_mm_dic,
            PDUID.PARM_OT_DCHG_TIME_START10_297:self._special_hh_mm_dic,
            PDUID.PARM_OT_DCHG_TIME_END10_298:self._special_hh_mm_dic,
            PDUID.REAL_IBM_BDC_FAULT1_255:self._special_bin_dic(),
            PDUID.REAL_IBM_BDC_FAULT2_256:self._special_bin_dic(),
            PDUID.REAL_IBM_SYS_STATUS1_STATUS2_274:self._special_bin_dic(),
            PDUID.REAL_IBM_BAT_STATUS1_STATUS2_289:self._special_bin_dic(),
            PDUID.REAL_IBM_BAT_STATUS3_STATUS4_290:self._special_bin_dic(),
            PDUID.REAL_IBM_BAT_STATUS5_STATUS6_291:self._special_bin_dic(),
            PDUID.REAL_IBM_BAT_STATUS7_292:self._special_bin_dic(),
            PDUID.REAL_IBM_BAT_WARNING1_WARNING2_293:self._special_bin_dic(),
            PDUID.REAL_IBM_BAT_WARNING3_294:self._special_bin_dic(),
            PDUID.REAL_IBM_BALANCE_VALUE_FLAG_326:self._special_bin_dic(),
            PDUID.REAL_PARALLEL_PARAMERTER_SET1_66_0:
            self._get_bit_dic(PDUID.REAL_PARALLEL_PARAMERTER_SET1_66, 0),
            PDUID.REAL_PARALLEL_PARAMERTER_SET1_66_1: {
                "get":
                lambda value: On_Off_List.get(
                    trans.get_bit(self.pdu_get(PDUID.REAL_PARALLEL_PARAMERTER_SET1_66), 1))
            },
            PDUID.REAL_PARALLEL_PARAMERTER_SET1_66_2:
                self._get_bit_dic(PDUID.REAL_PARALLEL_PARAMERTER_SET1_66, 2),
            PDUID.REAL_PARALLEL_PARAMERTER_SET1_66_3_4: {
                "get":
                lambda value: Parameter1_3_4_DIC.get(
                    trans.get_bits(
                        self.pdu_get(PDUID.REAL_PARALLEL_PARAMERTER_SET1_66), 3,
                        2))
            },
            PDUID.REAL_PARALLEL_PARAMERTER_SET1_66_5_6: {
                "get":
                lambda value: Parameter1_5_6_DIC.get(
                    trans.get_bits(
                        self.pdu_get(PDUID.REAL_PARALLEL_PARAMERTER_SET1_66), 5,
                        2))
            },
            PDUID.REAL_PARALLEL_PARAMERTER_SET1_66_7: {
                "get":
                lambda value: On_Off_List.get(
                    trans.get_bit(self.pdu_get(PDUID.REAL_PARALLEL_PARAMERTER_SET1_66), 7))
            },
            PDUID.REAL_PARALLEL_PARAMERTER_SET1_66_8: {
                "get":
                lambda value: On_Off_List.get(
                    trans.get_bit(self.pdu_get(PDUID.REAL_PARALLEL_PARAMERTER_SET1_66), 8))
            },
            PDUID.REAL_PARALLEL_PARAMERTER_SET1_66_9: {
                "get":
                lambda value: Freq_List.get(
                    trans.get_bit(self.pdu_get(PDUID.REAL_PARALLEL_PARAMERTER_SET1_66), 9))
            },
            PDUID.REAL_PARALLEL_PARAMERTER_SET1_66_10_12:  {
                "get":
                lambda value: Parameter1_10_12_DIC.get(
                    trans.get_bits(
                        self.pdu_get(PDUID.REAL_PARALLEL_PARAMERTER_SET1_66), 10,
                        3))
            },
            PDUID.REAL_PARALLEL_PARAMERTER_SET1_66_13:
                self._get_bit_dic(PDUID.REAL_PARALLEL_PARAMERTER_SET1_66, 13),
            PDUID.REAL_PARALLEL_PARAMERTER_SET1_66_14: {
                "get":
                lambda value: Freq_List.get(
                    trans.get_bit(self.pdu_get(PDUID.REAL_PARALLEL_PARAMERTER_SET1_66), 14))
            },
            PDUID.REAL_PARALLEL_PARAMERTER_SET1_66_15: {
                "get":
                lambda value: Parameter1_15_DIC.get(
                    trans.get_bit(self.pdu_get(PDUID.REAL_PARALLEL_PARAMERTER_SET1_66), 15))
            },
            PDUID.REAL_PARALLEL_PARAMERTER_SET4_69_0_8:
                self._get_bits_dic(PDUID.REAL_PARALLEL_PARAMERTER_SET4_69,0,9),
            PDUID.REAL_PARALLEL_PARAMERTER_SET4_69_9_15:
                self._get_bits_dic(PDUID.REAL_PARALLEL_PARAMERTER_SET4_69,9,6),
            PDUID.REAL_PARALLEL_PARAMERTER_SET7_72_0_7:  {
                "get":
                lambda value: Cetif_List.get(
                    trans.get_bits(
                        self.pdu_get(PDUID.REAL_PARALLEL_PARAMERTER_SET7_72), 0,
                        8))
            },
            PDUID.REAL_PARALLEL_PARAMERTER_SET7_72_8: {
                "get":
                lambda value: On_Off_List.get(
                    trans.get_bit(self.pdu_get(PDUID.REAL_PARALLEL_PARAMERTER_SET7_72), 8))
            },
            PDUID.REAL_PARALLEL_PARAMERTER_SET7_72_9: {
                "get":
                lambda value: On_Off_List.get(
                    trans.get_bit(self.pdu_get(PDUID.REAL_PARALLEL_PARAMERTER_SET7_72), 9))
            },
            PDUID.REAL_IBM_BDC_WORK_MODE_254_0_7: {
                "get":
                lambda value: BDCWorkMode_0_7_DIC.get(
                    trans.get_bits(
                        self.pdu_get(PDUID.REAL_IBM_BDC_WORK_MODE_254), 0,
                        8))
            },
            PDUID.REAL_IBM_BDC_WORK_MODE_254_8_11: {
                "get":
                lambda value: BDCWorkMode_8_11_DIC.get(
                    trans.get_bits(
                        self.pdu_get(PDUID.REAL_IBM_BDC_WORK_MODE_254), 8,
                        4))
            },
            PDUID.REAL_IBM_BDC_WORK_MODE_254_12: {
                "get":
                lambda value: On_Off_List.get(
                    trans.get_bit(
                        self.pdu_get(PDUID.REAL_IBM_BDC_WORK_MODE_254), 12))
            },
            PDUID.REAL_IBM_HOT_REQ_STA_273_0_3: {
                "get":
                lambda value: vol_gear_dic['get'](
                    trans.get_bits(
                        self.pdu_get(PDUID.REAL_IBM_HOT_REQ_STA_273), 0,
                        4))
            },
            PDUID.REAL_IBM_HOT_REQ_STA_273_4: {
                "get":
                lambda value: On_Off_List.get(
                    trans.get_bit(
                        self.pdu_get(PDUID.REAL_IBM_HOT_REQ_STA_273), 4))
            },
        }

    def _get_mutiple_cmd_dic(self):
        '''The parameters of ID in this dic should be tuple or list
            Usually it's processed in special dic first
        '''
        time_cmds = (PDUID.PARM_HMI_SYS_TIME_SUB_Y_35,
                     PDUID.PARM_HMI_SYS_TIME_SUB_M_36,
                     PDUID.PARM_HMI_SYS_TIME_SUB_D_37,
                     PDUID.PARM_HMI_SYS_TIME_SUB_H_38,
                     PDUID.PARM_HMI_SYS_TIME_SUB_MIN_39,
                     PDUID.PARM_HMI_SYS_TIME_SUB_S_40)
        calibration_cmds = (PDUID.PARM_PVV_1_Adj_KEE_4097,
                             PDUID.PARM_PVV_2_Adj_KEE_4098,
                             PDUID.PARM_PV1_Curr_Adj_KEE_4104,
                             PDUID.PARM_PV2_Curr_Adj_KEE_4105,
                             PDUID.PARM_Bus_P_Adj_KEE_4099,
                             PDUID.PARM_GridV_R_Adj_KEE_4101,
                             PDUID.PARM_RCurr_Adj_KEE_4106,
                             PDUID.PARM_INVP_DaJ_KEE_4120,
                             PDUID.PARM_Bat_V_Adj_KEE_4146)
        return {
            PDUID.PARM_BASE_MODULE_1_2:
            (PDUID.PARM_BASE_MODULE_HIGH_1, PDUID.PARM_BASE_MODULE_LOW_2),
            PDUID.PARM_BASE_INV_SN_13_17:
            (PDUID.PARM_BASE_INV_SN_SUB_13, PDUID.PARM_BASE_INV_SN_SUB_14,
             PDUID.PARM_BASE_INV_SN_SUB_15, PDUID.PARM_BASE_INV_SN_SUB_16,
             PDUID.PARM_BASE_INV_SN_SUB_17),
            PDUID.PARM_HMI_SYS_TIME_35_40:
            time_cmds,
            PDUID.VIRTUAL_SYS_TIME:
            time_cmds,
            PDUID.VIRTUAL_INDU_PF_SET:
            (PDUID.PARM_RM_OP_PF_52, PDUID.PARM_SP_PF_MODEL_122),
            PDUID.VIRTUAL_CAP_PF_SET: (PDUID.PARM_RM_OP_PF_52,
                                       PDUID.PARM_SP_PF_MODEL_122),
            PDUID.PARM_INV_SN_180_186:
            (PDUID.PARM_INV_SN_SUB_180, PDUID.PARM_INV_SN_SUB_181,
             PDUID.PARM_INV_SN_SUB_182, PDUID.PARM_INV_SN_SUB_183,
             PDUID.PARM_INV_SN_SUB_184, PDUID.PARM_INV_SN_SUB_185,
             PDUID.PARM_INV_SN_SUB_186),
            PDUID.VIRTUAL_SN: (PDUID.PARM_BASE_INV_SN_13_17,
                               PDUID.PARM_INV_SN_180_186),
            PDUID.VIRTUAL_CALIBRATION: calibration_cmds
        }
