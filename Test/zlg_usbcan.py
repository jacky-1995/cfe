# zlg_usbcan1.py
from zlgcan import *
import time
import platform
import os
import signal
import threading
from typing import Optional, List, Dict, Union


class ZLGUSBCAN1:
    """
    ZLG USBCAN1设备封装类
    功能：设备管理、CAN通道初始化、CAN帧发送、循环接收（支持线程/阻塞模式）、资源自动释放
    """
    def __init__(self, 
                 device_index: int = 0,
                 channel_idx: int = 0,
                 baud_rate: str = "500K",
                 receive_interval: float = 0.01):
        """
        初始化USBCAN1设备对象
        :param device_index: 设备索引（默认0，多设备时递增）
        :param channel_idx: CAN通道索引（默认0）
        :param baud_rate: 波特率（"250K"/"500K"/"1M"，默认500K）
        :param receive_interval: 循环接收检测间隔（秒，默认0.01）
        """
        # 配置参数
        self.device_index = device_index
        self.channel_idx = channel_idx
        self.baud_rate = baud_rate
        self.receive_interval = receive_interval
        
        # 状态变量
        self.zcanlib: Optional[ZCAN] = None
        self.device_handle: Optional[int] = None
        self.channel_handle: Optional[int] = None
        self.is_running: bool = False
        self.receive_thread: Optional[threading.Thread] = None
        self.receive_callback: Optional[callable] = None  # 接收回调函数
        
        # 适配Python 3.8+ DLL路径
        self._fix_dll_path()
        
        # 初始化CAN库
        self._init_can_lib()

    def _fix_dll_path(self) -> None:
        """适配Python 3.8+的DLL搜索路径"""
        if platform.python_version() >= '3.8.0':
            try:
                os.add_dll_directory(os.getcwd())
            except Exception as e:
                print(f"⚠️  添加DLL目录失败（不影响非Windows系统）：{e}")

    def _init_can_lib(self) -> None:
        """初始化ZCAN库对象"""
        try:
            self.zcanlib = ZCAN()
            if not hasattr(self.zcanlib, "_ZCAN__dll") or self.zcanlib._ZCAN__dll is None:
                raise RuntimeError("ZCAN DLL加载失败")
        except Exception as e:
            raise RuntimeError(f"初始化CAN库失败：{e}")

    @staticmethod
    def parse_can_frame_id(can_id: int) -> tuple:
        """
        解析CAN ID中的标识位和真实ID
        :param can_id: ZCAN_CAN_FRAME的can_id值
        :return: (real_id: int, is_extended: bool, is_remote: bool, is_error: bool)
        """
        is_error = (can_id >> 31) & 0x01    # bit31: 错误帧标识
        is_remote = (can_id >> 29) & 0x01   # bit29: 远程帧标识
        is_extended = (can_id >> 30) & 0x01 # bit30: 扩展帧标识
        
        # 提取真实CAN ID（屏蔽标识位）
        real_id = can_id & (0x1FFFFFFF if is_extended else 0x7FF)
        return real_id, is_extended, is_remote, is_error

    @staticmethod
    def pack_can_frame_id(real_id: int, 
                          is_extended: bool = False, 
                          is_remote: bool = False, 
                          is_error: bool = False) -> int:
        """
        将真实ID和标识位打包为can_id
        :param real_id: 真实CAN ID（标准帧0~0x7FF，扩展帧0~0x1FFFFFFF）
        :param is_extended: 是否扩展帧
        :param is_remote: 是否远程帧
        :param is_error: 是否错误帧
        :return: 打包后的can_id
        """
        if (not is_extended and real_id > 0x7FF) or (is_extended and real_id > 0x1FFFFFFF):
            raise ValueError(f"CAN ID超出范围：{real_id}（扩展帧{is_extended}）")
        
        can_id = real_id
        if is_extended:
            can_id |= (1 << 30)
        if is_remote:
            can_id |= (1 << 29)
        if is_error:
            can_id |= (1 << 31)
        return can_id

    def open_device(self) -> bool:
        """
        打开USBCAN1设备
        :return: 成功返回True，失败返回False
        """
        if self.zcanlib is None:
            print("❌ CAN库未初始化")
            return False
        
        self.device_handle = self.zcanlib.OpenDevice(ZCAN_USBCAN1, self.device_index, 0)
        if self.device_handle == INVALID_DEVICE_HANDLE:
            print(f"❌ 打开USBCAN1设备（索引{self.device_index}）失败")
            self.device_handle = None
            return False
        
        print(f"✅ USBCAN1设备打开成功，句柄：{self.device_handle}")
        return True

    def init_channel(self) -> bool:
        """
        初始化并启动CAN通道
        :return: 成功返回True，失败返回False
        """
        if self.device_handle is None:
            print("❌ 设备未打开，无法初始化通道")
            return False
        
        # 通道配置
        chn_init_cfg = ZCAN_CHANNEL_INIT_CONFIG()
        chn_init_cfg.can_type = ZCAN_TYPE_CAN
        
        # 波特率时序配置
        baud_config = {
            "250K": (0, 0x34),
            "500K": (0, 0x1C),
            "1M":   (0, 0x0E)
        }
        if self.baud_rate not in baud_config:
            print(f"❌ 不支持的波特率：{self.baud_rate}")
            return False
        chn_init_cfg.config.can.timing0, chn_init_cfg.config.can.timing1 = baud_config[self.baud_rate]
        
        # 滤波配置：接收所有帧
        chn_init_cfg.config.can.acc_code = 0x00000000
        chn_init_cfg.config.can.acc_mask = 0xFFFFFFFF
        chn_init_cfg.config.can.filter = 0
        chn_init_cfg.config.can.mode = 0  # 正常模式
        
        # 初始化通道
        self.channel_handle = self.zcanlib.InitCAN(self.device_handle, self.channel_idx, chn_init_cfg)
        if self.channel_handle is None:
            print(f"❌ 初始化{self.channel_idx}号通道失败")
            return False
        
        # 启动通道
        ret = self.zcanlib.StartCAN(self.channel_handle)
        if ret != ZCAN_STATUS_OK:
            print(f"❌ 启动{self.channel_idx}号通道失败")
            self.channel_handle = None
            return False
        
        # 清空缓冲区
        self.zcanlib.ClearBuffer(self.channel_handle)
        print(f"✅ {self.channel_idx}号通道初始化成功（波特率{self.baud_rate}），句柄：{self.channel_handle}")
        return True

    def send_frame(self, 
                   real_id: int, 
                   data: List[int], 
                   data_len: int, 
                   is_extended: bool = False, 
                   is_remote: bool = False) -> int:
        """
        发送CAN帧
        :param real_id: 真实CAN ID（标准帧0~0x7FF，扩展帧0~0x1FFFFFFF）
        :param data: 数据列表（最多8字节）
        :param data_len: 数据长度（1~8）
        :param is_extended: 是否扩展帧（默认False）
        :param is_remote: 是否远程帧（默认False）
        :return: 成功发送的帧数（失败返回0）
        """
        if self.channel_handle is None:
            print("❌ 通道未初始化，无法发送帧")
            return 0
        
        if data_len < 1 or data_len > 8:
            print("❌ 数据长度必须为1~8字节")
            return 0
        
        # 构造发送帧数组
        transmit_num = 1
        msgs = (ZCAN_Transmit_Data * transmit_num)()
        msgs[0].transmit_type = 0
        
        # 打包CAN ID
        try:
            msgs[0].frame.can_id = self.pack_can_frame_id(real_id, is_extended, is_remote)
        except ValueError as e:
            print(f"❌ 打包CAN ID失败：{e}")
            return 0
        
        # 设置帧参数
        msgs[0].frame.can_dlc = data_len
        # 填充数据（不足补0）
        for j in range(8):
            msgs[0].frame.data[j] = data[j] if j < len(data) else 0x00
        
        # 发送帧
        ret = self.zcanlib.Transmit(self.channel_handle, msgs, transmit_num)
        if ret > 0:
            print(f"📤 发送成功：ID=0x{real_id:X}（{'扩展帧' if is_extended else '标准帧'}），数据={[hex(x) for x in data[:data_len]]}")
        else:
            print(f"❌ 发送失败：ID=0x{real_id:X}")
        return ret

    def _loop_receive(self) -> None:
        """内部循环接收逻辑（线程执行）"""
        if self.channel_handle is None:
            print("❌ 通道未初始化，无法接收数据")
            return
        
        frame_count = 0
        print(f"\n📡 开始循环接收{self.channel_idx}号通道数据（按Ctrl+C停止）...")
        
        while self.is_running:
            # 获取待接收帧数
            rcv_num = self.zcanlib.GetReceiveNum(self.channel_handle, ZCAN_TYPE_CAN)
            if rcv_num > 0:
                # 接收数据（超时10ms）
                rcv_msg, actual_rcv_num = self.zcanlib.Receive(self.channel_handle, rcv_num, 10)
                if actual_rcv_num > 0:
                    frame_count += actual_rcv_num
                    # 解析每帧数据
                    for i in range(actual_rcv_num):
                        frame = rcv_msg[i].frame
                        timestamp = rcv_msg[i].timestamp
                        # 解析CAN ID
                        real_id, is_extended, is_remote, is_error = self.parse_can_frame_id(frame.can_id)
                        # 跳过错误帧
                        if is_error:
                            continue
                        # 提取数据
                        data = [frame.data[j] for j in range(frame.can_dlc)]
                        # 构造帧数据字典
                        frame_info = {
                            "timestamp": timestamp,
                            "real_id": real_id,
                            "is_extended": is_extended,
                            "is_remote": is_remote,
                            "data_len": frame.can_dlc,
                            "data": data,
                            "frame_count": frame_count
                        }
                        # 调用回调函数（如果设置）
                        if self.receive_callback is not None:
                            try:
                                self.receive_callback(frame_info)
                            except Exception as e:
                                print(f"⚠️  接收回调函数执行异常：{e}")
                        # 默认打印
                        else:
                            print(f"[{time.strftime('%H:%M:%S')}] "
                                  f"累计{frame_count}帧 | ID=0x{real_id:X} "
                                  f"({'扩展帧' if is_extended else '标准帧'}) | "
                                  f"数据={[hex(x) for x in data]} | "
                                  f"时间戳={timestamp}us")
            # 降低CPU占用
            time.sleep(self.receive_interval)
        
        print(f"\n🛑 循环接收停止，累计接收{frame_count}帧数据")

    def start_loop_receive(self, callback: Optional[callable] = None) -> bool:
        """
        启动循环接收（线程模式，不阻塞主线程）
        :param callback: 接收回调函数（参数为frame_info字典），可选
        :return: 成功返回True，失败返回False
        """
        if self.channel_handle is None:
            print("❌ 通道未初始化，无法启动接收")
            return False
        
        if self.is_running:
            print("⚠️  循环接收已在运行")
            return True
        
        self.is_running = True
        self.receive_callback = callback
        # 启动接收线程
        self.receive_thread = threading.Thread(target=self._loop_receive, daemon=True)
        self.receive_thread.start()
        return True

    def stop_receive(self) -> None:
        """停止循环接收"""
        self.is_running = False
        if self.receive_thread is not None and self.receive_thread.is_alive():
            self.receive_thread.join(timeout=1)
        print("✅ 循环接收已停止")

    def close(self) -> None:
        """释放所有资源（设备/通道）"""
        # 停止接收
        self.stop_receive()
        
        # 复位通道
        if self.channel_handle is not None:
            self.zcanlib.ResetCAN(self.channel_handle)
            self.channel_handle = None
        
        # 关闭设备
        if self.device_handle is not None:
            ret = self.zcanlib.CloseDevice(self.device_handle)
            if ret == ZCAN_STATUS_OK:
                print("✅ USBCAN1设备已关闭")
            else:
                print("❌ 关闭USBCAN1设备失败")
            self.device_handle = None

    def __del__(self):
        """析构函数：自动释放资源"""
        self.close()


