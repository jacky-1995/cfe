# zlgcan_device.py
from zlgcan import *
import time
import platform
import os
from typing import List, Dict, Union, Optional

class CANError(Exception):
    """CAN操作相关异常"""
    pass

class USBCANDevice:
    """
    ZLG USBCAN设备控制类（支持USBCAN1系列）
    封装了设备打开、通道初始化、发送、接收、关闭等操作。
    接收采用非阻塞轮询方式，用户可自行在主循环中调用receive()获取数据。
    """
    
    # 类级别的ZCAN库实例（单例）
    _zcanlib = None

    @classmethod
    def _get_zcanlib(cls):
        """获取或创建ZCAN库实例（处理Python 3.8+ DLL路径）"""
        if cls._zcanlib is None:
            if platform.python_version() >= '3.8.0':
                os.add_dll_directory(os.getcwd())
            cls._zcanlib = ZCAN()
        return cls._zcanlib

    def __init__(self, device_index: int = 0, channel: int = 0, 
                 baud_rate: str = "500K", device_type=ZCAN_USBCAN1):
        """
        初始化并打开USBCAN设备
        :param device_index: 设备索引号（默认0）
        :param channel: CAN通道号（默认0）
        :param baud_rate: 波特率，支持 "250K", "500K", "1M"
        :param device_type: 设备类型，默认为ZCAN_USBCAN1
        :raises CANError: 如果设备打开或通道初始化失败
        """
        self.device_index = device_index
        self.channel = channel
        self.baud_rate = baud_rate
        self.device_type = device_type

        self._dev_handle = None      # 设备句柄
        self._chn_handle = None      # 通道句柄
        self._zcan = self._get_zcanlib()

        # 打开设备
        self._open_device()
        # 初始化通道
        self._init_channel()

    def _open_device(self):
        """打开设备（内部方法）"""
        self._dev_handle = self._zcan.OpenDevice(self.device_type, self.device_index, 0)
        if self._dev_handle == INVALID_DEVICE_HANDLE:
            raise CANError(f"打开USBCAN1设备（索引{self.device_index}）失败！")
        print(f"✅ 设备打开成功，句柄：{self._dev_handle}")

    def _init_channel(self):
        """初始化并启动CAN通道（内部方法）"""
        # 波特率时序参数表
        baud_config = {
            "250K": (0, 0x34),
            "500K": (0, 0x1C),
            "1M":   (0, 0x0E)
        }
        if self.baud_rate not in baud_config:
            raise CANError(f"不支持的波特率：{self.baud_rate}")

        chn_init_cfg = ZCAN_CHANNEL_INIT_CONFIG()
        chn_init_cfg.can_type = ZCAN_TYPE_CAN
        chn_init_cfg.config.can.timing0, chn_init_cfg.config.can.timing1 = baud_config[self.baud_rate]
        
        # 滤波：接收所有帧
        chn_init_cfg.config.can.acc_code = 0x00000000
        chn_init_cfg.config.can.acc_mask = 0xFFFFFFFF
        chn_init_cfg.config.can.filter = 0
        chn_init_cfg.config.can.mode = 0

        self._chn_handle = self._zcan.InitCAN(self._dev_handle, self.channel, chn_init_cfg)
        if self._chn_handle is None:
            self._zcan.CloseDevice(self._dev_handle)
            raise CANError(f"初始化{self.channel}号通道失败！")

        # 启动通道
        ret = self._zcan.StartCAN(self._chn_handle)
        if ret != ZCAN_STATUS_OK:
            self._zcan.CloseDevice(self._dev_handle)
            raise CANError(f"启动{self.channel}号通道失败！")

        # 清空缓冲区
        self._zcan.ClearBuffer(self._chn_handle)
        print(f"✅ {self.channel}号通道初始化成功（波特率{self.baud_rate}），句柄：{self._chn_handle}")

    @staticmethod
    def _parse_can_frame_id(can_id: int) -> tuple:
        """
        解析CAN ID中的标识位和真实ID（内部静态方法）
        :param can_id: ZCAN_CAN_FRAME的can_id值
        :return: (real_id, is_extended, is_remote, is_error)
        """
        is_error = (can_id >> 31) & 0x01
        is_remote = (can_id >> 29) & 0x01
        is_extended = (can_id >> 30) & 0x01
        
        if is_extended:
            real_id = can_id & 0x1FFFFFFF
        else:
            real_id = can_id & 0x7FF
        return real_id, bool(is_extended), bool(is_remote), bool(is_error)

    @staticmethod
    def _pack_can_frame_id(real_id: int, is_extended: bool = False, 
                            is_remote: bool = False, is_error: bool = False) -> int:
        """
        将真实ID和标识位打包为can_id（内部静态方法）
        """
        can_id = real_id
        if is_extended:
            can_id |= (1 << 30)
        if is_remote:
            can_id |= (1 << 29)
        if is_error:
            can_id |= (1 << 31)
        return can_id

    def send(self, can_id: int, data: Union[List[int], bytes], 
             is_extended: bool = False, is_remote: bool = False) -> int:
        """
        发送一帧CAN数据
        :param can_id: CAN ID（标准帧范围0~0x7FF，扩展帧范围0~0x1FFFFFFF）
        :param data: 数据字节列表或字节串，长度不超过8
        :param is_extended: 是否为扩展帧
        :param is_remote: 是否为远程帧
        :return: 成功发送的帧数（通常为1）
        :raises CANError: 如果参数无效或发送失败
        """
        if len(data) > 8:
            raise CANError("数据长度不能超过8字节")
        if is_extended and (can_id > 0x1FFFFFFF):
            raise CANError("扩展帧ID超出范围 (0~0x1FFFFFFF)")
        if not is_extended and (can_id > 0x7FF):
            raise CANError("标准帧ID超出范围 (0~0x7FF)")

        transmit_num = 1
        msgs = (ZCAN_Transmit_Data * transmit_num)()
        msgs[0].transmit_type = 0

        frame = msgs[0].frame
        frame.can_id = self._pack_can_frame_id(can_id, is_extended, is_remote)
        frame.can_dlc = len(data)
        # 将数据填入frame.data（长度为8的c_ubyte数组）
        for i in range(len(data)):
            frame.data[i] = data[i]
        # 剩余字节置0（可选，但默认已为0）

        sent = self._zcan.Transmit(self._chn_handle, msgs, transmit_num)
        if sent <= 0:
            raise CANError("发送失败")
        return sent

    def receive(self) -> List[Dict]:
        """
        非阻塞接收当前缓冲区中的所有CAN帧
        :return: 帧列表，每个帧包含以下字段：
                 - id: 真实CAN ID (int)
                 - data: 数据字节列表 (List[int])
                 - timestamp: 时间戳 (int, 微秒)
                 - is_extended: 是否扩展帧 (bool)
                 - is_remote: 是否远程帧 (bool)
                 - is_error: 是否错误帧 (bool)
        """
        frames = []
        # 获取缓冲区待接收帧数
        rcv_num = self._zcan.GetReceiveNum(self._chn_handle, ZCAN_TYPE_CAN)
        if rcv_num <= 0:
            return frames

        # 接收数据（超时设为0，立即返回）
        rcv_msg, actual_rcv_num = self._zcan.Receive(self._chn_handle, rcv_num, 0)
        if actual_rcv_num <= 0:
            return frames

        for i in range(actual_rcv_num):
            frame = rcv_msg[i].frame
            timestamp = rcv_msg[i].timestamp
            real_id, is_extended, is_remote, is_error = self._parse_can_frame_id(frame.can_id)
            data = [frame.data[j] for j in range(frame.can_dlc)]
            frames.append({
                'id': real_id,
                'data': data,
                'timestamp': timestamp,
                'is_extended': is_extended,
                'is_remote': is_remote,
                'is_error': is_error
            })
        return frames

    def close(self):
        """关闭设备并释放资源"""
        if self._chn_handle is not None:
            self._zcan.ResetCAN(self._chn_handle)
            self._chn_handle = None
        if self._dev_handle is not None:
            ret = self._zcan.CloseDevice(self._dev_handle)
            if ret == ZCAN_STATUS_OK:
                print("✅ 设备已成功关闭")
            else:
                print("❌ 设备关闭失败")
            self._dev_handle = None

    def __enter__(self):
        """支持上下文管理器"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """退出上下文时自动关闭设备"""
        self.close()


# ===================== 使用示例 =====================
if __name__ == "__main__":
    try:
        # 1. 创建设备对象（自动打开并初始化）
        with USBCANDevice(device_index=0, channel=0, baud_rate="500K") as can:
            print("CAN设备已准备就绪")

            # 可选：发送一帧测试数据
            # can.send(0x123, [0xAA, 0xBB, 0xCC, 0xDD], is_extended=False)

            # 2. 主循环中轮询接收数据
            print("开始轮询接收CAN数据（按Ctrl+C退出）...")
            while True:
                frames = can.receive()
                for f in frames:
                    print(f"[{time.strftime('%H:%M:%S')}] "
                          f"ID=0x{f['id']:X} "
                          f"({'扩展' if f['is_extended'] else '标准'}) "
                          f"{'远程' if f['is_remote'] else '数据'} "
                          f"数据={[hex(x) for x in f['data']]} "
                          f"时间戳={f['timestamp']}us")
                time.sleep(0.01)  # 降低CPU占用

    except CANError as e:
        print(f"CAN错误: {e}")
    except KeyboardInterrupt:
        print("\n用户中断，程序退出")
    except Exception as e:
        print(f"其他错误: {e}")