from protocol import aprotocol
from util import crc
from bean.cmddefine import CmdType, Cmd
import struct
from enum import Enum, auto
import logging
import re
from handler import confighandler as cfg

FUN_CODE_UNKNOWN = 0x00
FUN_CODE_READ_HOLDING = 0x03
FUN_CODE_READ_INPUT = 0x04
FUN_CODE_WRITE_SINGLE = 0x06
FUN_CODE_WRITE_MULTIPLE = 0x10
FUN_CODE_READ_PRODUCT = 0x16
FUN_CODE_UPDATE_DSP = 0x24
FUN_CODE_UPDATE_ARM = 0x26

LEN_SN = 10
LEN_SN_14 = 14
LEN_ERROR_RESPONSE = 5
LEN_CHIP_VER = 8


class PDUID(Enum):
    PARM_TEST = auto()
    POLL_PARM_0_59 = auto()
    POLL_PARM_60_119 = auto()
    POLL_PARM_120_179 = auto()
    POLL_PARM_180_239 = auto()
    POLL_PARM_240_299 = auto()
    POLL_PARM_300_359 = auto()
    POLL_PARM_4097_4139 = auto()
    POLL_PARM_4140_4146 = auto()
    POLL_PARM_4380_4385 = auto()

    POLL_REAL_0_59 = auto()
    POLL_REAL_BMS_60_119 = auto()
    POLL_REAL_120_179 = auto()
    POLL_REAL_180_239 = auto()
    POLL_REAL_240_299 = auto()

    POLL_PRODUCT_METER_60_119 = auto()
    POLL_REAL_METER_60_119 = auto()
    POLL_REAL_METER2_68 = auto()
    POLL_REAL_METER3_68 = auto()

    POLL_REAL_HBMS_CFG_60_119 = auto()
    POLL_REAL_HBMS_BAMS_60_119 = auto()
    POLL_REAL_HBMS_BCU_60_119 = auto()
    POLL_REAL_HBMS_BCU_120_179 = auto()
    POLL_REAL_HBMS_BMU_60_119 = auto()

    POLL_REAL_PARALLEL_INFO_60_119 = auto()

    POLL_REAL_BDC_INFO_240_299 = auto()
    POLL_REAL_BDC_INFO_300_359 = auto()

    POLL_REAL_LBMS_BCU_INFO_60_119 = auto()

    POLL_REAL_400_419 = auto()
    POLL_REAL_420_479 = auto()

    VIRTUAL_SYS_TIME = auto()
    VIRTUAL_FW_VER = auto()
    VIRTUAL_INDU_PF_SET = auto()
    VIRTUAL_CAP_PF_SET = auto()
    VIRTUAL_HBMS_BCU_SW_VER = auto()
    VIRTUAL_SN = auto()

    PARM_BASE_DTC_0 = auto()
    PARM_BASE_MODULE_1_2 = auto()
    PARM_BASE_MODULE_HIGH_1 = auto()
    PARM_BASE_MODULE_HIGH_1_GFCI = auto()
    PARM_BASE_MODULE_HIGH_1_DCI = auto()
    PARM_BASE_MODULE_LOW_2 = auto()
    PARM_BASE_MODULE_LOW_2_SAFETY = auto()
    PARM_BASE_MODULE_LOW_2_SAFETY_FOR_SET = auto()
    PARM_BASE_MODULE_LOW_2_CAPCITY = auto()
    PARM_BASE_MODULE_LOW_2_CAPCITY_FOR_SET = auto()
    PARM_BASE_IN_OUT_SPEC_3 = auto()
    PARM_BASE_LOAD_SPEC_4_5 = auto()
    PARM_BASE_EN_METER_7 = auto()
    PARM_BASE_BAT_SN_8_12 = auto()
    PARM_BASE_INV_SN_13_17 = auto()
    PARM_BASE_INV_SN_SUB_13 = auto()
    PARM_BASE_INV_SN_SUB_14 = auto()
    PARM_BASE_INV_SN_SUB_15 = auto()
    PARM_BASE_INV_SN_SUB_16 = auto()
    PARM_BASE_INV_SN_SUB_17 = auto()
    PARM_BASE_BMS_VER_18 = auto()
    PARM_BASE_DSP_VER_19 = auto()
    PARM_BASE_EN_BAT_CHG_LIMIT_20 = auto()
    PARM_BASE_ARM_VER_21 = auto()
    PARM_BASE_USB_TYPE_22 = auto()
    PARM_BASE_CHIP_SELECT_23 = auto()
    PARM_BASE_VAR_ADDR_24 = auto()
    PARM_BASE_VAR_VAL_25 = auto()
    PARM_BASE_EXPORT_LIMIT_26 = auto()
    PARM_BASE_BAT_MODE_27 = auto()
    PARM_BASE_FREQ_MODE_28 = auto()
    PARM_BASE_BAT_CALI_STAGE_29 = auto()
    PARM_HMI_COM_ADDR_30 = auto()
    PARM_HMI_LANGUAGE_31 = auto()
    PARM_HMI_LCD_CONTRAST_32 = auto()
    PARM_HMI_USER_TYPE_33 = auto()
    PARM_HMI_MODBUS_VER_34 = auto()
    PARM_HMI_SYS_TIME_35_40 = auto()
    PARM_HMI_SYS_TIME_SUB_Y_35 = auto()
    PARM_HMI_SYS_TIME_SUB_M_36 = auto()
    PARM_HMI_SYS_TIME_SUB_D_37 = auto()
    PARM_HMI_SYS_TIME_SUB_H_38 = auto()
    PARM_HMI_SYS_TIME_SUB_MIN_39 = auto()
    PARM_HMI_SYS_TIME_SUB_S_40 = auto()
    # for sync pc time to inverter
    PARM_HMI_DRM_EN_41 = auto()
    PARM_HMI_CT_ADJUST_42 = auto()
    PARM_HMI_ADJ_METER_FINISH_43 = auto()
    PARM_HMI_DCHG2_START_TIME_44 = auto()
    PARM_HMI_DCHG2_END_TIME_45 = auto()
    PARM_HMI_BMS_FW_VER_46 = auto()
    PARM_HMI_METER_TYPE_47 = auto()
    PARM_HMI_EM115_CT_DIR_48 = auto()
    PARM_HMI_EM418_DIR_49 = auto()
    PARM_RM_ACT_P_RATE_50 = auto()
    PARM_RM_REACT_P_RATE_51 = auto()
    PARM_RM_OP_PF_52 = auto()
    PARM_RM_ON_OFF_53 = auto()
    PARM_RM_BAT_TYPE_54 = auto()
    PARM_RM_BAT_CAP_55 = auto()
    PARM_RM_DCHG1_START_TIME_56 = auto()
    PARM_RM_DCHG1_END_TIME_57 = auto()
    PARM_RM_EN_AUTO_JUDGE_BAT_TYPE_58 = auto()
    PARM_RM_EN_BAT_DCHG_59 = auto()
    PARM_PT_PV_IP_START_VOL_60 = auto()
    PARM_PT_INV_COUNTDOWN_START_61 = auto()
    PARM_PT_RESTART_DELAY_62 = auto()
    PARM_PT_AC_VOL_LOW_63 = auto()
    PARM_PT_AC_VOL_HIGH_64 = auto()
    PARM_PT_AC_FREQ_LOW_65 = auto()
    PARM_PT_AC_FREQ_HIGH_66 = auto()
    PARM_PT_AC_VOL_LOW_TIME_67 = auto()
    PARM_PT_AC_VOL_HIGH_TIME_68 = auto()
    PARM_PT_AC_FREQ_LOW_TIME_69 = auto()
    PARM_PT_AC_FREQ_HIGH_TIME_70 = auto()
    PARM_PT_AC_VOL_LOW2_71 = auto()
    PARM_PT_AC_VOL_HIGH2_72 = auto()
    PARM_PT_AC_FREQ_LOW2_73 = auto()
    PARM_PT_AC_FREQ_HIGH2_74 = auto()
    PARM_PT_AC_VOL_LOW_TIME2_75 = auto()
    PARM_PT_AC_VOL_HIGH_TIME2_76 = auto()
    PARM_PT_AC_FREQ_LOW_TIME2_77 = auto()
    PARM_PT_AC_FREQ_HIGH_TIME2_78 = auto()
    PARM_PT_AC_VOL_LOW_CONNECT_79 = auto()
    PARM_PT_AC_VOL_HIGH_CONNECT_80 = auto()
    PARM_PT_AC_FREQ_LOW_CONNECT_81 = auto()
    PARM_PT_AC_FREQ_HIGH_CONNECT_82 = auto()
    PARM_PT_VOL_10MIN_83 = auto()
    PARM_PT_SW_VER_84_86 = auto()

    PARM_PT_AC_CHG1_START_94 = auto()
    PARM_PT_AC_CHG1_END_95 = auto()
    PARM_PT_EN_AC_CHG_96 = auto()
    PARM_PT_BAT_UNDER_VOL_97 = auto()
    PARM_PT_BAT_OVER_VOL_98 = auto()
    PARM_PT_BAT_CHARGE_LIMIT_POWER_99 = auto()
    PARM_PT_BAT_DISCHARGE_LIMIT_POWER_100 = auto()
    PARM_PT_IMPORT_CUR_LIMIT_101 = auto()
    PARM_PT_IMPORT_CUR_LIMIT_ENABLE_102 = auto()
    PARM_OT_LORA_SETTING_103 = auto()

    PARM_PT_BAT_LOW_FORCE_CHG_108 = auto()
    PARM_PT_BMS_TYPE_109 = auto()
    PARM_PT_BAT_RESERVE_110 = auto()
    PARM_PT_BAT_CHG_111 = auto()
    PARM_PT_BAT_DCHG_112 = auto()
    PARM_PT_EN_BUZZER_113 = auto()
    PARM_PT_DCHG_MINI_114 = auto()
    PARM_PT_EN_ISLAND_CHK_115 = auto()
    PARM_PT_BAT_CHG_UP_TO_116 = auto()

    PARM_SP_LOCAL_CMD_TEST_121 = auto()
    PARM_SP_PF_MODEL_122 = auto()
    PARM_SP_FREQ_LOAD_RATE_123 = auto()
    PARM_SP_EN_LOW_VOL_FAULT_124 = auto()
    PARM_SP_EN_FREQ_DERATIN_125 = auto()
    PARM_SP_EN_CEI_6KW_126 = auto()
    PARM_SP_EN_AUTO_TEST_127 = auto()
    PARM_SP_EN_SPI_128 = auto()
    PARM_SP_PF_CMD_STATE_129 = auto()
    PARM_SP_PF_L1_LOAD_PER_130 = auto()
    PARM_SP_PF_L1_PF_131 = auto()
    PARM_SP_PF_L2_LOAD_PER_132 = auto()
    PARM_SP_PF_L2_PF_133 = auto()
    PARM_SP_PF_L3_LOAD_PER_134 = auto()
    PARM_SP_PF_L3_PF_135 = auto()
    PARM_SP_PF_L4_LOAD_PER_136 = auto()
    PARM_SP_PF_L4_PF_137 = auto()
    PARM_SP_V1S_138 = auto()
    PARM_SP_V2S_139 = auto()
    PARM_SP_V1L_140 = auto()
    PARM_SP_V2L_141 = auto()
    PARM_SP_Q_LOCK_IN_POWER_142 = auto()
    PARM_SP_Q_LOCK_OUT_POWER_143 = auto()
    PARM_SP_LOCK_IN_AC_144 = auto()
    PARM_SP_LOCK_OUT_AC_145 = auto()

    PARM_OT_RESET_ENERGY_162 = auto()
    PARM_OT_RESET_SETTINGS_163 = auto()
    PARM_OT_UPDATE_FW_164 = auto()

    PARM_OT_PP_BALANCE_168 = auto()

    PARM_OT_EN_ACT_BAT_PV_AC_175 = auto()
    PARM_OT_DEBUG_INV_176 = auto()
    PARM_OT_EN_0_SWITCH_177 = auto()
    PARM_OT_EN_G100_EXPORT_178 = auto()
    PARM_OT_EN_BAT_CABLES_CHK_179 = auto()

    PARM_INV_SN_180_186 = auto()
    PARM_INV_SN_SUB_180 = auto()
    PARM_INV_SN_SUB_181 = auto()
    PARM_INV_SN_SUB_182 = auto()
    PARM_INV_SN_SUB_183 = auto()
    PARM_INV_SN_SUB_184 = auto()
    PARM_INV_SN_SUB_185 = auto()
    PARM_INV_SN_SUB_186 = auto()

    PARM_BAT_PARA_MODE_198 = auto()
    PARM_PARA_OUTPUT_MODE_199 = auto()

    PARM_RC_RESET_BMS_COMMAND_201 = auto()

    PARM_OT_CHG_SOC1_242 = auto()
    PARM_OT_CHG_TIME_START2_243 = auto()
    PARM_OT_CHG_TIME_END2_244 = auto()
    PARM_OT_CHG_SOC2_245 = auto()
    PARM_OT_CHG_TIME_START3_246 = auto()
    PARM_OT_CHG_TIME_END3_247 = auto()
    PARM_OT_CHG_SOC3_248 = auto()
    PARM_OT_CHG_TIME_START4_249 = auto()
    PARM_OT_CHG_TIME_END4_250 = auto()
    PARM_OT_CHG_SOC4_251 = auto()
    PARM_OT_CHG_TIME_START5_252 = auto()
    PARM_OT_CHG_TIME_END5_253 = auto()
    PARM_OT_CHG_SOC5_254 = auto()
    PARM_OT_CHG_TIME_START6_255 = auto()
    PARM_OT_CHG_TIME_END6_256 = auto()
    PARM_OT_CHG_SOC6_257 = auto()
    PARM_OT_CHG_TIME_START7_258 = auto()
    PARM_OT_CHG_TIME_END7_259 = auto()
    PARM_OT_CHG_SOC7_260 = auto()
    PARM_OT_CHG_TIME_START8_261 = auto()
    PARM_OT_CHG_TIME_END8_262 = auto()
    PARM_OT_CHG_SOC8_263 = auto()
    PARM_OT_CHG_TIME_START9_264 = auto()
    PARM_OT_CHG_TIME_END9_265 = auto()
    PARM_OT_CHG_SOC9_266 = auto()
    PARM_OT_CHG_TIME_START10_267 = auto()
    PARM_OT_CHG_TIME_END10_268 = auto()
    PARM_OT_CHG_SOC10_269 = auto()

    PARM_OT_DCHG_SOC1_272 = auto()

    PARM_OT_DCHG_SOC2_275 = auto()
    PARM_OT_DCHG_TIME_START3_276 = auto()
    PARM_OT_DCHG_TIME_END3_277 = auto()
    PARM_OT_DCHG_SOC3_278 = auto()
    PARM_OT_DCHG_TIME_START4_279 = auto()
    PARM_OT_DCHG_TIME_END4_280 = auto()
    PARM_OT_DCHG_SOC4_281 = auto()
    PARM_OT_DCHG_TIME_START5_282 = auto()
    PARM_OT_DCHG_TIME_END5_283 = auto()
    PARM_OT_DCHG_SOC5_284 = auto()
    PARM_OT_DCHG_TIME_START6_285 = auto()
    PARM_OT_DCHG_TIME_END6_286 = auto()
    PARM_OT_DCHG_SOC6_287 = auto()
    PARM_OT_DCHG_TIME_START7_288 = auto()
    PARM_OT_DCHG_TIME_END7_289 = auto()
    PARM_OT_DCHG_SOC7_290 = auto()
    PARM_OT_DCHG_TIME_START8_291 = auto()
    PARM_OT_DCHG_TIME_END8_292 = auto()
    PARM_OT_DCHG_SOC8_293 = auto()
    PARM_OT_DCHG_TIME_START9_294 = auto()
    PARM_OT_DCHG_TIME_END9_295 = auto()
    PARM_OT_DCHG_SOC9_296 = auto()
    PARM_OT_DCHG_TIME_START10_297 = auto()
    PARM_OT_DCHG_TIME_END10_298 = auto()
    PARM_OT_DCHG_SOC10_299 = auto()

    PARM_OT_OVER_FREQ_LOAD_DROP_DELAY_300 = auto()
    PARM_OT_QU_CURVE_DELAY_301 = auto()
    PARM_OT_RECONNECT_LOAD_SLOPE_302 = auto()
    PARM_OT_OVER_FREQ_LOAD_DROP_RE_DELAY_303 = auto()

    PARM_OT_PV_MODEL_SELECT_305 = auto()
    PARM_OT_GRID_CONNECT_LOAD_SLOPE_306 = auto()
    PARM_OT_OFF_GRID_RATED_VOL_307 = auto()
    PARM_OT_BAT_RATING_308 = auto()
    PARM_OT_BAT_CHG_CURR_GO_UP_309 = auto()
    PARM_OT_BAT_CHG_SOC_UPPER_310 = auto()
    PARM_OT_ENERGY_PRI_311 = auto()
    PARM_OT_UNDER_FREQ_LOAD_DROP_DELAY_312 = auto()
    PARM_OT_BAT_CHG_PER_313 = auto()
    PARM_OT_BAT_DCHG_PER_314 = auto()
    PARM_OT_AC_0_CURR_LOW_VOL_315 = auto()
    PARM_OT_AC_0_CURR_HIGH_VOL_316 = auto()
    PARM_OT_EN_EPS_317 = auto()

    PARM_OT_OVER_F_LOAD_DERATE_P_321 = auto()

    PARM_OT_UNDER_F_LOAD_DERATE_P_326 = auto()
    PARM_OT_UNDER_F_UNDER_RATE_E_E_327 = auto()
    PARM_OT_OVER_F_DERATE_STOP_P_328 = auto()

    PARM_RM_BMS_COM_MODE_340 = auto()

    PARM_GENERATOR_ENABLE_343 = auto()
    PARM_GENERATOR_START_SOC_344 = auto()
    PARM_GENERATOR_STOP_SOC_345 = auto()
    PARM_GENERATOR_CHARGE_POWER_346 = auto()

    VIRTUAL_CALIBRATION = auto()
    PARM_PVV_1_Adj_KEE_4097 = auto()
    PARM_PVV_2_Adj_KEE_4098 = auto()
    PARM_Bus_P_Adj_KEE_4099 = auto()
    PARM_GridV_R_Adj_KEE_4101 = auto()
    PARM_Set_Bat_ChgDischg_Energy_Total_H_4102 = auto()
    PARM_Set_Bat_ChgDischg_Energy_Total_L_4103 = auto()
    PARM_PV1_Curr_Adj_KEE_4104 = auto()
    PARM_PV2_Curr_Adj_KEE_4105 = auto()
    PARM_RCurr_Adj_KEE_4106 = auto()
    PARM_PV_total_set_H_4107 = auto()
    PARM_PV_total_set_L_4108 = auto()
    PARM_Bat_discharge_energy_total_H_4109 = auto()
    PARM_Bat_discharge_energy_total_L_4110 = auto()
    PARM_Bat_charge_energy_total_H_4111 = auto()
    PARM_Bat_charge_energy_total_L_4112 = auto()
    PARM_Battery_discharge_energy_today_4113 = auto()
    PARM_Battery_charge_energy_today_4114 = auto()
    PARM_INVP_DaJ_KEE_4120 = auto()
    PARM_PV3_Volt_Adj_KEE_4121 = auto()
    PARM_PV3_Curr_Adj_KEE_4122 = auto()
    PARM_PV4_Volt_Adj_KEE_4123 = auto()
    PARM_PV4_Curr_Adj_KEE_4124 = auto()
    PARM_PV5_Volt_Adj_KEE_4125 = auto()
    PARM_PV5_Curr_Adj_KEE_4126 = auto()
    PARM_PV6_Volt_Adj_KEE_4127 = auto()
    PARM_PV6_Curr_Adj_KEE_4128 = auto()
    PARM_Inv_ETodayOutEE_4140 = auto()
    PARM_INV_Exp_total_H_4141 = auto()
    PARM_INV_Exp_total_L_4142 = auto()
    PARM_InvertedPTimeEE_H_4143 = auto()
    PARM_InvertedPTimeEE_L_4144 = auto()
    PARM_Bat_V_Adj_KEE_4146 = auto()

    PARM_wAC_ChgPower_Adj_KEE_4380 = auto()
    PARM_wAC_ChgPower_Adj_BEE_4381 = auto()
    PARM_wBat_ChgPower_Adj_KEE_4382 = auto()
    PARM_wBat_ChgPower_Adj_BEE_4383 = auto()
    PARM_wBat_DisPower_Adj_KEE_4384 = auto()
    PARM_wBat_DisPower_Adj_BEE_4385 = auto()

    REAL_BASE_INV_STATUS_0 = auto()
    REAL_BASE_PV1_VOL_1 = auto()
    REAL_BASE_PV2_VOL_2 = auto()
    REAL_BASE_BUS_VOL_P_3 = auto()
    REAL_BASE_BUS_VOL_N_4 = auto()
    REAL_BASE_GRID_VOL_5 = auto()
    REAL_BASE_BAT_DCHG_KWH_6_7 = auto()
    REAL_BASE_PV1_CURR_8 = auto()
    REAL_BASE_PV2_CURR_9 = auto()
    REAL_BASE_GRID_EXPORT_CURR_10 = auto()
    REAL_BASE_PV_kWH_11_12 = auto()
    REAL_BASE_GRID_FREQ_13 = auto()
    REAL_BASE_CHG_DCHG_STATUS_14 = auto()
    REAL_BASE_BUS_VOL_15 = auto()
    REAL_BASE_INV_PF_OP_16 = auto()
    REAL_BASE_PV1_KWH_17 = auto()
    REAL_BASE_PV1_W_18 = auto()
    REAL_BASE_PV2_KWH_19 = auto()
    REAL_BASE_PV2_W_20 = auto()
    REAL_BASE_GRID_KWH_TTL_21_22 = auto()
    REAL_BASE_AMBIENT_TEMP_23 = auto()
    REAL_BASE_INV_OP_W_24 = auto()
    REAL_BASE_GRID_KWH_OUT_25 = auto()
    REAL_BASE_GRID_KWH_IN_26 = auto()
    REAL_BASE_AC_CHG_KWH_TTL_27_28 = auto()

    REAL_BASE_PARALLEL_TYPE_29 = auto()
    REAL_BASE_PARALLEL_TYPE_High_29 = auto()
    REAL_BASE_PARALLEL_TYPE_Low_29 = auto()

    REAL_BASE_GRID_W_30 = auto()
    REAL_BASE_EPS_BACKUP_W_31 = auto()
    REAL_BASE_GRID_KWH_IN_TTL_32_33 = auto()

    REAL_BASE_AC_CHG_KWH_35 = auto()
    REAL_BASE_CHG_KWH_36 = auto()
    REAL_BASE_DCHG_KWH_37 = auto()
    REAL_BASE_INV_COUNTDOWN_38 = auto()
    REAL_BASE_FAULT_39_40 = auto()
    REAL_BASE_INV_TEMP_41 = auto()
    REAL_BASE_LOAD_W_42 = auto()
    REAL_BASE_GRID_VA_43 = auto()
    REAL_BASE_INV_OUT_KWH_44 = auto()
    REAL_BASE_INV_OUT_KWH_TTL_45_46 = auto()
    REAL_BASE_RUN_TIME_TTL_47_48 = auto()
    REAL_BASE_MODE_49 = auto()
    REAL_BASE_BAT_VOL_50 = auto()
    REAL_BASE_BAT_CURR_51 = auto()
    REAL_BASE_BAT_W_52 = auto()
    REAL_BASE_OP_VOL_53 = auto()
    REAL_BASE_OP_FREQ_54 = auto()
    REAL_BASE_CHG_TEMP_55 = auto()
    REAL_BASE_BAT_TEMP_56 = auto()
    REAL_BASE_WARNING_57 = auto()
    REAL_BASE_INV_AC_CURR_PORT_58 = auto()
    REAL_BASE_BAT_PERCENT_59 = auto()

    REAL_LBMS_BCU_BMSSTATUS1_60 = auto()
    REAL_LBMS_BCU_BMSSTATUS2_61 = auto()
    REAL_LBMS_BCU_REQUEST_CHG_CURR_62 = auto()
    REAL_LBMS_BCU_REQUEST_DISCHG_CURR_63 = auto()

    REAL_BMS_CELL1_VOL_60 = auto()
    REAL_BMS_CELL2_VOL_61 = auto()
    REAL_BMS_CELL3_VOL_62 = auto()
    REAL_BMS_CELL4_VOL_63 = auto()
    REAL_BMS_CELL5_VOL_64 = auto()
    REAL_BMS_CELL6_VOL_65 = auto()
    REAL_BMS_CELL7_VOL_66 = auto()
    REAL_BMS_CELL8_VOL_67 = auto()
    REAL_BMS_CELL9_VOL_68 = auto()
    REAL_BMS_CELL10_VOL_69 = auto()
    REAL_BMS_CELL11_VOL_70 = auto()
    REAL_BMS_CELL12_VOL_71 = auto()
    REAL_BMS_CELL13_VOL_72 = auto()
    REAL_BMS_CELL14_VOL_73 = auto()
    REAL_BMS_CELL15_VOL_74 = auto()
    REAL_BMS_CELL16_VOL_75 = auto()
    REAL_BMS_CELL1_TEMP_76 = auto()
    REAL_BMS_CELL2_TEMP_77 = auto()
    REAL_BMS_CELL3_TEMP_78 = auto()
    REAL_BMS_CELL4_TEMP_79 = auto()
    REAL_BMS_VOL_TTL_80 = auto()
    REAL_BMS_MSFT_TEMP_81 = auto()
    REAL_BMS_VOL_OUT_82_83 = auto()
    REAL_BMS_FULL_CAP_84_85 = auto()
    REAL_BMS_DESIGN_CAP_86_87 = auto()
    REAL_BMS_REMAIN_CAP_88_89 = auto()
    REAL_BMS_STATUS12_90 = auto()
    REAL_BMS_STATUS34_91 = auto()
    REAL_BMS_STATUS56_92 = auto()
    REAL_BMS_STATUS7_93 = auto()
    REAL_BMS_WARNING_94 = auto()
    REAL_BMS_BAT_CURR_95 = auto()
    REAL_BMS_BAT_CYCLE_96 = auto()
    REAL_BMS_CELL_NUM_97 = auto()
    REAL_BMS_FW_98 = auto()

    REAL_BMS_CHG_PER_100 = auto()
    REAL_BMS_BAT_CAP_101_102 = auto()
    REAL_BMS_TMP_MAX_103 = auto()
    REAL_BMS_TMP_MIN_104 = auto()
    REAL_BMS_DCHG_KWH_105 = auto()
    REAL_BMS_CHG_KWH_106 = auto()

    REAL_BMS_SN_110_114 = auto()
    REAL_BMS_USB_STICK_115 = auto()

    REAL_METER2_ACTIVE_W_68 = auto()
    REAL_METER3_ACTIVE_W_68 = auto()

    REAL_METER_L1_VOL_60 = auto()
    REAL_METER_L2_VOL_61 = auto()
    REAL_METER_L3_VOL_62 = auto()
    REAL_METER_L1_CURR_63 = auto()
    REAL_METER_L2_CURR_64 = auto()
    REAL_METER_L3_CURR_65 = auto()
    REAL_METER_L1_ACTIVE_W_68 = auto()
    REAL_METER_L2_ACTIVE_W_69 = auto()
    REAL_METER_L3_ACTIVE_W_70 = auto()
    REAL_METER_TOTAL_ACTIVE_W_71 = auto()
    REAL_METER_REACTIVE_W_72 = auto()
    REAL_METER_APPARENT_VA_76 = auto()
    REAL_METER_PF_80 = auto()
    REAL_METER_FREQ_84 = auto()
    REAL_METER_IMPORT_KWH_TTL_85 = auto()
    REAL_METER_EXPORT_KWH_TTL_87 = auto()

    REAL_BASE_BAT_CHARGE_KWH_TTL_194_195 = auto()
    REAL_BASE_BAT_DISCHARGE_KWH_TTL_196_197 = auto()

    REAL_PARALLEL_FAULT_MSG_215 = auto()
    REAL_FAULT_MSG_215 = auto()
    REAL_FAN_STATE_216 = auto()
    REAL_FAULT_MSG_217 = auto()
    REAL_FAULT_MSG_218 = auto()
    REAL_FAULT_MSG_219 = auto()
    REAL_FAULT_MSG_220 = auto()
    REAL_FAULT_MSG_221 = auto()
    REAL_FAULT_MSG_222 = auto()
    REAL_FAULT_MSG_223 = auto()
    REAL_FAULT_MSG_224 = auto()
    REAL_FAULT_MSG_217_224 = auto()

    REAL_AT_PROCESS_225_H = auto()
    REAL_AT_STEP_225_L = auto()
    REAL_AT_RESULT_226 = auto()
    REAL_AT_STEP_STOP_227 = auto()
    REAL_AT_STATUS_228 = auto()
    REAL_AT_V_F_DEF_229 = auto()
    REAL_AT_TIME_DEF_230 = auto()
    REAL_AT_V_F_NOW_231 = auto()
    REAL_AT_V_F_232 = auto()
    REAL_AT_V_F_TREAT_233 = auto()
    REAL_AT_TIME_TREAT_234 = auto()

    REAL_M3_AC_VOL_LIMIT_K_240 = auto()
    REAL_MPPT_NTC1_241 = auto()
    REAL_MPPT_NTC2_242 = auto()
    REAL_M3_AC_CURR_LIMIT_K_243 = auto()

    REAL_M3_GROUND_FAULT_CURR_LIMIT_K_246 = auto()

    REAL_AJ_PV1_VOL_LIMIT_B_258 = auto()
    REAL_AJ_PV2_VOL_LIMIT_B_259 = auto()
    REAL_AJ_BUS_VOL_LIMIT_B_260 = auto()

    REAL_AJ_PV1_CURR_LIMIT_265 = auto()
    REAL_AJ_PV2_CURR_LIMIT_266 = auto()
    REAL_AJ_AC_CURR_LIMIT_B_267 = auto()

    REAL_BASE_ARM_FW_VER_400_403 = auto()
    REAL_BASE_AC_DSP_FW_VER_404_407 = auto()
    REAL_BASE_DC_DSP_FW_VER_408_411 = auto()
    REAL_BASE_CHIP4_VER_412_415 = auto()
    REAL_BASE_CHIP5_VER_416_419 = auto()

    REAL_BASE_PV3_VOL_420 = auto()
    REAL_BASE_PV3_CURR_421 = auto()
    REAL_BASE_PV3_W_422 = auto()
    REAL_BASE_PV4_VOL_423 = auto()
    REAL_BASE_PV4_CURR_424 = auto()
    REAL_BASE_PV4_W_425 = auto()
    REAL_BASE_PV5_VOL_426 = auto()
    REAL_BASE_PV5_CURR_427 = auto()
    REAL_BASE_PV5_W_428 = auto()
    REAL_BASE_PV6_VOL_429 = auto()
    REAL_BASE_PV6_CURR_430 = auto()
    REAL_BASE_PV6_W_431 = auto()
    REAL_BASE_EXTERNAL_PV1_VOL_432 = auto()
    REAL_BASE_EXTERNAL_PV1_CURR_433 = auto()
    REAL_BASE_EXTERNAL_PV1_W_434 = auto()
    REAL_BASE_EXTERNAL_PV2_VOL_435 = auto()
    REAL_BASE_EXTERNAL_PV2_CURR_436 = auto()
    REAL_BASE_EXTERNAL_PV2_W_437 = auto()
    REAL_BASE_PV3_KWH_438 = auto()
    REAL_BASE_PV4_KWH_439 = auto()
    REAL_BASE_PV5_KWH_440 = auto()
    REAL_BASE_PV6_KWH_441 = auto()
    REAL_BASE_EXTERNAL_PV1_KWH_442 = auto()
    REAL_BASE_EXTERNAL_PV2_KWH_443 = auto()
    REAL_BASE_PV_SOFT_VER_444_447 = auto()

    PRODUCT_METER_SN_60_61 = auto()
    PRODUCT_METER_FACTORY_CODE_62_63 = auto()
    PRODUCT_METER_TYPE_CODE_64 = auto()
    PRODUCT_METER_HW_VER_65 = auto()
    PRODUCT_METER_SW_VER_66 = auto()
    PRODUCT_METER_MODBUS_ID_67 = auto()
    PRODUCT_METER_BAUD_RATE_68 = auto()

    REAL_PARALLEL_SEND_PARA_DATA_INDEX_60 = auto()
    REAL_PARALLEL_SERIAL_D1_61 = auto()
    REAL_PARALLEL_SERIAL_D2_62 = auto()
    REAL_PARALLEL_SERIAL_D3_63 = auto()
    REAL_PARALLEL_SERIAL_D4_64 = auto()
    REAL_PARALLEL_SERIAL_D5_65 = auto()
    REAL_PARALLEL_PARAMERTER_SET1_66 = auto()
    REAL_PARALLEL_PARAMERTER_SET1_66_0 = auto()
    REAL_PARALLEL_PARAMERTER_SET1_66_1 = auto()
    REAL_PARALLEL_PARAMERTER_SET1_66_2 = auto()
    REAL_PARALLEL_PARAMERTER_SET1_66_3_4 = auto()
    REAL_PARALLEL_PARAMERTER_SET1_66_5_6 = auto()
    REAL_PARALLEL_PARAMERTER_SET1_66_7 = auto()
    REAL_PARALLEL_PARAMERTER_SET1_66_8 = auto()
    REAL_PARALLEL_PARAMERTER_SET1_66_9 = auto()
    REAL_PARALLEL_PARAMERTER_SET1_66_10_12 = auto()
    REAL_PARALLEL_PARAMERTER_SET1_66_13 = auto()
    REAL_PARALLEL_PARAMERTER_SET1_66_14 = auto()
    REAL_PARALLEL_PARAMERTER_SET1_66_15 = auto()
    REAL_PARALLEL_PARAMERTER_SET2_67 = auto()
    REAL_PARALLEL_PARAMERTER_SET3_68 = auto()
    REAL_PARALLEL_PARAMERTER_SET4_69 = auto()
    REAL_PARALLEL_PARAMERTER_SET4_69_0_8 = auto()
    REAL_PARALLEL_PARAMERTER_SET4_69_9_15 = auto()
    REAL_PARALLEL_PARAMERTER_SET5_70 = auto()
    REAL_PARALLEL_PARAMERTER_SET6_71 = auto()
    REAL_PARALLEL_PARAMERTER_SET7_72 = auto()
    REAL_PARALLEL_PARAMERTER_SET7_72_0_7 = auto()
    REAL_PARALLEL_PARAMERTER_SET7_72_8 = auto()
    REAL_PARALLEL_PARAMERTER_SET7_72_9 = auto()
    REAL_PARALLEL_WORK_MODE_73 = auto()
    REAL_PARALLEL_LINE_VOLT_74 = auto()
    REAL_PARALLEL_LINE_FREQ_75 = auto()
    REAL_PARALLEL_INV_STATUS_76 = auto()
    REAL_PARALLEL_BAT_VOLT_77 = auto()
    REAL_PARALLEL_BAT_CURR_78 = auto()
    REAL_PARALLEL_LOAD_PERCENT_79 = auto()
    REAL_PARALLEL_INV_POWER_80 = auto()
    REAL_PARALLEL_LOAD_ACTIVE_POWER_81 = auto()
    REAL_PARALLEL_LOAD_REACTIVE_POWER_82 = auto()
    REAL_PARALLEL_INV_VOLT_83 = auto()
    REAL_PARALLEL_INV_FREQ_84 = auto()
    REAL_PARALLEL_BMS_BAT_VOLT_85 = auto()
    REAL_PARALLEL_BMS_BAT_CURR_86 = auto()
    REAL_PARALLEL_BB_WORK_MODE_87 = auto()
    REAL_PARALLEL_APPARENT_POWER_88 = auto()
    REAL_PARALLEL_MAX_CHARGE_POWER_89 = auto()
    REAL_PARALLEL_MAX_DISCHARGE_POWER_90 = auto()
    REAL_PARALLEL_PV_POWER_SUM_91 = auto()

    REAL_IBM_SERIAL_ID_240_244 = auto()
    REAL_IBM_SERIAL_ID1_240 = auto()
    REAL_IBM_SERIAL_ID2_241 = auto()
    REAL_IBM_SERIAL_ID3_242 = auto()
    REAL_IBM_SERIAL_ID4_243 = auto()
    REAL_IBM_SERIAL_ID5_244 = auto()
    VIRTUAL_HARD_DSP_VER = auto()
    REAL_IBM_HARDVERSION_DSPVERSION_245_H = auto()
    REAL_IBM_HARDVERSION_DSPVERSION_245_L = auto()
    REAL_IBM_BUS_VOLT_246 = auto()
    REAL_IBM_BUS2_VOLT_247 = auto()
    REAL_IBM_BAT_VOLT_248 = auto()
    REAL_IBM_BB_CURR_249 = auto()
    REAL_IBM_BB_POWER_250 = auto()
    REAL_IBM_BB_HEAT_SINK_TEMP_251 = auto()
    REAL_IBM_LLC1_SINK_TEMP_252 = auto()
    REAL_IBM_LLC2_SINK_TEMP_253 = auto()
    REAL_IBM_BDC_WORK_MODE_254 = auto()
    REAL_IBM_BDC_WORK_MODE_254_0_7 = auto()
    REAL_IBM_BDC_WORK_MODE_254_8_11 = auto()
    REAL_IBM_BDC_WORK_MODE_254_12 = auto()
    REAL_IBM_BDC_FAULT_255_256 = auto()
    REAL_IBM_BDC_FAULT1_255 = auto()
    REAL_IBM_BDC_FAULT2_256 = auto()

    REAL_IBM_PROHIBIT_CTRL_FLAG_270 = auto()
    REAL_IBM_REQUEST_CHG_CURRENT_271 = auto()
    REAL_IBM_REQUEST_DISCHG_CURRENT_272 = auto()
    REAL_IBM_HOT_REQ_STA_273 = auto()
    REAL_IBM_HOT_REQ_STA_273_0_3 = auto()
    REAL_IBM_HOT_REQ_STA_273_4 = auto()
    REAL_IBM_SYS_STATUS1_STATUS2_274 = auto()
    REAL_IBM_M3_VERSION_275 = auto()
    REAL_IBM_BMS_VERSION_276 = auto()
    REAL_IBM_U_DISK_JUDGMENT_277 = auto()
    REAL_IBM_DSG_CAPACITY_278 = auto()
    REAL_IBM_FULL_CAPACITY_279 = auto()
    REAL_IBM_REMAIN_CAPACITY_280 = auto()
    REAL_IBM_BAT_V_SUM_281 = auto()
    REAL_IBM_BAT_V_BAT_282 = auto()
    REAL_IBM_BAT_IM_AVG_283 = auto()
    REAL_IBM_BAT_DOD_SOC_284 = auto()
    REAL_IBM_BAT_SOC1_285 = auto()
    REAL_IBM_BAT_SOC2_286 = auto()
    REAL_IBM_BAT_SOH_287 = auto()
    REAL_IBM_BAT_CYCLE_288 = auto()
    REAL_IBM_BAT_STATUS1_STATUS2_289 = auto()
    REAL_IBM_BAT_STATUS3_STATUS4_290 = auto()
    REAL_IBM_BAT_STATUS5_STATUS6_291 = auto()
    REAL_IBM_BAT_STATUS7_292 = auto()
    REAL_IBM_BAT_WARNING1_WARNING2_293 = auto()
    REAL_IBM_BAT_WARNING3_294 = auto()
    REAL_IBM_BAT_V_G0_295 = auto()
    REAL_IBM_BAT_V_G1_296 = auto()
    REAL_IBM_BAT_V_G2_297 = auto()
    REAL_IBM_BAT_V_G3_298 = auto()
    REAL_IBM_BAT_V_G4_299 = auto()
    REAL_IBM_BAT_V_G5_300 = auto()
    REAL_IBM_BAT_TEMP0_301 = auto()
    REAL_IBM_BAT_TEMP1_302 = auto()
    REAL_IBM_BAT_TEMP2_303 = auto()
    REAL_IBM_BAT_TEMP3_304 = auto()
    REAL_IBM_BAT_TEMP4_305 = auto()
    REAL_IBM_BAT_TEMP5_306 = auto()
    REAL_IBM_BAT_SOC0_307 = auto()
    REAL_IBM_BAT_SOC1_308 = auto()
    REAL_IBM_BAT_SOC2_309 = auto()
    REAL_IBM_BAT_SOC3_310 = auto()
    REAL_IBM_BAT_SOC4_311 = auto()
    REAL_IBM_BAT_SOC5_312 = auto()
    REAL_IBM_BAT_SOH0_313 = auto()
    REAL_IBM_BAT_SOH1_314 = auto()
    REAL_IBM_BAT_SOH2_315 = auto()
    REAL_IBM_BAT_SOH3_316 = auto()
    REAL_IBM_BAT_SOH4_317 = auto()
    REAL_IBM_BAT_SOH5_318 = auto()
    REAL_IBM_BAT_R0_319 = auto()
    REAL_IBM_BAT_R1_320 = auto()
    REAL_IBM_BAT_R2_321 = auto()
    REAL_IBM_BAT_R3_322 = auto()
    REAL_IBM_BAT_R4_323 = auto()
    REAL_IBM_BAT_R5_324 = auto()
    REAL_IBM_BAL_TYPE_325 = auto()
    REAL_IBM_BALANCE_VALUE_FLAG_326 = auto()
    REAL_IBM_SOE_DAY_CHG_327 = auto()
    REAL_IBM_SOE_DAY_DISCHG_328 = auto()
    REAL_IBM_SOE_CHG_329 = auto()
    REAL_IBM_SOE_DISCHG_330 = auto()
    REAL_IBM_SOE_TOTAL_CHG_H_331 = auto()
    REAL_IBM_Soe_Total_Chg_L_332 = auto()
    REAL_IBM_SOE_TOTAL_CHG_331_332 = auto()
    REAL_IBM_SOE_TOTAL_DISCHG_H_333 = auto()
    REAL_IBM_SOE_TOTAL_DISCHG_L_334 = auto()
    REAL_IBM_SOE_TOTAL_DISCHG_333_334 = auto()
    REAL_IBM_BMS_VERSION_335_338 = auto()
    REAL_IBM_HEARING_FILM_NTC1_340 = auto()
    REAL_IBM_HEARING_FILM_NTC2_341 = auto()
    REAL_IBM_HEARING_FILM_NTC3_342 = auto()

    REAL_HBMS_CFG_HEAP_NUM_60 = auto()
    REAL_HBMS_CFG_PACK_NUM_61 = auto()
    REAL_HBMS_CFG_PACK_MOD_NUM_62 = auto()
    REAL_HBMS_CFG_MOD_CELL_VOL_NUM_63 = auto()
    REAL_HBMS_CFG_MOD_TEMP_NUM_64 = auto()

    REAL_HBMS_BAMS_HEAP_SW_VER_60_63 = auto()
    REAL_HBMS_BAMS_HEAP_SERICAL_NUM_64_70 = auto()
    REAL_HBMS_BAMS_HEAP_PACK_NUM_71 = auto()
    REAL_HBMS_BAMS_HEAP_PACK_ONELINE_NUM_72 = auto()
    REAL_HBMS_BAMS_HEAP_RELAY_STATUS_WORD_73_74 = auto()
    REAL_HBMS_BAMS_HEAP_FAULT_STATUS_WORD_75 = auto()
    REAL_HBMS_BAMS_HEAP_WARNING_STATUS_WORD_76 = auto()
    REAL_HBMS_BAMS_HEAP_PROTECT_STATUS_WORD_77 = auto()
    REAL_HBMS_BAMS_HEAP_BUS_PORT_VOL_78 = auto()
    REAL_HBMS_BAMS_HEAP_LOAD_PORT_VOL_79 = auto()
    REAL_HBMS_BAMS_HEAP_BUS_PORT_CURRENT_80 = auto()
    REAL_HBMS_BAMS_HEAP_DEBUG_DATA_81 = auto()
    REAL_HBMS_BAMS_HEAP_DISCHG_ENABLE_82 = auto()
    REAL_HBMS_BAMS_HEAP_ALLOW_MIN_DISCHG_VOL_83 = auto()
    REAL_HBMS_BAMS_HEAP_ALLOW_MIN_CHG_VOL_84 = auto()
    REAL_HBMS_BAMS_HEAP_ALLOW_MAX_DISCHG_CURRENT_85 = auto()
    REAL_HBMS_BAMS_HEAP_ALLOW_MAX_CHG_CURRENT_86 = auto()
    

    REAL_HBMS_BCU_SW_VER_60_61 = auto()
    REAL_HBMS_BCU_SW_VER_62_63 = auto()
    REAL_HBMS_BCU_CUR_MOD_NUM_64 = auto()
    REAL_HBMS_BCU_CELL_NUM_65 = auto()
    REAL_HBMS_BCU_MOD_TEMP_66 = auto()
    REAL_HBMS_BCU_CELL_NUM_67 = auto()
    REAL_HBMS_BCU_TEMP_NUM_68 = auto()
    REAL_HBMS_BCU_R_L_ONLINE_NUM_69 = auto()
    REAL_HBMS_BCU_R_L_ONLINE_NUM_69_H = auto()
    REAL_HBMS_BCU_R_L_ONLINE_NUM_69_L = auto()
    REAL_HBMS_BCU_JOB_STATE_70 = auto()
    REAL_HBMS_BCU_BREAKER_STATE_71 = auto()
    REAL_HBMS_BCU_CTL_STATE_72 = auto()
    REAL_HBMS_BCU_BUS_VOL_73 = auto()
    REAL_HBMS_BCU_LOAD_VOL_74 = auto()
    REAL_HBMS_BCU_NEG_BUS_VOL_75 = auto()
    REAL_HBMS_BCU_BUS_CURR_76 = auto()
    REAL_HBMS_BCU_BAT_77_78 = auto()
    REAL_HBMS_BCU_POWER_79 = auto()
    REAL_HBMS_BCU_SOC_80 = auto()
    REAL_HBMS_BCU_SOC_80_H = auto()
    REAL_HBMS_BCU_SOC_80_L = auto()
    REAL_HBMS_BCU_SOH_81 = auto()
    REAL_HBMS_BCU_CHG_ADD_POWER_82_83 = auto()
    REAL_HBMS_BCU_DCHG_ADD_POWER_84_85 = auto()
    REAL_HBMS_BCU_CHG_ADD_AH_86_87 = auto()
    REAL_HBMS_BCU_DCHG_ADD_AH_88_89 = auto()
    REAL_HBMS_BCU_CUR_Allow_CHG_POWER_90_91 = auto()
    REAL_HBMS_BCU_CUR_Allow_DCHG_POWER_92_93 = auto()
    REAL_HBMS_BCU_CUR_Allow_CHG_CAP_94_95 = auto()
    REAL_HBMS_BCU_CUR_Allow_DCHG_CAP_96_97 = auto()
    REAL_HBMS_BCU_SYS_CAP_98 = auto()
    REAL_HBMS_BCU_REMAIN_CAP_99 = auto()
    REAL_HBMS_BCU_CYCLE_ADD_TIMES_100 = auto()
    REAL_HBMS_BCU_DCHG_STATE_101 = auto()
    REAL_HBMS_BCU_MIN_DCHG_VOL_102 = auto()
    REAL_HBMS_BCU_MIN_CHG_VOL_103 = auto()
    REAL_HBMS_BCU_MIN_DCHG_CURR_104 = auto()
    REAL_HBMS_BCU_MIN_CHG_CURR_105 = auto()
    REAL_HBMS_BCU_FAN_SPEED_STATE_106 = auto()
    REAL_HBMS_BCU_FAN_SPEED_STATE_106_H = auto()
    REAL_HBMS_BCU_FAN_SPEED_STATE_106_L = auto()
    REAL_HBMS_BCU_FAN_FAULT_107 = auto()
    REAL_HBMS_BCU_BALENCE_108_109 = auto()
    REAL_HBMS_BCU_POS_RES_110 = auto()
    REAL_HBMS_BCU_NEG_RES_111 = auto()
    REAL_HBMS_BCU_DC_RES_112 = auto()
    REAL_HBMS_BCU_SELF_CHECK_113 = auto()
    REAL_HBMS_BCU_FAULT_114_119 = auto()
    REAL_HBMS_BCU_WARN_114_115 = auto()
    REAL_HBMS_BCU_PROTECT_116_117 = auto()
    REAL_HBMS_BCU_FAULT_118_119 = auto()
    REAL_HBMS_BCU_CELL_MAX_VOL_120 = auto()
    REAL_HBMS_BCU_MAX_VOL_MOD_NO_121 = auto()
    REAL_HBMS_BCU_MAX_VOL_CELL_NO_122 = auto()
    REAL_HBMS_BCU_MIN_VOL_NO_123 = auto()
    REAL_HBMS_BCU_124 = auto()
    REAL_HBMS_BCU_125 = auto()
    REAL_HBMS_BCU_126 = auto()
    REAL_HBMS_BCU_127 = auto()
    REAL_HBMS_BCU_128 = auto()
    REAL_HBMS_BCU_129 = auto()
    REAL_HBMS_BCU_130 = auto()
    REAL_HBMS_BCU_131 = auto()
    REAL_HBMS_BCU_132 = auto()
    REAL_HBMS_BCU_133 = auto()
    REAL_HBMS_BCU_134 = auto()
    REAL_HBMS_BCU_135 = auto()
    REAL_HBMS_BCU_136 = auto()
    REAL_HBMS_BCU_137 = auto()
    REAL_HBMS_BCU_SN_138_142 = auto()


    REAL_HBMS_BMU_CELL_VOL_60_89 = auto()
    REAL_HBMS_BMU_CELL_TEMP_90_113 = auto()
    REAL_HBMS_BMU_SN_114_118 = auto()

    # 综合信息
    POLL_SUMMARIZED_INFORMATION_0_50 = auto()
    SUMMARIZED_INFORMATION_SN_1 = auto()      
    SUMMARIZED_INFORMATION_HW_2 = auto()      
    SUMMARIZED_INFORMATION_SW_3 = auto()      
    SUMMARIZED_INFORMATION_SYSRUNTIME_4 = auto()  
    SUMMARIZED_INFORMATION_DEVADDR_5 = auto()     
    SUMMARIZED_INFORMATION_WORKMODE_6 = auto()    
    SUMMARIZED_INFORMATION_BMSSTATE_7 = auto()  

    DEBUG = auto()
    NULL = auto()


