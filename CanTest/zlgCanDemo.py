from zlgcan import *
import time
import platform
import os
import signal

# 全局变量：控制循环接收的开关
is_running = True

def signal_handler(signum, frame):
    """处理Ctrl+C中断，优雅退出"""
    global is_running
    print("\n⚠️  接收到退出信号，准备停止接收...")
    is_running = False

# 注册Ctrl+C中断处理
signal.signal(signal.SIGINT, signal_handler)

# 初始化ZCAN库对象
zcanlib = ZCAN() 

# ===================== 新增：CAN帧解析工具函数 =====================
def parse_can_frame_id(can_id):
    """
    解析CAN ID中的标识位和真实ID
    :param can_id: ZCAN_CAN_FRAME的can_id值
    :return: (real_id, is_extended, is_remote, is_error)
    """
    is_error = (can_id >> 31) & 0x01    # bit31: 错误帧标识
    is_remote = (can_id >> 29) & 0x01   # bit29: 远程帧标识
    is_extended = (can_id >> 30) & 0x01 # bit30: 扩展帧标识
    
    # 提取真实的CAN ID（屏蔽标识位）
    if is_extended:
        real_id = can_id & 0x1FFFFFFF  # 扩展帧：保留bit0-28
    else:
        real_id = can_id & 0x7FF       # 标准帧：保留bit0-10
    return real_id, is_extended, is_remote, is_error

def pack_can_frame_id(real_id, is_extended=False, is_remote=False, is_error=False):
    """
    将真实ID和标识位打包为can_id
    :param real_id: 真实CAN ID（标准帧0~0x7FF，扩展帧0~0x1FFFFFFF）
    :param is_extended: 是否扩展帧
    :param is_remote: 是否远程帧
    :param is_error: 是否错误帧
    :return: 打包后的can_id
    """
    can_id = real_id
    if is_extended:
        can_id |= (1 << 30)  # 设置bit30为1（扩展帧）
    if is_remote:
        can_id |= (1 << 29)  # 设置bit29为1（远程帧）
    if is_error:
        can_id |= (1 << 31)  # 设置bit31为1（错误帧）
    return can_id

def open_usbcan1(device_index=0):
    """打开USBCAN1设备"""
    device_handle = zcanlib.OpenDevice(ZCAN_USBCAN1, device_index, 0)
    if device_handle == INVALID_DEVICE_HANDLE:
        print(f"❌ 打开USBCAN1设备（索引{device_index}）失败！")
        return None
    print(f"✅ 设备打开成功，句柄：{device_handle}")
    return device_handle

def init_can_channel(device_handle, channel_idx=0, baud_rate="500K"):
    """初始化并启动CAN通道（默认0号通道）"""
    chn_init_cfg = ZCAN_CHANNEL_INIT_CONFIG()
    chn_init_cfg.can_type = ZCAN_TYPE_CAN
    
    # 波特率时序参数
    baud_config = {
        "250K": (0, 0x34),
        "500K": (0, 0x1C),
        "1M":   (0, 0x0E)
    }
    if baud_rate not in baud_config:
        print(f"❌ 不支持的波特率：{baud_rate}")
        return None
    chn_init_cfg.config.can.timing0, chn_init_cfg.config.can.timing1 = baud_config[baud_rate]
    
    # 滤波：接收所有帧
    chn_init_cfg.config.can.acc_code = 0x00000000
    chn_init_cfg.config.can.acc_mask = 0xFFFFFFFF
    chn_init_cfg.config.can.filter = 0
    chn_init_cfg.config.can.mode = 0
    
    # 初始化通道
    chn_handle = zcanlib.InitCAN(device_handle, channel_idx, chn_init_cfg)
    if chn_handle is None:
        print(f"❌ 初始化{channel_idx}号通道失败！")
        return None
    
    # 启动通道
    ret = zcanlib.StartCAN(chn_handle)
    if ret != ZCAN_STATUS_OK:
        print(f"❌ 启动{channel_idx}号通道失败！")
        return None
    
    # 清空缓冲区
    zcanlib.ClearBuffer(chn_handle)
    print(f"✅ {channel_idx}号通道初始化成功（波特率{baud_rate}），句柄：{chn_handle}")
    return chn_handle