# ===================== 信号处理：全局Ctrl+C停止 =====================
def global_signal_handler(signum, frame):
    """全局Ctrl+C处理"""
    print("\n⚠️  接收到全局退出信号")
    # 此处可添加全局清理逻辑
    exit(0)

signal.signal(signal.SIGINT, global_signal_handler)


# ===================== 测试示例（可删除，仅用于验证） =====================
if __name__ == "__main__":
    # 示例1：基础使用（默认打印）
    def test_basic():
        # 初始化设备
        can_device = ZLGUSBCAN1(device_index=0, channel_idx=0, baud_rate="500K")
        # 打开设备+初始化通道
        if not can_device.open_device() or not can_device.init_channel():
            return
        
        # 可选：发送测试帧
        can_device.send_frame(real_id=0x123, data=[0xAA, 0xBB, 0xCC, 0xDD], data_len=4)
        
        # 启动循环接收（默认打印）
        can_device.start_loop_receive()
        
        # 保持主线程运行（模拟项目主流程）
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            can_device.close()

    # 示例2：自定义回调（集成到项目时推荐）
    def test_callback():
        # 自定义接收回调函数（集成到项目时，在此处理业务逻辑）
        def on_receive(frame_info):
            """
            接收回调函数：处理每帧数据
            :param frame_info: 帧信息字典
            """
            # 示例：仅处理ID=0x123的帧
            if frame_info["real_id"] == 0x123:
                print(f"📌 业务处理：ID=0x{frame_info['real_id']:X}，数据={frame_info['data']}")
        
        # 初始化设备
        can_device = ZLGUSBCAN1(device_index=0, channel_idx=0, baud_rate="500K")
        if not can_device.open_device() or not can_device.init_channel():
            return
        
        # 启动循环接收（自定义回调）
        can_device.start_loop_receive(callback=on_receive)
        
        # 项目主逻辑
        try:
            while True:
                # 模拟项目其他业务
                time.sleep(1)
        except KeyboardInterrupt:
            can_device.close()

    # 运行测试（二选一）
    # test_basic()
    test_callback()