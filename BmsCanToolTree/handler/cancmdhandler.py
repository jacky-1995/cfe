import logging
# import path
from util.zlgcan import *
import serial
import serial.tools.list_ports
import time
from threading import Lock
from handler import canacmdhandler
from protocol import aprotocol
from typing import List, Dict, Union, Optional

class CANError(Exception):
    """CAN操作相关异常"""
    pass

def get_ports():
    port_name = [
        "USBCAN1 (I+)",
        "USBCAN1 (I+)",
        "USBCAN2 (II+)",
        "USBCAN2A",
        "USBCAN_E_U",
        "USBCAN_2E_U"
    ]
    return port_name

def get_baud_rate():
    port_name  = {
            "250K": (0, 0x34),
            "500K": (0, 0x1C),
            "1M":   (0, 0x0E)
        }
    return port_name

def common_check_func(buf: bytes, cmd: bytes = b''):
    if buf[-1:] == b'\r':
        return (aprotocol.CMD_EXEC_STATUS.OK, buf[0:-1])
    elif buf[-1:] == b'\n':
        return (aprotocol.CMD_EXEC_STATUS.OK, buf[0:-2])
    elif len(buf) >= 256:
        return (aprotocol.CMD_EXEC_STATUS.OK, buf[0:256])
    else:
        return (aprotocol.CMD_EXEC_STATUS.WAITING, buf)


class Handler(canacmdhandler.Handler):

    def __init__(self, device_index=None, channel=None, baud_rate=None ,device_type =ZCAN_USBCAN1):
        super().__init__()
        self._handler = ZCAN()
        self.device_index = device_index
        self.channel = channel
        self.baud_rate = baud_rate
        self.device_type = ZCAN_USBCAN1
        self._last_cmd_time = time.time()
        self._lock = Lock()

    @property
    def port(self):
        return self._handler.port

    @port.setter
    def port(self, value):
        self._handler.setPort(value)

    @property
    def baudrate(self):
        return self._handler.baudrate

    @baudrate.setter
    def baudrate(self, value):
        self._handler.baudrate = value


    def _init_channel(self):
        """初始化并启动CAN通道（内部方法）"""
        # 波特率时序参数表
        baud_config = get_baud_rate()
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

        self._chn_handle = self._handler.InitCAN(self._dev_handle, self.channel, chn_init_cfg)
        if self._chn_handle is None:
            self._handler.CloseDevice(self._dev_handle)
            raise CANError(f"初始化{self.channel}号通道失败！")

        # 启动通道
        ret = self._handler.StartCAN(self._chn_handle)
        if ret != ZCAN_STATUS_OK:
            self._handler.CloseDevice(self._dev_handle)
            raise CANError(f"启动{self.channel}号通道失败！")

        # 清空缓冲区
        self._handler.ClearBuffer(self._chn_handle)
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
    
    def exec_cmd(self, can_id: int, data: Union[List[int], bytes], 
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

        sent = self._handler.Transmit(self._chn_handle, msgs, transmit_num)
        if sent <= 0:
            raise CANError("发送失败")
        self.tx_count += 1
        return True,sent
    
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
        rcv_num = self._handler.GetReceiveNum(self._chn_handle, ZCAN_TYPE_CAN)
        if rcv_num <= 0:
            return frames

        # 接收数据（超时设为0，立即返回）
        rcv_msg, actual_rcv_num = self._handler.Receive(self._chn_handle, rcv_num, 0)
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
        self.rx_count += 1
        return frames
    

    def open(self):
        self.device_index= int(self.device_index)
        self.channel= int(self.channel)
        """打开设备（内部方法）"""
        self._dev_handle = self._handler.OpenDevice(self.device_type, self.device_index, 0)
        if self._dev_handle == INVALID_DEVICE_HANDLE:
            raise CANError(f"打开USBCAN1设备（索引{self.device_index}）失败！")
        print(f"✅ 设备打开成功，句柄：{self._dev_handle}")
        self._init_channel()


    def close(self):
        self.tx_count = 0
        self.rx_count = 0
       # 1. 检查并关闭设备 (修复部分)
        if hasattr(self, '_dev_handle') and self._dev_handle != INVALID_DEVICE_HANDLE:
            # 调用 ZCAN 提供的 CloseDevice 方法，并传入设备句柄
            self._handler.CloseDevice(self._dev_handle)
            self._dev_handle = INVALID_DEVICE_HANDLE  # 标记为已关闭，防止重复关闭
            print("✅ 设备已关闭")


if __name__ == '__main__':
    # ports = get_ports()
    handler = Handler(device_index=0, channel=0, baud_rate="500K")
        # 打开设备
    handler.open()
    handler.close()
    # 初始化通道
    # handler._init_channel()
    # handler.rev_check_func = common_check_func
    # handler.timeout_ms = 10000
    # handler.try_times = 1
    # handler.try_interval_ms = 1000
    # rev = handler.exec_cmd(b"^P004QPI\r")
    # handler.exec_cmd(0x123, [0xAA, 0xBB, 0xCC, 0xDD], is_extended=False)
    # while True:
    #     frames = handler.receive()
    #     for f in frames:
    #         print(f"[{time.strftime('%H:%M:%S')}] "
    #                 f"ID=0x{f['id']:X} "
    #                 f"({'扩展' if f['is_extended'] else '标准'}) "
    #                 f"{'远程' if f['is_remote'] else '数据'} "
    #                 f"数据={[hex(x) for x in f['data']]} "
    #                 f"时间戳={f['timestamp']}us")
    #     time.sleep(0.01)  # 降低CPU占用

