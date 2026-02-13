# 1. 导入封装类（确保zlg_usbcan1.py和zlgcan.py在项目目录）
from zlg_usbcan import ZLGUSBCAN1
import time
# 2. 定义接收回调函数（核心：处理你的业务逻辑）
def my_receive_callback(frame_info):
    """
    自定义接收回调：每接收到一帧就会调用
    :param frame_info: 帧信息字典，包含以下字段：
        - timestamp: 时间戳（us）
        - real_id: 真实CAN ID（无标识位）
        - is_extended: 是否扩展帧（bool）
        - is_remote: 是否远程帧（bool）
        - data_len: 数据长度（1~8）
        - data: 数据列表（[0x01, 0x02, ...]）
        - frame_count: 累计接收帧数
    """
    # ========== 你的业务逻辑 ==========
    # 示例1：过滤特定ID
    if frame_info["real_id"] == 0x123:
        print(f"处理业务数据：{frame_info['data']}")
    
    # 示例2：解析数据（如温度、电压）
    # temp = frame_info["data"][0] + frame_info["data"][1]/100
    # print(f"温度：{temp}℃")

# 3. 初始化并启动设备
def init_can_device():
    # 初始化设备（参数可根据实际调整）
    can_dev = ZLGUSBCAN1(
        device_index=0,       # 设备索引
        channel_idx=0,        # 通道索引
        baud_rate="500K",     # 波特率
        receive_interval=0.01 # 接收检测间隔
    )
    
    # 打开设备+初始化通道
    if not can_dev.open_device() or not can_dev.init_channel():
        return None
    
    # 启动循环接收（传入自定义回调）
    can_dev.start_loop_receive(callback=my_receive_callback)
    return can_dev

# 4. 项目主流程
if __name__ == "__main__":
    # 初始化CAN设备
    can_device = init_can_device()
    if can_device is None:
        exit(1)
    
    # ========== 你的项目主逻辑 ==========
    try:
        # 示例：发送帧（按需调用）
        can_device.send_frame(
            real_id=0x456,          # 发送的ID
            data=[0x01, 0x02, 0x03],# 数据
            data_len=3,             # 数据长度
            is_extended=False       # 标准帧
        )
        
        # 保持项目运行
        while True:
            # 你的其他业务代码
            time.sleep(1)
    
    except KeyboardInterrupt:
        # 退出时释放资源
        can_device.close()