def loop_receive_can(chn_handle, interval=0.01):
    """循环接收CAN数据（核心修正：解析can_id中的eff/rtr）"""
    print(f"\n📡 开始循环接收0号通道数据（按Ctrl+C停止）...")
    frame_count = 0  # 累计接收帧数
    while is_running:
        # 获取缓冲区待接收帧数
        rcv_num = zcanlib.GetReceiveNum(chn_handle, ZCAN_TYPE_CAN)
        if rcv_num > 0:
            # 接收数据（超时10ms，避免阻塞）
            rcv_msg, actual_rcv_num = zcanlib.Receive(chn_handle, rcv_num, 10)
            if actual_rcv_num > 0:
                frame_count += actual_rcv_num
                # 解析每帧数据
                for i in range(actual_rcv_num):
                    frame = rcv_msg[i].frame
                    timestamp = rcv_msg[i].timestamp
                    # 解析CAN ID和标识位（核心修正）
                    real_id, is_extended, is_remote, is_error = parse_can_frame_id(frame.can_id)
                    # 提取数据
                    data = [frame.data[j] for j in range(frame.can_dlc)]
                    # 格式化打印（避免eff属性错误）
                    print(f"[{time.strftime('%H:%M:%S')}] "
                          f"累计{frame_count}帧 | 真实ID=0x{real_id:X} "
                          f"({'扩展帧' if is_extended else '标准帧'}) | "
                          f"{'远程帧' if is_remote else '数据帧'} | "
                          f"数据={[hex(x) for x in data]} | "
                          f"时间戳={timestamp}us")
        # 降低CPU占用
        time.sleep(interval)
    print(f"\n🛑 循环接收停止，累计接收{frame_count}帧数据")

# 可选：发送测试帧函数（修正eff赋值方式）
def send_test_frame(chn_handle):
    """发送测试帧（用于验证接收，修正了can_id打包逻辑）"""
    transmit_num = 1
    msgs = (ZCAN_Transmit_Data * transmit_num)()
    msgs[0].transmit_type = 0
    
    # 配置帧参数（核心修正：打包can_id）
    frame = msgs[0].frame
    # 标准帧 ID=0x123，数据帧
    frame.can_id = pack_can_frame_id(real_id=0x123, is_extended=False, is_remote=False)
    frame.can_dlc = 4
    frame.data = (c_ubyte * 8)(0xAA, 0xBB, 0xCC, 0xDD, 0,0,0,0)
    
    # 发送帧
    ret = zcanlib.Transmit(chn_handle, msgs, transmit_num)
    if ret > 0:
        print("\n📤 发送测试帧成功：ID=0x123（标准帧），数据=[0xAA,0xBB,0xCC,0xDD]")
    else:
        print("\n❌ 发送测试帧失败")

if __name__ == "__main__":
    # ===================== 适配Python 3.8+ DLL路径 =====================
    if platform.python_version() >= '3.8.0':
        os.add_dll_directory(os.getcwd())
        print(f"📌 Python 3.8+，已添加DLL目录：{os.getcwd()}")
    
    # ===================== 1. 打开USBCAN1设备 =====================
    dev_handle = open_usbcan1(device_index=0)
    if dev_handle is None:
        exit(1)
    
    # ===================== 2. 初始化0号通道 =====================
    chn0_handle = init_can_channel(dev_handle, channel_idx=0, baud_rate="500K")
    if chn0_handle is None:
        zcanlib.CloseDevice(dev_handle)
        exit(1)
    
    # ===================== 3. 可选：发送测试数据（验证接收） =====================
    # 取消注释可发送测试帧
    # send_test_frame(chn0_handle)
    
    # ===================== 4. 循环接收数据 =====================
    loop_receive_can(chn0_handle, interval=0.01)
    
    # ===================== 5. 关闭资源 =====================
    print("\n========== 清理资源 ==========")
    zcanlib.ResetCAN(chn0_handle)
    ret = zcanlib.CloseDevice(dev_handle)
    if ret == ZCAN_STATUS_OK:
        print("✅ 设备已成功关闭")
    else:
        print("❌ 设备关闭失败")
    
    print("\n程序正常退出！")