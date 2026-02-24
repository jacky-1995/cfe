from protocol import onephaseprotocol as opt
from bean.cmddefine import CmdType, Cmd
from enum import Enum, auto

LEN_FW_VER = 6
LEN_ARM_FW_VER = 10


class PDUID(Enum):
    POLL_PARM_1000_1059 = auto()
    POLL_PARM_1060_1119 = auto()
    POLL_PARM_1120_1179 = auto()

    POLL_PARM_4500_4559 = auto()


    POLL_REAL_1000_1059 = auto()
    POLL_REAL_1060_1119 = auto()
    POLL_REAL_1120_1179 = auto()
    POLL_REAL_1180_1239 = auto()
    POLL_REAL_1240_1299 = auto()
    POLL_REAL_1300_1359 = auto()
    POLL_REAL_1360_1419 = auto()

    VIRTUAL_INDU_PERCENT = auto()
    VIRTUAL_CAP_PERCENT = auto()

    PARM_THR_EN_SYSTEM_1000 = auto()
    PARM_THR_EN_SYSTEM_1000_0 = auto()
    PARM_THR_EN_SYSTEM_1000_1 = auto()
    PARM_THR_EN_SYSTEM_1000_2 = auto()
    PARM_THR_EN_SYSTEM_1000_3 = auto()
    PARM_THR_EN_SYSTEM_1000_4 = auto()
    PARM_THR_EN_SYSTEM_1000_5 = auto()
    PARM_THR_EN_SYSTEM_1000_6 = auto()
    PARM_THR_EN_SYSTEM_1000_7 = auto()
    PARM_THR_EN_SYSTEM_1000_8 = auto()
    PARM_THR_EN_SYSTEM_1000_9 = auto()
    PARM_THR_EN_SYSTEM_1000_10 = auto()
    PARM_THR_EN_SYSTEM_1000_11 = auto()
    PARM_THR_EN_SYSTEM_1000_12 = auto()
    PARM_THR_EN_SYSTEM_1000_13 = auto()
    PARM_THR_EN_SYSTEM_1000_14 = auto()
    PARM_THR_EN_SYSTEM_1000_15 = auto()
    PARM_THR_CMD_SAVE_1001 = auto()
    PARM_THR_ACT_RATE_ORDER_1002 = auto()
    PARM_THR_REACT_RATE_ORDER_1003 = auto()
    PARM_THR_PF_1004 = auto()

    PARM_THR_PV_START_VOL_1006 = auto()
    PARM_THR_GRID_CONNECT_TIME_1007 = auto()
    PARM_THR_GRID_RECONNECT_TIME_1008 = auto()
    PARM_THR_ON_GRID_CONNECT_SLOPE_1009 = auto()
    PARM_THR_COM_BAUD_RATE_1010 = auto()
    PARM_THR_ON_GRID_RECONNECT_SLOPE_1011 = auto()
    PARM_THR_INV_MODULE_1012_1013 = auto()
    PARM_THR_INV_MODULE_HIGH_1012 = auto()
    PARM_THR_INV_MODULE_HIGH_1012_12_15_A = auto()
    PARM_THR_INV_MODULE_HIGH_1012_12_15_A_FOR_SET = auto()
    PARM_THR_INV_MODULE_LOW_1013 = auto()
    PARM_THR_INV_MODULE_LOW_1013_0_7_S = auto()
    PARM_THR_INV_MODULE_LOW_1013_0_7_S_FOR_SET = auto()
    PARM_THR_FLASH_START_1014 = auto()
    PARM_THR_ERASH_FLASH_1015 = auto()

    PARM_THR_EN_METER_FAIL_1017 = auto()
    PARM_THR_GRID_VOL_LOW_LIMIT1_1018 = auto()
    PARM_THR_GRID_VOL_HIGH_LIMIT1_1019 = auto()
    PARM_THR_GRID_FREQ_LOW_LIMIT1_1020 = auto()
    PARM_THR_GRID_FREQ_HIGH_LIMIT1_1021 = auto()
    PARM_THR_GRID_VOL_LOW_LIMIT2_1022 = auto()
    PARM_THR_GRID_VOL_HIGH_LIMIT2_1023 = auto()
    PARM_THR_GRID_FREQ_LOW_LIMIT2_1024 = auto()
    PARM_THR_GRID_FREQ_HIGH_LIMIT2_1025 = auto()
    PARM_THR_GRID_VOL_LOW_LIMIT3_1026 = auto()
    PARM_THR_GRID_VOL_HIGH_LIMIT3_1027 = auto()
    PARM_THR_GRID_FREQ_LOW_LIMIT3_1028 = auto()
    PARM_THR_GRID_FREQ_HIGH_LIMIT3_1029 = auto()
    PARM_THR_GRID_LOW_VOL_LIMIT_GRID_CONNECT_1030 = auto()
    PARM_THR_GRID_HIGH_VOL_LIMIT_GRID_CONNECT_1031 = auto()
    PARM_THR_GRID_LOW_FREQ_LIMIT_GRID_CONNECT_1032 = auto()
    PARM_THR_GRID_HIGH_FREQ_LIMIT_GRID_CONNECT_1033 = auto()
    PARM_THR_GRID_VOL_LOW_LIMIT_TIME1_1034 = auto()
    PARM_THR_GRID_VOL_HIGH_LIMIT_TIME1_1035 = auto()
    PARM_THR_GRID_VOL_LOW_LIMIT_TIME2_1036 = auto()
    PARM_THR_GRID_VOL_HIGH_LIMIT_TIME2_1037 = auto()
    PARM_THR_GRID_FREQ_LOW_LIMIT_TIME1_1038 = auto()
    PARM_THR_GRID_FREQ_HIGH_LIMIT_TIME1_1039 = auto()
    PARM_THR_GRID_FREQ_LOW_LIMIT_TIME2_1040 = auto()
    PARM_THR_GRID_FREQ_HIGH_LIMIT_TIME2_1041 = auto()
    PARM_THR_VOL_PROTECT_10_MIN_1042 = auto()
    PARM_THR_PF_MODEL_1043 = auto()
    PARM_THR_REACT_RATE_ORDER_1044 = auto()
    PARM_THR_OVER_FREQ_DERAT_START_POINT_1045 = auto()
    PARM_THR_OVER_FREQ_DERAT_SLOP_1046 = auto()
    PARM_THR_Q_LOCK_IN_POWER_1047 = auto()

    PARM_THR_PF_LOCK_IN_VOL_1049 = auto()
    PARM_THR_PF_LOCK_OUT_VOL_1050 = auto()
    PARM_THR_UNDER_FREQ_DERAT_SLOPE_1051 = auto()
    PARM_THR_VOL_REACT_DELAY_TIME_1052 = auto()
    PARM_THR_OVER_FREQ_DELAY_TIME_1053 = auto()
    PARM_THR_PF_LIMIT_LINE_POINT1_LOAD_PER_1054 = auto()
    PARM_THR_PF_LIMIT_LINE_POINT1_PF_1055 = auto()
    PARM_THR_PF_LIMIT_LINE_POINT2_LOAD_PER_1056 = auto()
    PARM_THR_PF_LIMIT_LINE_POINT2_PF_1057 = auto()
    PARM_THR_PF_LIMIT_LINE_POINT3_LOAD_PER_1058 = auto()
    PARM_THR_PF_LIMIT_LINE_POINT3_PF_1059 = auto()
    PARM_THR_PF_LIMIT_LINE_POINT4_LOAD_PER_1060 = auto()
    PARM_THR_PF_LIMIT_LINE_POINT4_PF_1061 = auto()
    PARM_THR_EN_BACK_FLOW_ANTI_1062 = auto()
    PARM_THR_BACK_FLOW_POWER_RATE_1063 = auto()
    PARM_THR_UNDER_FREQ_DERAT_START_POINT_1064 = auto()
    PARM_THR_UNDER_FREQ_DERAT_END_POINT_1065 = auto()
    PARM_THR_OVER_FREQ_DERAT_END_POINT_1066 = auto()
    PARM_THR_UNDER_FREQ_DERAT_DELAY_1067 = auto()
    PARM_THR_EN_VPP_PROTOCOL_1068 = auto()
    PARM_THR_OVER_FREQ_DERAT_STOP_POINT_1069 = auto()
    PARM_THR_OVER_FREQ_DERAT_RECOVER_DELAY_TIME_1070 = auto()
    PARM_THR_EN50549_ZERO_CURR_STATIC_LOW_VOL_1071 = auto()
    PARM_THR_EN50549_ZERO_CURR_STATIC_HIGH_VOL_1072 = auto()
    PARM_THR_POWER_ON_FREQ_RECOVER_POINT_1073 = auto()
    PARM_THR_UNDER_FREQ_DERAT_STOP_POINT_1074 = auto()
    PARM_THR_UNDER_FREQ_DERAT_RECOVER_DELAY_1075 = auto()
    PARM_THR_LOCAL_CMD_1076 = auto()
    PARM_THR_PV_INPUT_MODE_1077 = auto()
    PARM_THR_LOAD_FIRST_STOP_SOC_1078 = auto()
    PARM_THR_AC_HIGH_ACT_POWER_DERAT_DELAY_1079 = auto()
    PARM_THR_BAT_TYPE_1080 = auto()
    PARM_THR_GENERATOR_TYPE_1081 = auto()
    PARM_THR_GENERATOR_MODE_1082 = auto()
    PARM_THR_GENERATOR_SOC_START_1083 = auto()
    PARM_THR_GENERATOR_SOC_END_1084 = auto()
    PARM_THR_BAT_VOL_START_1085 = auto()
    PARM_THR_BAT_VOL_END_1086 = auto()
    PARM_THR_DRY_CTL_1087 = auto()
    PARM_THR_LEAD_ACID_MAX_CHG_CURR_1088 = auto()
    PARM_THR_BAT_LV_1089 = auto()
    PARM_THR_BAT_CV_1090 = auto()
    PARM_THR_LEAD_ACID_NUM_1091 = auto()

    PARM_THR_EN_DRMS_1093 = auto()
    PARM_THR_CT_MODE_1094 = auto()
    PARM_THR_BAT_FIRST_1095 = auto()
    PARM_THR_CHG_POWER_PER_1096 = auto()
    PARM_THR_DCHG_POWER_PER_1097 = auto()
    PARM_THR_AGING_TEST_CMD_1098 = auto()

    PARM_THR_EN_BYPASS_MODE_1100 = auto()
    PARM_THR_EN_N_PE_1101 = auto()
    PARM_SET_EXPORT_LIMIT_VALUE_1102 = auto()
    PARM_EXPORT_LIMIT_SWITCH_1103 = auto()
    PARM_THR_EN_THREE_P_FLOW_ANTI_1104 = auto()
    PARM_THR_EN_OFF_GRID_1105 = auto()
    PARM_THR_ON_GRID_NOMAL_VOL_1106 = auto()
    PARM_THR_ON_GRID_NOMAL_FREQ_1107 = auto()
    PARM_THR_DCHG_POWER_RATE_1108 = auto()
    PARM_THR_DCHG_STOP_SOC_1109 = auto()
    PARM_THR_CHG_POWER_RATE_1110 = auto()
    PARM_THR_CHG_STOP_SOC_1111 = auto()
    PARM_THR_EN_AC_CHG_1112 = auto()
    PARM_THR_CHG_START_TIME0_1113 = auto()
    PARM_THR_CHG_END_TIME0_1114 = auto()
    PARM_THR_CHG_START_TIME1_1115 = auto()
    PARM_THR_CHG_END_TIME1_1116 = auto()
    PARM_THR_REACT_POWER_COM_EN_1117 = auto()
    PARM_THR_DCHG_START_TIME0_1118 = auto()
    PARM_THR_DCHG_END_TIME0_1119 = auto()
    PARM_THR_DCHG_START_TIME1_1120 = auto()
    PARM_THR_DCHG_END_TIME1_1121 = auto()
    PARM_THR_FORCE_DCHG_EN_1122 = auto()
    PARM_THR_FORCE_CHG_EN_1123 = auto()
    PARM_THR_BAT_MAINTENANCE_MODE_1124 = auto()
    PARM_THR_LORA_SETTING_1125 = auto()
    PARM_THR_METER_DIRECT_1126 = auto()
    PARM_THR_GRID_HV_DERAT_START_POINT_1127 = auto()
    PARM_THR_GRID_HV_DERAT_END_POINT_1128 = auto()
    PARM_THR_GRID_HV_DERAT_END_POWER_1129 = auto()
    PARM_THR_IMPORT_CURR_LIMIT_1130 = auto()
    PARM_THR_IMPORT_CURR_LIMIT_EN_1131 = auto()
    PARM_THR_INV_MODULE_1132_1133 = auto()
    PARM_THR_INV_MODULE_HIGH_1132 = auto()
    PARM_THR_INV_MODULE_HIGH_1132_12_15_A = auto()
    PARM_THR_INV_MODULE_HIGH_1132_FOR_SET = auto()
    PARM_THR_INV_MODULE_LOW_1133 = auto()
    PARM_THR_INV_MODULE_LOW_1133_0_7_S = auto()
    PARM_THR_INV_MODULE_LOW_1133_FOR_SET = auto()
    PARM_THR_WORK_MODE_SWITCH_1134 = auto()
    PARM_THR_SOC_BASE_1141 = auto()
    PARM_THR_EMS_WORK_MODE_1142 = auto()
    PARM_THR_EMS_CAN_ADDR_1143 = auto()

    PARM_THR_ADJ_PV1_VOL_4500 = auto()
    PARM_THR_ADJ_PV2_VOL_4501 = auto()
    PARM_THR_ADJ_PV1_CURR_4502 = auto()
    PARM_THR_ADJ_PV2_CURR_4503 = auto()

    PARM_THR_ADJ_INV_W_4508_4509 = auto()
    PARM_THR_ADJ_INV_W_HIGH_4508 = auto()
    PARM_THR_ADJ_INV_W_LOW_4509 = auto()

    PARM_THR_ADJ_AUTO_PROOF_4511 = auto()
    PARM_THR_PRODUCT_MODE_4512 = auto()

    PARM_THR_ADJ_GRID_VOL_RS_4513 = auto()
    PARM_THR_ADJ_GRID_VOL_ST_4514 = auto()
    PARM_THR_ADJ_GRID_VOL_TR_4515 = auto()

    PARM_THR_ADJ_BUS_VOL_4524 = auto()

    PARM_THR_EN_AUTO_TEST_4527 = auto()

    PARM_THR_ADJ_BAT_VOL_4533 = auto()

    PARM_THR_ADJ_INV_CHG_POWER_4536 = auto()

    PARM_THR_ADJ_BAT_CURR_4540 = auto()
    PARM_THR_ADJ_INV_CURR_R_4541 = auto()
    PARM_THR_ADJ_INV_CURR_S_4542 = auto()
    PARM_THR_ADJ_INV_CURR_T_4543 = auto()

    REAL_BASE_PV1_VOL_1001 = auto()
    REAL_BASE_PV2_VOL_1002 = auto()

    REAL_BASE_PV1_CURR_1009 = auto()
    REAL_BASE_PV2_CURR_1010 = auto()

    REAL_BASE_PV1_POWER_1017_1018 = auto()
    REAL_BASE_PV2_POWER_1019_1020 = auto()
    REAL_BASE_PV_POWER_1033_1034 = auto()

    REAL_BASE_GRID_SYS_STATUS_1060 = auto()
    REAL_BASE_GRID_R_LINE_VOL_1061 = auto()
    REAL_BASE_GRID_S_LINE_VOL_1062 = auto()
    REAL_BASE_GRID_T_LINE_VOL_1063 = auto()
    REAL_BASE_GRID_R_OP_CURR_1064 = auto()
    REAL_BASE_GRID_S_OP_CURR_1065 = auto()
    REAL_BASE_GRID_T_OP_CURR_1066 = auto()
    REAL_BASE_GRID_FREQ_1067 = auto()
    REAL_BASE_GRID_PF_1068 = auto()
    REAL_BASE_GRID_OP_POWER_1069_1070 = auto()
    REAL_BASE_GRID_OP_POWER_1071_1072 = auto()
    REAL_BASE_GRID_POWER_VA_1073_1074 = auto()
    REAL_BASE_SYS_MODE_1075 = auto()
    REAL_BASE_INVERTER_STATUS_1076 = auto()
    REAL_BASE_START_DELAY_TIME_1077 = auto()

    REAL_BASE_GRID_MC_POWER_W_1079_1080 = auto()
    REAL_BASE_GRID_MC_POWER_W_1081_1082 = auto()
    REAL_BASE_GRID_R_MC_POWER_W_1083 = auto()
    REAL_BASE_GRID_S_MC_POWER_W_1084 = auto()
    REAL_BASE_GRID_T_MC_POWER_W_1085 = auto()
    REAL_BASE_GRID_R_LOAD_POWER_W_1086 = auto()
    REAL_BASE_GRID_S_LOAD_POWER_W_1087 = auto()
    REAL_BASE_GRID_T_LOAD_POWER_W_1088 = auto()
    REAL_BASE_GRID_ALL_LOAD_POWER_W_1089_1090 = auto()
    REAL_BASE_GRID_R_OP_POWER_W_1091 = auto()
    REAL_BASE_GRID_S_OP_POWER_W_1092 = auto()
    REAL_BASE_GRID_T_OP_POWER_W_1093 = auto()

    REAL_BASE_PARA_OUTPUT_MODE_1097 = auto()
    REAL_BASE_PARA_ID_1098 = auto()
    REAL_BASE_PARA_ID_HIGH_1098 = auto()
    REAL_BASE_PARA_ID_LOW_1098 = auto()

    REAL_BASE_DCBUS_VOLT_P_1101 = auto()
    REAL_BASE_DCBUS_VOLT_N_1102 = auto()

    REAL_BASE_BAT_PRI_1120 = auto()
    REAL_BASE_BAT_TYPE_1121 = auto()
    REAL_BASE_BAT_AUTO_PROOF_ADJ_CMD_1122 = auto()
    REAL_BASE_BAT_FLASH_ERASE_AGING_OK_1123 = auto()
    REAL_BASE_DC_DC_STATUS_1124 = auto()
    REAL_BASE_BAT_SYS_SET_EN_1125 = auto()
    REAL_BASE_BAT_DC_DSP_WORK_MODE_1126 = auto()
    REAL_BASE_BAT_Internal_Temp_1127 = auto()
    REAL_BASE_BAT_INV_TEMP_1128 = auto()
    REAL_BASE_BAT_BOOST_TEMP_1129 = auto()
    REAL_BASE_BAT_BUCK_BOOST_TEMP_1130 = auto()
    REAL_BASE_BAT_VOL_1131 = auto()
    REAL_BASE_BAT_SOC_1132 = auto()
    REAL_BASE_BAT_DSP_BAT_SAMPLE_VOL_1133 = auto()
    REAL_BASE_BAT_DC_DSP_BUS_VOL_1134 = auto()
    REAL_BASE_BAT_INV_DSP_BUS_VOL_1135 = auto()
    REAL_BASE_BAT_BULK_BOOST_DCHG_W_1136_1137 = auto()
    REAL_BASE_BAT_BULK_BOOST_CHG_W_1138_1139 = auto()
    REAL_BASE_BAT_BULK_BOOST_CURRENT_1140 = auto()

    REAL_BASE_EPS_OFF_GRID_NORMAL_FREQ_1180 = auto()
    REAL_BASE_EPS_R_OFF_GRID_VOL_RMS_1181 = auto()
    REAL_BASE_EPS_S_OFF_GRID_VOL_RMS_1182 = auto()
    REAL_BASE_EPS_T_OFF_GRID_VOL_RMS_1183 = auto()
    REAL_BASE_EPS_R_OFF_GRID_CURR_RMS_1184 = auto()
    REAL_BASE_EPS_S_OFF_GRID_CURR_RMS_1185 = auto()
    REAL_BASE_EPS_T_OFF_GRID_CURR_RMS_1186 = auto()
    REAL_BASE_EPS_R_OFF_GRID_VA_1187_1188 = auto()
    REAL_BASE_EPS_S_OFF_GRID_VA_1189_1190 = auto()
    REAL_BASE_EPS_T_OFF_GRID_VA_1191_1192 = auto()

    REAL_BASE_POW_TO_GRID_REACTIVE_1240_1241 = auto()

    REAL_BASE_POW_METER2_ACTIVE_POWER_1244_1245 = auto()
    REAL_BASE_POW_SYS_POWER_1246_1247 = auto()
    REAL_BASE_POW_SELF_POWER_1248_1249 = auto()

    REAL_BASE_FAULT_SYS_1300_1307 = auto()
    REAL_BASE_FAULT_SYS_WORD0_1300 = auto()
    REAL_BASE_FAULT_SYS_WORD1_1301 = auto()
    REAL_BASE_FAULT_SYS_WORD2_1302 = auto()
    REAL_BASE_FAULT_SYS_WORD3_1303 = auto()
    REAL_BASE_FAULT_SYS_WORD4_1304 = auto()
    REAL_BASE_FAULT_SYS_WORD5_1305 = auto()
    REAL_BASE_FAULT_SYS_WORD6_1306 = auto()
    REAL_BASE_FAULT_SYS_WORD7_1307 = auto()
    REAL_BASE_FAULT_SYS_WORD8_1308 = auto()
    REAL_BASE_FAULT_AUTO_TEST_STATUS_1309 = auto()
    REAL_BASE_FAULT_AUTO_TEST_STEP_1310 = auto()
    REAL_BASE_FAULT_AUTO_TEST_DEF_VF_1311 = auto()
    REAL_BASE_FAULT_AUTO_TEST_DEF_TIME_1312 = auto()
    REAL_BASE_FAULT_AUTO_TEST_VF_NOW_1313 = auto()
    REAL_BASE_FAULT_AUTO_TEST_VF_VAL_1314 = auto()
    REAL_BASE_FAULT_AUTO_TEST_FAULT_VAL_1315 = auto()
    REAL_BASE_FAULT_AUTO_TEST_BREAK_TIME_1316 = auto()
    REAL_BASE_FAULT_FW_VER_1317_1319 = auto()
    REAL_BASE_FAULT_ARM_FW_VER_1320_1324 = auto()
    REAL_BASE_AC_DSP_SUB_VER_1325 = auto()
    REAL_BASE_DC_DSP_SUB_VER_1326 = auto()
    REAL_BASE_ARM_SUB_VER_1327 = auto()
    REAL_BASE_FAULT_SYS_1333_1340 = auto()
    REAL_BASE_FAULT_SYS_WORD0_1333 = auto()
    REAL_BASE_FAULT_SYS_WORD1_1334 = auto()
    REAL_BASE_FAULT_SYS_WORD2_1335 = auto()
    REAL_BASE_FAULT_SYS_WORD3_1336 = auto()
    REAL_BASE_FAULT_SYS_WORD4_1337 = auto()
    REAL_BASE_FAULT_SYS_WORD5_1338 = auto()
    REAL_BASE_FAULT_SYS_WORD6_1339 = auto()
    REAL_BASE_FAULT_SYS_WORD7_1340 = auto()
    REAL_BASE_FAULT_SYS_WORD8_1341 = auto()
    REAL_BASE_ARM_FW_VER_1333_1336 = auto()
    REAL_BASE_ARM_FW_VER_1337_1340 = auto()
    REAL_BASE_ARM_FW_VER_1341_1344 = auto()

    REAL_BASE_ENERGY_TODAY_1360_1361 = auto()
    REAL_BASE_ENERGY_TTL_1362_1363 = auto()
    REAL_BASE_ENERGY_TIME_TTL_1364_1365 = auto()
    REAL_BASE_ENERGY_PV1_TODAY_1366_1367 = auto()
    REAL_BASE_ENERGY_PV1_TTL_1368_1369 = auto()
    REAL_BASE_ENERGY_PV2_TODAY_1370_1371 = auto()
    REAL_BASE_ENERGY_PV2_TTL_1372_1373 = auto()
    REAL_BASE_ENERGY_PV_TTL_1374_1375 = auto()
    REAL_BASE_ENERGY_AC_CHG_TODAY_1376_1377 = auto()
    REAL_BASE_ENERGY_AC_CHG_TTL_1378_1379 = auto()
    REAL_BASE_ENERGY_USER_TODAY_1380_1381 = auto()
    REAL_BASE_ENERGY_USER_TTL_1382_1383 = auto()
    REAL_BASE_ENERGY_GRID_TODAY_1384_1385 = auto()
    REAL_BASE_ENERGY_GRID_TTL_1386_1387 = auto()
    REAL_BASE_ENERGY_DCHG1_TODAY_1388_1389 = auto()
    REAL_BASE_ENERGY_DCHG1_TTL_1390_1391 = auto()
    REAL_BASE_ENERGY_CHG1_TODAY_1392_1393 = auto()
    REAL_BASE_ENERGY_CHG1_TTL_1394_1395 = auto()
    REAL_BASE_ENERGY_LOCAL_LOAD_TODAY_1396_1397 = auto()
    REAL_BASE_ENERGY_LOCAL_LOAD_TTL_1398_1399 = auto()
    REAL_BASE_ENERGY_TO_GRID_TODAY_1400_1401 = auto()
    REAL_BASE_ENERGY_TO_GRID_TTL_1402_1403 = auto()
    REAL_BASE_ENERGY_SYS_TODAY_1404_1405 = auto()
    REAL_BASE_ENERGY_SYS_TTL_1406_1407 = auto()
    REAL_BASE_ENERGY_SELF_TODAY_1408_1409 = auto()
    REAL_BASE_ENERGY_SELF_TTL_1410_1411 = auto()
    REAL_BASE_ENERGY_PV_TODAY_1412_1413 = auto()
    REAL_BASE_ENERGY_METER3_TODAY_1414_1415 = auto()
    REAL_BASE_ENERGY_METER3_TOTAL_1416_1417 = auto()


