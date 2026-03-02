import ctypes
from ctypes import wintypes, Structure, Union, c_uint, c_ubyte, c_ushort, c_int, c_char, c_void_p

# 广成科技ECAN状态枚举
class ECANStatus(ctypes.c_uint):
    STATUS_ERR = 0x00000
    STATUS_OK = 0x00001

# 广成科技错误信息结构体
class CAN_ERR_INFO(Structure):
    _fields_ = [
        ("ErrCode", c_uint),
        ("Passive_ErrData", c_ubyte * 3),
        ("ArLost_ErrData", c_ubyte)
    ]

# 广成科技初始化配置
class INIT_CONFIG(Structure):
    _fields_ = [
        ("AccCode", c_uint),
        ("AccMask", c_uint),
        ("Reserved", c_uint),
        ("Filter", c_ubyte),
        ("Timing0", c_ubyte),
        ("Timing1", c_ubyte),
        ("Mode", c_ubyte)
    ]

# 广成科技板卡信息
class BOARD_INFO(Structure):
    _fields_ = [
        ("hw_Version", c_ushort),
        ("fw_Version", c_ushort),
        ("dr_Version", c_ushort),
        ("in_Version", c_ushort),
        ("irq_Num", c_ushort),
        ("can_Num", c_ubyte),
        ("str_Serial_Num", c_char * 20),
        ("str_hw_Type", c_char * 40),
        ("Reserved", c_ushort * 4)
    ]

# 周立功板卡信息
class VCI_BOARD_INFO(Structure):
    _fields_ = [
        ("hw_Version", c_ushort),
        ("fw_Version", c_ushort),
        ("dr_Version", c_ushort),
        ("in_Version", c_ushort),
        ("irq_Num", c_ushort),
        ("can_Num", c_ubyte),
        ("str_Serial_Num", c_char * 20),
        ("str_hw_Type", c_char * 40),
        ("Reserved", c_ubyte * 8)
    ]

# 周立功CAN帧结构体（对应原unsafe struct）
class VCI_CAN_OBJ(Structure):
    _fields_ = [
        ("ID", c_uint),
        ("TimeStamp", c_uint),
        ("TimeFlag", c_ubyte),
        ("SendType", c_ubyte),  # 0正常发送 1单次 2自发自收 3单次自发自收
        ("RemoteFlag", c_ubyte),# 0数据帧 1远程帧
        ("ExternFlag", c_ubyte),# 0标准帧 1扩展帧
        ("DataLen", c_ubyte),
        ("Data", c_ubyte * 8),  # 替代fixed byte[8]
        ("Reserved", c_ubyte * 3)
    ]

# 周立功CAN状态
class VCI_CAN_STATUS(Structure):
    _fields_ = [
        ("ErrInterrupt", c_ubyte),
        ("regMode", c_ubyte),
        ("regStatus", c_ubyte),
        ("regALCapture", c_ubyte),
        ("regECCapture", c_ubyte),
        ("regEWLimit", c_ubyte),
        ("regRECounter", c_ubyte),
        ("regTECounter", c_ubyte),
        ("Reserved", c_ubyte * 4)
    ]

# 周立功错误信息
class VCI_ERR_INFO(Structure):
    _fields_ = [
        ("ErrCode", c_uint),
        ("Passive_ErrData1", c_ubyte),
        ("Passive_ErrData2", c_ubyte),
        ("Passive_ErrData3", c_ubyte),
        ("ArLost_ErrData", c_ubyte)
    ]

# 周立功初始化配置
class VCI_INIT_CONFIG(Structure):
    _fields_ = [
        ("AccCode", c_uint),
        ("AccMask", c_uint),
        ("Reserved", c_uint),
        ("Filter", c_ubyte),
        ("Timing0", c_ubyte),
        ("Timing1", c_ubyte),
        ("Mode", c_ubyte)
    ]

# 自定义CAN初始化配置（对应MY_CAN_INIT_CONFIG）
class MY_CAN_INIT_CONFIG:
    def __init__(self):
        self.m_bOpen = 0          # CAN状态 0关闭 1打开
        self.m_devtype = 2        # CAN卡类型
        self.m_devind = 0         # CAN索引号
        self.m_canind = 0         # CAN通道号
        self.AccCode = 0x00000000 # 验收码
        self.AccMask = 0xFFFFFFFF # 屏蔽码
        self.Reserved = 0
        self.Filter = 0           # 滤波模式 0双滤波 1单滤波
        self.Timing0 = 0x00       # 波特率T0（500K）
        self.Timing1 = 0x1C       # 波特率T1（500K）
        self.Mode = 0             # 0正常 1监听

