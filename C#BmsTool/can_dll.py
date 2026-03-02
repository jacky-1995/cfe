import ctypes
import os
from can_structs import *

# 加载DLL（注意32/64位匹配）
def load_dll(dll_name):
    """加载CAN卡DLL"""
    try:
        # 优先从当前目录加载
        dll_path = os.path.join(os.getcwd(), dll_name)
        return ctypes.WinDLL(dll_path)
    except Exception as e:
        # 系统目录加载
        try:
            return ctypes.WinDLL(dll_name)
        except:
            raise Exception(f"加载DLL失败: {dll_name}, 错误: {e}")

# 周立功DLL封装
class ZlgCanDll:
    def __init__(self):
        self.dll = load_dll(r"D:\jacky\CFE\C#BmsTool\dll\ControlCAN.dll")
        
        # 绑定函数
        self.VCI_OpenDevice = self.dll.VCI_OpenDevice
        self.VCI_OpenDevice.argtypes = [c_uint, c_uint, c_uint]
        self.VCI_OpenDevice.restype = c_uint

        self.VCI_CloseDevice = self.dll.VCI_CloseDevice
        self.VCI_CloseDevice.argtypes = [c_uint, c_uint]
        self.VCI_CloseDevice.restype = c_uint

        self.VCI_InitCAN = self.dll.VCI_InitCAN
        self.VCI_InitCAN.argtypes = [c_uint, c_uint, c_uint, ctypes.POINTER(VCI_INIT_CONFIG)]
        self.VCI_InitCAN.restype = c_uint

        self.VCI_ReadBoardInfo = self.dll.VCI_ReadBoardInfo
        self.VCI_ReadBoardInfo.argtypes = [c_uint, c_uint, ctypes.POINTER(VCI_BOARD_INFO)]
        self.VCI_ReadBoardInfo.restype = c_uint

        self.VCI_ReadErrInfo = self.dll.VCI_ReadErrInfo
        self.VCI_ReadErrInfo.argtypes = [c_uint, c_uint, c_uint, ctypes.POINTER(VCI_ERR_INFO)]
        self.VCI_ReadErrInfo.restype = c_uint

        self.VCI_ReadCANStatus = self.dll.VCI_ReadCANStatus
        self.VCI_ReadCANStatus.argtypes = [c_uint, c_uint, c_uint, ctypes.POINTER(VCI_CAN_STATUS)]
        self.VCI_ReadCANStatus.restype = c_uint

        self.VCI_GetReceiveNum = self.dll.VCI_GetReceiveNum
        self.VCI_GetReceiveNum.argtypes = [c_uint, c_uint, c_uint]
        self.VCI_GetReceiveNum.restype = c_uint

        self.VCI_ClearBuffer = self.dll.VCI_ClearBuffer
        self.VCI_ClearBuffer.argtypes = [c_uint, c_uint, c_uint]
        self.VCI_ClearBuffer.restype = c_uint

        self.VCI_StartCAN = self.dll.VCI_StartCAN
        self.VCI_StartCAN.argtypes = [c_uint, c_uint, c_uint]
        self.VCI_StartCAN.restype = c_uint

        self.VCI_ResetCAN = self.dll.VCI_ResetCAN
        self.VCI_ResetCAN.argtypes = [c_uint, c_uint, c_uint]
        self.VCI_ResetCAN.restype = c_uint

        self.VCI_Transmit = self.dll.VCI_Transmit
        self.VCI_Transmit.argtypes = [c_uint, c_uint, c_uint, ctypes.POINTER(VCI_CAN_OBJ), c_uint]
        self.VCI_Transmit.restype = c_uint

        self.VCI_Receive = self.dll.VCI_Receive
        self.VCI_Receive.argtypes = [c_uint, c_uint, c_uint, c_void_p, c_uint, c_int]
        self.VCI_Receive.restype = c_uint

    def open_device(self, dev_type, dev_ind, reserved=0):
        return self.VCI_OpenDevice(dev_type, dev_ind, reserved)

    def close_device(self, dev_type, dev_ind):
        return self.VCI_CloseDevice(dev_type, dev_ind)

    def init_can(self, dev_type, dev_ind, can_ind, init_config):
        return self.VCI_InitCAN(dev_type, dev_ind, can_ind, ctypes.byref(init_config))

    def start_can(self, dev_type, dev_ind, can_ind):
        return self.VCI_StartCAN(dev_type, dev_ind, can_ind)

    def transmit(self, dev_type, dev_ind, can_ind, can_obj_list):
        if not can_obj_list:
            return 0
        arr = (VCI_CAN_OBJ * len(can_obj_list))(*can_obj_list)
        return self.VCI_Transmit(dev_type, dev_ind, can_ind, arr, len(can_obj_list))

    def receive(self, dev_type, dev_ind, can_ind, max_len=100, wait_time=100):
        buf = (VCI_CAN_OBJ * max_len)()
        ret = self.VCI_Receive(dev_type, dev_ind, can_ind, ctypes.byref(buf), max_len, wait_time)
        if ret > 0:
            return [buf[i] for i in range(ret)]
        return []

