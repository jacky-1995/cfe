from asyncio import Protocol
import logging
from bean.powerflow import BatIconStatus, Flow, IconStatus, FlowStatus
from handler import acmdhandler
from processor import onephaseprocessor as ops
from protocol.threephaseprotocol import PDUID, opt
from bean.iteminfo import DEF_VAL_TEXT, ItemInfo, VTYPE, DEF_BUTTON_TEXT, DATETIME_F_HH_MM
from handler import confighandler as cfg
from bidict import bidict
from bean.unit import *
from util import trans


class Processor(ops.Processor):

    def __init__(self,
                 handler: acmdhandler.Handler = None,
                 protocol: Protocol = None) -> None:
        super().__init__(handler, protocol)
        self.MODEL_DIC = {
            7: u"6KW",
            9: u"8KW",
            10: u"10KW",
            11: u"11KW",
            12: u"15KW",
            13: u"20KW",
            14: u"30KW",
            15: u"50KW",
        }
        self.MODEL_1133_DIC = {
            60: u"6KW",
            80: u"8KW",
            100: u"10KW",
            110: u"11KW",
            150: u"15KW",
            200: u"20KW",
            300: u"30KW",
            500: u"50KW",
        }
        self.BAT_POWER_DIC = {
            5: u"6KW",
            7: u"8KW",
            8: u"10KW",
            9: u"11KW",
            10: u"15KW",
            11: u"20KW",
            12: u"30KW",
            13: u"50KW",
        }
        self.CERTIFICATE_DIC = {
            0: u"Null",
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
            29: u"Greece",
        }

    def set_module(self, value: int):
        return self.pdu_set(PDUID.PARM_THR_INV_MODULE_1012_1013, value)

    def get_module(self):
        if self.pdu_set(PDUID.POLL_PARM_1000_1059):
            return self.pdu_get(PDUID.PARM_THR_INV_MODULE_1012_1013)

    def get_module_low(self):
        if self.pdu_set(PDUID.POLL_PARM_1000_1059):
            return self.pdu_get(PDUID.PARM_THR_INV_MODULE_LOW_1013)

    def poll_module(self):
        return self.pdu_set(PDUID.POLL_PARM_1120_1179)

    def set_model(self, value: int):
        return self.pdu_set(
            PDUID.PARM_THR_INV_MODULE_HIGH_1012_12_15_A_FOR_SET, value)

    def get_model(self):
        return self.pdu_get(
            PDUID.PARM_THR_INV_MODULE_HIGH_1012_12_15_A_FOR_SET)

    def set_certification(self, value: int):
        return self.pdu_set(PDUID.PARM_THR_INV_MODULE_LOW_1013_0_7_S_FOR_SET,
                            value)

    def get_certification(self):
        return self.pdu_get(PDUID.PARM_THR_INV_MODULE_LOW_1013_0_7_S_FOR_SET)

    def set_iso_flag(self, value: int):
        if self._set_flag(PDUID.PARM_THR_INV_MODULE_HIGH_1012, value, 0):
            return self.pdu_set(
                PDUID.PARM_THR_INV_MODULE_LOW_1013,
                self.pdu_get(PDUID.PARM_THR_INV_MODULE_LOW_1013))

    def get_iso_flag(self):
        return self._get_flag(PDUID.PARM_THR_INV_MODULE_HIGH_1012, 0)

    def set_gfci_flag(self, value: int):
        if self._set_flag(PDUID.PARM_THR_INV_MODULE_HIGH_1012, value, 1):
            return self.pdu_set(
                PDUID.PARM_THR_INV_MODULE_LOW_1013,
                self.pdu_get(PDUID.PARM_THR_INV_MODULE_LOW_1013))

    def get_gfci_flag(self):
        return self._get_flag(PDUID.PARM_THR_INV_MODULE_HIGH_1012, 1)

    def set_backflow_flag(self, value: int):
        if self._set_flag(PDUID.PARM_THR_INV_MODULE_HIGH_1012, value, 2):
            return self.pdu_set(
                PDUID.PARM_THR_INV_MODULE_LOW_1013,
                self.pdu_get(PDUID.PARM_THR_INV_MODULE_LOW_1013))

    def get_backflow_flag(self):
        return self._get_flag(PDUID.PARM_THR_INV_MODULE_HIGH_1012, 2)

    def set_customer_flag(self, value: int):
        if self._set_flag(PDUID.PARM_THR_INV_MODULE_HIGH_1012, value, 3):
            return self.pdu_set(
                PDUID.PARM_THR_INV_MODULE_LOW_1013,
                self.pdu_get(PDUID.PARM_THR_INV_MODULE_LOW_1013))

    def get_customer_flag(self):
        return self._get_flag(PDUID.PARM_THR_INV_MODULE_HIGH_1012, 3)

    def set_indu_percent(self, value: int):
        return self.pdu_set(PDUID.VIRTUAL_INDU_PERCENT, value)

    def set_cap_percent(self, value: int):
        return self.pdu_set(PDUID.VIRTUAL_CAP_PERCENT, value)

    def set_indu_pf(self, value: float):
        return self.pdu_set(opt.PDUID.VIRTUAL_INDU_PF_SET, value)

    def set_cap_pf(self, value: float):
        return self.pdu_set(opt.PDUID.VIRTUAL_CAP_PF_SET, value)

    def set_pf_1(self):
        return self.pdu_set(PDUID.PARM_THR_PF_MODEL_1043, 0)

    def get_fw_version(self):
        if self.pdu_set(PDUID.POLL_REAL_1300_1359):
            return self._get_fw_version(None)
        
    def get_temp_internal(self):
        if self.pdu_set(PDUID.POLL_REAL_1120_1179):
            return self.pdu_get(PDUID.REAL_BASE_BAT_Internal_Temp_1127)

    def get_temp_inv(self):
        if self.pdu_set(PDUID.POLL_REAL_1120_1179):
            return self.pdu_get(PDUID.REAL_BASE_BAT_INV_TEMP_1128)

    def get_temp_boost(self):
        if self.pdu_set(PDUID.POLL_REAL_1120_1179):
            return self.pdu_get(PDUID.REAL_BASE_BAT_BOOST_TEMP_1129)

    def get_temp_buck_boost(self):
        if self.pdu_set(PDUID.POLL_REAL_1120_1179):
            return self.pdu_get(PDUID.REAL_BASE_BAT_BUCK_BOOST_TEMP_1130)

    def get_work_mode(self):
        if self.pdu_set(PDUID.POLL_REAL_1060_1119):
            return self.pdu_get(PDUID.REAL_BASE_GRID_SYS_STATUS_1060)

    def get_bat_vol(self):
        if self.pdu_set(PDUID.POLL_REAL_1120_1179):
            return self.pdu_get(PDUID.REAL_BASE_BAT_VOL_1131)

    def get_bat_soc(self):
        if self.pdu_set(PDUID.POLL_REAL_1120_1179):
            return self.pdu_get(PDUID.REAL_BASE_BAT_SOC_1132)

    def get_pv1_vol(self):
        if self.pdu_set(PDUID.POLL_REAL_1000_1059):
            return self.pdu_get(PDUID.REAL_BASE_PV1_VOL_1001)

    def get_pv2_vol(self):
        if self.pdu_set(PDUID.POLL_REAL_1000_1059):
            return self.pdu_get(PDUID.REAL_BASE_PV2_VOL_1002)

    def get_pv1_curr(self):
        if self.pdu_set(PDUID.POLL_REAL_1000_1059):
            return self.pdu_get(PDUID.REAL_BASE_PV1_CURR_1009)

    def get_pv2_curr(self):
        if self.pdu_set(PDUID.POLL_REAL_1000_1059):
            return self.pdu_get(PDUID.REAL_BASE_PV2_CURR_1010)

    def get_inv_charge_curr_r(self):
        if self.pdu_set(PDUID.POLL_REAL_1060_1119):
            return self.pdu_get(PDUID.REAL_BASE_GRID_R_OP_CURR_1064)

    def get_inv_charge_curr_s(self):
        if self.pdu_set(PDUID.POLL_REAL_1060_1119):
            return self.pdu_get(PDUID.REAL_BASE_GRID_S_OP_CURR_1065)

    def get_inv_charge_curr_t(self):
        if self.pdu_set(PDUID.POLL_REAL_1060_1119):
            return self.pdu_get(PDUID.REAL_BASE_GRID_T_OP_CURR_1066)

    def get_bat_curr(self):
        if self.pdu_set(PDUID.POLL_REAL_1120_1179):
            return self.pdu_get(PDUID.REAL_BASE_BAT_BULK_BOOST_CURRENT_1140)

    def get_dc_bus_vol(self):
        if self.pdu_set(PDUID.POLL_REAL_1120_1179):
            return self.pdu_get(PDUID.REAL_BASE_BAT_DC_DSP_BUS_VOL_1134)

    def get_ac_r_vol(self):
        if self.pdu_set(PDUID.POLL_REAL_1060_1119):
            return self.pdu_get(PDUID.REAL_BASE_GRID_R_LINE_VOL_1061)

    def get_ac_s_vol(self):
        if self.pdu_set(PDUID.POLL_REAL_1060_1119):
            return self.pdu_get(PDUID.REAL_BASE_GRID_S_LINE_VOL_1062)

    def get_ac_t_vol(self):
        if self.pdu_set(PDUID.POLL_REAL_1060_1119):
            return self.pdu_get(PDUID.REAL_BASE_GRID_T_LINE_VOL_1063)

    def get_inv_bus_vol(self):
        if self.pdu_set(PDUID.POLL_REAL_1120_1179):
            return self.pdu_get(PDUID.REAL_BASE_BAT_INV_DSP_BUS_VOL_1135)

    def get_eps_r_vol(self):
        if self.pdu_set(PDUID.POLL_REAL_1180_1239):
            return self.pdu_get(PDUID.REAL_BASE_EPS_R_OFF_GRID_VOL_RMS_1181)

    def get_eps_s_vol(self):
        if self.pdu_set(PDUID.POLL_REAL_1180_1239):
            return self.pdu_get(PDUID.REAL_BASE_EPS_S_OFF_GRID_VOL_RMS_1182)

    def get_eps_t_vol(self):
        if self.pdu_set(PDUID.POLL_REAL_1180_1239):
            return self.pdu_get(PDUID.REAL_BASE_EPS_T_OFF_GRID_VOL_RMS_1183)

    def get_eps_freq(self):
        if self.pdu_set(PDUID.POLL_REAL_1180_1239):
            return self.pdu_get(PDUID.REAL_BASE_EPS_OFF_GRID_NORMAL_FREQ_1180)

    def get_eps_r_power(self):
        if self.pdu_set(PDUID.POLL_REAL_1180_1239):
            return self.pdu_get(PDUID.REAL_BASE_EPS_R_OFF_GRID_VA_1187_1188)

    def get_eps_s_power(self):
        if self.pdu_set(PDUID.POLL_REAL_1180_1239):
            return self.pdu_get(PDUID.REAL_BASE_EPS_S_OFF_GRID_VA_1189_1190)

    def get_eps_t_power(self):
        if self.pdu_set(PDUID.POLL_REAL_1180_1239):
            return self.pdu_get(PDUID.REAL_BASE_EPS_T_OFF_GRID_VA_1191_1192)

    def get_output_r_power(self):
        if self.pdu_set(PDUID.POLL_REAL_1060_1119):
            return self.pdu_get(PDUID.REAL_BASE_GRID_R_OP_POWER_W_1091)

    def get_output_s_power(self):
        if self.pdu_set(PDUID.POLL_REAL_1060_1119):
            return self.pdu_get(PDUID.REAL_BASE_GRID_S_OP_POWER_W_1092)

    def get_output_t_power(self):
        if self.pdu_set(PDUID.POLL_REAL_1060_1119):
            return self.pdu_get(PDUID.REAL_BASE_GRID_T_OP_POWER_W_1093)

    def is_meter_commu_error(self):
        if self.pdu_set(PDUID.POLL_REAL_1300_1359):
            return trans.get_bit(
                self.pdu_get(PDUID.REAL_BASE_FAULT_SYS_WORD7_1340), 2) == 1

    def is_li_bat_error(self):
        if self.pdu_set(PDUID.POLL_REAL_1300_1359):
            return trans.get_bit(
                self.pdu_get(PDUID.REAL_BASE_FAULT_SYS_WORD3_1336), 9) == 1

    def set_en_auto_test(self, value: bool):
        return self.pdu_set(PDUID.PARM_THR_EN_AUTO_TEST_4527, value)

    def set_pv_mode(self, value):
        return self.pdu_set(PDUID.PARM_THR_PV_INPUT_MODE_1077, value)

    def set_factory_mode(self, value):
        return self.pdu_set(PDUID.PARM_THR_PRODUCT_MODE_4512, value)

    def set_bat_lv_vol(self, value: float):
        return self.pdu_set(PDUID.PARM_THR_BAT_LV_1089, value)

    def set_bat_current(self, value: int):
        return self.pdu_set(PDUID.PARM_THR_LEAD_ACID_MAX_CHG_CURR_1088, value)

    def set_bat_cv_vol(self, value: float):
        return self.pdu_set(PDUID.PARM_THR_BAT_CV_1090, value)

    def set_bat_num(self, value):
        return self.pdu_set(PDUID.PARM_THR_LEAD_ACID_NUM_1091, value)

    def set_bat_vol_adj(self, value):
        return self.pdu_set(PDUID.PARM_THR_ADJ_BAT_VOL_4533, value)

    def set_pv1_vol_adj(self, value):
        return self.pdu_set(PDUID.PARM_THR_ADJ_PV1_VOL_4500, value)

    def set_pv2_vol_adj(self, value):
        return self.pdu_set(PDUID.PARM_THR_ADJ_PV2_VOL_4501, value)

    def set_pv1_curr_adj(self, value):
        return self.pdu_set(PDUID.PARM_THR_ADJ_PV1_CURR_4502, value)

    def set_pv2_curr_adj(self, value):
        return self.pdu_set(PDUID.PARM_THR_ADJ_PV2_CURR_4503, value)

    def set_inv_curr_r_adj(self, value):
        return self.pdu_set(PDUID.PARM_THR_ADJ_INV_CURR_R_4541, value)

    def set_inv_curr_s_adj(self, value):
        return self.pdu_set(PDUID.PARM_THR_ADJ_INV_CURR_S_4542, value)

    def set_inv_curr_t_adj(self, value):
        return self.pdu_set(PDUID.PARM_THR_ADJ_INV_CURR_T_4543, value)

    def set_bat_curr_adj(self, value):
        return self.pdu_set(PDUID.PARM_THR_ADJ_BAT_CURR_4540, value)

    def set_bus_vol_adj(self, value):
        return self.pdu_set(PDUID.PARM_THR_ADJ_BUS_VOL_4524, value)

    def set_ac_r_vol_adj(self, value):
        return self.pdu_set(PDUID.PARM_THR_ADJ_GRID_VOL_RS_4513, value)

    def set_ac_s_vol_adj(self, value):
        return self.pdu_set(PDUID.PARM_THR_ADJ_GRID_VOL_ST_4514, value)

    def set_ac_t_vol_adj(self, value):
        return self.pdu_set(PDUID.PARM_THR_ADJ_GRID_VOL_TR_4515, value)

    def set_export_limit(self, value):
        return self.pdu_set(PDUID.PARM_THR_BACK_FLOW_POWER_RATE_1063, value)

    def set_active_power_percent(self, value):
        return self.pdu_set(PDUID.PARM_THR_ACT_RATE_ORDER_1002, value)

    def set_auto_proof(self, value):
        return self.pdu_set(PDUID.PARM_THR_ADJ_AUTO_PROOF_4511, value)

    def set_discharge_en(self, value: bool):
        return self.pdu_set(PDUID.PARM_THR_FORCE_DCHG_EN_1122, value)

    def set_charge_en(self, value: bool):
        return self.pdu_set(PDUID.PARM_THR_FORCE_CHG_EN_1123, value)

    def set_ac_charge_en(self, value: bool):
        return self.pdu_set(PDUID.PARM_THR_EN_AC_CHG_1112, value)

    def set_charge_power_rate(self, value):
        return self.pdu_set(PDUID.PARM_THR_CHG_POWER_RATE_1110, value)

    def set_discharge_power_rate(self, value):
        return self.pdu_set(PDUID.PARM_THR_DCHG_POWER_RATE_1108, value)

    def set_bat_type(self, value):
        return self.pdu_set(PDUID.PARM_THR_BAT_TYPE_1080, value)

    def set_inv_charge_power(self, value):
        return self.pdu_set(PDUID.PARM_THR_ADJ_INV_CHG_POWER_4536, value)

    def set_chg_start_time(self, hour, min):
        return self.pdu_set(PDUID.PARM_THR_CHG_START_TIME0_1113,
                            (0, 0, 0, hour, min, 0))

    def set_chg_end_time(self, hour, min):
        return self.pdu_set(PDUID.PARM_THR_CHG_END_TIME0_1114,
                            (0, 0, 0, hour, min, 0))

    def set_dchg_start_time(self, hour, min):
        return self.pdu_set(PDUID.PARM_THR_DCHG_START_TIME0_1118,
                            (0, 0, 0, hour, min, 0))

    def set_dchg_end_time(self, hour, min):
        return self.pdu_set(PDUID.PARM_THR_DCHG_END_TIME0_1119,
                            (0, 0, 0, hour, min, 0))

    def clear_flash(self):
        return self.pdu_set(PDUID.PARM_THR_ERASH_FLASH_1015, 1)

    def set_en_aging(self, value: bool):
        return self.pdu_set(PDUID.PARM_THR_AGING_TEST_CMD_1098, value)

    def poll_real_auto_test(self):
        super(ops.Processor, self).pdu_set(PDUID.POLL_REAL_1300_1359)

    def log_data(self):
        self.log_item_info(*self.get_real_base_info(cfg.get_device_name()),
                           *self.get_power_flow_info())

    def get_real_base_info(self,machine_type: str = cfg.get_device_name()):
        '''return: [ItemInfo]'''
        items = []
        # base
        items.append(ItemInfo(opt.PDUID.NULL, u"System Info",
                              type=VTYPE.TITLE))
        # items.append(ItemInfo(PDUID.PARM_THR_INV_MODULE_1132_1133, u"Module"))
        items.append(
            ItemInfo(PDUID.PARM_THR_INV_MODULE_HIGH_1012_12_15_A, u"Model"))
        items.append(
            ItemInfo(PDUID.PARM_THR_INV_MODULE_LOW_1013_0_7_S,
                     u"Certification"))
        items.append(
            ItemInfo(opt.PDUID.PARM_BASE_INV_SN_13_17, u"Serial Number"))
        items.append(
            ItemInfo(PDUID.REAL_BASE_FAULT_FW_VER_1317_1319,
                     u"Software Version"))
        #items.append(ItemInfo(opt.PDUID.VIRTUAL_FW_VER, u"Firmware Version"))
        # items.append(ItemInfo(PDUID.REAL_BASE_ARM_FW_VER_1333_1336, u"ARM Firmware Version"))
        # items.append(ItemInfo(PDUID.REAL_BASE_ARM_FW_VER_1337_1340, u"AC DSP Firmware Version"))
        # items.append(ItemInfo(PDUID.REAL_BASE_ARM_FW_VER_1341_1344, u"DC DSP Firmware Version"))
        items.append(ItemInfo(opt.PDUID.REAL_BASE_ARM_FW_VER_400_403, u"ARM Firmware Version"))
        items.append(ItemInfo(opt.PDUID.REAL_BASE_AC_DSP_FW_VER_404_407, u"AC DSP Firmware Version"))
        items.append(ItemInfo(opt.PDUID.REAL_BASE_DC_DSP_FW_VER_408_411, u"DC DSP Firmware Version"))
        items.append(
            ItemInfo(opt.PDUID.PARM_BASE_BAT_SN_8_12, u"BAT Serial Number"))
        # pv
        items.append(ItemInfo(opt.PDUID.NULL, u"PV Info", type=VTYPE.TITLE))
        items.append(
            ItemInfo(PDUID.REAL_BASE_PV1_VOL_1001, u"PV1 Voltage",
                     unit=UNIT_V))
        items.append(
            ItemInfo(PDUID.REAL_BASE_PV2_VOL_1002, u"PV2 Voltage",
                     unit=UNIT_V))
        items.append(
            ItemInfo(PDUID.REAL_BASE_PV1_CURR_1009,
                     u"PV1 Current",
                     unit=UNIT_A))
        items.append(
            ItemInfo(PDUID.REAL_BASE_PV2_CURR_1010,
                     u"PV2 Current",
                     unit=UNIT_A))
        items.append(
            ItemInfo(PDUID.REAL_BASE_PV1_POWER_1017_1018,
                     u"PV1 Power",
                     unit=UNIT_W))
        items.append(
            ItemInfo(PDUID.REAL_BASE_PV2_POWER_1019_1020,
                     u"PV2 Power",
                     unit=UNIT_W))
        items.append(
            ItemInfo(PDUID.REAL_BASE_PV_POWER_1033_1034,
                     u"PV Power",
                     unit=UNIT_W))
        # battery
        items.append(
            ItemInfo(opt.PDUID.NULL, u"Battery Info", type=VTYPE.TITLE))
        items.append(
            ItemInfo(PDUID.REAL_BASE_BAT_PRI_1120, u"Battery Priority"))
        items.append(ItemInfo(PDUID.REAL_BASE_BAT_TYPE_1121, u"Battery Type"))
        items.append(
            ItemInfo(PDUID.REAL_BASE_BAT_VOL_1131,
                     u"Battery Volt(BMS)",
                     unit=UNIT_V))
        items.append(
            ItemInfo(PDUID.REAL_BASE_BAT_SOC_1132,
                     u"Battery SOC",
                     unit=UNIT_PERCENT))
        items.append(
            ItemInfo(PDUID.REAL_BASE_BAT_DSP_BAT_SAMPLE_VOL_1133,
                     u"Battery Volt(PCS)",
                     unit=UNIT_V))
        items.append(
            ItemInfo(PDUID.REAL_BASE_BAT_BULK_BOOST_DCHG_W_1136_1137,
                     u"Battery Discharge Power",
                     unit=UNIT_W))
        items.append(
            ItemInfo(PDUID.REAL_BASE_BAT_BULK_BOOST_CHG_W_1138_1139,
                     u"Battery Charge Power",
                     unit=UNIT_W))
        items.append(
            ItemInfo(PDUID.REAL_BASE_BAT_BULK_BOOST_CURRENT_1140,
                     u"Battery Current",
                     unit=UNIT_A))
        # Energy today
        items.append(
            ItemInfo(opt.PDUID.NULL, u"Energy Today Info", type=VTYPE.TITLE))
        items.append(
            ItemInfo(PDUID.REAL_BASE_ENERGY_PV1_TODAY_1366_1367,
                     u"PV1 Today",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_ENERGY_PV2_TODAY_1370_1371,
                     u"PV2 Today",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_ENERGY_USER_TODAY_1380_1381,
                     u"Energy To User Today",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_ENERGY_GRID_TODAY_1384_1385,
                     u"Energy To Grid Today",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_ENERGY_DCHG1_TODAY_1388_1389,
                     u"Bat Discharge Today",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_ENERGY_CHG1_TODAY_1392_1393,
                     u"Bat Charge Today",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_ENERGY_TODAY_1360_1361,
                     u"AC Discharge Today",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_ENERGY_AC_CHG_TODAY_1376_1377,
                     u"AC Charge Today",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_ENERGY_LOCAL_LOAD_TODAY_1396_1397,
                     u"Local Load Energy Today",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_ENERGY_TO_GRID_TODAY_1400_1401,
                     u"Meter2 Exported Energy Today",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_ENERGY_METER3_TODAY_1414_1415,
                     u"Meter3 Exported Energy Today",
                     unit=UNIT_KWH))
        # grid
        items.append(ItemInfo(opt.PDUID.NULL, "", type=VTYPE.TITLE))
        items.append(ItemInfo(opt.PDUID.NULL, "", type=VTYPE.TITLE))
        items.append(ItemInfo(opt.PDUID.NULL, "", type=VTYPE.TITLE))
        items.append(ItemInfo(opt.PDUID.NULL, u"Grid Info", type=VTYPE.TITLE))
        items.append(
            ItemInfo(PDUID.REAL_BASE_GRID_FREQ_1067,
                     u"Grid Frequency",
                     unit=UNIT_HZ))
        items.append(
            ItemInfo(PDUID.REAL_BASE_GRID_R_LINE_VOL_1061,
                     u"Voltage R",
                     unit=UNIT_V))
        items.append(
            ItemInfo(PDUID.REAL_BASE_GRID_S_LINE_VOL_1062,
                     u"Voltage S",
                     unit=UNIT_V))
        items.append(
            ItemInfo(PDUID.REAL_BASE_GRID_T_LINE_VOL_1063,
                     u"Voltage T",
                     unit=UNIT_V))
        items.append(
            ItemInfo(PDUID.REAL_BASE_GRID_R_OP_CURR_1064,
                     u"Current R",
                     unit=UNIT_A))
        items.append(
            ItemInfo(PDUID.REAL_BASE_GRID_S_OP_CURR_1065,
                     u"Current S",
                     unit=UNIT_A))
        items.append(
            ItemInfo(PDUID.REAL_BASE_GRID_T_OP_CURR_1066,
                     u"Current T",
                     unit=UNIT_A))
        items.append(
            ItemInfo(PDUID.REAL_BASE_GRID_POWER_VA_1073_1074,
                     u"Apparent Power",
                     unit=UNIT_VA))
        items.append(
            ItemInfo(PDUID.REAL_BASE_GRID_OP_POWER_1069_1070,
                     u"Output Power",
                     unit=UNIT_W))
        items.append(
            ItemInfo(PDUID.REAL_BASE_GRID_R_OP_POWER_W_1091,
                     u"Output Power R",
                     unit=UNIT_W))
        items.append(
            ItemInfo(PDUID.REAL_BASE_GRID_S_OP_POWER_W_1092,
                     u"Output Power S",
                     unit=UNIT_W))
        items.append(
            ItemInfo(PDUID.REAL_BASE_GRID_T_OP_POWER_W_1093,
                     u"Output Power T",
                     unit=UNIT_W))
        # EPS
        items.append(ItemInfo(opt.PDUID.NULL, u"EPS Info", type=VTYPE.TITLE))
        items.append(
            ItemInfo(PDUID.REAL_BASE_EPS_OFF_GRID_NORMAL_FREQ_1180,
                     u"EPS Frequency",
                     unit=UNIT_HZ))
        items.append(
            ItemInfo(PDUID.REAL_BASE_EPS_R_OFF_GRID_VOL_RMS_1181,
                     u"EPS Voltage R",
                     unit=UNIT_V))
        items.append(
            ItemInfo(PDUID.REAL_BASE_EPS_S_OFF_GRID_VOL_RMS_1182,
                     u"EPS Voltage S",
                     unit=UNIT_V))
        items.append(
            ItemInfo(PDUID.REAL_BASE_EPS_T_OFF_GRID_VOL_RMS_1183,
                     u"EPS Voltage T",
                     unit=UNIT_V))
        items.append(
            ItemInfo(PDUID.REAL_BASE_EPS_R_OFF_GRID_CURR_RMS_1184,
                     u"EPS Current R",
                     unit=UNIT_A))
        items.append(
            ItemInfo(PDUID.REAL_BASE_EPS_S_OFF_GRID_CURR_RMS_1185,
                     u"EPS Current S",
                     unit=UNIT_A))
        items.append(
            ItemInfo(PDUID.REAL_BASE_EPS_T_OFF_GRID_CURR_RMS_1186,
                     u"EPS Current T",
                     unit=UNIT_A))
        items.append(
            ItemInfo(PDUID.REAL_BASE_EPS_R_OFF_GRID_VA_1187_1188,
                     u"EPS Apparent Power R",
                     unit=UNIT_VA))
        items.append(
            ItemInfo(PDUID.REAL_BASE_EPS_S_OFF_GRID_VA_1189_1190,
                     u"EPS Apparent Power S",
                     unit=UNIT_VA))
        items.append(
            ItemInfo(PDUID.REAL_BASE_EPS_T_OFF_GRID_VA_1191_1192,
                     u"EPS Apparent Power T",
                     unit=UNIT_VA))
        # Energy Total
        items.append(
            ItemInfo(opt.PDUID.NULL, u"Energy Total Info", type=VTYPE.TITLE))
        items.append(
            ItemInfo(PDUID.REAL_BASE_ENERGY_PV1_TTL_1368_1369,
                     u"PV1 Total",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_ENERGY_PV2_TTL_1372_1373,
                     u"PV2 Total",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_ENERGY_USER_TTL_1382_1383,
                     u"Energy To User Total",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_ENERGY_GRID_TTL_1386_1387,
                     u"Energy To Grid Total",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_ENERGY_DCHG1_TTL_1390_1391,
                     u"Battery Discharge Total",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_ENERGY_CHG1_TTL_1394_1395,
                     u"Bat Charge Total",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_ENERGY_TTL_1362_1363,
                     u"AC Discharge Total",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_ENERGY_AC_CHG_TTL_1378_1379,
                     u"AC Charge Total",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_ENERGY_LOCAL_LOAD_TTL_1398_1399,
                     u"Local Load Energy Total",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_ENERGY_TO_GRID_TTL_1402_1403,
                     u"Meter2 Exported Energy Total",
                     unit=UNIT_KWH))
        items.append(
            ItemInfo(PDUID.REAL_BASE_ENERGY_METER3_TOTAL_1416_1417,
                     u"Meter3 Exported Energy Total",
                     unit=UNIT_KWH))
        items.append(ItemInfo(opt.PDUID.NULL, "", type=VTYPE.TITLE))
        items.append(ItemInfo(opt.PDUID.NULL, "", type=VTYPE.TITLE))
        items.append(ItemInfo(opt.PDUID.NULL, "", type=VTYPE.TITLE))
        items.append(ItemInfo(opt.PDUID.NULL, "", type=VTYPE.TITLE))
        items.append(ItemInfo(opt.PDUID.NULL, "", type=VTYPE.TITLE))
        # meter
        items.append(ItemInfo(opt.PDUID.NULL, u"Meter Info", type=VTYPE.TITLE))
        items.append(
            ItemInfo(PDUID.REAL_BASE_GRID_MC_POWER_W_1079_1080,
                     u"Meter Power To User",
                     unit=UNIT_W))
        items.append(
            ItemInfo(PDUID.REAL_BASE_GRID_MC_POWER_W_1081_1082,
                     u"Meter Power To Grid",
                     unit=UNIT_W))
        items.append(
            ItemInfo(PDUID.REAL_BASE_GRID_R_MC_POWER_W_1083,
                     u"Meter Power R",
                     unit=UNIT_W))
        items.append(
            ItemInfo(PDUID.REAL_BASE_GRID_S_MC_POWER_W_1084,
                     u"Meter Power S",
                     unit=UNIT_W))
        items.append(
            ItemInfo(PDUID.REAL_BASE_GRID_T_MC_POWER_W_1085,
                     u"Meter Power T",
                     unit=UNIT_W))
        items.append(
            ItemInfo(PDUID.REAL_BASE_POW_TO_GRID_REACTIVE_1240_1241,
                     u"Meter Reactive Power",
                     unit=UNIT_VAR))
        items.append(
            ItemInfo(PDUID.REAL_BASE_POW_METER2_ACTIVE_POWER_1244_1245,
                     u"Meter 2 Power",
                     unit=UNIT_W))
        # load
        items.append(ItemInfo(opt.PDUID.NULL, u"Load Info", type=VTYPE.TITLE))
        items.append(
            ItemInfo(PDUID.REAL_BASE_GRID_ALL_LOAD_POWER_W_1089_1090,
                     u"All Load Power",
                     unit=UNIT_W))
        items.append(
            ItemInfo(PDUID.REAL_BASE_GRID_R_LOAD_POWER_W_1086,
                     u"Load Power R",
                     unit=UNIT_W))
        items.append(
            ItemInfo(PDUID.REAL_BASE_GRID_S_LOAD_POWER_W_1087,
                     u"Load Power S",
                     unit=UNIT_W))
        items.append(
            ItemInfo(PDUID.REAL_BASE_GRID_T_LOAD_POWER_W_1088,
                     u"Load Power T",
                     unit=UNIT_W))
        # inter
        items.append(ItemInfo(opt.PDUID.NULL, u"Inter Info", type=VTYPE.TITLE))
        items.append(
            ItemInfo(PDUID.REAL_BASE_GRID_SYS_STATUS_1060, u"System Status"))
        items.append(
            ItemInfo(PDUID.REAL_BASE_BAT_DC_DSP_WORK_MODE_1126,
                     u"DC DSP Work Mode"))
        items.append(
            ItemInfo(PDUID.REAL_BASE_BAT_Internal_Temp_1127,
                     u"Internal Temperature",
                     unit=UNIT_CELSIUS))
        items.append(
            ItemInfo(PDUID.REAL_BASE_BAT_INV_TEMP_1128,
                     u"INV Temperature",
                     unit=UNIT_CELSIUS))
        items.append(
            ItemInfo(PDUID.REAL_BASE_BAT_BOOST_TEMP_1129,
                     u"Boost Temperature",
                     unit=UNIT_CELSIUS))
        items.append(
            ItemInfo(PDUID.REAL_BASE_BAT_BUCK_BOOST_TEMP_1130,
                     u"Buck Boost Temperature",
                     unit=UNIT_CELSIUS))
        items.append(
            ItemInfo(PDUID.REAL_BASE_BAT_DC_DSP_BUS_VOL_1134,
                     u"DC Bus Voltage",
                     unit=UNIT_V))
        items.append(
            ItemInfo(PDUID.REAL_BASE_DCBUS_VOLT_P_1101,
                     u"DC Bus P Voltage",
                     unit=UNIT_V))
        items.append(
            ItemInfo(PDUID.REAL_BASE_DCBUS_VOLT_N_1102,
                     u"DC Bus N Voltage",
                     unit=UNIT_V))
        items.append(
            ItemInfo(PDUID.REAL_BASE_BAT_INV_DSP_BUS_VOL_1135,
                     u"INV Bus Voltage",
                     unit=UNIT_V))
        items.append(
            ItemInfo(PDUID.REAL_BASE_BAT_SYS_SET_EN_1125,
                     u"System Set Enable"))
        items.append(
            ItemInfo(PDUID.REAL_BASE_AC_DSP_SUB_VER_1325,
                     u"AC DSP Sub-version"))
        items.append(
            ItemInfo(PDUID.REAL_BASE_DC_DSP_SUB_VER_1326,
                     u"DC DSP Sub-version"))
        items.append(
            ItemInfo(PDUID.REAL_BASE_ARM_SUB_VER_1327, u"ARM Sub-version"))
        items.append(
            ItemInfo(ops.PDUID.PARM_BASE_USB_TYPE_22, u"USB Type"))
        items.append(
            ItemInfo(PDUID.REAL_BASE_PARA_OUTPUT_MODE_1097, u"Parallel Output Mode"))
        items.append(
            ItemInfo(PDUID.REAL_BASE_PARA_ID_1098, u"Parallel ID"))
        # fault
        items.append(
            ItemInfo(opt.PDUID.NULL,
                     "System Status Word Info",
                     type=VTYPE.TITLE))
        items.append(
            ItemInfo(PDUID.REAL_BASE_FAULT_SYS_WORD0_1333,
                     u"Special/Gird Side Abnormal Message"))
        items.append(
            ItemInfo(PDUID.REAL_BASE_FAULT_SYS_WORD1_1334,
                     u"Grid Side Abnormal Message"))
        items.append(
            ItemInfo(PDUID.REAL_BASE_FAULT_SYS_WORD2_1335,
                     u"Grid/EPS Side Abnormal Message"))
        items.append(
            ItemInfo(PDUID.REAL_BASE_FAULT_SYS_WORD3_1336,
                     u"Battery Side Abnormal Message"))
        items.append(
            ItemInfo(PDUID.REAL_BASE_FAULT_SYS_WORD4_1337,
                     u"PV Side Abnormal Message"))
        items.append(
            ItemInfo(PDUID.REAL_BASE_FAULT_SYS_WORD5_1338,
                     u"System Fault 1 Message"))
        items.append(
            ItemInfo(PDUID.REAL_BASE_FAULT_SYS_WORD6_1339,
                     u"System Fault 2 Message"))
        items.append(
            ItemInfo(PDUID.REAL_BASE_FAULT_SYS_WORD7_1340,
                     u"Other Warning Message"))
        items.append(
            ItemInfo(PDUID.REAL_BASE_FAULT_SYS_WORD8_1341,
                      u"Parallel Fault Message"))
        # for align
        # items.append(ItemInfo(opt.PDUID.NULL, "", type=VTYPE.TITLE))
        # items.append(ItemInfo(opt.PDUID.NULL, "", type=VTYPE.TITLE))
        # items.append(ItemInfo(opt.PDUID.NULL, "", type=VTYPE.TITLE))
        # items.append(ItemInfo(opt.PDUID.NULL, "", type=VTYPE.TITLE))
        return items

    def get_power_flow(self):
        '''
        p_pv: uint
        p_bat: int,+:discharging; -:charging
        p_grid: int,+:power export to grid; -:import
        p_load: uint
        '''
        flow = Flow()
        try:
            p_pv = self.pdu_get(PDUID.REAL_BASE_PV1_POWER_1017_1018) + \
                self.pdu_get(PDUID.REAL_BASE_PV2_POWER_1019_1020)
            p_load = self.pdu_get(
                PDUID.REAL_BASE_GRID_ALL_LOAD_POWER_W_1089_1090)
            p_grid_import = self.pdu_get(
                PDUID.REAL_BASE_GRID_MC_POWER_W_1079_1080)
            p_grid_export = self.pdu_get(
                PDUID.REAL_BASE_GRID_MC_POWER_W_1081_1082)
            p_grid = p_grid_import
            if p_grid == 0:
                p_grid = -p_grid_export
            p_bat = self.pdu_get(
                PDUID.REAL_BASE_BAT_BULK_BOOST_DCHG_W_1136_1137)
            if p_bat == 0:
                p_bat = -self.pdu_get(
                    PDUID.REAL_BASE_BAT_BULK_BOOST_CHG_W_1138_1139)
            p_charge = abs(p_bat) if p_bat < 0 else 0
            p_discharge = p_bat if p_bat > 0 else 0
            is_solar = p_pv > 0
            is_home = p_load > 0
            is_grid = p_grid != 0
            is_charging = p_charge > 0
            is_discharging = p_discharge > 0
            is_bat = self.pdu_get(
                PDUID.REAL_BASE_BAT_VOL_1131) > ops.THRESHOLD_V_BAT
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
                if p_grid_export > ops.THRESHOLD_P_GRID_EXPORT:
                    flow.solar_to_grid = FlowStatus.FLOW
            # self._s_h
            if is_solar and is_home:
                flow.solar_to_home = FlowStatus.ACTIVE
                # if generating and demand is not being fully covered by grid, solar will be meeting demand
                if p_load > p_grid_import:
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
                if p_grid_import > 0 and p_load > 0:
                    flow.grid_to_home = FlowStatus.FLOW
            # self._g_b
            if is_grid and is_bat:
                flow.grid_to_battery = FlowStatus.ACTIVE
                # if importing, battery is charging and battery charge amount is greater than solar amount, battery is being charged by grid
                if p_grid_import > 0 and p_charge > p_load:
                    flow.grid_to_battery = FlowStatus.FLOW
                # if discharging, exporting and export amount exceeds threshold
                elif p_discharge > 0 and p_grid_export > ops.THRESHOLD_P_GRID_EXPORT:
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
                self.pdu_get(PDUID.REAL_BASE_BAT_SOC_1132))
        except Exception as e:
            logging.exception(e)
        return flow

    def get_power_flow_info(self):
        '''return: [ItemInfo]'''
        items = []
        items.append(
            ItemInfo(PDUID.REAL_BASE_START_DELAY_TIME_1077,
                     u"Countdown Timer",
                     unit=UNIT_S,
                     length=10))
        items.append(ItemInfo(PDUID.REAL_BASE_SYS_MODE_1075, u"System Mode"))
        items.append(
            ItemInfo(PDUID.REAL_BASE_INVERTER_STATUS_1076, u"Inverter Status"))
        items.append(
            ItemInfo(PDUID.REAL_BASE_DC_DC_STATUS_1124, u"DC/DC Status"))
        return items

    def get_real_auto_test_info(self):
        '''return: [ItemInfo]'''
        items = []
        items.append(
            ItemInfo(opt.PDUID.PARM_BASE_INV_SN_13_17, u"Serial Number"))
        items.append(ItemInfo(PDUID.PARM_THR_INV_MODULE_1012_1013, u"Module"))
        items.append(
            ItemInfo(opt.PDUID.PARM_PT_SW_VER_84_86, u"Software Version"))
        items.append(ItemInfo(opt.PDUID.VIRTUAL_FW_VER, u"Firmware Version"))
        # items.append(
        #     ItemInfo(PDUID.REAL_BASE_FAULT_AUTO_TEST_PROCESS_1308,
        #              u"Test Status"))
        items.append(
            ItemInfo(PDUID.REAL_BASE_FAULT_AUTO_TEST_STEP_1310, u"Process"))
        # items.append(ItemInfo(PDUID.REAL_AT_RESULT_226, u"Result"))
        # items.append(ItemInfo(PDUID.REAL_AT_STEP_STOP_227, u"Stop Step"))
        items.append(
            ItemInfo(PDUID.REAL_BASE_FAULT_AUTO_TEST_STATUS_1309,
                     u"Process Status"))
        items.append(
            ItemInfo(PDUID.REAL_BASE_FAULT_AUTO_TEST_DEF_VF_1311,
                     u"Protection Value",
                     unit=UNIT_HZ if self._is_at_freq else UNIT_V,
                     is_dynamic=True))
        items.append(
            ItemInfo(PDUID.REAL_BASE_FAULT_AUTO_TEST_FAULT_VAL_1315,
                     u"Trigger Value",
                     unit=UNIT_HZ if self._is_at_freq else UNIT_V,
                     is_dynamic=True))
        items.append(
            ItemInfo(PDUID.REAL_BASE_FAULT_AUTO_TEST_VF_VAL_1314,
                     u"Test Value",
                     unit=UNIT_HZ if self._is_at_freq else UNIT_V,
                     is_dynamic=True))
        items.append(
            ItemInfo(PDUID.REAL_BASE_FAULT_AUTO_TEST_VF_NOW_1313,
                     u"Actual Value",
                     unit=UNIT_HZ if self._is_at_freq else UNIT_V,
                     is_dynamic=True))
        items.append(
            ItemInfo(PDUID.REAL_BASE_FAULT_AUTO_TEST_DEF_TIME_1312,
                     u"Protection Time",
                     unit=UNIT_MS))
        items.append(
            ItemInfo(PDUID.REAL_BASE_FAULT_AUTO_TEST_BREAK_TIME_1316,
                     u"Trigger Time",
                     unit=UNIT_MS))
        return items

    def get_alarm_info(self):
        '''return: [AlarmInfo]'''
        items = []
        try:
            items += self._get_alarm(PDUID.REAL_BASE_FAULT_SYS_1333_1340,
                                     self._get_sys_fault_id,
                                     switch_bytes=True)
            items += self._get_alarm(PDUID.REAL_BASE_FAULT_SYS_WORD8_1341,
                                     self._get_parallel_fault_id, switch_bytes=True, _len = 16)
            items += self._get_alarm(ops.PDUID.REAL_HBMS_BCU_FAULT_114_119,
                                        self._get_hbms_fault_id)
        except Exception as e:
            logging.exception(e)
        return items

    def get_control_info(self):
        '''return: [ItemInfo]'''
        items = []
        items.append(
            ItemInfo(opt.PDUID.VIRTUAL_SYS_TIME,
                     u"Sync Monitor Time To Device",
                     type=VTYPE.NULL,
                     enabled=True,
                     button_text=DEF_BUTTON_TEXT))
        items.append(
            ItemInfo(opt.PDUID.PARM_RM_ON_OFF_53,
                     u"Inverter Switch",
                     type=VTYPE.ENUM,
                     enabled=True,
                     enum_val=[u"Off", u"On"],
                     button_text=DEF_BUTTON_TEXT))
        # items.append(
        #     ItemInfo(PDUID.VIRTUAL_INDU_PERCENT,
        #              u"Indu Reactive Power Percent",
        #              type=VTYPE.RANGE,
        #              unit=UNIT_PERCENT,
        #              enabled=True,
        #              min_val=0,
        #              max_val=60,
        #              button_text=DEF_BUTTON_TEXT))
        # items.append(
        #     ItemInfo(PDUID.VIRTUAL_CAP_PERCENT,
        #              u"Cap Reactive Power Percent",
        #              type=VTYPE.RANGE,
        #              unit=UNIT_PERCENT,
        #              enabled=True,
        #              min_val=0,
        #              max_val=60,
        #              button_text=DEF_BUTTON_TEXT))
        # items.append(
        #     ItemInfo(opt.PDUID.VIRTUAL_INDU_PF_SET,
        #              u"Indu PF Set",
        #              type=VTYPE.RANGE,
        #              enabled=True,
        #              min_val=0.8,
        #              max_val=1.0,
        #              step_val=0.1,
        #              decimals=1,
        #              button_text=DEF_BUTTON_TEXT))
        # items.append(
        #     ItemInfo(opt.PDUID.VIRTUAL_CAP_PF_SET,
        #              u"Cap PF Set",
        #              type=VTYPE.RANGE,
        #              enabled=True,
        #              min_val=0.8,
        #              max_val=1.0,
        #              step_val=0.1,
        #              decimals=1,
        #              button_text=DEF_BUTTON_TEXT))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_RESET_SETTINGS_163,
                     u"Restart Inverter",
                     type=VTYPE.NULL,
                     enabled=True,
                     button_text=DEF_BUTTON_TEXT))
        return items

    def get_calibration_info(self):
        '''return: [ItemInfo]'''
        items = []
        items.append(
            ItemInfo(PDUID.PARM_THR_ADJ_PV1_VOL_4500,
                     u"PV1 Volt",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=50.0,
                     max_val=1000.0,
                     step_val=0.1,
                     decimals=1,
                     button_text=DEF_BUTTON_TEXT))
        items.append(
            ItemInfo(PDUID.PARM_THR_ADJ_PV2_VOL_4501,
                     u"PV2 Volt",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=50.0,
                     max_val=1000.0,
                     step_val=0.1,
                     decimals=1,
                     button_text=DEF_BUTTON_TEXT))
        items.append(
            ItemInfo(PDUID.PARM_THR_ADJ_PV1_CURR_4502,
                     u"PV1 Current",
                     type=VTYPE.RANGE,
                     unit=UNIT_A,
                     enabled=True,
                     min_val=0.50,
                     max_val=30.00,
                     step_val=0.01,
                     decimals=2,
                     button_text=DEF_BUTTON_TEXT))
        items.append(
            ItemInfo(PDUID.PARM_THR_ADJ_PV2_CURR_4503,
                     u"PV2 Current",
                     type=VTYPE.RANGE,
                     unit=UNIT_A,
                     enabled=True,
                     min_val=0.50,
                     max_val=30.00,
                     step_val=0.01,
                     decimals=2,
                     button_text=DEF_BUTTON_TEXT))
        items.append(
            ItemInfo(PDUID.PARM_THR_ADJ_GRID_VOL_RS_4513,
                     u"Grid Volt R",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=50.0,
                     max_val=600.0,
                     step_val=0.1,
                     decimals=1,
                     button_text=DEF_BUTTON_TEXT))
        items.append(
            ItemInfo(PDUID.PARM_THR_ADJ_GRID_VOL_ST_4514,
                     u"Grid Volt S",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=50.0,
                     max_val=600.0,
                     step_val=0.1,
                     decimals=1,
                     button_text=DEF_BUTTON_TEXT))
        items.append(
            ItemInfo(PDUID.PARM_THR_ADJ_GRID_VOL_TR_4515,
                     u"Grid Volt T",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=50.0,
                     max_val=600.0,
                     step_val=0.1,
                     decimals=1,
                     button_text=DEF_BUTTON_TEXT))
        items.append(
            ItemInfo(PDUID.PARM_THR_ADJ_BUS_VOL_4524,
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
            ItemInfo(PDUID.PARM_THR_ADJ_BAT_VOL_4533,
                     u"Battery Volt",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=0.0,
                     max_val=600.0,
                     step_val=0.1,
                     decimals=1,
                     button_text=DEF_BUTTON_TEXT))
        items.append(
            ItemInfo(PDUID.PARM_THR_ADJ_BAT_CURR_4540,
                     u"Battery Current",
                     type=VTYPE.RANGE,
                     unit=UNIT_A,
                     enabled=True,
                     min_val=0.50,
                     max_val=50.00,
                     step_val=0.01,
                     decimals=2,
                     button_text=DEF_BUTTON_TEXT))
        items.append(
            ItemInfo(PDUID.PARM_THR_ADJ_INV_CHG_POWER_4536,
                     u"Total INV Power",
                     type=VTYPE.RANGE,
                     unit=UNIT_W,
                     enabled=True,
                     min_val=3000,
                     max_val=50000,
                     button_text=DEF_BUTTON_TEXT))
        items.append(
            ItemInfo(PDUID.PARM_THR_ADJ_AUTO_PROOF_4511,
                     u"Auto Proof",
                     type=VTYPE.RANGE,
                     enabled=True,
                     min_val=0,
                     max_val=0xffff,
                     base=16,
                     button_text=DEF_BUTTON_TEXT))
        return items

    def get_basic_setting_info(self):
        '''return: [ItemInfo]'''
        items = []
        items.append(
            ItemInfo(opt.PDUID.PARM_BASE_DTC_0, u"Device Type Code",
                     length=22))
        items.append(ItemInfo(PDUID.PARM_THR_INV_MODULE_1012_1013, u"Module"))
        # items.append(
        #     ItemInfo(PDUID.PARM_THR_INV_MODULE_HIGH_1132,
        #              u"Inverter Model High",
        #              type=VTYPE.RANGE,
        #              enabled=True,
        #              min_val=0,
        #              max_val=0xffff,
        #              step_val=1))
        # items.append(
        #     ItemInfo(PDUID.PARM_THR_INV_MODULE_LOW_1133,
        #              u"Inverter Model Low",
        #              type=VTYPE.RANGE,
        #              enabled=True,
        #              min_val=0,
        #              max_val=0xffff,
        #              step_val=1))
        # items.append(
        #     ItemInfo(
        #         PDUID.PARM_THR_INV_MODULE_HIGH_1132_FOR_SET,
        #         u"Model",
        #         type=VTYPE.ENUM,
        #         enabled=True,
        #         enum_val=[self.MODEL_DIC[i] for i in self.MODEL_DIC.keys()]))
        # items.append(
        #     ItemInfo(PDUID.PARM_THR_INV_MODULE_LOW_1133_FOR_SET,
        #              u"Certification",
        #              type=VTYPE.ENUM,
        #              enabled=True,
        #              enum_val=[
        #                  self.CERTIFICATE_DIC[i]
        #                  for i in self.CERTIFICATE_DIC.keys()
        #              ]))
        # items.append(
        #     ItemInfo(opt.PDUID.PARM_BASE_IN_OUT_SPEC_3, u"Tracker & Output"))
        # items.append(
        #     ItemInfo(opt.PDUID.PARM_BASE_LOAD_SPEC_4_5, u"Load Specific"))
        # items.append(
        #     ItemInfo(opt.PDUID.PARM_BASE_EN_METER_7,
        #              u"Enable Meter",
        #              type=VTYPE.RANGE,
        #              enabled=True,
        #              min_val=0,
        #              max_val=255))
        items.append(
            ItemInfo(opt.PDUID.PARM_BASE_INV_SN_13_17,
                     u"Serial Number",
                     type=VTYPE.TEXT_EDIT,
                     enabled=True,
                     length=10))
        # items.append(
        #     ItemInfo(opt.PDUID.PARM_BASE_EN_BAT_CHG_LIMIT_20,
        #              u"Battery Charge Upper Limit",
        #              type=VTYPE.BOOL,
        #              enabled=True))
        # items.append(
        #     ItemInfo(opt.PDUID.PARM_BASE_VAR_ADDR_24,
        #              u"Variable Address",
        #              type=VTYPE.RANGE,
        #              enabled=True,
        #              min_val=0,
        #              max_val=65535))
        # items.append(
        #     ItemInfo(opt.PDUID.PARM_BASE_VAR_VAL_25, u"Variable Value"))
        # items.append(
        #     ItemInfo(opt.PDUID.PARM_BASE_EXPORT_LIMIT_26,
        #              u"Export Limitation",
        #              type=VTYPE.RANGE,
        #              enabled=True,
        #              min_val=0,
        #              max_val=60000))
        # items.append(
        #     ItemInfo(opt.PDUID.PARM_BASE_BAT_MODE_27,
        #              u"Battery Mode",
        #              type=VTYPE.ENUM,
        #              enabled=True,
        #              enum_val=[u"Export", u"Self Consumption"]))
        # items.append(
        #     ItemInfo(opt.PDUID.PARM_BASE_FREQ_MODE_28,
        #              u"Frequency Mode",
        #              type=VTYPE.ENUM,
        #              enabled=True,
        #              enum_val=["50Hz", "60Hz"]))
        # items.append(
        #     ItemInfo(opt.PDUID.PARM_BASE_BAT_CALI_STAGE_29,
        #              u"Battery Calibration Stage",
        #              type=VTYPE.ENUM,
        #              enabled=True,
        #              enum_val=[
        #                  u"Off", u"Discharge", u"Set Lower Limit", u"Charge",
        #                  u"Set Upper Limit", u"Balance", u"Set Full Capacity",
        #                  u"Finish"
        #              ]))
        items.append(
            ItemInfo(opt.PDUID.PARM_BASE_BAT_CALI_STAGE_29,
                     u"Battery SOC Calibration",
                     type=VTYPE.ENUM,
                     enabled=True,
                     enum_val=[
                         u"Off", u"Discharge", u"Set Lower Limit", u"Charge",
                         u"Set Upper Limit", u"Balance", u"Set Full Capacity",
                         u"Finish"
                     ]))
        items.append(
            ItemInfo(PDUID.PARM_THR_BAT_MAINTENANCE_MODE_1124,
                     u"Battery Maintenance Mode",
                     type=VTYPE.ENUM,
                     enabled=True,
                     enum_val=[
                         u"Off", u"Discharge To Standby", u"Charge To Standby",
                         u"Standby"
                     ]))
        if cfg.get_device_name() == "PCS":
            items.append(
                ItemInfo(PDUID.PARM_THR_WORK_MODE_SWITCH_1134,
                        u"On-grid or Off-grid",
                        type=VTYPE.ENUM,
                        enabled=True,
                        enum_val=[u"On-grid", u"Off-grid"]))
            items.append(
                ItemInfo(PDUID.PARM_THR_EMS_WORK_MODE_1142,
                        u"PCS Work Mode",
                        type=VTYPE.ENUM,
                        enabled=True,
                        enum_val=[u"EMS_Control", u"Independent"]))
        return items

    def get_hmi_setting_info(self):
        '''return: [ItemInfo]'''
        items = []
        items.append(
            ItemInfo(ops.PDUID.PARM_HMI_COM_ADDR_30,
                     u"Communication Address",
                     type=VTYPE.RANGE,
                     enabled=True,
                     min_val=1,
                     max_val=255))
        items.append(
            ItemInfo(PDUID.PARM_THR_COM_BAUD_RATE_1010,
                     u"Com Baud Rate",
                     type=VTYPE.ENUM,
                     enabled=True,
                     enum_val=[u"9600bps", u"38400bps", u"115200bps"]))
        # items.append(
        #     ItemInfo(PDUID.PARM_HMI_LANGUAGE_31,
        #              u"Language",
        #              type=VTYPE.RANGE,
        #              enabled=True,
        #              min_val=0,
        #              max_val=4))
        # items.append(ItemInfo(PDUID.PARM_HMI_LCD_CONTRAST_32, u"LCD Contrast"))
        # items.append(
        #     ItemInfo(PDUID.PARM_HMI_USER_TYPE_33,
        #              u"User Type",
        #              type=VTYPE.ENUM,
        #              enabled=True,
        #              enum_val=[
        #                  u"No User", u"Lantrun", u"SS", u"JMHING", u"PRIME",
        #                  u"Catch", u"ESA", '7'
        #              ]))
        # items.append(ItemInfo(PDUID.PARM_HMI_MODBUS_VER_34, u"MODBUS Version"))
        items.append(
            ItemInfo(ops.PDUID.PARM_HMI_SYS_TIME_35_40,
                     u"System Time",
                     type=VTYPE.DATETIME,
                     enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_THR_EN_DRMS_1093,
                     u"DRM Enable",
                     type=VTYPE.ENUM,
                     enum_val=self.ON_OFF_LIST,
                     enabled=True))
        if cfg.get_device_name() == "PCS":
            items.append(
            ItemInfo(PDUID.PARM_THR_EMS_CAN_ADDR_1143,
                     u"EMS CAN Address",
                     type=VTYPE.RANGE,
                     enabled=True,
                     min_val=2,
                     max_val=255))
        # items.append(
        #     ItemInfo(PDUID.PARM_HMI_CT_ADJUST_42,
        #              u"Adjust CT/Meter Current Direction",
        #              type=VTYPE.ENUM,
        #              enabled=True,
        #              enum_val=[u"Positive", u"Negative", u"2", u"3"]))
        # items.append(
        #     ItemInfo(PDUID.PARM_HMI_ADJ_METER_FINISH_43,
        #              u"Adjust Meter Direct Finish Flag",
        #              type=VTYPE.RANGE,
        #              enabled=True,
        #              min_val=0))
        # items.append(
        #     ItemInfo(PDUID.PARM_HMI_METER_TYPE_47,
        #              u"Meter Type",
        #              type=VTYPE.ENUM,
        #              enabled=True,
        #              enum_val=[u"CT/EM418", u"EM115"]))
        # items.append(
        #     ItemInfo(PDUID.PARM_HMI_EM115_CT_DIR_48,
        #              u"EM115 Direction",
        #              type=VTYPE.ENUM,
        #              enabled=True,
        #              enum_val=[u"Positive", u"Negative"]))
        # items.append(
        #     ItemInfo(PDUID.PARM_HMI_EM418_DIR_49,
        #              u"EM418 Direction",
        #              type=VTYPE.ENUM,
        #              enabled=True,
        #              enum_val=[u"Positive", u"Negative"]))
        return items

    def get_remote_setting_info(self, is_super_admin: bool = False, machine_type: str = cfg.get_device_name()):
        '''return: [ItemInfo]'''
        items = []
        items.append(
            ItemInfo(PDUID.PARM_THR_CMD_SAVE_1001,
                     u"Set Command Save",
                     type=VTYPE.ENUM,
                     enum_val=self.ON_OFF_LIST,
                     enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_THR_IMPORT_CURR_LIMIT_1130,
                     u"Import Current Limitation",
                     type=VTYPE.RANGE,
                     unit=UNIT_A,
                     enabled=True,
                     min_val=0,
                     max_val=200))
        items.append(
            ItemInfo(PDUID.PARM_THR_IMPORT_CURR_LIMIT_EN_1131,
                     u"Import Current Limit Enable",
                     type=VTYPE.ENUM,
                     enum_val=self.ON_OFF_LIST,
                     enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_THR_ACT_RATE_ORDER_1002,
                     u"Active Power Percent",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0.0,
                     max_val=100.0))
        # items.append(
        #     ItemInfo(PDUID.PARM_THR_EN_BACK_FLOW_ANTI_1062,
        #              u"Export Limit Enable",
        #              type=VTYPE.BOOL,
        #              enabled=True))
        # items.append(
        #     ItemInfo(PDUID.PARM_THR_BACK_FLOW_POWER_RATE_1063,
        #              u"Export Limit",
        #              type=VTYPE.RANGE,
        #              unit=UNIT_PERCENT,
        #              enabled=True,
        #              min_val=0.0,
        #              max_val=100.0,
        #              decimals=1))
        items.append(
            ItemInfo(PDUID.PARM_SET_EXPORT_LIMIT_VALUE_1102,
                     u"Export Limitation",
                     type=VTYPE.RANGE,
                     unit=UNIT_W,
                     enabled=True,
                     min_val=0,
                     max_val=60000))
        items.append(
            ItemInfo(PDUID.PARM_EXPORT_LIMIT_SWITCH_1103,
                     u"Export Limit Enable",
                     type=VTYPE.ENUM,
                     enum_val=self.ON_OFF_LIST,
                     enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_THR_EN_THREE_P_FLOW_ANTI_1104,
                     u"Unbalance Output Enable",
                     type=VTYPE.ENUM,
                     enum_val=self.ON_OFF_LIST,
                     enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_THR_EN_OFF_GRID_1105,
                     u"EPS Enable",
                     type=VTYPE.ENUM,
                     enum_val=self.ON_OFF_LIST,
                     enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_THR_ON_GRID_NOMAL_VOL_1106,
                     u"EPS Nominal Voltage",
                     type=VTYPE.ENUM,
                     unit=UNIT_V,
                     enabled=True,
                     enum_val=[u"230", u"208", u"240"]))
        items.append(
            ItemInfo(PDUID.PARM_THR_ON_GRID_NOMAL_FREQ_1107,
                     u"EPS Nominal Frequency",
                     type=VTYPE.ENUM,
                     unit=UNIT_HZ,
                     enabled=True,
                     enum_val=[u"50", u"60"]))
        if is_super_admin:
            items.append(
                ItemInfo(PDUID.PARM_THR_BAT_TYPE_1080,
                        u"Battery Type",
                        type=VTYPE.ENUM,
                        enabled=True,
                        enum_val=[u"Lead-Acid", u"Lithium"]))
            items.append(
                ItemInfo(PDUID.PARM_THR_BAT_LV_1089,
                        u"Lead Acid LV",
                        type=VTYPE.RANGE,
                        unit=UNIT_V,
                        enabled=True,
                        min_val=9.0,
                        max_val=12.0,
                        step_val=0.1,
                        decimals=1))
            items.append(
                ItemInfo(PDUID.PARM_THR_BAT_CV_1090,
                        u"Lead Acid CV",
                        type=VTYPE.RANGE,
                        unit=UNIT_V,
                        enabled=True,
                        min_val=12.0,
                        max_val=15.0,
                        step_val=0.1,
                        decimals=1))
            if(machine_type == cfg.DEVICE_PCS):
                items.append(
                    ItemInfo(PDUID.PARM_THR_LEAD_ACID_NUM_1091,
                            u"Lead Acid Number",
                            type=VTYPE.RANGE,
                            enabled=True,
                            min_val=12,
                            max_val=60))
                items.append(
                    ItemInfo(PDUID.PARM_THR_LEAD_ACID_MAX_CHG_CURR_1088,
                            u"Lead Acid Max Current",
                            type=VTYPE.RANGE,
                            unit=UNIT_A,
                            enabled=True,
                            min_val=1,
                            max_val=140))
            else:
                items.append(
                    ItemInfo(PDUID.PARM_THR_LEAD_ACID_NUM_1091,
                            u"Lead Acid Number",
                            type=VTYPE.RANGE,
                            enabled=True,
                            min_val=12,
                            max_val=36))
                items.append(
                    ItemInfo(PDUID.PARM_THR_LEAD_ACID_MAX_CHG_CURR_1088,
                            u"Lead Acid Max Current",
                            type=VTYPE.RANGE,
                            unit=UNIT_A,
                            enabled=True,
                            min_val=1,
                            max_val=50))

        return items

    def get_protect_setting_info(self):
        '''return: [ItemInfo]'''
        items = []
        items.append(
            ItemInfo(PDUID.PARM_THR_GRID_CONNECT_TIME_1007,
                     u"Grid Connect Time",
                     type=VTYPE.RANGE,
                     unit=UNIT_S,
                     enabled=True,
                     min_val=30,
                     max_val=900))
        items.append(
            ItemInfo(PDUID.PARM_THR_GRID_RECONNECT_TIME_1008,
                     u"Grid Reconnect Time",
                     type=VTYPE.RANGE,
                     unit=UNIT_S,
                     enabled=True,
                     min_val=30,
                     max_val=900))
        items.append(
            ItemInfo(PDUID.PARM_THR_ON_GRID_CONNECT_SLOPE_1009,
                     u"On Grid Connect Slope",
                     type=VTYPE.RANGE,
                     enabled=True,
                     min_val=0,
                     max_val=30000))
        items.append(
            ItemInfo(PDUID.PARM_THR_ON_GRID_RECONNECT_SLOPE_1011,
                     u"On Grid Reconnect Slope",
                     type=VTYPE.RANGE,
                     enabled=True,
                     min_val=0,
                     max_val=30000))
        items.append(
            ItemInfo(PDUID.PARM_THR_GRID_VOL_LOW_LIMIT1_1018,
                     u"Grid Volt Low Limit 1",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=1.0,
                     max_val=600.0,
                     step_val=0.1,
                     decimals=1))
        items.append(
            ItemInfo(PDUID.PARM_THR_GRID_VOL_HIGH_LIMIT1_1019,
                     u"Grid Volt High Limit 1",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=1.0,
                     max_val=600.0,
                     step_val=0.1,
                     decimals=1))

        items.append(
            ItemInfo(PDUID.PARM_THR_GRID_FREQ_LOW_LIMIT1_1020,
                     u"Grid Freq Low Limit 1",
                     type=VTYPE.RANGE,
                     unit=UNIT_HZ,
                     enabled=True,
                     min_val=45.00,
                     max_val=65.00,
                     step_val=0.01,
                     decimals=2))
        items.append(
            ItemInfo(PDUID.PARM_THR_GRID_FREQ_HIGH_LIMIT1_1021,
                     u"Grid Freq High Limit 1",
                     type=VTYPE.RANGE,
                     unit=UNIT_HZ,
                     enabled=True,
                     min_val=45.00,
                     max_val=65.00,
                     step_val=0.01,
                     decimals=2))
        items.append(
            ItemInfo(PDUID.PARM_THR_GRID_VOL_LOW_LIMIT2_1022,
                     u"Grid Volt Low Limit 2",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=1.0,
                     max_val=600.0,
                     step_val=0.1,
                     decimals=1))
        items.append(
            ItemInfo(PDUID.PARM_THR_GRID_VOL_HIGH_LIMIT2_1023,
                     u"Grid Volt High Limit 2",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=1.0,
                     max_val=600.0,
                     step_val=0.1,
                     decimals=1))
        items.append(
            ItemInfo(PDUID.PARM_THR_GRID_FREQ_LOW_LIMIT2_1024,
                     u"Grid Freq Low Limit 2",
                     unit=UNIT_HZ,
                     type=VTYPE.RANGE,
                     enabled=True,
                     min_val=45.00,
                     max_val=65.00,
                     step_val=0.01,
                     decimals=2))
        items.append(
            ItemInfo(PDUID.PARM_THR_GRID_FREQ_HIGH_LIMIT2_1025,
                     u"Grid Freq High Limit 2",
                     unit=UNIT_HZ,
                     type=VTYPE.RANGE,
                     enabled=True,
                     min_val=45.00,
                     max_val=65.00,
                     step_val=0.01,
                     decimals=2))
        # items.append(
        #     ItemInfo(PDUID.PARM_THR_GRID_VOL_LOW_LIMIT3_1026,
        #              u"Grid Volt Low Limit 3",
        #              type=VTYPE.RANGE,
        #              enabled=True,
        #              min_val=1.0,
        #              max_val=600.0,
        #              step_val=0.1,
        #              decimals=1))
        # items.append(
        #     ItemInfo(PDUID.PARM_THR_GRID_VOL_HIGH_LIMIT3_1027,
        #              u"Grid Volt High Limit 3",
        #              type=VTYPE.RANGE,
        #              enabled=True,
        #              min_val=1.0,
        #              max_val=600.0,
        #              step_val=0.1,
        #              decimals=1))
        # items.append(
        #     ItemInfo(PDUID.PARM_THR_GRID_FREQ_LOW_LIMIT3_1028,
        #              u"Grid Freq Low Limit 3",
        #              type=VTYPE.RANGE,
        #              enabled=True,
        #              min_val=45.00,
        #              max_val=65.00,
        #              step_val=0.01,
        #              decimals=2))
        # items.append(
        #     ItemInfo(PDUID.PARM_THR_GRID_FREQ_HIGH_LIMIT3_1029,
        #              u"Grid Freq High Limit 3",
        #              type=VTYPE.RANGE,
        #              enabled=True,
        #              min_val=45.00,
        #              max_val=65.00,
        #              step_val=0.01,
        #              decimals=2))
        items.append(
            ItemInfo(PDUID.PARM_THR_GRID_LOW_VOL_LIMIT_GRID_CONNECT_1030,
                     u"Grid Low Volt Recovery",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=1.0,
                     max_val=600.0,
                     step_val=0.1,
                     decimals=1))
        items.append(
            ItemInfo(PDUID.PARM_THR_GRID_HIGH_VOL_LIMIT_GRID_CONNECT_1031,
                     u"Grid High Volt Recovery",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=1.0,
                     max_val=600.0,
                     step_val=0.1,
                     decimals=1))
        items.append(
            ItemInfo(PDUID.PARM_THR_GRID_LOW_FREQ_LIMIT_GRID_CONNECT_1032,
                     u"Grid Low Freq Recovery",
                     type=VTYPE.RANGE,
                     unit=UNIT_HZ,
                     enabled=True,
                     min_val=45.00,
                     max_val=65.00,
                     step_val=0.01,
                     decimals=2))
        items.append(
            ItemInfo(PDUID.PARM_THR_GRID_HIGH_FREQ_LIMIT_GRID_CONNECT_1033,
                     u"Grid High Freq Recovery",
                     type=VTYPE.RANGE,
                     unit=UNIT_HZ,
                     enabled=True,
                     min_val=45.00,
                     max_val=65.00,
                     step_val=0.01,
                     decimals=2))
        items.append(
            ItemInfo(PDUID.PARM_THR_GRID_VOL_LOW_LIMIT_TIME1_1034,
                     u"Grid Volt Low Limit Time 1",
                     type=VTYPE.RANGE,
                     unit=UNIT_S,
                     enabled=True,
                     min_val=0.00,
                     max_val=100.02,
                     step_val=0.02,
                     decimals=2))
        items.append(
            ItemInfo(PDUID.PARM_THR_GRID_VOL_HIGH_LIMIT_TIME1_1035,
                     u"Grid Volt High Limit Time 1",
                     type=VTYPE.RANGE,
                     unit=UNIT_S,
                     enabled=True,
                     min_val=0.00,
                     max_val=100.02,
                     step_val=0.02,
                     decimals=2))
        items.append(
            ItemInfo(PDUID.PARM_THR_GRID_VOL_LOW_LIMIT_TIME2_1036,
                     u"Grid Volt Low Limit Time 2",
                     type=VTYPE.RANGE,
                     unit=UNIT_S,
                     enabled=True,
                     min_val=0.00,
                     max_val=5.02,
                     step_val=0.02,
                     decimals=2))
        items.append(
            ItemInfo(PDUID.PARM_THR_GRID_VOL_HIGH_LIMIT_TIME2_1037,
                     u"Grid Volt High Limit Time 2",
                     type=VTYPE.RANGE,
                     unit=UNIT_S,
                     enabled=True,
                     min_val=0.00,
                     max_val=5.02,
                     step_val=0.02,
                     decimals=2))
        items.append(
            ItemInfo(PDUID.PARM_THR_GRID_FREQ_LOW_LIMIT_TIME1_1038,
                     u"Grid Freq Low Limit Time 1",
                     type=VTYPE.RANGE,
                     unit=UNIT_S,
                     enabled=True,
                     min_val=0.00,
                     max_val=100.02,
                     step_val=0.02,
                     decimals=2))
        items.append(
            ItemInfo(PDUID.PARM_THR_GRID_FREQ_HIGH_LIMIT_TIME1_1039,
                     u"Grid Freq High Limit Time 1",
                     type=VTYPE.RANGE,
                     unit=UNIT_S,
                     enabled=True,
                     min_val=0.00,
                     max_val=100.02,
                     step_val=0.02,
                     decimals=2))
        items.append(
            ItemInfo(PDUID.PARM_THR_GRID_FREQ_LOW_LIMIT_TIME2_1040,
                     u"Grid Freq Low Limit Time 2",
                     type=VTYPE.RANGE,
                     unit=UNIT_S,
                     enabled=True,
                     min_val=0.00,
                     max_val=5.02,
                     step_val=0.02,
                     decimals=2))
        items.append(
            ItemInfo(PDUID.PARM_THR_GRID_FREQ_HIGH_LIMIT_TIME2_1041,
                     u"Grid Freq High Limit Time 2",
                     type=VTYPE.RANGE,
                     unit=UNIT_S,
                     enabled=True,
                     min_val=0.00,
                     max_val=5.02,
                     step_val=0.02,
                     decimals=2))
        items.append(
            ItemInfo(PDUID.PARM_THR_VOL_PROTECT_10_MIN_1042,
                     u"Grid 10 min Protect",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=1.0,
                     max_val=600.0,
                     step_val=0.1,
                     decimals=1))
        return items

    def get_specific_setting_info(self):
        '''return: [ItemInfo]'''
        items = []
        # PF related settings
        items.append(
            ItemInfo(PDUID.PARM_THR_PF_MODEL_1043,
                     u"Power Factor Model",
                     type=VTYPE.ENUM,
                     enabled=True,
                     enum_val=[
                         u"PF=1", u"PF by Set", u"Default PF Line",
                         u"User PF Line",
                         u"Over Excited(Capa) Reactive Power",
                         u"Under Excited (Inda) Reactive Power", u"Q(v)model",
                         u"Default PF Line 2", u"Under Excited Qu Mode",
                         u"Over Excited Qu Mode"
                     ]))
        items.append(
            ItemInfo(PDUID.PARM_THR_REACT_RATE_ORDER_1003,
                     u"Reactive Power Percent",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=60))
        items.append(
            ItemInfo(PDUID.PARM_THR_PF_1004,
                     u"Power Factor Set",
                     type=VTYPE.RANGE,
                     enabled=True,
                     min_val=0,
                     max_val=20000))
        # items.append(
        #     ItemInfo(PDUID.PARM_THR_REACT_RATE_ORDER_1044,
        #              u"Reactive Rate Order",
        #              type=VTYPE.RANGE,
        #              unit=UNIT_PERCENT,
        #              enabled=True,
        #              min_val=0,
        #              max_val=100))

        items.append(
            ItemInfo(PDUID.PARM_THR_Q_LOCK_IN_POWER_1047,
                     u"Q Lock In Power",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=10,
                     max_val=3000))
        items.append(
            ItemInfo(PDUID.PARM_THR_PF_LOCK_IN_VOL_1049,
                     u"Power Factor Lock In Voltage",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=1.0,
                     max_val=600.0,
                     step_val=0.1,
                     decimals=1))
        items.append(
            ItemInfo(PDUID.PARM_THR_PF_LOCK_OUT_VOL_1050,
                     u"Power Factor Lock Out Voltage",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=10,
                     max_val=6000,
                     step_val=0.1,
                     decimals=1))

        items.append(
            ItemInfo(PDUID.PARM_THR_VOL_REACT_DELAY_TIME_1052,
                     u"Voltage-Reactive Delay Time",
                     type=VTYPE.RANGE,
                     unit=UNIT_S,
                     enabled=True,
                     min_val=0,
                     max_val=1000))

        items.append(
            ItemInfo(PDUID.PARM_THR_PF_LIMIT_LINE_POINT1_LOAD_PER_1054,
                     u"PF Limit Line Point 1 Load",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_THR_PF_LIMIT_LINE_POINT1_PF_1055,
                     u"PF Limit Line Point 1 Power Factor",
                     type=VTYPE.RANGE,
                     enabled=True,
                     min_val=2500,
                     max_val=7500))
        items.append(
            ItemInfo(PDUID.PARM_THR_PF_LIMIT_LINE_POINT2_LOAD_PER_1056,
                     u"PF Limit Line Point 2 Load",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_THR_PF_LIMIT_LINE_POINT2_PF_1057,
                     u"PF Limit Line Point 2 Power Factor",
                     type=VTYPE.RANGE,
                     enabled=True,
                     min_val=2500,
                     max_val=7500))
        items.append(
            ItemInfo(PDUID.PARM_THR_PF_LIMIT_LINE_POINT3_LOAD_PER_1058,
                     u"PF Limit Line Point 3 Load",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_THR_PF_LIMIT_LINE_POINT3_PF_1059,
                     u"PF Limit Line Point 3 Power Factor",
                     type=VTYPE.RANGE,
                     enabled=True,
                     min_val=2500,
                     max_val=7500))
        items.append(
            ItemInfo(PDUID.PARM_THR_PF_LIMIT_LINE_POINT4_LOAD_PER_1060,
                     u"PF Limit Line Point 4 Load",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_THR_PF_LIMIT_LINE_POINT4_PF_1061,
                     u"PF Limit Line Point 4 Power Factor",
                     type=VTYPE.RANGE,
                     enabled=True,
                     min_val=2500,
                     max_val=7500))
        # over freq derating settings
        items.append(
            ItemInfo(PDUID.PARM_THR_OVER_FREQ_DERAT_START_POINT_1045,
                     u"Over Frequency Derat Start Point",
                     type=VTYPE.RANGE,
                     unit=UNIT_HZ,
                     enabled=True,
                     min_val=50.01,
                     max_val=65.00,
                     step_val=0.01,
                     decimals=2))
        items.append(
            ItemInfo(PDUID.PARM_THR_OVER_FREQ_DERAT_SLOP_1046,
                     u"Over Frequency Derat Slop",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_THR_OVER_FREQ_DELAY_TIME_1053,
                     u"Over Frequency Delay Time",
                     type=VTYPE.RANGE,
                     unit=UNIT_S,
                     enabled=True,
                     min_val=0.00,
                     max_val=30.00,
                     step_val=0.02,
                     decimals=2))
        items.append(
            ItemInfo(PDUID.PARM_THR_OVER_FREQ_DERAT_END_POINT_1066,
                     u"Over Frequency Derat End Point",
                     type=VTYPE.RANGE,
                     unit=UNIT_HZ,
                     enabled=True,
                     min_val=50.00,
                     max_val=65.00,
                     step_val=0.01,
                     decimals=2))
        items.append(
            ItemInfo(PDUID.PARM_THR_OVER_FREQ_DERAT_STOP_POINT_1069,
                     u"Over Frequency Derat Stop Point",
                     type=VTYPE.RANGE,
                     unit=UNIT_HZ,
                     enabled=True,
                     min_val=50.00,
                     max_val=65.00,
                     step_val=0.01,
                     decimals=2))
        items.append(
            ItemInfo(PDUID.PARM_THR_OVER_FREQ_DERAT_RECOVER_DELAY_TIME_1070,
                     u"Over Frequency Derat Recover Delay Time",
                     type=VTYPE.RANGE,
                     unit=UNIT_S,
                     enabled=True,
                     min_val=0.00,
                     max_val=600.00,
                     step_val=0.02,
                     decimals=2))
        # under derating settings
        items.append(
            ItemInfo(PDUID.PARM_THR_UNDER_FREQ_DERAT_SLOPE_1051,
                     u"Under Frequency Derat Slope",
                     type=VTYPE.RANGE,
                     enabled=True,
                     min_val=0,
                     max_val=100))

        items.append(
            ItemInfo(PDUID.PARM_THR_UNDER_FREQ_DERAT_START_POINT_1064,
                     u"Under Frequency Derat Start Point",
                     type=VTYPE.RANGE,
                     unit=UNIT_HZ,
                     enabled=True,
                     min_val=46.00,
                     max_val=65.00,
                     step_val=0.01,
                     decimals=2))
        items.append(
            ItemInfo(PDUID.PARM_THR_UNDER_FREQ_DERAT_END_POINT_1065,
                     u"Under Frequency Derat End Point",
                     type=VTYPE.RANGE,
                     unit=UNIT_HZ,
                     enabled=True,
                     min_val=46.00,
                     max_val=65.00,
                     step_val=0.01,
                     decimals=2))

        items.append(
            ItemInfo(PDUID.PARM_THR_UNDER_FREQ_DERAT_DELAY_1067,
                     u"Under Frequency Derat Delay",
                     type=VTYPE.RANGE,
                     unit=UNIT_S,
                     enabled=True,
                     min_val=0.00,
                     max_val=30.00,
                     step_val=0.02,
                     decimals=2))
        items.append(
            ItemInfo(PDUID.PARM_THR_UNDER_FREQ_DERAT_STOP_POINT_1074,
                     u"Under Frequency Derat Stop Point",
                     type=VTYPE.RANGE,
                     unit=UNIT_HZ,
                     enabled=True,
                     min_val=46.00,
                     max_val=65.00,
                     step_val=0.01,
                     decimals=2))
        items.append(
            ItemInfo(PDUID.PARM_THR_UNDER_FREQ_DERAT_RECOVER_DELAY_1075,
                     u"Under Frequency Derat Recovery Delay",
                     type=VTYPE.RANGE,
                     unit=UNIT_S,
                     enabled=True,
                     min_val=0.00,
                     max_val=600.00,
                     step_val=0.02,
                     decimals=2))
        # others
        # items.append(
        #     ItemInfo(PDUID.PARM_THR_EN_VPP_PROTOCOL_1068,
        #              u"Vpp Protocol Enable",
        #              type=VTYPE.BOOL,
        #              enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_THR_EN50549_ZERO_CURR_STATIC_LOW_VOL_1071,
                     u"EN50549 Zero Current Static Low Voltage",
                     type=VTYPE.RANGE,
                     enabled=True,
                     unit=UNIT_V,
                     min_val=70.0,
                     max_val=400.0,
                     step_val=0.1,
                     decimals=1))
        items.append(
            ItemInfo(PDUID.PARM_THR_EN50549_ZERO_CURR_STATIC_HIGH_VOL_1072,
                     u"EN50549 Zero Current Static High Voltage",
                     type=VTYPE.RANGE,
                     enabled=True,
                     unit=UNIT_V,
                     min_val=400.0,
                     max_val=520.0,
                     step_val=0.1,
                     decimals=1))
        items.append(
            ItemInfo(PDUID.PARM_THR_POWER_ON_FREQ_RECOVER_POINT_1073,
                     u"Power On Frequency Recovery Point",
                     type=VTYPE.RANGE,
                     unit=UNIT_HZ,
                     enabled=True,
                     min_val=50.00,
                     max_val=65.00,
                     step_val=0.01,
                     decimals=2))
        # items.append(
        #     ItemInfo(PDUID.PARM_THR_LOCAL_CMD_1076,
        #              u"Local Command",
        #              type=VTYPE.RANGE,
        #              enabled=True,
        #              min_val=0,
        #              max_val=3))

        items.append(
            ItemInfo(PDUID.PARM_THR_AC_HIGH_ACT_POWER_DERAT_DELAY_1079,
                     u"AC High Active Power Derat Delay Time",
                     type=VTYPE.RANGE,
                     unit=UNIT_S,
                     enabled=True,
                     min_val=0.00,
                     max_val=600.00,
                     step_val=0.02,
                     decimals=2))
        items.append(
            ItemInfo(PDUID.PARM_THR_GRID_HV_DERAT_START_POINT_1127,
                     u"Grid Volt High Derating Start Volt Point",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=1.0,
                     max_val=600.0,
                     step_val=0.1,
                     decimals=1))
        items.append(
            ItemInfo(PDUID.PARM_THR_GRID_HV_DERAT_END_POINT_1128,
                     u"Grid Volt High Derating End Volt Point",
                     type=VTYPE.RANGE,
                     unit=UNIT_V,
                     enabled=True,
                     min_val=1.0,
                     max_val=600.0,
                     step_val=0.1,
                     decimals=1))
        items.append(
            ItemInfo(PDUID.PARM_THR_GRID_HV_DERAT_END_POWER_1129,
                     u"Grid Volt High Derating End Volt Power",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        # items.append(
        #     ItemInfo(PDUID.PARM_THR_LEAD_ACID_MAX_CHG_CURR_1088,
        #              u"Lead-Acid Max Charge Current",
        #              type=VTYPE.RANGE,
        #              unit=UNIT_A,
        #              enabled=True,
        #              min_val=1,
        #              max_val=25))

        # items.append(
        #     ItemInfo(PDUID.PARM_THR_EN_DRMS_1093,
        #              u"DRMS Enable",
        #              type=VTYPE.BOOL,
        #              enabled=True))
        # items.append(
        #     ItemInfo(PDUID.PARM_THR_CT_MODE_1094,
        #              u"CT Mode",
        #              type=VTYPE.ENUM,
        #              enabled=True,
        #              enum_val=[u"0x13"]))

        # items.append(
        #     ItemInfo(PDUID.PARM_THR_CHG_POWER_PER_1096,
        #              u"Charge Power Percent",
        #              type=VTYPE.RANGE,
        #              unit=UNIT_PERCENT,
        #              enabled=True,
        #              min_val=0,
        #              max_val=100))
        # items.append(
        #     ItemInfo(PDUID.PARM_THR_DCHG_POWER_PER_1097,
        #              u"Discharge Power Percent",
        #              type=VTYPE.RANGE,
        #              unit=UNIT_PERCENT,
        #              enabled=True,
        #              min_val=0,
        #              max_val=100))
        # items.append(
        #     ItemInfo(PDUID.PARM_THR_AGING_TEST_CMD_1098,
        #              u"Aging Test Command",
        #              type=VTYPE.BOOL,
        #              enabled=True))

        # items.append(
        #     ItemInfo(PDUID.PARM_EXPORT_LIMIT_SWITCH_1103,
        #              u"Single Phase Flow Anti Enable",
        #              type=VTYPE.BOOL,
        #              enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_THR_EN_SYSTEM_1000_1,
                     u"System: DciCtrlEn",
                     type=VTYPE.BOOL,
                     enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_THR_EN_SYSTEM_1000_2,
                     u"System: OFDeratCurveEn",
                     type=VTYPE.BOOL,
                     enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_THR_EN_SYSTEM_1000_3,
                     u"System: OFDeratEn",
                     type=VTYPE.BOOL,
                     enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_THR_EN_SYSTEM_1000_4,
                     u"System: VRTEn",
                     type=VTYPE.BOOL,
                     enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_THR_EN_SYSTEM_1000_6,
                     u"System: AcHighDeratEn",
                     type=VTYPE.BOOL,
                     enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_THR_EN_SYSTEM_1000_7,
                     u"System: NEDetectEn",
                     type=VTYPE.BOOL,
                     enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_THR_EN_SYSTEM_1000_8,
                     u"System: DRMSFuncEn",
                     type=VTYPE.BOOL,
                     enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_THR_EN_SYSTEM_1000_10,
                     u"System: BackflowProtectEn",
                     type=VTYPE.BOOL,
                     enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_THR_EN_SYSTEM_1000_11,
                     u"System: AntiIslandEn",
                     type=VTYPE.BOOL,
                     enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_THR_EN_SYSTEM_1000_12,
                     u"System: UFDeratEn",
                     type=VTYPE.BOOL,
                     enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_THR_EN_SYSTEM_1000_13,
                     u"System: DcvCtrlEn",
                     type=VTYPE.BOOL,
                     enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_THR_EN_SYSTEM_1000_14,
                     u"System: NLineDisEn",
                     type=VTYPE.BOOL,
                     enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_THR_EN_SYSTEM_1000_15,
                     u"System: ZeroCurrEn",
                     type=VTYPE.BOOL,
                     enabled=True))

        return items

    def get_other_setting_info(self):
        '''return: [ItemInfo]'''
        items = []
        items.append(
            ItemInfo(PDUID.PARM_THR_EN_METER_FAIL_1017,
                     u"Meter Fail Enable",
                     type=VTYPE.ENUM,
                     enum_val=self.ON_OFF_LIST,
                     enabled=True))
        # items.append(
        #     ItemInfo(PDUID.PARM_THR_PV_START_VOL_1006,
        #              u"PV Start Voltage",
        #              type=VTYPE.RANGE,
        #              unit=UNIT_V,
        #              enabled=True,
        #              min_val=120,
        #              max_val=360))
        items.append(
            ItemInfo(PDUID.PARM_THR_EN_BYPASS_MODE_1100,
                     u"Bypass Mode",
                     type=VTYPE.ENUM,
                     enum_val=self.ON_OFF_LIST,
                     enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_THR_EN_N_PE_1101,
                     u"N-PE Enable",
                     type=VTYPE.ENUM,
                     enum_val=self.ON_OFF_LIST,
                     enabled=True))
        # items.append(
        #     ItemInfo(PDUID.PARM_THR_DRY_CTL_1087,
        #              u"Dry Control Set",
        #              type=VTYPE.RANGE,
        #              enabled=True,
        #              min_val=0,
        #              max_val=4))
        # items.append(
        #     ItemInfo(PDUID.PARM_THR_GENERATOR_TYPE_1081,
        #              u"Generator Type",
        #              type=VTYPE.RANGE,
        #              enabled=True,
        #              min_val=0,
        #              max_val=3))
        # items.append(
        #     ItemInfo(PDUID.PARM_THR_GENERATOR_MODE_1082,
        #              u"Generator Mode",
        #              type=VTYPE.ENUM,
        #              enabled=True,
        #              enum_val=[u"0", u"2"]))
        # items.append(
        #     ItemInfo(PDUID.PARM_THR_GENERATOR_SOC_START_1083,
        #              u"Generator SOC Start",
        #              type=VTYPE.RANGE,
        #              enabled=True,
        #              min_val=20,
        #              max_val=89))
        # items.append(
        #     ItemInfo(PDUID.PARM_THR_GENERATOR_SOC_END_1084,
        #              u"Generator SOC End",
        #              type=VTYPE.RANGE,
        #              enabled=True,
        #              min_val=30,
        #              max_val=99))
        # items.append(
        #     ItemInfo(PDUID.PARM_THR_BAT_VOL_START_1085,
        #              u"Battery Voltage Start",
        #              type=VTYPE.RANGE,
        #              enabled=True,
        #              min_val=115,
        #              max_val=135))
        # items.append(
        #     ItemInfo(PDUID.PARM_THR_BAT_VOL_END_1086,
        #              u"Battery Voltage End",
        #              type=VTYPE.RANGE,
        #              enabled=True,
        #              min_val=130,
        #              max_val=150))

        # items.append(
        #     ItemInfo(PDUID.PARM_THR_EN_SYSTEM_1000,
        #              u"System Enable Set",
        #              type=VTYPE.RANGE,
        #              enabled=True,
        #              min_val=0,
        #              max_val=0xffff))
        # items.append(
        #     ItemInfo(PDUID.PARM_THR_CMD_SAVE_1001,
        #              u"Set Command Save",
        #              type=VTYPE.BOOL,
        #              enabled=True))

        # items.append(
        #     ItemInfo(PDUID.PARM_THR_PF_1004,
        #              u"Power Factor set",
        #              type=VTYPE.RANGE,
        #              enabled=True,
        #              min_val=0,
        #              max_val=20000))

        # items.append(
        #     ItemInfo(PDUID.PARM_THR_COM_BAUD_RATE_1010,
        #              u"Select Com Baud Rate",
        #              type=VTYPE.ENUM,
        #              enabled=True,
        #              enum_val=["9600bps", "38400bps", "115200bps"]))

        # items.append(
        #     ItemInfo(PDUID.PARM_THR_INV_MODULE_1132_1133,
        #              u"Inverter Moudle",
        #              type=VTYPE.RANGE,
        #              enabled=True,
        #              min_val=0,
        #              max_val=0xffff))
        # items.append(
        #     ItemInfo(PDUID.PARM_THR_FLASH_START_1014,
        #              u"Flash Start",
        #              type=VTYPE.ENUM,
        #              enabled=True,
        #              enum_val=["0x01", "0x10"]))
        # items.append(
        #     ItemInfo(PDUID.PARM_THR_ERASH_FLASH_1015,
        #              u"Erase Flash",
        #              type=VTYPE.BOOL,
        #              enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_THR_REACT_POWER_COM_EN_1117,
                     u"Reactive Power Compensation Enable",
                     type=VTYPE.ENUM,
                     enum_val=self.ON_OFF_LIST,
                     enabled=True))
        items.append(
            ItemInfo(
                PDUID.PARM_THR_PV_INPUT_MODE_1077,
                u"PV Input Mode",
                type=VTYPE.ENUM,
                enabled=True,
                enum_val=[u"PV Input Independent", u"PV Input One By Two"]))
        items.append(
            ItemInfo(PDUID.PARM_THR_LORA_SETTING_1125,
                     u"Lora Setting",
                     type=VTYPE.ENUM,
                     enum_val=self.ON_OFF_LIST,
                     enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_THR_METER_DIRECT_1126,
                     u"Meter CT Direction",
                     type=VTYPE.ENUM,
                     enum_val=[u"Positive", u"Negative"],
                     enabled=True))
        items.append(
            ItemInfo(opt.PDUID.PARM_BASE_EN_METER_7,
                     u"Enable Meter",
                     type=VTYPE.RANGE,
                     enabled=True,
                     min_val=0,
                     max_val=255))
        return items

    def get_charge_setting_info(self,machine_type: str = cfg.get_device_name()):
        '''return: [ItemInfo]'''
        items = []
        # items.append(
        #     ItemInfo(
        #         PDUID.PARM_THR_BAT_FIRST_1095,
        #         u"Battery Priority Setting",
        #         type=VTYPE.ENUM,
        #         enabled=True,
        #         enum_val=[u"Load First", u"Battery First", u"Girid First"]))
        items.append(
            ItemInfo(PDUID.PARM_THR_FORCE_CHG_EN_1123,
                     u"Force charge Enable",
                     type=VTYPE.ENUM,
                     enum_val=self.ON_OFF_LIST,
                     enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_THR_CHG_STOP_SOC_1111,
                     u"Charge Stop SOC",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_THR_CHG_START_TIME0_1113,
                     u"Charge Start Time 1",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_THR_CHG_START_TIME1_1115,
                     u"Charge Start Time 2",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_CHG_TIME_START3_246,
                     u"Charge Start Time 3",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_CHG_TIME_START4_249,
                     u"Charge Start Time 4",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_CHG_TIME_START5_252,
                     u"Charge Start Time 5",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_CHG_TIME_START6_255,
                     u"Charge Start Time 6",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_CHG_TIME_START7_258,
                     u"Charge Start Time 7",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_CHG_TIME_START8_261,
                     u"Charge Start Time 8",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_CHG_TIME_START9_264,
                     u"Charge Start Time 9",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_CHG_TIME_START10_267,
                     u"Charge Start Time 10",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_THR_CHG_POWER_RATE_1110,
                     u"Charge Power Rate",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_THR_SOC_BASE_1141,
                     u"Base SOC",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=4,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_THR_CHG_END_TIME0_1114,
                     u"Charge End Time 1",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_THR_CHG_END_TIME1_1116,
                     u"Charge End Time 2",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_CHG_TIME_END3_247,
                     u"Charge End Time 3",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_CHG_TIME_END4_250,
                     u"Charge End Time 4",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_CHG_TIME_END5_253,
                     u"Charge End Time 5",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_CHG_TIME_END6_256,
                     u"Charge End Time 6",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_CHG_TIME_END7_259,
                     u"Charge End Time 7",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_CHG_TIME_END8_262,
                     u"Charge End Time 8",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_CHG_TIME_END9_265,
                     u"Charge End Time 9",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_CHG_TIME_END10_268,
                     u"Charge End Time 10",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_THR_EN_AC_CHG_1112,
                     u"AC Charge Enable",
                     type=VTYPE.ENUM,
                     enum_val=self.ON_OFF_LIST,
                     enabled=True))
        items.append(
            ItemInfo(opt.PDUID.PARM_PT_BAT_CHARGE_LIMIT_POWER_99,
                     u"Eco Charge Power",
                     type=VTYPE.RANGE,
                     unit=UNIT_W,
                     enabled=True,
                     min_val=100,
                     max_val=20000
                     ))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_CHG_SOC1_242,
                     u"Charge Limited SOC 1",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_CHG_SOC2_245,
                     u"Charge Limited SOC 2",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_CHG_SOC3_248,
                     u"Charge Limited SOC 3",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_CHG_SOC4_251,
                     u"Charge Limited SOC 4",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_CHG_SOC5_254,
                     u"Charge Limited SOC 5",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_CHG_SOC6_257,
                     u"Charge Limited SOC 6",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_CHG_SOC7_260,
                     u"Charge Limited SOC 7",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_CHG_SOC8_263,
                     u"Charge Limited SOC 8",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_CHG_SOC9_266,
                     u"Charge Limited SOC 9",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_CHG_SOC10_269,
                     u"Charge Limited SOC 10",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_THR_FORCE_DCHG_EN_1122,
                     u"Force Discharge Enable",
                     type=VTYPE.ENUM,
                     enum_val=self.ON_OFF_LIST,
                     enabled=True))
        items.append(
            ItemInfo(PDUID.PARM_THR_DCHG_STOP_SOC_1109,
                     u"Discharge Stop SOC",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(PDUID.PARM_THR_DCHG_START_TIME0_1118,
                     u"Discharge Start Time 1",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_THR_DCHG_START_TIME1_1120,
                     u"Discharge Start Time 2",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_DCHG_TIME_START3_276,
                     u"Discharge Start Time 3",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_DCHG_TIME_START4_279,
                     u"Discharge Start Time 4",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_DCHG_TIME_START5_282,
                     u"Discharge Start Time 5",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_DCHG_TIME_START6_285,
                     u"Discharge Start Time 6",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_DCHG_TIME_START7_288,
                     u"Discharge Start Time 7",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_DCHG_TIME_START8_291,
                     u"Discharge Start Time 8",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_DCHG_TIME_START9_294,
                     u"Discharge Start Time 9",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_DCHG_TIME_START10_297,
                     u"Discharge Start Time 10",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_THR_DCHG_POWER_RATE_1108,
                     u"Discharge Power Rate",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(opt.PDUID.PARM_PT_BAT_DISCHARGE_LIMIT_POWER_100,
                     u"Eco Discharge Power",
                     type=VTYPE.RANGE,
                     unit=UNIT_W,
                     enabled=True,
                     min_val=100,
                     max_val=20000
                     ))
        items.append(
            ItemInfo(PDUID.PARM_THR_DCHG_END_TIME0_1119,
                     u"Discharge End Time 1",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_THR_DCHG_END_TIME1_1121,
                     u"Discharge End Time 2",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_DCHG_TIME_END3_277,
                     u"Discharge End Time 3",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_DCHG_TIME_END4_280,
                     u"Discharge End Time 4",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_DCHG_TIME_END5_283,
                     u"Discharge End Time 5",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_DCHG_TIME_END6_286,
                     u"Discharge End Time 6",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_DCHG_TIME_END7_289,
                     u"Discharge End Time 7",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_DCHG_TIME_END8_292,
                     u"Discharge End Time 8",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_DCHG_TIME_END9_295,
                     u"Discharge End Time 9",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_DCHG_TIME_END10_298,
                     u"Discharge End Time 10",
                     type=VTYPE.DATETIME,
                     enabled=True,
                     datetime_format=DATETIME_F_HH_MM))
        items.append(
            ItemInfo(PDUID.PARM_THR_LOAD_FIRST_STOP_SOC_1078,
                     u"Load First Stop SOC",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(ItemInfo(opt.PDUID.NULL, "", type=VTYPE.TITLE))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_DCHG_SOC1_272,
                     u"Discharge Limited SOC 1",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_DCHG_SOC2_275,
                     u"Discharge Limited SOC 2",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_DCHG_SOC3_278,
                     u"Discharge Limited SOC 3",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_DCHG_SOC4_281,
                     u"Discharge Limited SOC 4",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_DCHG_SOC5_284,
                     u"Discharge Limited SOC 5",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_DCHG_SOC6_287,
                     u"Discharge Limited SOC 6",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_DCHG_SOC7_290,
                     u"Discharge Limited SOC 7",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_DCHG_SOC8_293,
                     u"Discharge Limited SOC 8",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_DCHG_SOC9_296,
                     u"Discharge Limited SOC 9",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        items.append(
            ItemInfo(opt.PDUID.PARM_OT_DCHG_SOC10_299,
                     u"Discharge Limited SOC 10",
                     type=VTYPE.RANGE,
                     unit=UNIT_PERCENT,
                     enabled=True,
                     min_val=0,
                     max_val=100))
        return items

    @property
    def is_at_step_last(self):
        return self.pdu_get(
            PDUID.REAL_BASE_FAULT_AUTO_TEST_STEP_1310) == self._at_step_dic[
                max(self._at_step_dic)]

    @property
    def is_at_status_ok(self):
        return self.pdu_get(
            PDUID.REAL_BASE_FAULT_AUTO_TEST_STATUS_1309) == ops.AT_STATUS_OK

    @property
    def is_at_status_fail(self):
        return self.pdu_get(
            PDUID.REAL_BASE_FAULT_AUTO_TEST_STATUS_1309) == ops.AT_STATUS_FAIL

    @property
    def is_at_status_running(self):
        return self.pdu_get(PDUID.REAL_BASE_FAULT_AUTO_TEST_STATUS_1309
                            ) == ops.AT_STATUS_RUNNING

    @property
    def _is_at_freq(self):
        value = self.pdu_get(PDUID.REAL_BASE_FAULT_AUTO_TEST_STEP_1310)
        if value != None and 'Frequency' in value:
            return True
        else:
            return False

    def _get_indu_pf_set(self, value):
        val = self.pdu_get(PDUID.PARM_THR_PF_1004) / 10000 - 1.0
        return val

    def _get_cap_pf_set(self, value):
        val = 1.0 - (self.pdu_get(PDUID.PARM_THR_PF_1004)) / 10000
        return val

    def _get_fw_version(self, value):
        ver = self.pdu_get(PDUID.REAL_BASE_FAULT_ARM_FW_VER_1320_1324)
        if ver != None:
            return '{}'.format(ver[4:])
        
    def _get_arm_fw_version2(self):
        if self.pdu_set(PDUID.POLL_REAL_1300_1359):
            ver = self.pdu_get(PDUID.REAL_BASE_ARM_FW_VER_1333_1336)
            if ver != None:
                return ver
        
    def _get_ac_dsp_fw_version2(self):
        if self.pdu_set(PDUID.POLL_REAL_1300_1359):
            ver = self.pdu_get(PDUID.REAL_BASE_ARM_FW_VER_1337_1340)
            if ver != None:
                return ver
        
    def _get_dc_dsp_fw_version2(self):
        if self.pdu_set(PDUID.POLL_REAL_1300_1359):
            ver = self.pdu_get(PDUID.REAL_BASE_ARM_FW_VER_1341_1344)
            if ver != None:
                return ver
            

    def _get_decimals_dic(self):
        dic = super()._get_decimals_dic()
        dic.update({
            PDUID.PARM_THR_GRID_VOL_LOW_LIMIT1_1018: 1,
            PDUID.PARM_THR_GRID_VOL_HIGH_LIMIT1_1019: 1,
            PDUID.PARM_THR_GRID_FREQ_LOW_LIMIT1_1020: 2,
            PDUID.PARM_THR_GRID_FREQ_HIGH_LIMIT1_1021: 2,
            PDUID.PARM_THR_GRID_VOL_LOW_LIMIT2_1022: 1,
            PDUID.PARM_THR_GRID_VOL_HIGH_LIMIT2_1023: 1,
            PDUID.PARM_THR_GRID_FREQ_LOW_LIMIT2_1024: 2,
            PDUID.PARM_THR_GRID_FREQ_HIGH_LIMIT2_1025: 2,
            PDUID.PARM_THR_GRID_VOL_LOW_LIMIT3_1026: 1,
            PDUID.PARM_THR_GRID_VOL_HIGH_LIMIT3_1027: 1,
            PDUID.PARM_THR_GRID_FREQ_LOW_LIMIT3_1028: 2,
            PDUID.PARM_THR_GRID_FREQ_HIGH_LIMIT3_1029: 2,
            PDUID.PARM_THR_GRID_LOW_VOL_LIMIT_GRID_CONNECT_1030: 1,
            PDUID.PARM_THR_GRID_HIGH_VOL_LIMIT_GRID_CONNECT_1031: 1,
            PDUID.PARM_THR_GRID_LOW_FREQ_LIMIT_GRID_CONNECT_1032: 2,
            PDUID.PARM_THR_GRID_HIGH_FREQ_LIMIT_GRID_CONNECT_1033: 2,
            PDUID.PARM_THR_VOL_PROTECT_10_MIN_1042: 1,
            PDUID.PARM_THR_OVER_FREQ_DERAT_START_POINT_1045: 2,
            PDUID.PARM_THR_PF_LOCK_IN_VOL_1049: 1,
            PDUID.PARM_THR_PF_LOCK_OUT_VOL_1050: 1,
            PDUID.PARM_THR_BACK_FLOW_POWER_RATE_1063: 1,
            PDUID.PARM_THR_UNDER_FREQ_DERAT_START_POINT_1064: 2,
            PDUID.PARM_THR_UNDER_FREQ_DERAT_END_POINT_1065: 2,
            PDUID.PARM_THR_OVER_FREQ_DERAT_END_POINT_1066: 2,
            PDUID.PARM_THR_EN50549_ZERO_CURR_STATIC_LOW_VOL_1071: 1,
            PDUID.PARM_THR_EN50549_ZERO_CURR_STATIC_HIGH_VOL_1072: 1,
            PDUID.PARM_THR_POWER_ON_FREQ_RECOVER_POINT_1073: 2,
            PDUID.PARM_THR_UNDER_FREQ_DERAT_STOP_POINT_1074: 2,
            PDUID.PARM_THR_BAT_LV_1089: 1,
            PDUID.PARM_THR_BAT_CV_1090: 1,
            PDUID.PARM_THR_GRID_HV_DERAT_START_POINT_1127: 1,
            PDUID.PARM_THR_GRID_HV_DERAT_END_POINT_1128: 1,
            PDUID.PARM_THR_ADJ_PV1_VOL_4500: 1,
            PDUID.PARM_THR_ADJ_PV2_VOL_4501: 1,
            PDUID.PARM_THR_ADJ_PV1_CURR_4502: 2,
            PDUID.PARM_THR_ADJ_PV2_CURR_4503: 2,
            PDUID.PARM_THR_ADJ_BUS_VOL_4524: 1,
            PDUID.PARM_THR_ADJ_BAT_VOL_4533: 1,
            PDUID.PARM_THR_ADJ_BAT_CURR_4540: 2,
            PDUID.PARM_THR_ADJ_INV_CURR_R_4541: 2,
            PDUID.PARM_THR_ADJ_INV_CURR_S_4542: 2,
            PDUID.PARM_THR_ADJ_INV_CURR_T_4543: 2,
            PDUID.REAL_BASE_PV1_VOL_1001: 1,
            PDUID.REAL_BASE_PV2_VOL_1002: 1,
            PDUID.REAL_BASE_PV1_CURR_1009: 1,
            PDUID.REAL_BASE_PV2_CURR_1010: 1,
            PDUID.REAL_BASE_PV1_POWER_1017_1018: 1,
            PDUID.REAL_BASE_PV2_POWER_1019_1020: 1,
            PDUID.REAL_BASE_PV_POWER_1033_1034: 1,
            PDUID.REAL_BASE_GRID_R_LINE_VOL_1061: 1,
            PDUID.REAL_BASE_GRID_S_LINE_VOL_1062: 1,
            PDUID.REAL_BASE_GRID_T_LINE_VOL_1063: 1,
            PDUID.REAL_BASE_GRID_R_OP_CURR_1064: 1,
            PDUID.REAL_BASE_GRID_S_OP_CURR_1065: 1,
            PDUID.REAL_BASE_GRID_T_OP_CURR_1066: 1,
            PDUID.REAL_BASE_GRID_FREQ_1067: 2,
            PDUID.PARM_THR_OVER_FREQ_DERAT_STOP_POINT_1069: 2,
            PDUID.REAL_BASE_GRID_OP_POWER_1069_1070: 1,
            PDUID.REAL_BASE_GRID_OP_POWER_1071_1072: 1,
            PDUID.REAL_BASE_GRID_POWER_VA_1073_1074: 1,
            PDUID.REAL_BASE_GRID_MC_POWER_W_1079_1080: 1,
            PDUID.REAL_BASE_GRID_MC_POWER_W_1081_1082: 1,
            PDUID.REAL_BASE_GRID_ALL_LOAD_POWER_W_1089_1090: 1,
            PDUID.REAL_BASE_DCBUS_VOLT_P_1101: 1,
            PDUID.REAL_BASE_DCBUS_VOLT_N_1102: 1,
            PDUID.REAL_BASE_BAT_Internal_Temp_1127: 1,
            PDUID.REAL_BASE_BAT_INV_TEMP_1128: 1,
            PDUID.REAL_BASE_BAT_BOOST_TEMP_1129: 1,
            PDUID.REAL_BASE_BAT_BUCK_BOOST_TEMP_1130: 1,
            PDUID.REAL_BASE_BAT_VOL_1131: 1,
            PDUID.REAL_BASE_BAT_DSP_BAT_SAMPLE_VOL_1133: 1,
            PDUID.REAL_BASE_BAT_DC_DSP_BUS_VOL_1134: 1,
            PDUID.REAL_BASE_BAT_INV_DSP_BUS_VOL_1135: 1,
            PDUID.REAL_BASE_BAT_BULK_BOOST_DCHG_W_1136_1137: 1,
            PDUID.REAL_BASE_BAT_BULK_BOOST_CHG_W_1138_1139: 1,
            PDUID.REAL_BASE_BAT_BULK_BOOST_CURRENT_1140: 2,
            PDUID.REAL_BASE_EPS_OFF_GRID_NORMAL_FREQ_1180: 2,
            PDUID.REAL_BASE_EPS_R_OFF_GRID_VOL_RMS_1181: 1,
            PDUID.REAL_BASE_EPS_S_OFF_GRID_VOL_RMS_1182: 1,
            PDUID.REAL_BASE_EPS_T_OFF_GRID_VOL_RMS_1183: 1,
            PDUID.REAL_BASE_EPS_R_OFF_GRID_CURR_RMS_1184: 1,
            PDUID.REAL_BASE_EPS_S_OFF_GRID_CURR_RMS_1185: 1,
            PDUID.REAL_BASE_EPS_T_OFF_GRID_CURR_RMS_1186: 1,
            PDUID.REAL_BASE_EPS_R_OFF_GRID_VA_1187_1188: 1,
            PDUID.REAL_BASE_EPS_S_OFF_GRID_VA_1189_1190: 1,
            PDUID.REAL_BASE_EPS_T_OFF_GRID_VA_1191_1192: 1,
            PDUID.REAL_BASE_POW_TO_GRID_REACTIVE_1240_1241: 1,
            PDUID.REAL_BASE_POW_METER2_ACTIVE_POWER_1244_1245: 1,
            PDUID.REAL_BASE_POW_SYS_POWER_1246_1247: 1,
            PDUID.REAL_BASE_POW_SELF_POWER_1248_1249: 1,
            PDUID.REAL_BASE_ENERGY_TODAY_1360_1361: 1,
            PDUID.REAL_BASE_ENERGY_TTL_1362_1363: 1,
            PDUID.REAL_BASE_ENERGY_TIME_TTL_1364_1365: 1,
            PDUID.REAL_BASE_ENERGY_PV1_TODAY_1366_1367: 1,
            PDUID.REAL_BASE_ENERGY_PV1_TTL_1368_1369: 1,
            PDUID.REAL_BASE_ENERGY_PV2_TODAY_1370_1371: 1,
            PDUID.REAL_BASE_ENERGY_PV2_TTL_1372_1373: 1,
            PDUID.REAL_BASE_ENERGY_PV_TTL_1374_1375: 1,
            PDUID.REAL_BASE_ENERGY_AC_CHG_TODAY_1376_1377: 1,
            PDUID.REAL_BASE_ENERGY_AC_CHG_TTL_1378_1379: 1,
            PDUID.REAL_BASE_ENERGY_USER_TODAY_1380_1381: 1,
            PDUID.REAL_BASE_ENERGY_USER_TTL_1382_1383: 1,
            PDUID.REAL_BASE_ENERGY_GRID_TODAY_1384_1385: 1,
            PDUID.REAL_BASE_ENERGY_GRID_TTL_1386_1387: 1,
            PDUID.REAL_BASE_ENERGY_DCHG1_TODAY_1388_1389: 1,
            PDUID.REAL_BASE_ENERGY_DCHG1_TTL_1390_1391: 1,
            PDUID.REAL_BASE_ENERGY_CHG1_TODAY_1392_1393: 1,
            PDUID.REAL_BASE_ENERGY_CHG1_TTL_1394_1395: 1,
            PDUID.REAL_BASE_ENERGY_LOCAL_LOAD_TODAY_1396_1397: 1,
            PDUID.REAL_BASE_ENERGY_LOCAL_LOAD_TTL_1398_1399: 1,
            PDUID.REAL_BASE_ENERGY_TO_GRID_TODAY_1400_1401: 1,
            PDUID.REAL_BASE_ENERGY_TO_GRID_TTL_1402_1403: 1,
            PDUID.REAL_BASE_ENERGY_SYS_TODAY_1404_1405: 1,
            PDUID.REAL_BASE_ENERGY_SYS_TTL_1406_1407: 1,
            PDUID.REAL_BASE_ENERGY_SELF_TODAY_1408_1409: 1,
            PDUID.REAL_BASE_ENERGY_SELF_TTL_1410_1411: 1,
            PDUID.REAL_BASE_ENERGY_PV_TODAY_1412_1413: 1,
            PDUID.REAL_BASE_ENERGY_METER3_TODAY_1414_1415: 1,
            PDUID.REAL_BASE_ENERGY_METER3_TOTAL_1416_1417: 1,
            opt.PDUID.REAL_METER_L1_CURR_63: 1,
            opt.PDUID.REAL_METER_L2_CURR_64: 1,
            opt.PDUID.REAL_METER_L3_CURR_65: 1,
        })
        return dic

    def _get_translate_dic(self):
        dic = super()._get_translate_dic()
        dic.update({
            PDUID.REAL_BASE_SYS_MODE_1075: {
                0: u"Offline",
                1: u"Grid Tied"
            },
            PDUID.REAL_BASE_INVERTER_STATUS_1076: {
                0: u"Waiting",
                1: u"Normal",
                2: u"Warning",
                3: u"Fault",
                4: u"Flash(FW Update)",
                5: u"Bypass"
            },
            PDUID.REAL_BASE_PARA_OUTPUT_MODE_1097: {
                0: u"New",
                1: u"Slave",
                2: u"Master"
            },
            PDUID.REAL_BASE_BAT_PRI_1120: {
                0: u"Load Frist",
                1: u"Bat Frist",
                2: u"Grid Frist"
            },
            PDUID.REAL_BASE_BAT_TYPE_1121: {
                0: u"Lead-acid",
                1: u"Lithium"
            },
            PDUID.REAL_BASE_DC_DC_STATUS_1124: {
                0: u"Waiting",
                1: u"Normal",
                2: u"Warning",
                3: u"Fault",
                4: u"Flash(FW Update)",
                5: u"Bypass"
            },
            # PDUID.REAL_BASE_FAULT_AUTO_TEST_PROCESS_1308: {
            #     0: u"Stop",
            #     1: u"Wating",
            #     2: u"Testing"
            # },
            PDUID.REAL_BASE_FAULT_AUTO_TEST_STEP_1310: self._at_step_dic,
            PDUID.REAL_BASE_FAULT_AUTO_TEST_STATUS_1309: {
                0: u"Waiting",
                1: ops.AT_STATUS_RUNNING,
                2: ops.AT_STATUS_OK,
                3: u"Stop",
                4: ops.AT_STATUS_FAIL,
                5: u"All OK"
            },
        })
        return dic

    def _get_bidic(self):
        dic = super()._get_bidic()
        dic.pop(opt.PDUID.PARM_OT_RESET_SETTINGS_163)
        bool_common = bidict({0: False, 1: True})
        bool_common_reverse = bidict({0: True, 1: False})
        dic.update({
            # PDUID.PARM_THR_CMD_SAVE_1001:
            # bool_common,
            PDUID.PARM_THR_FLASH_START_1014:
            bidict({
                0x01: 0,
                0x10: 1
            }),
            PDUID.PARM_THR_ERASH_FLASH_1015:
            bool_common,
            PDUID.PARM_THR_EN_METER_FAIL_1017:
            bool_common,
            PDUID.PARM_THR_PF_MODEL_1043:
            bidict({
                0: 0,
                1: 1,
                2: 2,
                3: 3,
                4: 4,
                5: 5,
                6: 6,
                7: 7,
                8: 8,
                9: 9
            }),
            PDUID.PARM_THR_EN_BACK_FLOW_ANTI_1062:
            bool_common,
            PDUID.PARM_THR_EN_VPP_PROTOCOL_1068:
            bool_common,
            PDUID.PARM_THR_GENERATOR_MODE_1082:
            bidict({
                1: 0,
                2: 1
            }),
            PDUID.PARM_THR_EN_DRMS_1093:
            bool_common,
            PDUID.PARM_THR_CT_MODE_1094:
            bidict({
                0x13: 0,
            }),
            PDUID.PARM_THR_AGING_TEST_CMD_1098:
            bool_common,
            PDUID.PARM_THR_EN_BYPASS_MODE_1100:
            bool_common_reverse,
            PDUID.PARM_THR_EN_N_PE_1101:
            bool_common,
            PDUID.PARM_EXPORT_LIMIT_SWITCH_1103:
            bool_common,
            PDUID.PARM_THR_EN_THREE_P_FLOW_ANTI_1104:
            bool_common,
            PDUID.PARM_THR_EN_OFF_GRID_1105:
            bool_common,
            PDUID.PARM_THR_EN_AC_CHG_1112:
            bool_common,
            PDUID.PARM_THR_REACT_POWER_COM_EN_1117:
            bool_common,
            PDUID.PARM_THR_FORCE_DCHG_EN_1122:
            bool_common,
            PDUID.PARM_THR_FORCE_CHG_EN_1123:
            bool_common,
            PDUID.PARM_THR_LORA_SETTING_1125:
            bool_common_reverse,
            PDUID.PARM_THR_IMPORT_CURR_LIMIT_EN_1131:
            bool_common,
        })
        return dic

    def _get_bit_dic(self, id: PDUID, bit: int):
        return {
            "get":
            lambda value: trans.get_bit(self.pdu_get(id), bit) == 1,
            "set":
            lambda value: trans.set_bit(self.pdu_get(id), bit)
            if value else trans.clear_bit(self.pdu_get(id), bit)
        }
    
    def _get_parallel_outputmode_id(self, value):
        parallel_outputmode = self.pdu_get(PDUID.REAL_BASE_PARA_ID_HIGH_1098)
        parallel_id = str(self.pdu_get(PDUID.REAL_BASE_PARA_ID_LOW_1098)+1)
        if parallel_outputmode == 1:
            return 'Slave %s'%(parallel_id.zfill(2))
        elif parallel_outputmode == 2:
            return 'Master %s'%(parallel_id.zfill(2))
        else:
            return 'New %s'%(parallel_id.zfill(2))

    @property
    def _get_1_732_dic(self):
        return {
            "get": lambda value: value / 10 / 1.732,
            "set": lambda value: int(value * 1.732 * 10)
        }

    def _get_special_dic(self):
        dic = super()._get_special_dic()
        at_dic = {"get": self._get_at_value}
        s0_02_dic = {
            "get": lambda value: value * 0.02,
            "set": lambda value: int(value / 0.02)
        }
        dic.update({
            opt.PDUID.PARM_OT_RESET_SETTINGS_163: {
                "get": lambda value: 100,
                "set": lambda value: 100
            },
            PDUID.PARM_THR_EN_SYSTEM_1000_0:
            self._get_bit_dic(PDUID.PARM_THR_EN_SYSTEM_1000, 0),
            PDUID.PARM_THR_EN_SYSTEM_1000_1:
            self._get_bit_dic(PDUID.PARM_THR_EN_SYSTEM_1000, 1),
            PDUID.PARM_THR_EN_SYSTEM_1000_2:
            self._get_bit_dic(PDUID.PARM_THR_EN_SYSTEM_1000, 2),
            PDUID.PARM_THR_EN_SYSTEM_1000_3:
            self._get_bit_dic(PDUID.PARM_THR_EN_SYSTEM_1000, 3),
            PDUID.PARM_THR_EN_SYSTEM_1000_4:
            self._get_bit_dic(PDUID.PARM_THR_EN_SYSTEM_1000, 4),
            PDUID.PARM_THR_EN_SYSTEM_1000_5:
            self._get_bit_dic(PDUID.PARM_THR_EN_SYSTEM_1000, 5),
            PDUID.PARM_THR_EN_SYSTEM_1000_6:
            self._get_bit_dic(PDUID.PARM_THR_EN_SYSTEM_1000, 6),
            PDUID.PARM_THR_EN_SYSTEM_1000_7:
            self._get_bit_dic(PDUID.PARM_THR_EN_SYSTEM_1000, 7),
            PDUID.PARM_THR_EN_SYSTEM_1000_8:
            self._get_bit_dic(PDUID.PARM_THR_EN_SYSTEM_1000, 8),
            PDUID.PARM_THR_EN_SYSTEM_1000_9:
            self._get_bit_dic(PDUID.PARM_THR_EN_SYSTEM_1000, 9),
            PDUID.PARM_THR_EN_SYSTEM_1000_10:
            self._get_bit_dic(PDUID.PARM_THR_EN_SYSTEM_1000, 10),
            PDUID.PARM_THR_EN_SYSTEM_1000_11:
            self._get_bit_dic(PDUID.PARM_THR_EN_SYSTEM_1000, 11),
            PDUID.PARM_THR_EN_SYSTEM_1000_12:
            self._get_bit_dic(PDUID.PARM_THR_EN_SYSTEM_1000, 12),
            PDUID.PARM_THR_EN_SYSTEM_1000_13:
            self._get_bit_dic(PDUID.PARM_THR_EN_SYSTEM_1000, 13),
            PDUID.PARM_THR_EN_SYSTEM_1000_14:
            self._get_bit_dic(PDUID.PARM_THR_EN_SYSTEM_1000, 14),
            PDUID.PARM_THR_EN_SYSTEM_1000_15:
            self._get_bit_dic(PDUID.PARM_THR_EN_SYSTEM_1000, 15),
            PDUID.VIRTUAL_INDU_PERCENT: {
                "get": self.pdu_get(PDUID.PARM_THR_REACT_RATE_ORDER_1003),
                "set": lambda value: (value, 4)
            },
            PDUID.VIRTUAL_CAP_PERCENT: {
                "get": self.pdu_get(PDUID.PARM_THR_REACT_RATE_ORDER_1003),
                "set": lambda value: (value, 5)
            },
            PDUID.PARM_THR_INV_MODULE_1012_1013:
            self._special_module_dic,
            PDUID.PARM_THR_INV_MODULE_HIGH_1012_12_15_A: {
                "get":
                lambda value: self.MODEL_DIC.get(
                    trans.get_bits(
                        self.pdu_get(PDUID.PARM_THR_INV_MODULE_HIGH_1012), 12,
                        4))
            },
            PDUID.PARM_THR_INV_MODULE_LOW_1013_0_7_S: {
                "get":
                lambda value: self.CERTIFICATE_DIC.get(
                    trans.get_bits(
                        self.pdu_get(PDUID.PARM_THR_INV_MODULE_LOW_1013), 0, 8)
                )
            },
            PDUID.PARM_THR_INV_MODULE_HIGH_1012_12_15_A_FOR_SET: {
                "get":
                lambda value:
                {j: i
                 for i, j in enumerate(self.MODEL_DIC.keys())}.get(
                     trans.get_bits(
                         self.pdu_get(PDUID.PARM_THR_INV_MODULE_HIGH_1012), 12,
                         4)),
                "set":
                lambda value: trans.set_bits(
                    trans.set_bits(
                        self.pdu_get(PDUID.PARM_THR_INV_MODULE_HIGH_1012), 12,
                        4, {i: j
                            for i, j in enumerate(self.MODEL_DIC.keys())}.
                        get(value)), 4, 4, {
                            i: j
                            for i, j in enumerate(self.BAT_POWER_DIC.keys())
                        }.get(value))
            },
            PDUID.PARM_THR_INV_MODULE_LOW_1013_0_7_S_FOR_SET: {
                "get":
                lambda value:
                {j: i
                 for i, j in enumerate(self.CERTIFICATE_DIC.keys())}.get(
                     trans.get_bits(
                         self.pdu_get(PDUID.PARM_THR_INV_MODULE_LOW_1013), 0, 8
                     )),
                "set":
                lambda value: trans.set_bits(
                    self.pdu_get(PDUID.PARM_THR_INV_MODULE_LOW_1013), 0, 8, {
                        i: j
                        for i, j in enumerate(self.CERTIFICATE_DIC.keys())
                    }.get(value))
            },
            PDUID.PARM_THR_INV_MODULE_1132_1133:
            self._special_module_dic,
            PDUID.PARM_THR_INV_MODULE_LOW_1133_FOR_SET: {
                "get":
                lambda value:
                {j: i
                 for i, j in enumerate(self.MODEL_1133_DIC.keys())}.get(
                         self.pdu_get(PDUID.PARM_THR_INV_MODULE_LOW_1133)),
                "set":
                lambda value: 
                {i: j
                for i, j in enumerate(self.MODEL_1133_DIC.keys())}.get(value)
            },
            PDUID.PARM_THR_INV_MODULE_HIGH_1132_FOR_SET: {
                "get":
                lambda value:
                {j: i
                 for i, j in enumerate(self.CERTIFICATE_DIC.keys())}.get(
                         self.pdu_get(PDUID.PARM_THR_INV_MODULE_HIGH_1132)),
                "set":
                lambda value:
                {
                i: j
                for i, j in enumerate(self.CERTIFICATE_DIC.keys())
                    }.get(value)
            },
            PDUID.PARM_THR_GRID_VOL_LOW_LIMIT_TIME1_1034:
            s0_02_dic,
            PDUID.PARM_THR_GRID_VOL_HIGH_LIMIT_TIME1_1035:
            s0_02_dic,
            PDUID.PARM_THR_GRID_VOL_LOW_LIMIT_TIME2_1036:
            s0_02_dic,
            PDUID.PARM_THR_GRID_VOL_HIGH_LIMIT_TIME2_1037:
            s0_02_dic,
            PDUID.PARM_THR_GRID_FREQ_LOW_LIMIT_TIME1_1038:
            s0_02_dic,
            PDUID.PARM_THR_GRID_FREQ_HIGH_LIMIT_TIME1_1039:
            s0_02_dic,
            PDUID.PARM_THR_GRID_FREQ_LOW_LIMIT_TIME2_1040:
            s0_02_dic,
            PDUID.PARM_THR_GRID_FREQ_HIGH_LIMIT_TIME2_1041:
            s0_02_dic,
            PDUID.PARM_THR_OVER_FREQ_DELAY_TIME_1053:
            s0_02_dic,
            PDUID.PARM_THR_UNDER_FREQ_DERAT_DELAY_1067:
            s0_02_dic,
            PDUID.PARM_THR_OVER_FREQ_DERAT_RECOVER_DELAY_TIME_1070:
            s0_02_dic,
            PDUID.PARM_THR_UNDER_FREQ_DERAT_RECOVER_DELAY_1075:
            s0_02_dic,
            PDUID.PARM_THR_AC_HIGH_ACT_POWER_DERAT_DELAY_1079:
            s0_02_dic,
            PDUID.REAL_BASE_PARA_ID_1098: {
                "get": self._get_parallel_outputmode_id
            },
            PDUID.PARM_THR_INV_MODULE_1012_1013:
            self._special_module_dic,
            PDUID.PARM_THR_INV_MODULE_1132_1133:
            self._special_module_dic,
            PDUID.PARM_THR_CHG_START_TIME0_1113:
            self._special_hh_mm_dic,
            PDUID.PARM_THR_CHG_END_TIME0_1114:
            self._special_hh_mm_dic,
            PDUID.PARM_THR_CHG_START_TIME1_1115:
            self._special_hh_mm_dic,
            PDUID.PARM_THR_CHG_END_TIME1_1116:
            self._special_hh_mm_dic,
            PDUID.PARM_THR_DCHG_START_TIME0_1118:
            self._special_hh_mm_dic,
            PDUID.PARM_THR_DCHG_END_TIME0_1119:
            self._special_hh_mm_dic,
            PDUID.PARM_THR_DCHG_START_TIME1_1120:
            self._special_hh_mm_dic,
            PDUID.PARM_THR_DCHG_END_TIME1_1121:
            self._special_hh_mm_dic,
            PDUID.REAL_BASE_FAULT_AUTO_TEST_DEF_VF_1311:
            at_dic,
            PDUID.REAL_BASE_FAULT_AUTO_TEST_VF_NOW_1313:
            at_dic,
            PDUID.REAL_BASE_FAULT_AUTO_TEST_VF_VAL_1314:
            at_dic,
            PDUID.REAL_BASE_FAULT_AUTO_TEST_FAULT_VAL_1315: {
                "get":
                lambda value: DEF_VAL_TEXT
                if self.is_at_status_running else self._get_at_value(value)
            },
            PDUID.REAL_BASE_FAULT_AUTO_TEST_BREAK_TIME_1316: {
                "get":
                lambda value: DEF_VAL_TEXT
                if self.is_at_status_running else value
            },
            # PDUID.REAL_BASE_ARM_FW_VER_1333_1336: {
            #     "get": self._get_arm_fw_version2
            # },
            # PDUID.REAL_BASE_ARM_FW_VER_1337_1340: {
            #     "get": self._get_ac_dsp_fw_version2
            # },
            # PDUID.REAL_BASE_ARM_FW_VER_1341_1344: {
            #     "get": self._get_dc_dsp_fw_version2
            # },
            PDUID.PARM_THR_ADJ_GRID_VOL_RS_4513:
            self._get_1_732_dic,
            PDUID.PARM_THR_ADJ_GRID_VOL_ST_4514:
            self._get_1_732_dic,
            PDUID.PARM_THR_ADJ_GRID_VOL_TR_4515:
            self._get_1_732_dic,
        })
        return dic

    def _get_mutiple_cmd_dic(self):
        dic = super()._get_mutiple_cmd_dic()
        dic.update({
            PDUID.PARM_THR_INV_MODULE_1012_1013:
            (PDUID.PARM_THR_INV_MODULE_HIGH_1012,
             PDUID.PARM_THR_INV_MODULE_LOW_1013),
            PDUID.PARM_THR_INV_MODULE_1132_1133:
            (PDUID.PARM_THR_INV_MODULE_HIGH_1132,
             PDUID.PARM_THR_INV_MODULE_LOW_1133),
            PDUID.PARM_THR_ADJ_INV_W_4508_4509:
            (PDUID.PARM_THR_ADJ_INV_W_HIGH_4508,
             PDUID.PARM_THR_ADJ_INV_W_LOW_4509),
            PDUID.VIRTUAL_INDU_PERCENT: (PDUID.PARM_THR_REACT_RATE_ORDER_1003,
                                         PDUID.PARM_THR_PF_MODEL_1043),
            PDUID.VIRTUAL_CAP_PERCENT: (PDUID.PARM_THR_REACT_RATE_ORDER_1003,
                                        PDUID.PARM_THR_PF_MODEL_1043),
            opt.PDUID.VIRTUAL_INDU_PF_SET:
            (PDUID.PARM_THR_PF_1004, PDUID.PARM_THR_PF_MODEL_1043),
            opt.PDUID.VIRTUAL_CAP_PF_SET:
            (PDUID.PARM_THR_PF_1004, PDUID.PARM_THR_PF_MODEL_1043)
        })
        return dic