class Protocol(opt.Protocol):

    def get_cmd_dic(self):
        if not self._cmd_dic:
            cmd_list = (
                # holding
                Cmd(
                    opt.PDUID.POLL_PARM_0_59, CmdType.POLL_PARM_NEED,
                    lambda *args: self._cmd_format_read_holding(
                        self.slave_id, 0, 60),
                    self._read_holding_0_59_paraser),
                Cmd(
                    opt.PDUID.POLL_PARM_60_119, CmdType.POLL_PARM,
                    lambda *args: self._cmd_format_read_holding(
                        self.slave_id, 60, 60),
                    self._read_holding_60_119_paraser),
                Cmd(
                    opt.PDUID.POLL_PARM_180_239, CmdType.POLL_PARM,
                    lambda *args: self._cmd_format_read_holding(
                        self.slave_id, 180, 60),
                    self._read_holding_180_239_paraser),
                Cmd(
                    opt.PDUID.POLL_PARM_240_299, CmdType.POLL_PARM,
                    lambda *args: self._cmd_format_read_holding(
                        self.slave_id, 240, 60),
                    self._read_holding_240_299_paraser),
                Cmd(
                    PDUID.POLL_PARM_1000_1059, CmdType.POLL_PARM,
                    lambda *args: self._cmd_format_read_holding(
                        self.slave_id, 1000, 60),
                    self._read_holding_1000_1059_paraser),
                Cmd(
                    PDUID.POLL_PARM_1060_1119, CmdType.POLL_PARM,
                    lambda *args: self._cmd_format_read_holding(
                        self.slave_id, 1060, 60),
                    self._read_holding_1060_1119_paraser),
                Cmd(
                    PDUID.POLL_PARM_1120_1179, CmdType.POLL_PARM,
                    lambda *args: self._cmd_format_read_holding(
                        self.slave_id, 1120, 60),
                    self._read_holding_1120_1179_paraser),
                Cmd(
                    PDUID.POLL_PARM_4500_4559, CmdType.POLL_PARM,
                    lambda *args: self._cmd_format_read_holding(
                        self.slave_id, 4500, 60),
                    self._read_holding_4500_4559_paraser),
                # input
                Cmd(
                    opt.PDUID.POLL_REAL_0_59, CmdType.POLL_REAL,
                    lambda *args: self._cmd_format_read_input(
                        self.slave_id, 0, 60), self._read_input_0_59_paraser),
                Cmd(
                    opt.PDUID.POLL_REAL_HBMS_BCU_60_119, CmdType.POLL_REAL_IF_NEED,
                    lambda *args: self._cmd_format_read_input(
                        args[0], args[1], 60),
                    self._read_input_hbms_bcu_60_119_paraser),
                Cmd(
                    opt.PDUID.POLL_REAL_400_419, CmdType.POLL_REAL,
                    lambda *args: self._cmd_format_read_input(
                        self.slave_id, 400, 20), self._read_input_400_419_paraser),
                Cmd(
                    PDUID.POLL_REAL_1000_1059, CmdType.POLL_REAL,
                    lambda *args: self._cmd_format_read_input(
                        self.slave_id, 1000, 60),
                    self._read_input_1000_1059_paraser),
                Cmd(
                    PDUID.POLL_REAL_1060_1119, CmdType.POLL_REAL,
                    lambda *args: self._cmd_format_read_input(
                        self.slave_id, 1060, 60),
                    self._read_input_1060_1119_paraser),
                Cmd(
                    PDUID.POLL_REAL_1120_1179, CmdType.POLL_REAL,
                    lambda *args: self._cmd_format_read_input(
                        self.slave_id, 1120, 60),
                    self._read_input_1120_1179_paraser),
                Cmd(
                    PDUID.POLL_REAL_1180_1239, CmdType.POLL_REAL,
                    lambda *args: self._cmd_format_read_input(
                        self.slave_id, 1180, 60),
                    self._read_input_1180_1239_paraser),
                Cmd(
                    PDUID.POLL_REAL_1240_1299, CmdType.POLL_REAL,
                    lambda *args: self._cmd_format_read_input(
                        self.slave_id, 1240, 60),
                    self._read_input_1240_1299_paraser),
                Cmd(
                    PDUID.POLL_REAL_1300_1359, CmdType.POLL_REAL,
                    lambda *args: self._cmd_format_read_input(
                        self.slave_id, 1300, 60),
                    self._read_input_1300_1359_paraser),
                Cmd(
                    PDUID.POLL_REAL_1360_1419, CmdType.POLL_REAL,
                    lambda *args: self._cmd_format_read_input(
                        self.slave_id, 1360, 60),
                    self._read_input_1360_1419_paraser))
            self._cmd_dic = {cmd.id: cmd for cmd in cmd_list}
            self.add_active_call_cmd()

        return self._cmd_dic

    def add_active_call_cmd(self):
        # single
        super().add_active_call_cmd()
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_EN_SYSTEM_1000,
                                   1000,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_EN_SYSTEM_1000_0,
                                   1000,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_EN_SYSTEM_1000_1,
                                   1000,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_EN_SYSTEM_1000_2,
                                   1000,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_EN_SYSTEM_1000_3,
                                   1000,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_EN_SYSTEM_1000_4,
                                   1000,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_EN_SYSTEM_1000_5,
                                   1000,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_EN_SYSTEM_1000_6,
                                   1000,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_EN_SYSTEM_1000_7,
                                   1000,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_EN_SYSTEM_1000_8,
                                   1000,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_EN_SYSTEM_1000_9,
                                   1000,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_EN_SYSTEM_1000_10,
                                   1000,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_EN_SYSTEM_1000_11,
                                   1000,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_EN_SYSTEM_1000_12,
                                   1000,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_EN_SYSTEM_1000_13,
                                   1000,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_EN_SYSTEM_1000_14,
                                   1000,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_EN_SYSTEM_1000_15,
                                   1000,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_CMD_SAVE_1001,
                                   1001,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_ACT_RATE_ORDER_1002,
                                   1002,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_REACT_RATE_ORDER_1003,
                                   1003,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_PF_1004,
                                   1004,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_PV_START_VOL_1006,
                                   1006,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_GRID_CONNECT_TIME_1007,
                                   1007,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_GRID_RECONNECT_TIME_1008,
                                   1008,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_ON_GRID_CONNECT_SLOPE_1009,
                                   1009,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_COM_BAUD_RATE_1010,
                                   1010,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_ON_GRID_RECONNECT_SLOPE_1011,
                                   1011,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_INV_MODULE_HIGH_1012,
                                   1012,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_THR_INV_MODULE_HIGH_1012_12_15_A_FOR_SET,
                1012,
                signed=False,
                check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_INV_MODULE_LOW_1013,
                                   1013,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_THR_INV_MODULE_LOW_1013_0_7_S_FOR_SET,
                1013,
                signed=False,
                check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_FLASH_START_1014,
                                   1014,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_ERASH_FLASH_1015,
                                   1015,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_EN_METER_FAIL_1017,
                                   1017,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_GRID_VOL_LOW_LIMIT1_1018,
                                   1018,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_GRID_VOL_HIGH_LIMIT1_1019,
                                   1019,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_GRID_FREQ_LOW_LIMIT1_1020,
                                   1020,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_GRID_FREQ_HIGH_LIMIT1_1021,
                                   1021,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_GRID_VOL_LOW_LIMIT2_1022,
                                   1022,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_GRID_VOL_HIGH_LIMIT2_1023,
                                   1023,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_GRID_FREQ_LOW_LIMIT2_1024,
                                   1024,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_GRID_FREQ_HIGH_LIMIT2_1025,
                                   1025,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_GRID_VOL_LOW_LIMIT3_1026,
                                   1026,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_GRID_VOL_HIGH_LIMIT3_1027,
                                   1027,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_GRID_FREQ_LOW_LIMIT3_1028,
                                   1028,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_GRID_FREQ_HIGH_LIMIT3_1029,
                                   1029,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_THR_GRID_LOW_VOL_LIMIT_GRID_CONNECT_1030,
                1030,
                check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_THR_GRID_HIGH_VOL_LIMIT_GRID_CONNECT_1031,
                1031,
                check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_THR_GRID_LOW_FREQ_LIMIT_GRID_CONNECT_1032,
                1032,
                check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_THR_GRID_HIGH_FREQ_LIMIT_GRID_CONNECT_1033,
                1033,
                check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_THR_GRID_VOL_LOW_LIMIT_TIME1_1034,
                1034,
                check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_THR_GRID_VOL_HIGH_LIMIT_TIME1_1035,
                1035,
                check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_THR_GRID_VOL_LOW_LIMIT_TIME2_1036,
                1036,
                check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_THR_GRID_VOL_HIGH_LIMIT_TIME2_1037,
                1037,
                check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_THR_GRID_FREQ_LOW_LIMIT_TIME1_1038,
                1038,
                check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_THR_GRID_FREQ_HIGH_LIMIT_TIME1_1039,
                1039,
                check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_THR_GRID_FREQ_LOW_LIMIT_TIME2_1040,
                1040,
                check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_THR_GRID_FREQ_HIGH_LIMIT_TIME2_1041,
                1041,
                check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_VOL_PROTECT_10_MIN_1042,
                                   1042,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_PF_MODEL_1043,
                                   1043,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_REACT_RATE_ORDER_1044,
                                   1044,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_THR_OVER_FREQ_DERAT_START_POINT_1045,
                1045,
                check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_OVER_FREQ_DERAT_SLOP_1046,
                                   1046,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_Q_LOCK_IN_POWER_1047,
                                   1047,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_PF_LOCK_IN_VOL_1049,
                                   1049,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_PF_LOCK_OUT_VOL_1050,
                                   1050,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_UNDER_FREQ_DERAT_SLOPE_1051,
                                   1051,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_VOL_REACT_DELAY_TIME_1052,
                                   1052,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_OVER_FREQ_DELAY_TIME_1053,
                                   1053,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_THR_PF_LIMIT_LINE_POINT1_LOAD_PER_1054,
                1054,
                check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_PF_LIMIT_LINE_POINT1_PF_1055,
                                   1055,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_THR_PF_LIMIT_LINE_POINT2_LOAD_PER_1056,
                1056,
                check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_PF_LIMIT_LINE_POINT2_PF_1057,
                                   1057,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_THR_PF_LIMIT_LINE_POINT3_LOAD_PER_1058,
                1058,
                check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_PF_LIMIT_LINE_POINT3_PF_1059,
                                   1059,
                                   check_id=PDUID.POLL_PARM_1000_1059))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_THR_PF_LIMIT_LINE_POINT4_LOAD_PER_1060,
                1060,
                check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_PF_LIMIT_LINE_POINT4_PF_1061,
                                   1061,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_EN_BACK_FLOW_ANTI_1062,
                                   1062,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_BACK_FLOW_POWER_RATE_1063,
                                   1063,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_THR_UNDER_FREQ_DERAT_START_POINT_1064,
                1064,
                check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_THR_UNDER_FREQ_DERAT_END_POINT_1065,
                1065,
                check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_THR_OVER_FREQ_DERAT_END_POINT_1066,
                1066,
                check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_UNDER_FREQ_DERAT_DELAY_1067,
                                   1067,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_EN_VPP_PROTOCOL_1068,
                                   1068,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_THR_OVER_FREQ_DERAT_STOP_POINT_1069,
                1069,
                check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_THR_OVER_FREQ_DERAT_RECOVER_DELAY_TIME_1070,
                1070,
                check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_THR_EN50549_ZERO_CURR_STATIC_LOW_VOL_1071,
                1071,
                check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_THR_EN50549_ZERO_CURR_STATIC_HIGH_VOL_1072,
                1072,
                check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_THR_POWER_ON_FREQ_RECOVER_POINT_1073,
                1073,
                check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_THR_UNDER_FREQ_DERAT_STOP_POINT_1074,
                1074,
                check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_THR_UNDER_FREQ_DERAT_RECOVER_DELAY_1075,
                1075,
                check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_LOCAL_CMD_1076,
                                   1076,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_PV_INPUT_MODE_1077,
                                   1077,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_LOAD_FIRST_STOP_SOC_1078,
                                   1078,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_THR_AC_HIGH_ACT_POWER_DERAT_DELAY_1079,
                1079,
                check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_BAT_TYPE_1080,
                                   1080,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_GENERATOR_TYPE_1081,
                                   1081,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_GENERATOR_MODE_1082,
                                   1082,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_GENERATOR_SOC_START_1083,
                                   1083,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_GENERATOR_SOC_END_1084,
                                   1084,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_BAT_VOL_START_1085,
                                   1085,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_BAT_VOL_END_1086,
                                   1086,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_DRY_CTL_1087,
                                   1087,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_LEAD_ACID_MAX_CHG_CURR_1088,
                                   1088,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_BAT_LV_1089,
                                   1089,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_BAT_CV_1090,
                                   1090,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_LEAD_ACID_NUM_1091,
                                   1091,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_EN_DRMS_1093,
                                   1093,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_CT_MODE_1094,
                                   1094,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_BAT_FIRST_1095,
                                   1095,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_CHG_POWER_PER_1096,
                                   1096,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_DCHG_POWER_PER_1097,
                                   1097,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_AGING_TEST_CMD_1098,
                                   1098,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_EN_BYPASS_MODE_1100,
                                   1100,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_EN_N_PE_1101,
                                   1101,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_SET_EXPORT_LIMIT_VALUE_1102,
                                   1102,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_EXPORT_LIMIT_SWITCH_1103,
                                   1103,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_EN_THREE_P_FLOW_ANTI_1104,
                                   1104,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_EN_OFF_GRID_1105,
                                   1105,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_ON_GRID_NOMAL_VOL_1106,
                                   1106,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_ON_GRID_NOMAL_FREQ_1107,
                                   1107,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_DCHG_POWER_RATE_1108,
                                   1108,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_DCHG_STOP_SOC_1109,
                                   1109,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_CHG_POWER_RATE_1110,
                                   1110,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_CHG_STOP_SOC_1111,
                                   1111,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_EN_AC_CHG_1112,
                                   1112,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_CHG_START_TIME0_1113,
                                   1113,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_CHG_END_TIME0_1114,
                                   1114,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_CHG_START_TIME1_1115,
                                   1115,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_CHG_END_TIME1_1116,
                                   1116,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_REACT_POWER_COM_EN_1117,
                                   1117,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_DCHG_START_TIME0_1118,
                                   1118,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_DCHG_END_TIME0_1119,
                                   1119,
                                   check_id=PDUID.POLL_PARM_1060_1119))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_DCHG_START_TIME1_1120,
                                   1120,
                                   check_id=PDUID.POLL_PARM_1120_1179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_DCHG_END_TIME1_1121,
                                   1121,
                                   check_id=PDUID.POLL_PARM_1120_1179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_FORCE_DCHG_EN_1122,
                                   1122,
                                   check_id=PDUID.POLL_PARM_1120_1179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_FORCE_CHG_EN_1123,
                                   1123,
                                   check_id=PDUID.POLL_PARM_1120_1179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_BAT_MAINTENANCE_MODE_1124,
                                   1124,
                                   check_id=PDUID.POLL_PARM_1120_1179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_LORA_SETTING_1125,
                                   1125,
                                   check_id=PDUID.POLL_PARM_1120_1179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_METER_DIRECT_1126,
                                   1126,
                                   check_id=PDUID.POLL_PARM_1120_1179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_GRID_HV_DERAT_START_POINT_1127,
                                    1127,
                                    check_id=PDUID.POLL_PARM_1120_1179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_GRID_HV_DERAT_END_POINT_1128,
                                    1128,
                                    check_id=PDUID.POLL_PARM_1120_1179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_GRID_HV_DERAT_END_POWER_1129,
                                    1129,
                                    check_id=PDUID.POLL_PARM_1120_1179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_IMPORT_CURR_LIMIT_1130,
                                   1130,
                                   check_id=PDUID.POLL_PARM_1120_1179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_IMPORT_CURR_LIMIT_EN_1131,
                                   1131,
                                   check_id=PDUID.POLL_PARM_1120_1179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_INV_MODULE_HIGH_1132,
                                   1132,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_1120_1179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_THR_INV_MODULE_HIGH_1132_FOR_SET,
                1132,
                signed=False,
                check_id=PDUID.POLL_PARM_1120_1179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_INV_MODULE_LOW_1133,
                                   1133,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_1120_1179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_WORK_MODE_SWITCH_1134,
                                   1134,
                                   check_id=PDUID.POLL_PARM_1120_1179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_SOC_BASE_1141,
                                   1141,
                                   check_id=PDUID.POLL_PARM_1120_1179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_EMS_WORK_MODE_1142,
                                   1142,
                                   check_id=PDUID.POLL_PARM_1120_1179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_EMS_CAN_ADDR_1143,
                                   1143,
                                   check_id=PDUID.POLL_PARM_1120_1179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(
                PDUID.PARM_THR_INV_MODULE_LOW_1133_FOR_SET,
                1133,
                signed=False,
                check_id=PDUID.POLL_PARM_1120_1179))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_ADJ_PV1_VOL_4500,
                                   4500,
                                   check_id=PDUID.POLL_PARM_4500_4559))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_ADJ_PV2_VOL_4501,
                                   4501,
                                   check_id=PDUID.POLL_PARM_4500_4559))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_ADJ_PV1_CURR_4502,
                                   4502,
                                   check_id=PDUID.POLL_PARM_4500_4559))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_ADJ_PV2_CURR_4503,
                                   4503,
                                   check_id=PDUID.POLL_PARM_4500_4559))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_ADJ_AUTO_PROOF_4511,
                                   4511,
                                   check_id=PDUID.POLL_PARM_4500_4559))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_PRODUCT_MODE_4512,
                                   4512,
                                   check_id=PDUID.POLL_PARM_4500_4559))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_ADJ_GRID_VOL_RS_4513,
                                   4513,
                                   check_id=PDUID.POLL_PARM_4500_4559))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_ADJ_GRID_VOL_ST_4514,
                                   4514,
                                   check_id=PDUID.POLL_PARM_4500_4559))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_ADJ_GRID_VOL_TR_4515,
                                   4515,
                                   check_id=PDUID.POLL_PARM_4500_4559))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_ADJ_BUS_VOL_4524,
                                   4524,
                                   check_id=PDUID.POLL_PARM_4500_4559))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_ADJ_BAT_VOL_4533,
                                   4533,
                                   check_id=PDUID.POLL_PARM_4500_4559))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_ADJ_INV_CHG_POWER_4536,
                                   4536,
                                   signed = False,
                                   check_id=PDUID.POLL_PARM_4500_4559))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_EN_AUTO_TEST_4527,
                                   4527,
                                   check_id=PDUID.POLL_PARM_4500_4559))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_ADJ_BAT_CURR_4540,
                                   4540,
                                   check_id=PDUID.POLL_PARM_4500_4559))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_ADJ_INV_CURR_R_4541,
                                   4541,
                                   check_id=PDUID.POLL_PARM_4500_4559))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_ADJ_INV_CURR_S_4542,
                                   4542,
                                   check_id=PDUID.POLL_PARM_4500_4559))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_ADJ_INV_CURR_T_4543,
                                   4543,
                                   check_id=PDUID.POLL_PARM_4500_4559))
        # mutiple
        # fuck! inverter not support mutiple cmd,use sigle cmd instead
        # module
        self._cmd_dic.update(
            self._get_10_int32_cmd(PDUID.PARM_THR_ADJ_INV_W_4508_4509,
                                   4508,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_4500_4559))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_ADJ_INV_W_HIGH_4508,
                                   4508,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_4500_4559))
        self._cmd_dic.update(
            self._get_06_int16_cmd(PDUID.PARM_THR_ADJ_INV_W_LOW_4509,
                                   4509,
                                   signed=False,
                                   check_id=PDUID.POLL_PARM_4500_4559))

    def _read_holding_1000_1059_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_holding(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.PARM_THR_EN_SYSTEM_1000,
                               signed=False)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_THR_CMD_SAVE_1001)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_ACT_RATE_ORDER_1002)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_REACT_RATE_ORDER_1003)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_THR_PF_1004)
        pos += 2
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_PV_START_VOL_1006)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_GRID_CONNECT_TIME_1007)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_GRID_RECONNECT_TIME_1008)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_ON_GRID_CONNECT_SLOPE_1009)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_COM_BAUD_RATE_1010)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.PARM_THR_ON_GRID_RECONNECT_SLOPE_1011,
                               signed=False)
        pos = self._read_int32(buf,
                               pos,
                               dic[sn],
                               PDUID.PARM_THR_INV_MODULE_1012_1013,
                               auto_add_pos=False,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.PARM_THR_INV_MODULE_HIGH_1012,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.PARM_THR_INV_MODULE_LOW_1013,
                               signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_FLASH_START_1014)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_ERASH_FLASH_1015)
        pos += 2
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_EN_METER_FAIL_1017)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_GRID_VOL_LOW_LIMIT1_1018)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_GRID_VOL_HIGH_LIMIT1_1019)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_GRID_FREQ_LOW_LIMIT1_1020)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_GRID_FREQ_HIGH_LIMIT1_1021)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_GRID_VOL_LOW_LIMIT2_1022)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_GRID_VOL_HIGH_LIMIT2_1023)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_GRID_FREQ_LOW_LIMIT2_1024)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_GRID_FREQ_HIGH_LIMIT2_1025)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_GRID_VOL_LOW_LIMIT3_1026)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_GRID_VOL_HIGH_LIMIT3_1027)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_GRID_FREQ_LOW_LIMIT3_1028)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_GRID_FREQ_HIGH_LIMIT3_1029)
        pos = self._read_int16(
            buf, pos, dic[sn],
            PDUID.PARM_THR_GRID_LOW_VOL_LIMIT_GRID_CONNECT_1030)
        pos = self._read_int16(
            buf, pos, dic[sn],
            PDUID.PARM_THR_GRID_HIGH_VOL_LIMIT_GRID_CONNECT_1031)
        pos = self._read_int16(
            buf, pos, dic[sn],
            PDUID.PARM_THR_GRID_LOW_FREQ_LIMIT_GRID_CONNECT_1032)
        pos = self._read_int16(
            buf, pos, dic[sn],
            PDUID.PARM_THR_GRID_HIGH_FREQ_LIMIT_GRID_CONNECT_1033)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_GRID_VOL_LOW_LIMIT_TIME1_1034)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_GRID_VOL_HIGH_LIMIT_TIME1_1035)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_GRID_VOL_LOW_LIMIT_TIME2_1036)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_GRID_VOL_HIGH_LIMIT_TIME2_1037)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_GRID_FREQ_LOW_LIMIT_TIME1_1038)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_GRID_FREQ_HIGH_LIMIT_TIME1_1039)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_GRID_FREQ_LOW_LIMIT_TIME2_1040)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_GRID_FREQ_HIGH_LIMIT_TIME2_1041)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_VOL_PROTECT_10_MIN_1042)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_THR_PF_MODEL_1043)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_REACT_RATE_ORDER_1044)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_OVER_FREQ_DERAT_START_POINT_1045)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_OVER_FREQ_DERAT_SLOP_1046)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_Q_LOCK_IN_POWER_1047)
        pos += 2
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_PF_LOCK_IN_VOL_1049)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_PF_LOCK_OUT_VOL_1050)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_UNDER_FREQ_DERAT_SLOPE_1051)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_VOL_REACT_DELAY_TIME_1052)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_OVER_FREQ_DELAY_TIME_1053)
        pos = self._read_int16(
            buf, pos, dic[sn],
            PDUID.PARM_THR_PF_LIMIT_LINE_POINT1_LOAD_PER_1054)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_PF_LIMIT_LINE_POINT1_PF_1055)
        pos = self._read_int16(
            buf, pos, dic[sn],
            PDUID.PARM_THR_PF_LIMIT_LINE_POINT2_LOAD_PER_1056)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_PF_LIMIT_LINE_POINT2_PF_1057)
        pos = self._read_int16(
            buf, pos, dic[sn],
            PDUID.PARM_THR_PF_LIMIT_LINE_POINT3_LOAD_PER_1058)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_PF_LIMIT_LINE_POINT3_PF_1059)
        return True

    def _read_holding_1060_1119_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_holding(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_int16(
            buf, pos, dic[sn],
            PDUID.PARM_THR_PF_LIMIT_LINE_POINT4_LOAD_PER_1060)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_PF_LIMIT_LINE_POINT4_PF_1061)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_EN_BACK_FLOW_ANTI_1062)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_BACK_FLOW_POWER_RATE_1063)
        pos = self._read_int16(
            buf, pos, dic[sn],
            PDUID.PARM_THR_UNDER_FREQ_DERAT_START_POINT_1064)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_UNDER_FREQ_DERAT_END_POINT_1065)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_OVER_FREQ_DERAT_END_POINT_1066)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_UNDER_FREQ_DERAT_DELAY_1067)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_EN_VPP_PROTOCOL_1068)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_OVER_FREQ_DERAT_STOP_POINT_1069)
        pos = self._read_int16(
            buf, pos, dic[sn],
            PDUID.PARM_THR_OVER_FREQ_DERAT_RECOVER_DELAY_TIME_1070)
        pos = self._read_int16(
            buf, pos, dic[sn],
            PDUID.PARM_THR_EN50549_ZERO_CURR_STATIC_LOW_VOL_1071)
        pos = self._read_int16(
            buf, pos, dic[sn],
            PDUID.PARM_THR_EN50549_ZERO_CURR_STATIC_HIGH_VOL_1072)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_POWER_ON_FREQ_RECOVER_POINT_1073)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_UNDER_FREQ_DERAT_STOP_POINT_1074)
        pos = self._read_int16(
            buf, pos, dic[sn],
            PDUID.PARM_THR_UNDER_FREQ_DERAT_RECOVER_DELAY_1075)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_LOCAL_CMD_1076)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_PV_INPUT_MODE_1077)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_LOAD_FIRST_STOP_SOC_1078)
        pos = self._read_int16(
            buf, pos, dic[sn],
            PDUID.PARM_THR_AC_HIGH_ACT_POWER_DERAT_DELAY_1079)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_THR_BAT_TYPE_1080)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_GENERATOR_TYPE_1081)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_GENERATOR_MODE_1082)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_GENERATOR_SOC_START_1083)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_GENERATOR_SOC_END_1084)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_BAT_VOL_START_1085)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_BAT_VOL_END_1086)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_THR_DRY_CTL_1087)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_LEAD_ACID_MAX_CHG_CURR_1088)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_THR_BAT_LV_1089)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_THR_BAT_CV_1090)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_LEAD_ACID_NUM_1091)
        pos += 2
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_THR_EN_DRMS_1093)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_THR_CT_MODE_1094)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_BAT_FIRST_1095)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_CHG_POWER_PER_1096)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_DCHG_POWER_PER_1097)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_AGING_TEST_CMD_1098)
        pos += 2
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_EN_BYPASS_MODE_1100)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.PARM_THR_EN_N_PE_1101)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_SET_EXPORT_LIMIT_VALUE_1102,
                               signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_EXPORT_LIMIT_SWITCH_1103)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_EN_THREE_P_FLOW_ANTI_1104)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_EN_OFF_GRID_1105)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_ON_GRID_NOMAL_VOL_1106)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_ON_GRID_NOMAL_FREQ_1107)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_DCHG_POWER_RATE_1108)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_DCHG_STOP_SOC_1109)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_CHG_POWER_RATE_1110)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_CHG_STOP_SOC_1111)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_EN_AC_CHG_1112)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_CHG_START_TIME0_1113)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_CHG_END_TIME0_1114)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_CHG_START_TIME1_1115)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_CHG_END_TIME1_1116)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_REACT_POWER_COM_EN_1117)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_DCHG_START_TIME0_1118)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_DCHG_END_TIME0_1119)

        return True

    def _read_holding_1120_1179_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_holding(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_DCHG_START_TIME1_1120)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_DCHG_END_TIME1_1121)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_FORCE_DCHG_EN_1122)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_FORCE_CHG_EN_1123)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_BAT_MAINTENANCE_MODE_1124)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_LORA_SETTING_1125)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_METER_DIRECT_1126)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_GRID_HV_DERAT_START_POINT_1127)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_GRID_HV_DERAT_END_POINT_1128)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_GRID_HV_DERAT_END_POWER_1129)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_IMPORT_CURR_LIMIT_1130)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_IMPORT_CURR_LIMIT_EN_1131)
        pos = self._read_int32(buf,
                               pos,
                               dic[sn],
                               PDUID.PARM_THR_INV_MODULE_1132_1133,
                               auto_add_pos=False,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.PARM_THR_INV_MODULE_HIGH_1132,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.PARM_THR_INV_MODULE_LOW_1133,
                               signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_WORK_MODE_SWITCH_1134)
        pos += 12
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_SOC_BASE_1141)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_EMS_WORK_MODE_1142)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_EMS_CAN_ADDR_1143)
        return True

    def _read_holding_4500_4559_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_holding(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_ADJ_PV1_VOL_4500)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_ADJ_PV2_VOL_4501)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_ADJ_PV1_CURR_4502)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_ADJ_PV2_CURR_4503)
        pos += 8
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.PARM_THR_ADJ_INV_W_4508_4509)
        pos += 2
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.PARM_THR_ADJ_AUTO_PROOF_4511,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.PARM_THR_PRODUCT_MODE_4512,
                               signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_ADJ_GRID_VOL_RS_4513)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_ADJ_GRID_VOL_ST_4514)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_ADJ_GRID_VOL_TR_4515)
        pos += 16
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_ADJ_BUS_VOL_4524)
        pos += 16
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_ADJ_BAT_VOL_4533)
        pos += 4
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_ADJ_INV_CHG_POWER_4536,
                               signed = False)
        pos += 6
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_ADJ_BAT_CURR_4540)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_ADJ_INV_CURR_R_4541)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_ADJ_INV_CURR_S_4542)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.PARM_THR_ADJ_INV_CURR_T_4543)
        return True

    def _read_input_1000_1059_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_input(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos += 2
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_PV1_VOL_1001)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_PV2_VOL_1002)
        pos += 12
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_PV1_CURR_1009)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_PV2_CURR_1010)
        pos += 12
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_PV1_POWER_1017_1018)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_PV2_POWER_1019_1020)
        pos += 24
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_PV_POWER_1033_1034,
                               signed=False)
        return True

    def _read_input_1060_1119_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_input(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_BASE_GRID_SYS_STATUS_1060,
                               signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_GRID_R_LINE_VOL_1061)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_GRID_S_LINE_VOL_1062)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_GRID_T_LINE_VOL_1063)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_GRID_R_OP_CURR_1064)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_GRID_S_OP_CURR_1065)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_GRID_T_OP_CURR_1066)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_GRID_FREQ_1067)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_GRID_PF_1068)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_GRID_OP_POWER_1069_1070)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_GRID_OP_POWER_1071_1072)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_GRID_POWER_VA_1073_1074)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_SYS_MODE_1075)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_INVERTER_STATUS_1076)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_BASE_START_DELAY_TIME_1077,
                               signed=False)
        pos += 2
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_GRID_MC_POWER_W_1079_1080)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_GRID_MC_POWER_W_1081_1082)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_GRID_R_MC_POWER_W_1083)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_GRID_S_MC_POWER_W_1084)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_GRID_T_MC_POWER_W_1085)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_GRID_R_LOAD_POWER_W_1086)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_GRID_S_LOAD_POWER_W_1087)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_GRID_T_LOAD_POWER_W_1088)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_GRID_ALL_LOAD_POWER_W_1089_1090)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_GRID_R_OP_POWER_W_1091)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_GRID_S_OP_POWER_W_1092)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_GRID_T_OP_POWER_W_1093)
        pos += 6
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_PARA_OUTPUT_MODE_1097)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_PARA_ID_1098,auto_add_pos=False)
        pos = self._read_int8(buf,pos,dic[sn],PDUID.REAL_BASE_PARA_ID_HIGH_1098)
        pos = self._read_int8(buf,pos,dic[sn],PDUID.REAL_BASE_PARA_ID_LOW_1098)
        pos += 4
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_DCBUS_VOLT_P_1101,
                               signed=False)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_DCBUS_VOLT_N_1102,
                               signed=False)

        return True

    def _read_input_1120_1179_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_input(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_BAT_PRI_1120)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_BAT_TYPE_1121)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_BAT_AUTO_PROOF_ADJ_CMD_1122)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_BAT_FLASH_ERASE_AGING_OK_1123)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_DC_DC_STATUS_1124)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_BAT_SYS_SET_EN_1125)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_BAT_DC_DSP_WORK_MODE_1126)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_BAT_Internal_Temp_1127)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_BAT_INV_TEMP_1128)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_BAT_BOOST_TEMP_1129)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_BAT_BUCK_BOOST_TEMP_1130)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_BAT_VOL_1131)
        pos = self._read_int16(buf, pos, dic[sn], PDUID.REAL_BASE_BAT_SOC_1132)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_BAT_DSP_BAT_SAMPLE_VOL_1133)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_BAT_DC_DSP_BUS_VOL_1134)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_BAT_INV_DSP_BUS_VOL_1135)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_BAT_BULK_BOOST_DCHG_W_1136_1137)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_BAT_BULK_BOOST_CHG_W_1138_1139)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_BAT_BULK_BOOST_CURRENT_1140)
        return True

    def _read_input_1180_1239_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_input(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_EPS_OFF_GRID_NORMAL_FREQ_1180)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_EPS_R_OFF_GRID_VOL_RMS_1181)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_EPS_S_OFF_GRID_VOL_RMS_1182)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_EPS_T_OFF_GRID_VOL_RMS_1183)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_EPS_R_OFF_GRID_CURR_RMS_1184)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_EPS_S_OFF_GRID_CURR_RMS_1185)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_EPS_T_OFF_GRID_CURR_RMS_1186)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_EPS_R_OFF_GRID_VA_1187_1188)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_EPS_S_OFF_GRID_VA_1189_1190)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_EPS_T_OFF_GRID_VA_1191_1192)
        return True

    def _read_input_1240_1299_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_input(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_POW_TO_GRID_REACTIVE_1240_1241)
        pos += 4
        pos = self._read_int32(
            buf, pos, dic[sn],
            PDUID.REAL_BASE_POW_METER2_ACTIVE_POWER_1244_1245)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_POW_SYS_POWER_1246_1247)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_POW_SELF_POWER_1248_1249)
        return True

    def _read_input_1300_1359_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_input(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_int8(buf,
                              pos,
                              dic[sn],
                              PDUID.REAL_BASE_FAULT_SYS_1300_1307,
                              count=16,
                              auto_add_pos=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_BASE_FAULT_SYS_WORD0_1300,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_BASE_FAULT_SYS_WORD1_1301,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_BASE_FAULT_SYS_WORD2_1302,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_BASE_FAULT_SYS_WORD3_1303,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_BASE_FAULT_SYS_WORD4_1304,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_BASE_FAULT_SYS_WORD5_1305,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_BASE_FAULT_SYS_WORD6_1306,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_BASE_FAULT_SYS_WORD7_1307,
                               signed=False)
        pos = self._read_int8(buf,
                              pos,
                              dic[sn],
                              PDUID.REAL_BASE_FAULT_SYS_WORD8_1308,
                              count=2)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_FAULT_AUTO_TEST_STATUS_1309)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_FAULT_AUTO_TEST_STEP_1310)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_FAULT_AUTO_TEST_DEF_VF_1311)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_FAULT_AUTO_TEST_DEF_TIME_1312)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_FAULT_AUTO_TEST_VF_NOW_1313)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_FAULT_AUTO_TEST_VF_VAL_1314)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_FAULT_AUTO_TEST_FAULT_VAL_1315)
        pos = self._read_int16(buf, pos, dic[sn],
                               PDUID.REAL_BASE_FAULT_AUTO_TEST_BREAK_TIME_1316)
        pos = self._read_str(buf, pos, dic[sn],
                             PDUID.REAL_BASE_FAULT_FW_VER_1317_1319,
                             LEN_FW_VER)
        pos = self._read_str(buf, pos, dic[sn],
                             PDUID.REAL_BASE_FAULT_ARM_FW_VER_1320_1324,
                             LEN_ARM_FW_VER)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_BASE_AC_DSP_SUB_VER_1325,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_BASE_DC_DSP_SUB_VER_1326,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_BASE_ARM_SUB_VER_1327,
                               signed=False)
        pos += 10
        pos = self._read_int8(buf,
                              pos,
                              dic[sn],
                              PDUID.REAL_BASE_FAULT_SYS_1333_1340,
                              count=16,
                              auto_add_pos=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_BASE_FAULT_SYS_WORD0_1333,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_BASE_FAULT_SYS_WORD1_1334,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_BASE_FAULT_SYS_WORD2_1335,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_BASE_FAULT_SYS_WORD3_1336,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_BASE_FAULT_SYS_WORD4_1337,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_BASE_FAULT_SYS_WORD5_1338,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_BASE_FAULT_SYS_WORD6_1339,
                               signed=False)
        pos = self._read_int16(buf,
                               pos,
                               dic[sn],
                               PDUID.REAL_BASE_FAULT_SYS_WORD7_1340,
                               signed=False)
        pos = self._read_int16(buf,
                               pos, 
                               dic[sn],
                               PDUID.REAL_BASE_FAULT_SYS_WORD8_1341,
                               signed=False)
        # pos = self._read_str(buf, pos, dic[sn],
        #                      PDUID.REAL_BASE_ARM_FW_VER_1333_1336,
        #                      LEN_DSP_FW_VER)
        # pos = self._read_str(buf, pos, dic[sn],
        #                      PDUID.REAL_BASE_ARM_FW_VER_1337_1340,
        #                      LEN_DSP_FW_VER)
        # pos = self._read_str(buf, pos, dic[sn],
        #                      PDUID.REAL_BASE_ARM_FW_VER_1341_1344,
        #                      LEN_DSP_FW_VER)
        return True

    def _read_input_1360_1419_paraser(self, buf: bytes, *args):
        sn, buf = self._cmd_parasing_read_input(buf)
        dic = args[0]
        if not sn in dic:
            dic[sn] = {}
        pos = 0
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_ENERGY_TODAY_1360_1361)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_ENERGY_TTL_1362_1363)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_ENERGY_TIME_TTL_1364_1365)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_ENERGY_PV1_TODAY_1366_1367)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_ENERGY_PV1_TTL_1368_1369)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_ENERGY_PV2_TODAY_1370_1371)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_ENERGY_PV2_TTL_1372_1373)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_ENERGY_PV_TTL_1374_1375)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_ENERGY_AC_CHG_TODAY_1376_1377)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_ENERGY_AC_CHG_TTL_1378_1379)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_ENERGY_USER_TODAY_1380_1381)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_ENERGY_USER_TTL_1382_1383)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_ENERGY_GRID_TODAY_1384_1385)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_ENERGY_GRID_TTL_1386_1387)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_ENERGY_DCHG1_TODAY_1388_1389)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_ENERGY_DCHG1_TTL_1390_1391)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_ENERGY_CHG1_TODAY_1392_1393)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_ENERGY_CHG1_TTL_1394_1395)
        pos = self._read_int32(
            buf, pos, dic[sn],
            PDUID.REAL_BASE_ENERGY_LOCAL_LOAD_TODAY_1396_1397)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_ENERGY_LOCAL_LOAD_TTL_1398_1399)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_ENERGY_TO_GRID_TODAY_1400_1401)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_ENERGY_TO_GRID_TTL_1402_1403)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_ENERGY_SYS_TODAY_1404_1405)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_ENERGY_SYS_TTL_1406_1407)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_ENERGY_SELF_TODAY_1408_1409)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_ENERGY_SELF_TTL_1410_1411)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_ENERGY_PV_TODAY_1412_1413)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_ENERGY_METER3_TODAY_1414_1415)
        pos = self._read_int32(buf, pos, dic[sn],
                               PDUID.REAL_BASE_ENERGY_METER3_TOTAL_1416_1417)
        return True