# 广成科技DLL封装
class GcCanDll:
    def __init__(self):
        self.dll = load_dll(r"D:\jacky\CFE\C#BmsTool\dll\ECANVCI64.dll")
        
        # 绑定函数
        self.OpenDevice = self.dll.OpenDevice
        self.OpenDevice.argtypes = [c_uint, c_uint, c_uint]
        self.OpenDevice.restype = ECANStatus

        self.CloseDevice = self.dll.CloseDevice
        self.CloseDevice.argtypes = [c_uint, c_uint]
        self.CloseDevice.restype = ECANStatus

        self.InitCAN = self.dll.InitCAN
        self.InitCAN.argtypes = [c_uint, c_uint, c_uint, ctypes.POINTER(INIT_CONFIG)]
        self.InitCAN.restype = ECANStatus

        self.StartCAN = self.dll.StartCAN
        self.StartCAN.argtypes = [c_uint, c_uint, c_uint]
        self.StartCAN.restype = ECANStatus

        self.ResetCAN = self.dll.ResetCAN
        self.ResetCAN.argtypes = [c_uint, c_uint, c_uint]
        self.ResetCAN.restype = ECANStatus

        self.Transmit = self.dll.Transmit
        self.Transmit.argtypes = [c_uint, c_uint, c_uint, ctypes.POINTER(VCI_CAN_OBJ), c_ushort]
        self.Transmit.restype = ECANStatus

        self.Receive = self.dll.Receive
        self.Receive.argtypes = [c_uint, c_uint, c_uint, c_void_p, c_uint, c_uint]
        self.Receive.restype = ECANStatus

        self.ReadErrInfo = self.dll.ReadErrInfo
        self.ReadErrInfo.argtypes = [c_uint, c_uint, c_uint, ctypes.POINTER(CAN_ERR_INFO)]
        self.ReadErrInfo.restype = ECANStatus

        self.ReadBoardInfo = self.dll.ReadBoardInfo
        self.ReadBoardInfo.argtypes = [c_uint, c_uint, ctypes.POINTER(BOARD_INFO)]
        self.ReadBoardInfo.restype = ECANStatus

        self.GetReceiveNum = self.dll.GetReceiveNum
        self.GetReceiveNum.argtypes = [c_uint, c_uint, c_uint]
        self.GetReceiveNum.restype = c_uint

    def open_device(self, dev_type, dev_ind, reserved=0):
        return self.OpenDevice(dev_type, dev_ind, reserved)

    def close_device(self, dev_type, dev_ind):
        return self.CloseDevice(dev_type, dev_ind)

    def init_can(self, dev_type, dev_ind, can_ind, init_config):
        return self.InitCAN(dev_type, dev_ind, can_ind, ctypes.byref(init_config))

    def start_can(self, dev_type, dev_ind, can_ind):
        return self.StartCAN(dev_type, dev_ind, can_ind)

    def transmit(self, dev_type, dev_ind, can_ind, can_obj_list):
        if not can_obj_list:
            return ECANStatus.STATUS_ERR
        arr = (VCI_CAN_OBJ * len(can_obj_list))(*can_obj_list)
        return self.Transmit(dev_type, dev_ind, can_ind, arr, len(can_obj_list))

    def receive(self, dev_type, dev_ind, can_ind, max_len=100, wait_time=100):
        buf = (VCI_CAN_OBJ * max_len)()
        ret = self.Receive(dev_type, dev_ind, can_ind, ctypes.byref(buf), max_len, wait_time)
        if ret == ECANStatus.STATUS_OK:
            return [buf[i] for i in range(max_len)]
        return []