# CAN ID解析结构体（对应Can_Comm_id_bit）
class Can_Comm_id_bit:
    def __init__(self):
        self.Dev_SN = 0
        self.Dev_Addr = 0
        self.Fun_code = 0
        self.Data_status = 0
        self.Frame_len = 0
        self.Boot_Code = 0
        self.Num = 0

# OTA相关结构体（对应Can_Boot_ota/File_info等）
class File_info:
    def __init__(self):
        self.fileStream = None
        self.fileName = ""
        self.file_size_byte = 0
        self.Max_kb = 0
        self.PROGRAM_BUILD_TIME = []
        self.HARDWARE_VERSION = 0
        self.SOFTWARE_VERSION = 0
        self.Request_Pack_Data = 0
        self.File_Bin_Buff = []  # 文件缓存

class Can_Boot_ota_var:
    def __init__(self):
        self.Can_Recive_cnt = 0
        self.Can_Send_cnt = 0
        self.Can_Recive_Point = 0
        self.CircleToReadPointer = 0
        self.Request_Pack_Data = 0
        self.Can_Send_timeout = 0
        self.Can_Recive_timeout = 0

class Page_Control_Def:
    def __init__(self):
        self.Function_Control = 0  # 1数据读写 2OTA升级
        self.Tree_Gridview_Control = 0
        self.Page_Gridview_ID = 0
        self.ReadWriteDelay = 0

class Can_Boot_ota:
    def __init__(self):
        self.RW_Enable = 0
        self.Base_addr = 0
        self.Sub_addr = 0
        self.PackOffset = 0
        self.RW_RegNum = 0
        self.Reg_Address = 0
        self.SetReg_Address = 0
        self.SetRW_ByteNum = 0
        self.Row_Index = 0
        self.T_Buff = []
        self.Can_Boot_ID = 0
        self.Dev_SN = 0x01
        self.Dev_Addr = 0
        self.Fun_code = 0
        self.Data_status = 0
        self.Frame_len = 0
        self.Boot_Code = 0
        self.Data = []
        self.Can_rdata = []
        self.Can_tdata = []
        self.Rx_buf = []
        self.Recive_OK_Flag = 0
        self.Can_Boot_Ota_Step = 0
        self.Can_Boot_state = 0
        self.Recive_count_old = 0
        self.Recive_Idle_Time = 0
        self.Variable = Can_Boot_ota_var()
        self.Recive_id_Sorting = Can_Comm_id_bit()
        self.Recive_id = Can_Comm_id_bit()
        self.Recive_id_Filter = Can_Comm_id_bit()
        self.Page_Control = Page_Control_Def()
        self.File_Info = File_info()

# 协议常量（对应原C#常量）
CAN_PC_TX_STATE = 0x0  # PC发送
CAN_DEV_TX_STATE = 0x1  # 设备发送
START_FRAME = 0x00
INFO_FRAME = 0x01
DATA_FRAME = 0x02
END_FRAME = 0x03
STOP_JUMP = 0x07

# 功能码
CAN_FUN_CODE_IDLE = 0x0
CAN_FUN_CODE_READ = 0x1
CAN_FUN_CODE_WRITE = 0x2
CAN_FUN_CODE_CONTROL_1 = 0x3
CAN_FUN_CODE_CONTROL_2 = 0x4
CAN_FUN_CODE_SYN = 0x5
CAN_FUN_CODE_BOOT = 0x6
CAN_FUN_CODE_COMM = 0x9

# CAN卡类型常量
VCI_USBCAN1 = 3
VCI_USBCAN2 = 4
VCI_USBCAN2A = 4
VCI_USBCAN_E_U = 20
VCI_USBCAN_2E_U = 21
GC_USBCAN = 0

# 波特率配置（Timing0/Timing1）
BAUDRATE_CONFIG = {
    5000: (0xBF, 0xFF),
    10000: (0x31, 0x1C),
    20000: (0x18, 0x1C),
    40000: (0x87, 0xFF),
    50000: (0x09, 0x1C),
    80000: (0x83, 0xFF),
    100000: (0x04, 0x1C),
    125000: (0x03, 0x1C),
    200000: (0x81, 0xFA),
    250000: (0x01, 0x1C),
    400000: (0x80, 0xFA),
    500000: (0x00, 0x1C),
    666000: (0x80, 0xB6),
    800000: (0x00, 0x16),
    1000000: (0x00, 0x14)
}