# Precompile regex and build a PDUID -> pos lookup at import time to avoid
# repeated parsing during runtime. This makes lookups O(1) and shifts the
# work to module import (cheap compared to repeated per-call regex/loops).


def find_pduid_pos(pduid):
    """Return precomputed start position for a PDUID, or None."""
    try:
        return get_all_pduid_pos().get(pduid)
    except Exception:
        return None


def get_all_pduid_pos():
    """Return a copy of the mapping {PDUID: pos} for all PDUID entries.

    The values are integers (start register) or ``None`` if no numeric
    position could be inferred from the PDUID name.
    """
    _PDUID_POS_RE = re.compile(r"(\d+)")
    _PDUID_POS = {}
    for _p in PDUID:
        _name = _p.name
        _pos = None
        nums = _PDUID_POS_RE.findall(_name)
        if nums:
            # prefer the last numeric group with length >= 2, else use last
            for n in reversed(nums):
                if len(n) >= 2:
                    try:
                        _pos = int(n)
                    except Exception:
                        _pos = None
                    break
            if _pos is None:
                try:
                    _pos = int(nums[-1])
                except Exception:
                    _pos = None
        _PDUID_POS[_p] = _pos
    return dict(_PDUID_POS)


class Protocol(aprotocol.Protocol):
    '''
    Don't do precision conversion in parsing, all display related processing is done in the processor.
    '''

    def __init__(self) -> None:
        super().__init__()
        self.slave_id = 0x01
        self._cmd_dic = None
        self._len_sn = LEN_SN
        self._machine_type = cfg.get_device_name()

    def check_received(self, buf: bytes,
                       cmd: bytes) -> 'tuple(aprotocol.CMD_EXEC_STATUS,bytes)':
        result = (aprotocol.CMD_EXEC_STATUS.ERROR, buf)
        if len(buf) >= LEN_ERROR_RESPONSE:
            # check slave addr
            if cmd[0] != buf[0]:
                return result
            func_code = buf[1]
            # check function code
            if cmd[1] != func_code:
                if cmd[1] | 0x80 != func_code:
                    return result
            # judge length
            if func_code == FUN_CODE_READ_HOLDING or func_code == FUN_CODE_READ_INPUT or func_code == FUN_CODE_READ_PRODUCT:
                need_len = struct.unpack_from('>H', cmd,
                                              4)[0] * 2 + 8 + LEN_SN
            elif func_code == FUN_CODE_WRITE_SINGLE:
                need_len = 8 + LEN_SN
            elif func_code == FUN_CODE_WRITE_MULTIPLE:
                need_len = 8 + LEN_SN
            else:
                need_len = LEN_ERROR_RESPONSE
            is_long_sn = False
            if len(buf) >= need_len:
                if len(buf) >= need_len +4:
                    need_len += 4
                    is_long_sn = True
                # check crc
                read_crc = struct.unpack_from('>H', buf, need_len - 2)[0]
                cal_crc = crc.crc16(buf[0:need_len - 2])
                if read_crc != cal_crc:
                    # check twice for short sn
                    if is_long_sn:
                        need_len -= 4
                        read_crc = struct.unpack_from(
                            '>H', buf, need_len - 2)[0]
                        cal_crc = crc.crc16(buf[0:need_len - 2])
                        if read_crc != cal_crc:
                            return result
                        else:
                            self._len_sn = LEN_SN
                    else:
                        return (aprotocol.CMD_EXEC_STATUS.OK.WAITING, buf)
                else:
                    if is_long_sn:
                        self._len_sn = LEN_SN_14
                    else:
                        self._len_sn = LEN_SN
                # error response
                if func_code == cmd[1] | 0x80:
                    return (aprotocol.CMD_EXEC_STATUS.ERROR, buf[0:need_len])
                # check start register address
                if cmd[2] != buf[self._len_sn+2] or cmd[3] != buf[self._len_sn+3]:
                    return (aprotocol.CMD_EXEC_STATUS.ERROR, buf[0:need_len])
                return (aprotocol.CMD_EXEC_STATUS.OK, buf[0:need_len])
        return (aprotocol.CMD_EXEC_STATUS.OK.WAITING, buf)

    def get_cmd_dic(self):
        if not self._cmd_dic:
            cmd_list = (
                # holding
                Cmd(
                    PDUID.POLL_SUMMARIZED_INFORMATION_0_50, CmdType.POLL_PARM_NEED,
                    lambda *args: self._cmd_format_read_holding(
                        self.slave_id, 0, 60),
                    self._read_summarized_information_0_50_paraser),
                Cmd(
                    PDUID.POLL_PARM_0_59, CmdType.POLL_PARM_NEED,
                    lambda *args: self._cmd_format_read_holding(
                        self.slave_id, 0, 60),
                    self._read_holding_0_59_paraser),
                Cmd(
                    PDUID.POLL_PARM_60_119, CmdType.POLL_PARM,
                    lambda *args: self._cmd_format_read_holding(
                        self.slave_id, 60, 60),
                    self._read_holding_60_119_paraser),
                Cmd(
                    PDUID.POLL_PARM_120_179, CmdType.POLL_PARM,
                    lambda *args: self._cmd_format_read_holding(
                        self.slave_id, 120, 60),
                    self._read_holding_120_179_paraser),
                Cmd(
                    PDUID.POLL_PARM_180_239, CmdType.POLL_PARM,
                    lambda *args: self._cmd_format_read_holding(
                        self.slave_id, 180, 60),
                    self._read_holding_180_239_paraser),
                Cmd(
                    PDUID.POLL_PARM_240_299, CmdType.POLL_PARM,
                    lambda *args: self._cmd_format_read_holding(
                        self.slave_id, 240, 60),
                    self._read_holding_240_299_paraser),
                Cmd(
                    PDUID.POLL_PARM_300_359, CmdType.POLL_PARM,
                    lambda *args: self._cmd_format_read_holding(
                        self.slave_id, 300, 60),
                    self._read_holding_300_359_paraser),
                Cmd(
                    PDUID.POLL_PARM_4097_4139, CmdType.POLL_PARM,
                    lambda *args: self._cmd_format_read_holding(
                        self.slave_id, 4097, 43),
                    self._read_holding_4097_4146_paraser),
                Cmd(
                    PDUID.POLL_PARM_4140_4146, CmdType.POLL_PARM,
                    lambda *args: self._cmd_format_read_holding(
                        self.slave_id, 4140, 7),
                    self._read_holding_4140_4146_paraser),
                Cmd(
                    PDUID.POLL_PARM_4380_4385, CmdType.POLL_PARM,
                    lambda *args: self._cmd_format_read_holding(
                        self.slave_id, 4380, 6),
                    self._read_holding_4380_4385_paraser),
                # input
                Cmd(
                    PDUID.POLL_REAL_0_59, CmdType.POLL_REAL,
                    lambda *args: self._cmd_format_read_input(
                        self.slave_id, 0, 60), self._read_input_0_59_paraser),
                Cmd(
                    PDUID.POLL_REAL_180_239, CmdType.POLL_REAL,
                    lambda *args: self._cmd_format_read_input(
                        self.slave_id, 180, 60),
                    self._read_input_180_239_paraser),
                Cmd(
                    PDUID.POLL_REAL_400_419, CmdType.POLL_REAL,
                    lambda *args: self._cmd_format_read_input(
                        self.slave_id, 400, 20), self._read_input_400_419_paraser))        
            if cfg.get_device_name() == cfg.DEVICE_AIO:
                cmd_list+=(
                    Cmd(
                        PDUID.POLL_REAL_420_479, CmdType.POLL_REAL,
                        lambda *args: self._cmd_format_read_input(
                        self.slave_id, 420, 60), self._read_input_420_459_paraser),
                    Cmd(
                        PDUID.POLL_REAL_240_299, CmdType.POLL_REAL,
                        lambda *args: self._cmd_format_read_input(
                            self.slave_id, 240, 60), self._read_input_240_299_paraser),)
            else:
                cmd_list+=(
                    Cmd(
                        PDUID.POLL_REAL_240_299, CmdType.POLL_REAL_IF_NEED,
                        lambda *args: self._cmd_format_read_input(
                            self.slave_id, 240, 60), self._read_input_240_299_paraser),)
            self._cmd_dic = {cmd.id: cmd for cmd in cmd_list}
            self.add_active_call_cmd()
        return self._cmd_dic

    def get_poll_id_for_pduid(self, id):
        """Map 'data key' PDUID to a required poll command.

        Some PDUID entries represent parsed values only and are not direct
        commands in cmd_dic. This helper allows processors/controllers to
        request the right POLL_* command without hardcoding per-page logic.
        """
        name = getattr(id, "name", "")
        if name.startswith("SUMMARIZED_INFORMATION_"):
            return PDUID.POLL_SUMMARIZED_INFORMATION_0_50
        return None

    def add_active_call_cmd(self):
        # input
        cmd_list = (
            Cmd(PDUID.POLL_REAL_METER2_68, CmdType.POLL_REAL_IF_NEED,
                lambda *args: self._cmd_format_read_input(args[0], 68, 1),
                self._read_power_meter2_68_paraser),
            Cmd(PDUID.POLL_REAL_METER3_68, CmdType.POLL_REAL_IF_NEED,
                lambda *args: self._cmd_format_read_input(args[0], 68, 1),
                self._read_power_meter3_68_paraser),
            Cmd(PDUID.POLL_REAL_BMS_60_119, CmdType.POLL_REAL_IF_NEED,
                lambda *args: self._cmd_format_read_input(args[0], 60, 60),
                self._read_input_bms_60_119_paraser),
            Cmd(PDUID.POLL_REAL_METER_60_119, CmdType.POLL_REAL_IF_NEED,
                lambda *args: self._cmd_format_read_input(args[0], 60, 60),
                self._read_input_meter_60_119_paraser),
            # product
            Cmd(PDUID.POLL_PRODUCT_METER_60_119, CmdType.POLL_REAL_IF_NEED,
                lambda *args: self._cmd_format_read_product(args[0], 60, 60),
                self._read_product_meter_60_119_paraser),
            # HBMS
            Cmd(PDUID.POLL_REAL_HBMS_CFG_60_119, CmdType.POLL_REAL_IF_NEED,
                lambda *args: self._cmd_format_read_input(args[0], 60, 60),
                self._read_input_hbms_cfg_60_119_paraser),
            Cmd(PDUID.POLL_REAL_HBMS_BAMS_60_119, CmdType.POLL_REAL_IF_NEED,
                lambda *args: self._cmd_format_read_input(args[0], 60, 60),
                self._read_input_hbms_bams_60_119_paraser),
            Cmd(
                PDUID.POLL_REAL_HBMS_BCU_60_119, CmdType.POLL_REAL_IF_NEED,
                lambda *args: self._cmd_format_read_input(
                    args[0], args[1], 60),
                self._read_input_hbms_bcu_60_119_paraser),
            Cmd(
                PDUID.POLL_REAL_HBMS_BCU_120_179, CmdType.POLL_REAL_IF_NEED,
                lambda *args: self._cmd_format_read_input(
                    args[0], args[1], 60),
                self._read_input_hbms_bcu_120_179_paraser),
            Cmd(
                PDUID.POLL_REAL_HBMS_BMU_60_119, CmdType.POLL_REAL_IF_NEED,
                lambda *args: self._cmd_format_read_input(
                    args[0], args[1], 60),
                self._read_input_hbms_bmu_60_119_paraser),
            Cmd(
                PDUID.POLL_REAL_PARALLEL_INFO_60_119, CmdType.POLL_REAL_IF_NEED,
                lambda *args: self._cmd_format_read_input(
                    args[0], 60, 60),
                self._read_input_parallel_info_60_119_paraser),
            Cmd(
                PDUID.POLL_REAL_LBMS_BCU_INFO_60_119, CmdType.POLL_REAL_IF_NEED,
                lambda *args: self._cmd_format_read_input(
                    args[0], 60, 60),
                self._read_input_lbms_bcu_60_119_paraser),
            Cmd(
                PDUID.POLL_REAL_BDC_INFO_240_299, CmdType.POLL_REAL_IF_NEED,
                lambda *args: self._cmd_format_read_input(
                    args[0], args[1], 60),
                self._read_input_bdc_info_240_299_paraser),
            Cmd(
                PDUID.POLL_REAL_BDC_INFO_300_359, CmdType.POLL_REAL_IF_NEED,
                lambda *args: self._cmd_format_read_input(
                    args[0], args[1], 60),
                self._read_input_bdc_info_320_359_paraser),
            # debug
            Cmd(PDUID.DEBUG, CmdType.DEBUG, self._debug_builder,
                self._debug_paraser))
        self._cmd_dic.update({cmd.id: cmd for cmd in cmd_list})
        # single
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_BASE_EN_METER_7,
                                   7,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_BASE_EN_BAT_CHG_LIMIT_20,
                                   20,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_BASE_CHIP_SELECT_23,
                                   23,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_BASE_VAR_ADDR_24,
                                   24,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_BASE_EXPORT_LIMIT_26,
                                   26,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_BASE_BAT_MODE_27,
                                   27,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_BASE_FREQ_MODE_28,
                                   28,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_BASE_BAT_CALI_STAGE_29,
                                   29,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_HMI_COM_ADDR_30,
                                   30,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_HMI_LANGUAGE_31,
                                   31,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_HMI_USER_TYPE_33,
                                   33,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_HMI_DRM_EN_41,
                                   41,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_HMI_CT_ADJUST_42,
                                   42,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_HMI_DCHG2_START_TIME_44,
                                   44,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_HMI_DCHG2_END_TIME_45,
                                   45,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_HMI_METER_TYPE_47,
                                   47,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_HMI_EM115_CT_DIR_48,
                                   48,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_HMI_EM418_DIR_49,
                                   49,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_RM_ACT_P_RATE_50,
                                   50,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_RM_REACT_P_RATE_51,
                                   51,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_RM_OP_PF_52,
                                   52,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_RM_ON_OFF_53,
                                   53,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_RM_BAT_TYPE_54,
                                   54,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_RM_BAT_CAP_55,
                                   55,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_RM_DCHG1_START_TIME_56,
                                   56,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_RM_DCHG1_END_TIME_57,
                                   57,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_RM_EN_AUTO_JUDGE_BAT_TYPE_58,
                                   58,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_RM_EN_BAT_DCHG_59,
                                   59,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_PV_IP_START_VOL_60,
                                   60,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_INV_COUNTDOWN_START_61,
                                   61,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_RESTART_DELAY_62,
                                   62,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_AC_VOL_LOW_63,
                                   63,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_AC_VOL_HIGH_64,
                                   64,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_AC_FREQ_LOW_65,
                                   65,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_AC_FREQ_HIGH_66,
                                   66,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_AC_VOL_LOW_TIME_67,
                                   67,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_AC_VOL_HIGH_TIME_68,
                                   68,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_AC_FREQ_LOW_TIME_69,
                                   69,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_AC_FREQ_HIGH_TIME_70,
                                   70,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_AC_VOL_LOW2_71,
                                   71,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_AC_VOL_HIGH2_72,
                                   72,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_AC_FREQ_LOW2_73,
                                   73,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_AC_FREQ_HIGH2_74,
                                   74,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_AC_VOL_LOW_TIME2_75,
                                   75,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_AC_VOL_HIGH_TIME2_76,
                                   76,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_AC_FREQ_LOW_TIME2_77,
                                   77,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_AC_FREQ_HIGH_TIME2_78,
                                   78,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_AC_VOL_LOW_CONNECT_79,
                                   79,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_AC_VOL_HIGH_CONNECT_80,
                                   80,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_AC_FREQ_LOW_CONNECT_81,
                                   81,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_AC_FREQ_HIGH_CONNECT_82,
                                   82,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_VOL_10MIN_83,
                                   83,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_AC_CHG1_START_94,
                                   94,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_AC_CHG1_END_95,
                                   95,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_EN_AC_CHG_96,
                                   96,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_BAT_UNDER_VOL_97,
                                   97,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_BAT_OVER_VOL_98,
                                   98,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_BAT_CHARGE_LIMIT_POWER_99,
                                   99,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_BAT_DISCHARGE_LIMIT_POWER_100,
                                   100,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_IMPORT_CUR_LIMIT_101,
                                   101,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_IMPORT_CUR_LIMIT_ENABLE_102,
                                   102,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_LORA_SETTING_103,
                                   103,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_BAT_LOW_FORCE_CHG_108,
                                   108,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_BMS_TYPE_109,
                                   109,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_BAT_RESERVE_110,
                                   110,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_BAT_CHG_111,
                                   111,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_BAT_DCHG_112,
                                   112,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_DCHG_MINI_114,
                                   114,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_EN_ISLAND_CHK_115,
                                   115,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_BAT_CHG_UP_TO_116,
                                   116,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PT_BAT_CHG_UP_TO_116,
                                   116,
                                   check_id=PDUID.POLL_PARM_60_119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_SP_LOCAL_CMD_TEST_121,
                                   121,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_SP_PF_MODEL_122,
                                   122,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_SP_FREQ_LOAD_RATE_123,
                                   123,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_SP_EN_LOW_VOL_FAULT_124,
                                   124,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_SP_EN_FREQ_DERATIN_125,
                                   125,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_SP_EN_CEI_6KW_126,
                                   126,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_SP_EN_AUTO_TEST_127,
                                   127,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_SP_EN_SPI_128,
                                   128,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_SP_PF_CMD_STATE_129,
                                   129,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_SP_PF_L1_LOAD_PER_130,
                                   130,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_SP_PF_L1_PF_131,
                                   131,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_SP_PF_L2_LOAD_PER_132,
                                   132,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_SP_PF_L2_PF_133,
                                   133,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_SP_PF_L3_LOAD_PER_134,
                                   134,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_SP_PF_L3_PF_135,
                                   135,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_SP_PF_L4_LOAD_PER_136,
                                   136,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_SP_PF_L4_PF_137,
                                   137,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_SP_V1S_138,
                                   138,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_SP_V2S_139,
                                   139,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_SP_V1L_140,
                                   140,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_SP_V2L_141,
                                   141,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_SP_Q_LOCK_IN_POWER_142,
                                   142,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_SP_Q_LOCK_OUT_POWER_143,
                                   143,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_SP_LOCK_IN_AC_144,
                                   144,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_SP_LOCK_OUT_AC_145,
                                   145,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_RESET_ENERGY_162,
                                   162,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_RESET_SETTINGS_163,
                                   163,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_UPDATE_FW_164,
                                   164,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_PP_BALANCE_168,
                                   168,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_EN_ACT_BAT_PV_AC_175,
                                   175,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_DEBUG_INV_176,
                                   176,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_EN_0_SWITCH_177,
                                   177,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_EN_G100_EXPORT_178,
                                   178,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_EN_BAT_CABLES_CHK_179,
                                   179,
                                   check_id=PDUID.POLL_PARM_120_179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_EN_BAT_CABLES_CHK_179,
                                   198,
                                   check_id=PDUID.POLL_PARM_180_239))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_CHG_SOC1_242,
                                   242,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_CHG_TIME_START2_243,
                                   243,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_CHG_TIME_END2_244,
                                   244,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_CHG_SOC2_245,
                                   245,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_CHG_TIME_START3_246,
                                   246,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_CHG_TIME_END3_247,
                                   247,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_CHG_SOC3_248,
                                   248,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_CHG_TIME_START4_249,
                                   249,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_CHG_TIME_END4_250,
                                   250,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_CHG_SOC4_251,
                                   251,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_CHG_TIME_START5_252,
                                   252,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_CHG_TIME_END5_253,
                                   253,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_CHG_SOC5_254,
                                   254,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_CHG_TIME_START6_255,
                                   255,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_CHG_TIME_END6_256,
                                   256,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_CHG_SOC6_257,
                                   257,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_CHG_TIME_START7_258,
                                   258,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_CHG_TIME_END7_259,
                                   259,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_CHG_SOC7_260,
                                   260,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_CHG_TIME_START8_261,
                                   261,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_CHG_TIME_END8_262,
                                   262,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_CHG_SOC8_263,
                                   263,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_CHG_TIME_START9_264,
                                   264,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_CHG_TIME_END9_265,
                                   265,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_CHG_SOC9_266,
                                   266,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_CHG_TIME_START10_267,
                                   267,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_CHG_TIME_END10_268,
                                   268,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_CHG_SOC10_269,
                                   269,
                                   check_id=PDUID.POLL_PARM_240_299))
        # discharge
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_DCHG_SOC1_272,
                                   272,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_DCHG_SOC2_275,
                                   275,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_DCHG_TIME_START3_276,
                                   276,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_DCHG_TIME_END3_277,
                                   277,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_DCHG_SOC3_278,
                                   278,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_DCHG_TIME_START4_279,
                                   279,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_DCHG_TIME_END4_280,
                                   280,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_DCHG_SOC4_281,
                                   281,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_DCHG_TIME_START5_282,
                                   282,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_DCHG_TIME_END5_283,
                                   283,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_DCHG_SOC5_284,
                                   284,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_DCHG_TIME_START6_285,
                                   285,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_DCHG_TIME_END6_286,
                                   286,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_DCHG_SOC6_287,
                                   287,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_DCHG_TIME_START7_288,
                                   288,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_DCHG_TIME_END7_289,
                                   289,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_DCHG_SOC7_290,
                                   290,
                                   check_id=PDUID.POLL_PARM_240_299))

        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_DCHG_TIME_START8_291,
                                   291,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_DCHG_TIME_END8_292,
                                   292,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_DCHG_SOC8_293,
                                   293,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_DCHG_TIME_START9_294,
                                   294,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_DCHG_TIME_END9_295,
                                   295,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_DCHG_SOC9_296,
                                   296,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_DCHG_TIME_START10_297,
                                   297,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_DCHG_TIME_END10_298,
                                   298,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_DCHG_SOC10_299,
                                   299,
                                   check_id=PDUID.POLL_PARM_240_299))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_OVER_FREQ_LOAD_DROP_DELAY_300,
                                   300,
                                   check_id=PDUID.POLL_PARM_300_359))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_QU_CURVE_DELAY_301,
                                   301,
                                   check_id=PDUID.POLL_PARM_300_359))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_RECONNECT_LOAD_SLOPE_302,
                                   302,
                                   check_id=PDUID.POLL_PARM_300_359))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_OT_OVER_FREQ_LOAD_DROP_RE_DELAY_303,
                303,
                check_id=PDUID.POLL_PARM_300_359))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_PV_MODEL_SELECT_305,
                                   305,
                                   check_id=PDUID.POLL_PARM_300_359))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_GRID_CONNECT_LOAD_SLOPE_306,
                                   306,
                                   check_id=PDUID.POLL_PARM_300_359))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_OFF_GRID_RATED_VOL_307,
                                   307,
                                   check_id=PDUID.POLL_PARM_300_359))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_BAT_RATING_308,
                                   308,
                                   check_id=PDUID.POLL_PARM_300_359))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_BAT_CHG_CURR_GO_UP_309,
                                   309,
                                   check_id=PDUID.POLL_PARM_300_359))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_BAT_CHG_SOC_UPPER_310,
                                   310,
                                   check_id=PDUID.POLL_PARM_300_359))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_ENERGY_PRI_311,
                                   311,
                                   check_id=PDUID.POLL_PARM_300_359))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_OT_UNDER_FREQ_LOAD_DROP_DELAY_312,
                312,
                check_id=PDUID.POLL_PARM_300_359))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_BAT_CHG_PER_313,
                                   313,
                                   check_id=PDUID.POLL_PARM_300_359))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_BAT_DCHG_PER_314,
                                   314,
                                   check_id=PDUID.POLL_PARM_300_359))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_AC_0_CURR_LOW_VOL_315,
                                   315,
                                   check_id=PDUID.POLL_PARM_300_359))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_AC_0_CURR_HIGH_VOL_316,
                                   316,
                                   check_id=PDUID.POLL_PARM_300_359))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_EN_EPS_317,
                                   317,
                                   check_id=PDUID.POLL_PARM_300_359))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_OVER_F_LOAD_DERATE_P_321,
                                   321,
                                   check_id=PDUID.POLL_PARM_300_359))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_UNDER_F_LOAD_DERATE_P_326,
                                   326,
                                   check_id=PDUID.POLL_PARM_300_359))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_UNDER_F_UNDER_RATE_E_E_327,
                                   327,
                                   check_id=PDUID.POLL_PARM_300_359))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_OT_OVER_F_DERATE_STOP_P_328,
                                   328,
                                   check_id=PDUID.POLL_PARM_300_359))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_RM_BMS_COM_MODE_340,
                                   340,
                                   check_id=PDUID.POLL_PARM_300_359))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_GENERATOR_ENABLE_343,
                                   343,
                                   check_id=PDUID.POLL_PARM_300_359))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_GENERATOR_START_SOC_344,
                                   344,
                                   check_id=PDUID.POLL_PARM_300_359))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_GENERATOR_STOP_SOC_345,
                                   345,
                                   check_id=PDUID.POLL_PARM_300_359))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_GENERATOR_CHARGE_POWER_346,
                                   346,
                                   check_id=PDUID.POLL_PARM_300_359))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PVV_1_Adj_KEE_4097,
                                   4097,
                                   check_id=PDUID.POLL_PARM_4097_4139))  
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PVV_2_Adj_KEE_4098,
                                   4098,
                                   check_id=PDUID.POLL_PARM_4097_4139))      
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_Bus_P_Adj_KEE_4099,
                                   4099,
                                   check_id=PDUID.POLL_PARM_4097_4139))           
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_GridV_R_Adj_KEE_4101,
                                   4101,
                                   check_id=PDUID.POLL_PARM_4097_4139))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PV1_Curr_Adj_KEE_4104,
                                   4104,
                                   check_id=PDUID.POLL_PARM_4097_4139))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PV2_Curr_Adj_KEE_4105,
                                   4105,
                                   check_id=PDUID.POLL_PARM_4097_4139))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_INVP_DaJ_KEE_4120,
                                   4120,
                                   check_id=PDUID.POLL_PARM_4097_4139))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PV3_Volt_Adj_KEE_4121,
                                   4121,
                                   check_id=PDUID.POLL_PARM_4097_4139))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PV3_Curr_Adj_KEE_4122,
                                   4122,
                                   check_id=PDUID.POLL_PARM_4097_4139))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PV4_Volt_Adj_KEE_4123,
                                   4123,
                                   check_id=PDUID.POLL_PARM_4097_4139))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PV4_Curr_Adj_KEE_4124,
                                   4124,
                                   check_id=PDUID.POLL_PARM_4097_4139))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PV5_Volt_Adj_KEE_4125,
                                   4125,
                                   check_id=PDUID.POLL_PARM_4097_4139))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PV5_Curr_Adj_KEE_4126,
                                   4126,
                                   check_id=PDUID.POLL_PARM_4097_4139))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PV6_Volt_Adj_KEE_4127,
                                   4127,
                                   check_id=PDUID.POLL_PARM_4097_4139))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PV6_Curr_Adj_KEE_4128,
                                   4128,
                                   check_id=PDUID.POLL_PARM_4097_4139))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_Bat_V_Adj_KEE_4146,
                                   4146,
                                   check_id=PDUID.POLL_PARM_4140_4146))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_wAC_ChgPower_Adj_KEE_4380,
                                   4380,
                                   check_id=PDUID.POLL_PARM_4380_4385))  
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_wAC_ChgPower_Adj_BEE_4381,
                                   4381,
                                   check_id=PDUID.POLL_PARM_4380_4385))      
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_wBat_ChgPower_Adj_KEE_4382,
                                   4382,
                                   check_id=PDUID.POLL_PARM_4380_4385))           
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_wBat_ChgPower_Adj_BEE_4383,
                                   4383,
                                   check_id=PDUID.POLL_PARM_4380_4385))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_wBat_DisPower_Adj_KEE_4384,
                                   4384,
                                   check_id=PDUID.POLL_PARM_4380_4385))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_wBat_DisPower_Adj_BEE_4385,
                                   4385,
                                   check_id=PDUID.POLL_PARM_4380_4385))
        # mutiple
        # fuck! inverter not support mutiple cmd,use sigle cmd instead
        # module
        self._cmd_dic.update(
            self._get_10_int32_cmd(PDUID.PARM_BASE_MODULE_1_2,
                                   1,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_BASE_MODULE_HIGH_1,
                                   1,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_BASE_MODULE_HIGH_1_GFCI,
                                   1,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_BASE_MODULE_HIGH_1_DCI,
                                   1,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_BASE_MODULE_LOW_2,
                                   2,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_BASE_MODULE_LOW_2_SAFETY_FOR_SET,
                                   2,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_BASE_MODULE_LOW_2_CAPCITY_FOR_SET,
                2,
                signed=False,
                check_id=PDUID.POLL_PARM_0_59))
        # sn
        self._cmd_dic.update(
            self._get_10_str_cmd(PDUID.PARM_BASE_INV_SN_13_17,
                                 13,
                                 check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_str_cmd(PDUID.PARM_BASE_INV_SN_SUB_13,
                                 13,
                                 check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_str_cmd(PDUID.PARM_BASE_INV_SN_SUB_14,
                                 14,
                                 check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_str_cmd(PDUID.PARM_BASE_INV_SN_SUB_15,
                                 15,
                                 check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_str_cmd(PDUID.PARM_BASE_INV_SN_SUB_16,
                                 16,
                                 check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_str_cmd(PDUID.PARM_BASE_INV_SN_SUB_17,
                                 17,
                                 check_id=PDUID.POLL_PARM_0_59))
        # sn 14
        self._cmd_dic.update(
            self._get_10_str_cmd(PDUID.PARM_INV_SN_180_186,
                                 180,
                                 len=LEN_SN_14,
                                 check_id=PDUID.POLL_PARM_180_239))
        self._cmd_dic.update(
            self._get_06_str_cmd(PDUID.PARM_INV_SN_SUB_180,
                                 180,
                                 check_id=PDUID.POLL_PARM_180_239))
        self._cmd_dic.update(
            self._get_06_str_cmd(PDUID.PARM_INV_SN_SUB_181,
                                 181,
                                 check_id=PDUID.POLL_PARM_180_239))
        self._cmd_dic.update(
            self._get_06_str_cmd(PDUID.PARM_INV_SN_SUB_182,
                                 182,
                                 check_id=PDUID.POLL_PARM_180_239))
        self._cmd_dic.update(
            self._get_06_str_cmd(PDUID.PARM_INV_SN_SUB_183,
                                 183,
                                 check_id=PDUID.POLL_PARM_180_239))
        self._cmd_dic.update(
            self._get_06_str_cmd(PDUID.PARM_INV_SN_SUB_184,
                                 184,
                                 check_id=PDUID.POLL_PARM_180_239))
        self._cmd_dic.update(
            self._get_06_str_cmd(PDUID.PARM_INV_SN_SUB_185,
                                 185,
                                 check_id=PDUID.POLL_PARM_180_239))
        self._cmd_dic.update(
            self._get_06_str_cmd(PDUID.PARM_INV_SN_SUB_186,
                                 186,
                                 check_id=PDUID.POLL_PARM_180_239))
        #parallel
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_BAT_PARA_MODE_198,
                                 198,
                                 check_id=PDUID.POLL_PARM_180_239))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_PARA_OUTPUT_MODE_199,
                                 199,
                                 check_id=PDUID.POLL_PARM_180_239))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_RC_RESET_BMS_COMMAND_201,
                                 201,
                                 check_id=PDUID.POLL_PARM_180_239))
        # time
        self._cmd_dic.update(
            self._get_10_int16_cmd(PDUID.PARM_HMI_SYS_TIME_35_40,
                                   35,
                                   count=6,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_10_int16_cmd(PDUID.VIRTUAL_SYS_TIME,
                                   35,
                                   count=6,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_HMI_SYS_TIME_SUB_Y_35,
                                   35,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_HMI_SYS_TIME_SUB_M_36,
                                   36,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_HMI_SYS_TIME_SUB_D_37,
                                   37,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_HMI_SYS_TIME_SUB_H_38,
                                   38,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_HMI_SYS_TIME_SUB_MIN_39,
                                   39,
                                   check_id=PDUID.POLL_PARM_0_59))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_HMI_SYS_TIME_SUB_S_40,
                                   40,
                                   check_id=PDUID.POLL_PARM_0_59))

    def _cmd_format_read_common(self, slave, code, start, count):
        cmd = struct.pack('>B', slave)
        cmd += struct.pack('>B', code)
        cmd += struct.pack('>H', start)
        cmd += struct.pack('>H', count)
        cmd += struct.pack('<H', crc.crc16(cmd))
        return cmd

    def _cmd_parasing_read_common(self, buf: bytes) -> 'tuple(str, bytes)':
        pos = 2
        # sn = struct.unpack_from('>{}s'.format(LEN_SN), buf,
        #                         offset=pos)[0].decode(encoding='utf-8')
        sn = "SN0"
        pos += self._len_sn + 2
        len = struct.unpack_from('>H', buf, offset=pos)[0] * 2
        pos += 2
        value = buf[pos:pos + len]
        return (sn, value)

    def _cmd_format_read_holding(self, slave, start, count):
        return self._cmd_format_read_common(slave, FUN_CODE_READ_HOLDING,
                                            start, count)

    def _cmd_parasing_read_holding(self, buf: bytes) -> 'tuple(str, bytes)':
        return self._cmd_parasing_read_common(buf)

    def _cmd_format_read_input(self, slave, start, count):
        return self._cmd_format_read_common(slave, FUN_CODE_READ_INPUT, start,
                                            count)

    def _cmd_format_read_product(self, slave, start, count):
        return self._cmd_format_read_common(slave, FUN_CODE_READ_PRODUCT,
                                            start, count)

    def _cmd_parasing_read_input(self, buf: bytes) -> 'tuple(str, bytes)':
        return self._cmd_parasing_read_common(buf)

    def _cmd_parasing_read_product(self, buf: bytes) -> 'tuple(str, bytes)':
        return self._cmd_parasing_read_common(buf)

    def _cmd_format_write_single(self, slave, start, value: bytes):
        cmd = struct.pack('>B', slave)
        cmd += struct.pack('>B', FUN_CODE_WRITE_SINGLE)
        cmd += struct.pack('>H', start)
        cmd += value
        cmd += struct.pack('<H', crc.crc16(cmd))
        return cmd

    def _cmd_format_write_multiple(self, slave, start, value: bytes):
        cmd = struct.pack('>B', slave)
        cmd += struct.pack('>B', FUN_CODE_WRITE_MULTIPLE)
        cmd += struct.pack('>H', start)
        cmd += struct.pack('>H', len(value) // 2)
        cmd += value
        cmd += struct.pack('<H', crc.crc16(cmd))
        return cmd

    def _cmd_parasing_write_common(self, buf: bytes) -> bool:
        return True

    def _get_06_int16_cmd(self,
                          id,
                          addr,
                          signed=True,
                          offset=0,
                          check_id=None):
        return {
            id:
            Cmd(id,
                CmdType.SET,
                lambda *args: self._cmd_format_write_single(
                    self.slave_id, addr,
                    struct.pack('>{}'.format('h' if signed else 'H'), args[
                        offset])),
                lambda buf, *args: self._cmd_parasing_write_common(buf),
                check_id=check_id)
        }

    def _get_06_str_cmd(self, id, addr, offset=0, check_id=None):
        return {
            id:
            Cmd(id,
                CmdType.SET,
                lambda *args: self._cmd_format_write_single(
                    self.slave_id, addr,
                    struct.pack('>2s', args[0][offset:offset + 2].encode())),
                lambda buf, *args: self._cmd_parasing_write_common(buf),
                check_id=check_id)
        }

    def _get_10_int32_cmd(self, id, addr, signed=True, check_id=None):
        return {
            id:
            Cmd(id,
                CmdType.SET,
                lambda *args: self._cmd_format_write_multiple(
                    self.slave_id, addr,
                    struct.pack('>{}'.format('l'
                                             if signed else 'L'), args[0])),
                lambda buf, *args: self._cmd_parasing_write_common(buf),
                check_id=check_id)
        }

    def _get_10_str_cmd(self, id, addr, len=LEN_SN, check_id=None):
        return {
            id:
            Cmd(id,
                CmdType.SET,
                lambda *args: self._cmd_format_write_multiple(
                    self.slave_id, addr,
                    struct.pack('>{}s'.format(len), args[0].encode())),
                lambda buf, *args: self._cmd_parasing_write_common(buf),
                check_id=check_id)
        }

    def _get_10_int16_cmd(self, id, addr, count=1, check_id=None):
        return {
            id:
            Cmd(id,
                CmdType.SET,
                lambda *args: self._cmd_format_write_multiple(
                    self.slave_id, addr,
                    struct.pack('>{}h'.format(count), *args)),
                lambda buf, *args: self._cmd_parasing_write_common(buf),
                check_id=check_id)
        }

    def _read_int8(self, buf, pos, dic, id, auto_add_pos=True, count=1):
        value = struct.unpack_from('>{}B'.format(count), buf, offset=pos)
        if count == 1:
            dic[id] = value[0]
        else:
            dic[id] = value
        if auto_add_pos:
            pos += count
        return pos
    
    def _read_int64(self,
                    buf,
                    pos,
                    dic,
                    id,
                    auto_add_pos=True,
                    count=1,
                    signed: bool = True,
                    big_endian: bool = True):
        value = struct.unpack_from('{}{}{}'.format('>' if big_endian else '<',
                                                   count,
                                                   'h' if signed else 'H'),
                                   buf,
                                   offset=pos)
        if count == 1:
            dic[id] = value[0]
        else:
            dic[id] = value
        if auto_add_pos:
            pos += count << 1
        return pos

    def _read_int16(self,
                    buf,
                    pos,
                    dic,
                    id,
                    auto_add_pos=True,
                    count=1,
                    signed: bool = True,
                    big_endian: bool = True):
        value = struct.unpack_from('{}{}{}'.format('>' if big_endian else '<',
                                                   count,
                                                   'h' if signed else 'H'),
                                   buf,
                                   offset=pos)
        if count == 1:
            dic[id] = value[0]
        else:
            dic[id] = value
        if auto_add_pos:
            pos += count << 1
        return pos

    def _read_int32(self,
                    buf,
                    pos,
                    dic,
                    id,
                    auto_add_pos=True,
                    signed: bool = True):
        dic[id] = struct.unpack_from('>{}'.format('l' if signed else 'L'),
                                     buf,
                                     offset=pos)[0]
        if auto_add_pos:
            pos += 4
        return pos

    def _read_str(self, buf, pos, dic, id, len):
        try:
            dic[id] = struct.unpack_from('>{}s'.format(len), buf,
                                        offset=pos)[0].decode(encoding='utf-8')
        except Exception as e:
            logging.error(e)
        pos += len
        return pos


    def _read_summarized_information_0_50_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_holding(buf)
        dic = args[0]
        if sn not in dic:
            dic[sn] = {}
        sn_dic = dic[sn]
        pos = 0
        # 1. 读取SN（序号1）
        pos = self._read_int64(buf,
                               pos,
                               sn_dic,
                               PDUID.SUMMARIZED_INFORMATION_SN_1,
                               signed=False)
        pos = self._read_int64(buf,
                               pos,
                               sn_dic,
                               PDUID.SUMMARIZED_INFORMATION_HW_2,
                               signed=False)
        pos = self._read_int64(buf,
                               pos,
                               sn_dic,
                               PDUID.SUMMARIZED_INFORMATION_SW_3,
                               signed=False)
        pos = self._read_int64(buf,
                               pos,
                               sn_dic,
                               PDUID.SUMMARIZED_INFORMATION_SYSRUNTIME_4,
                               signed=False)
        pos = self._read_int64(buf,
                               pos,
                               sn_dic,
                               PDUID.SUMMARIZED_INFORMATION_DEVADDR_5,
                               signed=False)
        pos = self._read_int64(buf,
                               pos,
                               sn_dic,
                               PDUID.SUMMARIZED_INFORMATION_WORKMODE_6,
                               signed=False)
        pos = self._read_int64(buf,
                               pos,
                               sn_dic,
                               PDUID.SUMMARIZED_INFORMATION_BMSSTATE_7,
                               signed=False)
        return True

    def _read_holding_0_59_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_holding(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.PARM_BASE_DTC_0,
                               signed=False)
        pos = self._read_int32(buf,
                               pos,
                               dic[sn],
                               PDUID.PARM_BASE_MODULE_1_2,
                               auto_add_pos=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.PARM_BASE_MODULE_HIGH_1_GFCI,
                               auto_add_pos=False,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.PARM_BASE_MODULE_HIGH_1_DCI,
                               auto_add_pos=False,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.PARM_BASE_MODULE_HIGH_1,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.PARM_BASE_MODULE_LOW_2,
                               auto_add_pos=False,
                               signed=False)
        pos = self._read_int8(buf,
                              pos,
                              dic[sn],
                              PDUID.PARM_BASE_MODULE_LOW_2_SAFETY,
                              auto_add_pos=False)
        pos = self._read_int8(buf, pos, dic[sn],
                              PDUID.PARM_BASE_MODULE_LOW_2_SAFETY_FOR_SET)
        pos = self._read_int8(buf,
                              pos,
                              dic[sn],
                              PDUID.PARM_BASE_MODULE_LOW_2_CAPCITY,
                              auto_add_pos=False)
        pos = self._read_int8(buf,
                              pos,
                              dic[sn],
                              PDUID.PARM_TEST,
                              auto_add_pos=False)
        pos = self._read_int8(buf, pos, dic[sn],
                              PDUID.PARM_BASE_MODULE_LOW_2_CAPCITY_FOR_SET)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_BASE_IN_OUT_SPEC_3)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.PARM_BASE_LOAD_SPEC_4_5)
        # skip 06 3600?
        pos += 2
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_BASE_EN_METER_7)
        pos = self._read_str(buf, pos, dic[sn], PDUID.PARM_BASE_BAT_SN_8_12,
                             LEN_SN)
        pos = self._read_str(buf, pos, dic[sn], PDUID.PARM_BASE_INV_SN_13_17,
                             LEN_SN)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_BASE_BMS_VER_18)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_BASE_DSP_VER_19)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_BASE_EN_BAT_CHG_LIMIT_20)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_BASE_ARM_VER_21)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_BASE_USB_TYPE_22)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_BASE_CHIP_SELECT_23)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.PARM_BASE_VAR_ADDR_24,
                               signed=False)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_BASE_VAR_VAL_25)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_BASE_EXPORT_LIMIT_26)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_BASE_BAT_MODE_27)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_BASE_FREQ_MODE_28)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_BASE_BAT_CALI_STAGE_29)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_HMI_COM_ADDR_30)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_HMI_LANGUAGE_31)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_HMI_LCD_CONTRAST_32)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_HMI_USER_TYPE_33)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_HMI_MODBUS_VER_34)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.PARM_HMI_SYS_TIME_35_40,
                               count=6)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_HMI_DRM_EN_41)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_HMI_CT_ADJUST_42)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_HMI_ADJ_METER_FINISH_43)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_HMI_DCHG2_START_TIME_44)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_HMI_DCHG2_END_TIME_45)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_HMI_BMS_FW_VER_46)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_HMI_METER_TYPE_47)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_HMI_EM115_CT_DIR_48)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_HMI_EM418_DIR_49)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_RM_ACT_P_RATE_50)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_RM_REACT_P_RATE_51)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_RM_OP_PF_52)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_RM_ON_OFF_53)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_RM_BAT_TYPE_54)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_RM_BAT_CAP_55)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_RM_DCHG1_START_TIME_56)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_RM_DCHG1_END_TIME_57)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_RM_EN_AUTO_JUDGE_BAT_TYPE_58)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_RM_EN_BAT_DCHG_59)
        return True

    def _read_holding_60_119_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_holding(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PT_PV_IP_START_VOL_60)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PT_INV_COUNTDOWN_START_61)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PT_RESTART_DELAY_62)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_PT_AC_VOL_LOW_63)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_PT_AC_VOL_HIGH_64)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_PT_AC_FREQ_LOW_65)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PT_AC_FREQ_HIGH_66)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PT_AC_VOL_LOW_TIME_67)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PT_AC_VOL_HIGH_TIME_68)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PT_AC_FREQ_LOW_TIME_69)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PT_AC_FREQ_HIGH_TIME_70)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_PT_AC_VOL_LOW2_71)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PT_AC_VOL_HIGH2_72)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PT_AC_FREQ_LOW2_73)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PT_AC_FREQ_HIGH2_74)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PT_AC_VOL_LOW_TIME2_75)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PT_AC_VOL_HIGH_TIME2_76)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PT_AC_FREQ_LOW_TIME2_77)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PT_AC_FREQ_HIGH_TIME2_78)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PT_AC_VOL_LOW_CONNECT_79)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PT_AC_VOL_HIGH_CONNECT_80)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PT_AC_FREQ_LOW_CONNECT_81)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PT_AC_FREQ_HIGH_CONNECT_82)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_PT_VOL_10MIN_83)
        pos = self._read_str(buf, pos, dic[sn], PDUID.PARM_PT_SW_VER_84_86, 6)
        pos += 14
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PT_AC_CHG1_START_94)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_PT_AC_CHG1_END_95)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_PT_EN_AC_CHG_96)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.PARM_PT_BAT_UNDER_VOL_97,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.PARM_PT_BAT_OVER_VOL_98,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.PARM_PT_BAT_CHARGE_LIMIT_POWER_99,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.PARM_PT_BAT_DISCHARGE_LIMIT_POWER_100,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.PARM_PT_IMPORT_CUR_LIMIT_101,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.PARM_PT_IMPORT_CUR_LIMIT_ENABLE_102
                               )
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.PARM_OT_LORA_SETTING_103
                               )
        pos += 8
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PT_BAT_LOW_FORCE_CHG_108)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_PT_BMS_TYPE_109)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PT_BAT_RESERVE_110)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_PT_BAT_CHG_111)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_PT_BAT_DCHG_112)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_PT_EN_BUZZER_113)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_PT_DCHG_MINI_114)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PT_EN_ISLAND_CHK_115)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PT_BAT_CHG_UP_TO_116)
        return True

    def _read_holding_120_179_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_holding(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos += 2
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_SP_LOCAL_CMD_TEST_121)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_SP_PF_MODEL_122)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_SP_FREQ_LOAD_RATE_123)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_SP_EN_LOW_VOL_FAULT_124)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_SP_EN_FREQ_DERATIN_125)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_SP_EN_CEI_6KW_126)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_SP_EN_AUTO_TEST_127)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_SP_EN_SPI_128)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_SP_PF_CMD_STATE_129)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_SP_PF_L1_LOAD_PER_130)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_SP_PF_L1_PF_131)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_SP_PF_L2_LOAD_PER_132)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_SP_PF_L2_PF_133)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_SP_PF_L3_LOAD_PER_134)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_SP_PF_L3_PF_135)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_SP_PF_L4_LOAD_PER_136)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_SP_PF_L4_PF_137)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_SP_V1S_138)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_SP_V2S_139)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_SP_V1L_140)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_SP_V2L_141)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_SP_Q_LOCK_IN_POWER_142)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_SP_Q_LOCK_OUT_POWER_143)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_SP_LOCK_IN_AC_144)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_SP_LOCK_OUT_AC_145)
        pos += 32
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_RESET_ENERGY_162)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_RESET_SETTINGS_163)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_OT_UPDATE_FW_164)
        pos += 6
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_OT_PP_BALANCE_168)
        pos += 12
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_EN_ACT_BAT_PV_AC_175)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_OT_DEBUG_INV_176)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_EN_0_SWITCH_177)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_EN_G100_EXPORT_178)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_EN_BAT_CABLES_CHK_179)
        return True

    def _read_holding_180_239_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_holding(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_str(buf, pos, dic[sn], PDUID.PARM_INV_SN_180_186,
                             LEN_SN_14)
        pos += 22
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_BAT_PARA_MODE_198)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_PARA_OUTPUT_MODE_199)
        pos += 2
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_RC_RESET_BMS_COMMAND_201)
        return True

    def _read_holding_240_299_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_holding(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos += 4
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_OT_CHG_SOC1_242)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_CHG_TIME_START2_243)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_CHG_TIME_END2_244)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_OT_CHG_SOC2_245)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_CHG_TIME_START3_246)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_CHG_TIME_END3_247)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_OT_CHG_SOC3_248)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_CHG_TIME_START4_249)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_CHG_TIME_END4_250)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_OT_CHG_SOC4_251)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_CHG_TIME_START5_252)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_CHG_TIME_END5_253)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_OT_CHG_SOC5_254)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_CHG_TIME_START6_255)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_CHG_TIME_END6_256)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_OT_CHG_SOC6_257)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_CHG_TIME_START7_258)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_CHG_TIME_END7_259)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_OT_CHG_SOC7_260)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_CHG_TIME_START8_261)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_CHG_TIME_END8_262)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_OT_CHG_SOC8_263)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_CHG_TIME_START9_264)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_CHG_TIME_END9_265)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_OT_CHG_SOC9_266)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_CHG_TIME_START10_267)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_CHG_TIME_END10_268)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_OT_CHG_SOC10_269)
        pos += 4
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_OT_DCHG_SOC1_272)
        pos += 4
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_OT_DCHG_SOC2_275)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_DCHG_TIME_START3_276)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_DCHG_TIME_END3_277)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_OT_DCHG_SOC3_278)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_DCHG_TIME_START4_279)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_DCHG_TIME_END4_280)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_OT_DCHG_SOC4_281)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_DCHG_TIME_START5_282)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_DCHG_TIME_END5_283)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_OT_DCHG_SOC5_284)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_DCHG_TIME_START6_285)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_DCHG_TIME_END6_286)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_OT_DCHG_SOC6_287)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_DCHG_TIME_START7_288)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_DCHG_TIME_END7_289)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_OT_DCHG_SOC7_290)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_DCHG_TIME_START8_291)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_DCHG_TIME_END8_292)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_OT_DCHG_SOC8_293)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_DCHG_TIME_START9_294)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_DCHG_TIME_END9_295)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_OT_DCHG_SOC9_296)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_DCHG_TIME_START10_297)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_DCHG_TIME_END10_298)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_OT_DCHG_SOC10_299)
        return True

    def _read_holding_300_359_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_holding(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_OVER_FREQ_LOAD_DROP_DELAY_300)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_QU_CURVE_DELAY_301)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_RECONNECT_LOAD_SLOPE_302)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_OVER_FREQ_LOAD_DROP_RE_DELAY_303)
        pos += 2
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_PV_MODEL_SELECT_305)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_GRID_CONNECT_LOAD_SLOPE_306)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_OFF_GRID_RATED_VOL_307)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_OT_BAT_RATING_308)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_BAT_CHG_CURR_GO_UP_309)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_BAT_CHG_SOC_UPPER_310)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_OT_ENERGY_PRI_311)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_UNDER_FREQ_LOAD_DROP_DELAY_312)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_BAT_CHG_PER_313)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_BAT_DCHG_PER_314)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_AC_0_CURR_LOW_VOL_315)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_AC_0_CURR_HIGH_VOL_316)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_OT_EN_EPS_317)
        pos += 6
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_OVER_F_LOAD_DERATE_P_321)
        pos += 8
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_UNDER_F_LOAD_DERATE_P_326)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_UNDER_F_UNDER_RATE_E_E_327)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_OT_OVER_F_DERATE_STOP_P_328)
        pos += 22
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_RM_BMS_COM_MODE_340)
        pos += 4
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_GENERATOR_ENABLE_343)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_GENERATOR_START_SOC_344)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_GENERATOR_STOP_SOC_345)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_GENERATOR_CHARGE_POWER_346)
        return True
    
    def _read_holding_4097_4146_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_holding(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PVV_1_Adj_KEE_4097)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PVV_2_Adj_KEE_4098)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_Bus_P_Adj_KEE_4099)
        pos += 2
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_GridV_R_Adj_KEE_4101)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_Set_Bat_ChgDischg_Energy_Total_H_4102)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_Set_Bat_ChgDischg_Energy_Total_L_4103)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PV1_Curr_Adj_KEE_4104)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_PV2_Curr_Adj_KEE_4105)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_RCurr_Adj_KEE_4106)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PV_total_set_H_4107)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_PV_total_set_L_4108)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_Bat_discharge_energy_total_H_4109)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_Bat_discharge_energy_total_L_4110)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_Bat_charge_energy_total_H_4111)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_Bat_charge_energy_total_L_4112)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_Battery_discharge_energy_today_4113)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_Battery_charge_energy_today_4114)
        pos += 10
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_INVP_DaJ_KEE_4120)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PV3_Volt_Adj_KEE_4121)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PV3_Curr_Adj_KEE_4122)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PV4_Volt_Adj_KEE_4123)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PV4_Curr_Adj_KEE_4124)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PV5_Volt_Adj_KEE_4125)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PV5_Curr_Adj_KEE_4126)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PV6_Volt_Adj_KEE_4127)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_PV6_Curr_Adj_KEE_4128)
        
    def _read_holding_4140_4146_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_holding(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_Inv_ETodayOutEE_4140)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_INV_Exp_total_H_4141)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_INV_Exp_total_L_4142)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_InvertedPTimeEE_H_4143)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_InvertedPTimeEE_L_4144)
        pos += 2
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_Bat_V_Adj_KEE_4146)
        return True
    
    def _read_holding_4380_4385_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_holding(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_wAC_ChgPower_Adj_KEE_4380)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_wAC_ChgPower_Adj_BEE_4381)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_wBat_ChgPower_Adj_KEE_4382)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_wBat_ChgPower_Adj_BEE_4383)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_wBat_DisPower_Adj_KEE_4384)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_wBat_DisPower_Adj_BEE_4385)
        return True

    def _read_input_0_59_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_input(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_INV_STATUS_0)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_PV1_VOL_1)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_PV2_VOL_2)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_BUS_VOL_P_3)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_BUS_VOL_N_4)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_GRID_VOL_5)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_BAT_DCHG_KWH_6_7)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_PV1_CURR_8)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_PV2_CURR_9)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_GRID_EXPORT_CURR_10)
        pos = self._read_int32(buf, pos, dic[sn], PDUID.REAL_BASE_PV_kWH_11_12)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_GRID_FREQ_13)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_CHG_DCHG_STATUS_14)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_BUS_VOL_15)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_INV_PF_OP_16)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_PV1_KWH_17)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_PV1_W_18)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_PV2_KWH_19)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_PV2_W_20)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_GRID_KWH_TTL_21_22)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_AMBIENT_TEMP_23)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_INV_OP_W_24)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_GRID_KWH_OUT_25)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_GRID_KWH_IN_26)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_AC_CHG_KWH_TTL_27_28)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_PARALLEL_TYPE_29,auto_add_pos=False)
        pos = self._read_int8(buf,pos,dic[sn],PDUID.REAL_BASE_PARALLEL_TYPE_High_29)
        pos = self._read_int8(buf,pos,dic[sn],PDUID.REAL_BASE_PARALLEL_TYPE_Low_29)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_GRID_W_30)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_EPS_BACKUP_W_31)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_GRID_KWH_IN_TTL_32_33)
        pos += 2
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_AC_CHG_KWH_35)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_CHG_KWH_36)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_DCHG_KWH_37)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_INV_COUNTDOWN_38)
        pos = self._read_int8(buf,
                              pos,
                              dic[sn],
                              PDUID.REAL_BASE_FAULT_39_40,
                              count=4)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_INV_TEMP_41)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_LOAD_W_42)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_GRID_VA_43)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_INV_OUT_KWH_44)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_INV_OUT_KWH_TTL_45_46)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_RUN_TIME_TTL_47_48)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_MODE_49)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_BASE_BAT_VOL_50,
                               signed=False)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_BAT_CURR_51)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_BAT_W_52)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_OP_VOL_53)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_OP_FREQ_54)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_CHG_TEMP_55)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_BAT_TEMP_56)
        pos = self._read_int8(buf,
                              pos,
                              dic[sn],
                              PDUID.REAL_BASE_WARNING_57,
                              count=2)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_INV_AC_CURR_PORT_58)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_BAT_PERCENT_59)
        return True

    def _read_input_lbms_bcu_60_119_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_input(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_LBMS_BCU_BMSSTATUS1_60)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_LBMS_BCU_BMSSTATUS2_61)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_LBMS_BCU_REQUEST_CHG_CURR_62)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_LBMS_BCU_REQUEST_DISCHG_CURR_63)
        return True

    def _read_input_bms_60_119_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_input(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_CELL1_VOL_60)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_CELL2_VOL_61)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_CELL3_VOL_62)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_CELL4_VOL_63)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_CELL5_VOL_64)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_CELL6_VOL_65)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_CELL7_VOL_66)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_CELL8_VOL_67)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_CELL9_VOL_68)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_CELL10_VOL_69)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_CELL11_VOL_70)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_CELL12_VOL_71)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_CELL13_VOL_72)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_CELL14_VOL_73)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_CELL15_VOL_74)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_CELL16_VOL_75)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_CELL1_TEMP_76)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_CELL2_TEMP_77)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_CELL3_TEMP_78)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_CELL4_TEMP_79)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_BMS_VOL_TTL_80,
                               signed=False)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_MSFT_TEMP_81)
        pos = self._read_int32(buf, pos, dic[sn], PDUID.REAL_BMS_VOL_OUT_82_83)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BMS_FULL_CAP_84_85)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BMS_DESIGN_CAP_86_87)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BMS_REMAIN_CAP_88_89)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_STATUS12_90)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_STATUS34_91)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_STATUS56_92)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_STATUS7_93)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_WARNING_94)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_BAT_CURR_95)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_BAT_CYCLE_96)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_CELL_NUM_97)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_FW_98)
        pos += 2
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_CHG_PER_100)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BMS_BAT_CAP_101_102)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_TMP_MAX_103)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_TMP_MIN_104)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_DCHG_KWH_105)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_CHG_KWH_106)
        pos += 6
        pos = self._read_str(buf, pos, dic[sn], PDUID.REAL_BMS_SN_110_114,
                             LEN_SN)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BMS_USB_STICK_115)
        return True

    def _read_input_meter_60_119_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_input(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_METER_L1_VOL_60)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_METER_L2_VOL_61)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_METER_L3_VOL_62)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_METER_L1_CURR_63)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_METER_L2_CURR_64)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_METER_L3_CURR_65)
        pos += 4
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_METER_L1_ACTIVE_W_68)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_METER_L2_ACTIVE_W_69)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_METER_L3_ACTIVE_W_70)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_METER_TOTAL_ACTIVE_W_71)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_METER_REACTIVE_W_72)
        pos += 6
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_METER_APPARENT_VA_76)
        pos += 6
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_METER_PF_80)
        pos += 6
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_METER_FREQ_84)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_METER_IMPORT_KWH_TTL_85,
                               signed=False)
        pos += 2
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_METER_EXPORT_KWH_TTL_87,
                               signed=False)
        return True

    def _read_product_meter_60_119_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_product(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_int32(buf, pos, dic[sn], PDUID.PRODUCT_METER_SN_60_61)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.PRODUCT_METER_FACTORY_CODE_62_63)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PRODUCT_METER_TYPE_CODE_64)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PRODUCT_METER_HW_VER_65)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PRODUCT_METER_SW_VER_66)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PRODUCT_METER_MODBUS_ID_67)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PRODUCT_METER_BAUD_RATE_68)
        return True
    
    def _read_power_meter2_68_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_product(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_METER2_ACTIVE_W_68)
        return True
    
    def _read_power_meter3_68_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_product(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_METER3_ACTIVE_W_68)
        return True

    def _read_input_180_239_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_input(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos += 28
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_BAT_CHARGE_KWH_TTL_194_195)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_BAT_DISCHARGE_KWH_TTL_196_197)
        pos += 34
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_FAULT_MSG_215,
                               signed=False,
                               big_endian=False)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_FAN_STATE_216)
        pos = self._read_int8(buf,
                              pos,
                              dic[sn],
                              PDUID.REAL_FAULT_MSG_217_224,
                              count=16,
                              auto_add_pos=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_FAULT_MSG_217,
                               signed=False,
                               big_endian=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_FAULT_MSG_218,
                               signed=False,
                               big_endian=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_FAULT_MSG_219,
                               signed=False,
                               big_endian=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_FAULT_MSG_220,
                               signed=False,
                               big_endian=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_FAULT_MSG_221,
                               signed=False,
                               big_endian=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_FAULT_MSG_222,
                               signed=False,
                               big_endian=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_FAULT_MSG_223,
                               signed=False,
                               big_endian=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_FAULT_MSG_224,
                               signed=False,
                               big_endian=False)
        pos = self._read_int8(buf, pos, dic[sn], PDUID.REAL_AT_PROCESS_225_H)
        pos = self._read_int8(buf, pos, dic[sn], PDUID.REAL_AT_STEP_225_L)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_AT_RESULT_226)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_AT_STEP_STOP_227)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_AT_STATUS_228)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_AT_V_F_DEF_229)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_AT_TIME_DEF_230)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_AT_V_F_NOW_231)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_AT_V_F_232)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_AT_V_F_TREAT_233)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_AT_TIME_TREAT_234)
        return True
    
    def _read_input_400_419_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_input(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_str(buf, pos, dic[sn],
                             PDUID.REAL_BASE_ARM_FW_VER_400_403,
                             LEN_CHIP_VER)
        pos = self._read_str(buf, pos, dic[sn],
                             PDUID.REAL_BASE_AC_DSP_FW_VER_404_407,
                             LEN_CHIP_VER)
        pos = self._read_str(buf, pos, dic[sn],
                             PDUID.REAL_BASE_DC_DSP_FW_VER_408_411,
                             LEN_CHIP_VER)
        pos = self._read_str(buf, pos, dic[sn],
                             PDUID.REAL_BASE_CHIP4_VER_412_415,
                             LEN_CHIP_VER)
        pos = self._read_str(buf, pos, dic[sn],
                             PDUID.REAL_BASE_CHIP5_VER_416_419,
                             LEN_CHIP_VER)
        return True

    def _read_input_420_459_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_input(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_PV3_VOL_420,signed=False)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_PV3_CURR_421,signed=False)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_PV3_W_422,signed=False)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_PV4_VOL_423,signed=False)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_PV4_CURR_424,signed=False)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_PV4_W_425,signed=False)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_PV5_VOL_426,signed=False)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_PV5_CURR_427,signed=False)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_PV5_W_428,signed=False)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_PV6_VOL_429,signed=False)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_PV6_CURR_430,signed=False)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_PV6_W_431,signed=False)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_EXTERNAL_PV1_VOL_432,signed=False)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_EXTERNAL_PV1_CURR_433,signed=False)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_EXTERNAL_PV1_W_434,signed=False)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_EXTERNAL_PV2_VOL_435,signed=False)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_EXTERNAL_PV2_CURR_436,signed=False)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_EXTERNAL_PV2_W_437,signed=False)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_PV3_KWH_438,signed=False)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_PV4_KWH_439,signed=False)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_PV5_KWH_440,signed=False)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_PV6_KWH_441,signed=False)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_EXTERNAL_PV1_KWH_442,signed=False)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_EXTERNAL_PV2_KWH_443,signed=False)
        pos = self._read_str(buf, pos, dic[sn], PDUID.REAL_BASE_PV_SOFT_VER_444_447,LEN_CHIP_VER)
        return True

    def _read_input_240_299_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_input(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_M3_AC_VOL_LIMIT_K_240)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_MPPT_NTC1_241)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_MPPT_NTC2_242)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_M3_AC_CURR_LIMIT_K_243)
        pos += 4
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_M3_GROUND_FAULT_CURR_LIMIT_K_246)
        pos += 22
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_AJ_PV1_VOL_LIMIT_B_258)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_AJ_PV2_VOL_LIMIT_B_259)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_AJ_BUS_VOL_LIMIT_B_260)
        pos += 8
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_AJ_PV1_CURR_LIMIT_265)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_AJ_PV2_CURR_LIMIT_266)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_AJ_AC_CURR_LIMIT_B_267)
        return True
    
    def _read_input_parallel_info_60_119_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_input(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_PARALLEL_SEND_PARA_DATA_INDEX_60)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_PARALLEL_SERIAL_D1_61)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_PARALLEL_SERIAL_D2_62)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_PARALLEL_SERIAL_D3_63)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_PARALLEL_SERIAL_D4_64)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_PARALLEL_SERIAL_D5_65)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_PARALLEL_PARAMERTER_SET1_66,signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_PARALLEL_PARAMERTER_SET2_67,signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_PARALLEL_PARAMERTER_SET3_68,signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_PARALLEL_PARAMERTER_SET4_69,signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_PARALLEL_PARAMERTER_SET5_70,signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_PARALLEL_PARAMERTER_SET6_71,signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_PARALLEL_PARAMERTER_SET7_72,signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_PARALLEL_WORK_MODE_73)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_PARALLEL_LINE_VOLT_74,
                               signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_PARALLEL_LINE_FREQ_75,
                               signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_PARALLEL_INV_STATUS_76)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_PARALLEL_BAT_VOLT_77,
                               signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_PARALLEL_BAT_CURR_78)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_PARALLEL_LOAD_PERCENT_79,
                               signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_PARALLEL_INV_POWER_80)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_PARALLEL_LOAD_ACTIVE_POWER_81,
                               signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_PARALLEL_LOAD_REACTIVE_POWER_82,
                               signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_PARALLEL_INV_VOLT_83,
                               signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_PARALLEL_INV_FREQ_84,
                               signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_PARALLEL_BMS_BAT_VOLT_85,
                               signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_PARALLEL_BMS_BAT_CURR_86)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_PARALLEL_BB_WORK_MODE_87,signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_PARALLEL_APPARENT_POWER_88,signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_PARALLEL_MAX_CHARGE_POWER_89,signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_PARALLEL_MAX_DISCHARGE_POWER_90,signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_PARALLEL_PV_POWER_SUM_91,signed=False)
        return True
    
    def _read_input_bdc_info_240_299_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_input(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_str(buf, pos, dic[sn],PDUID.REAL_IBM_SERIAL_ID_240_244,
                             LEN_SN)
        pos = self._read_int8(buf, pos, dic[sn],
                               PDUID.REAL_IBM_HARDVERSION_DSPVERSION_245_H)
        pos = self._read_int8(buf, pos, dic[sn],
                               PDUID.REAL_IBM_HARDVERSION_DSPVERSION_245_L)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BUS_VOLT_246)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BUS2_VOLT_247)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_VOLT_248)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BB_CURR_249)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BB_POWER_250)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BB_HEAT_SINK_TEMP_251)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_LLC1_SINK_TEMP_252)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_LLC2_SINK_TEMP_253)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BDC_WORK_MODE_254)
        pos = self._read_int8(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BDC_FAULT_255_256,
                               count=4,
                               auto_add_pos=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BDC_FAULT1_255,signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BDC_FAULT2_256,signed=False)
        pos += 26
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_PROHIBIT_CTRL_FLAG_270)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_REQUEST_CHG_CURRENT_271)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_REQUEST_DISCHG_CURRENT_272)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_HOT_REQ_STA_273)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_SYS_STATUS1_STATUS2_274,signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_M3_VERSION_275,signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BMS_VERSION_276,signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_U_DISK_JUDGMENT_277)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_DSG_CAPACITY_278)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_FULL_CAPACITY_279)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_REMAIN_CAPACITY_280)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_V_SUM_281)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_V_BAT_282)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_IM_AVG_283)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_DOD_SOC_284)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_SOC1_285)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_SOC2_286)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_SOH_287)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_CYCLE_288)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_STATUS1_STATUS2_289,signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_STATUS3_STATUS4_290,signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_STATUS5_STATUS6_291,signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_STATUS7_292,signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_WARNING1_WARNING2_293,signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_WARNING3_294,signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_V_G0_295)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_V_G1_296)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_V_G2_297)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_V_G3_298)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_V_G4_299)
        return True
    
    def _read_input_bdc_info_320_359_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_input(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_V_G5_300)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_TEMP0_301)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_TEMP1_302)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_TEMP2_303)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_TEMP3_304)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_TEMP4_305)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_TEMP5_306)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_SOC0_307)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_SOC1_308)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_SOC2_309)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_SOC3_310)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_SOC4_311)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_SOC5_312)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_SOH0_313)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_SOH1_314)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_SOH2_315)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_SOH3_316)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_SOH4_317)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_SOH5_318)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_R0_319)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_R1_320)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_R2_321)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_R3_322)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_R4_323)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAT_R5_324)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BAL_TYPE_325)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_BALANCE_VALUE_FLAG_326,signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_SOE_DAY_CHG_327)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_SOE_DAY_DISCHG_328)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_SOE_CHG_329)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_SOE_DISCHG_330)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_IBM_SOE_TOTAL_CHG_331_332)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_IBM_SOE_TOTAL_DISCHG_333_334)
        pos = self._read_str(buf, pos, dic[sn],PDUID.REAL_IBM_BMS_VERSION_335_338,LEN_CHIP_VER)
        pos += 2
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_HEARING_FILM_NTC1_340)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_HEARING_FILM_NTC2_341)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_IBM_HEARING_FILM_NTC3_342)
        return True

    def _read_input_hbms_cfg_60_119_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_input(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_HBMS_CFG_HEAP_NUM_60)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_HBMS_CFG_PACK_NUM_61)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_HBMS_CFG_PACK_MOD_NUM_62)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_HBMS_CFG_MOD_CELL_VOL_NUM_63)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_HBMS_CFG_MOD_TEMP_NUM_64)

        return True

    def _read_input_hbms_bams_60_119_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_input(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_str(buf, pos, dic[sn],
                             PDUID.REAL_HBMS_BAMS_HEAP_SW_VER_60_63, 8)
        pos = self._read_str(buf, pos, dic[sn],
                             PDUID.REAL_HBMS_BAMS_HEAP_SERICAL_NUM_64_70, 14)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_HBMS_BAMS_HEAP_PACK_NUM_71)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_HBMS_BAMS_HEAP_PACK_ONELINE_NUM_72)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_HBMS_BAMS_HEAP_RELAY_STATUS_WORD_73_74,
                               signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_HBMS_BAMS_HEAP_FAULT_STATUS_WORD_75,
                               signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_HBMS_BAMS_HEAP_WARNING_STATUS_WORD_76,
                               signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_HBMS_BAMS_HEAP_PROTECT_STATUS_WORD_77,
                               signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_HBMS_BAMS_HEAP_BUS_PORT_VOL_78,
                               signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_HBMS_BAMS_HEAP_LOAD_PORT_VOL_79,
                               signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_HBMS_BAMS_HEAP_BUS_PORT_CURRENT_80)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_HBMS_BAMS_HEAP_DEBUG_DATA_81,
                               signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_HBMS_BAMS_HEAP_DISCHG_ENABLE_82,
                               signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_HBMS_BAMS_HEAP_ALLOW_MIN_DISCHG_VOL_83,
                               signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_HBMS_BAMS_HEAP_ALLOW_MIN_CHG_VOL_84,
                               signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_HBMS_BAMS_HEAP_ALLOW_MAX_DISCHG_CURRENT_85,
                               signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_HBMS_BAMS_HEAP_ALLOW_MAX_CHG_CURRENT_86,
                               signed=False)
        return True

    def _read_input_hbms_bcu_60_119_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_input(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_str(buf, pos, dic[sn],
                             PDUID.REAL_HBMS_BCU_SW_VER_60_61, 4)
        pos = self._read_int8(buf,
                              pos,
                              dic[sn],
                              PDUID.REAL_HBMS_BCU_SW_VER_62_63,
                              count=4)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_HBMS_BCU_CUR_MOD_NUM_64)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_HBMS_BCU_CELL_NUM_65)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_HBMS_BCU_MOD_TEMP_66)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_HBMS_BCU_CELL_NUM_67)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_HBMS_BCU_TEMP_NUM_68)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_R_L_ONLINE_NUM_69,
                               signed=False,
                               auto_add_pos=False)
        pos = self._read_int8(buf, pos, dic[sn],
                              PDUID.REAL_HBMS_BCU_R_L_ONLINE_NUM_69_H)
        pos = self._read_int8(buf, pos, dic[sn],
                              PDUID.REAL_HBMS_BCU_R_L_ONLINE_NUM_69_L)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_JOB_STATE_70,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_BREAKER_STATE_71,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_CTL_STATE_72,
                               signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_HBMS_BCU_BUS_VOL_73)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_HBMS_BCU_LOAD_VOL_74)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_HBMS_BCU_NEG_BUS_VOL_75)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_HBMS_BCU_BUS_CURR_76)
        pos = self._read_int32(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_BAT_77_78,
                               signed=False)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_HBMS_BCU_POWER_79)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_SOC_80,
                               signed=False,
                               auto_add_pos=False)
        pos = self._read_int8(buf, pos, dic[sn], PDUID.REAL_HBMS_BCU_SOC_80_H)
        pos = self._read_int8(buf, pos, dic[sn], PDUID.REAL_HBMS_BCU_SOC_80_L)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_SOH_81,
                               signed=False)
        pos = self._read_int32(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_CHG_ADD_POWER_82_83,
                               signed=False)
        pos = self._read_int32(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_DCHG_ADD_POWER_84_85,
                               signed=False)
        pos = self._read_int32(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_CHG_ADD_AH_86_87,
                               signed=False)
        pos = self._read_int32(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_DCHG_ADD_AH_88_89,
                               signed=False)
        pos = self._read_int32(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_CUR_Allow_CHG_POWER_90_91,
                               signed=False)
        pos = self._read_int32(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_CUR_Allow_DCHG_POWER_92_93,
                               signed=False)
        pos = self._read_int32(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_CUR_Allow_CHG_CAP_94_95,
                               signed=False)
        pos = self._read_int32(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_CUR_Allow_DCHG_CAP_96_97,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_SYS_CAP_98,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_REMAIN_CAP_99,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_CYCLE_ADD_TIMES_100,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_DCHG_STATE_101,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_MIN_DCHG_VOL_102,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_MIN_CHG_VOL_103,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_MIN_DCHG_CURR_104,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_MIN_CHG_CURR_105,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_FAN_SPEED_STATE_106,
                               signed=False,
                               auto_add_pos=False)
        pos = self._read_int8(buf, pos, dic[sn],
                              PDUID.REAL_HBMS_BCU_FAN_SPEED_STATE_106_H)
        pos = self._read_int8(buf, pos, dic[sn],
                              PDUID.REAL_HBMS_BCU_FAN_SPEED_STATE_106_L)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_FAN_FAULT_107,
                               signed=False)
        pos = self._read_int32(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_BALENCE_108_109,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_POS_RES_110,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_NEG_RES_111,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_DC_RES_112,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_SELF_CHECK_113,
                               signed=False)
        pos = self._read_int8(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_FAULT_114_119,
                               count=12,
                               auto_add_pos=False)
        pos = self._read_int32(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_WARN_114_115,
                               signed=False)
        pos = self._read_int32(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_PROTECT_116_117,
                               signed=False)
        pos = self._read_int32(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_FAULT_118_119,
                               signed=False)
        return True

    def _read_input_hbms_bcu_120_179_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_input(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_CELL_MAX_VOL_120,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_MAX_VOL_MOD_NO_121,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_MAX_VOL_CELL_NO_122,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_MIN_VOL_NO_123,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_124,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_125,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_126)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_127,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_128,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_129)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_130,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_131,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_132)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_133)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_134,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_135,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_136,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BCU_137)
        pos = self._read_str(buf,
                            pos,
                            dic[sn],
                            PDUID.REAL_HBMS_BCU_SN_138_142,
                            10)
        return True

    def _read_input_hbms_bmu_60_119_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_input(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BMU_CELL_VOL_60_89,
                               count=30)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_HBMS_BMU_CELL_TEMP_90_113,
                               count=24)
        pos = self._read_str(buf,
                            pos,
                            dic[sn],
                            PDUID.REAL_HBMS_BMU_SN_114_118,
                            10)
        return True

    # debug命令构造器
    def _debug_builder(self, *args):
        # slave, code, addr, count, data
        slave_id: int = args[0]
        func_code: int = args[1]
        start: int = args[2]
        count: int = args[3]
        value: bytes = args[4]
        if func_code == FUN_CODE_READ_HOLDING:
            return self._cmd_format_read_holding(slave_id, start, count)
        elif func_code == FUN_CODE_READ_INPUT:
            return self._cmd_format_read_input(slave_id, start, count)
        elif func_code == FUN_CODE_READ_PRODUCT:
            return self._cmd_format_read_product(slave_id, start, count)
        elif func_code == FUN_CODE_WRITE_SINGLE:
            if value != None and len(value) == 2:
                return self._cmd_format_write_single(slave_id, start, value)
        elif func_code == FUN_CODE_WRITE_MULTIPLE:
            if value != None and len(value) % 2 == 0 and len(value) <= 248:
                return self._cmd_format_write_multiple(slave_id, start, value)
        else:
            pass

    def _debug_paraser(self, buf: bytes, *args):
        return buf


if __name__ == "__main__":
    protocol = Protocol()
    # cmd = protocol._cmd_format_write_multiple(0x11,0,b'123456789')
    # for i in cmd:print(hex(i))
    value = b'\x11\x03\x43\x45\x32\x30\x34\x39\x47\x31\x32\x33\x00\x14\x00\x03\x00\x01\x00\x02\x00\x03\x32\x8F'
    result = protocol._cmd_parasing_read_common(value)
    print(result)
