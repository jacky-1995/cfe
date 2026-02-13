import time
import zcanpro

stopTask = False

def z_notify(type, obj):
    zcanpro.write_log("Notify " + str(type) + " " + str(obj))
    if type == "stop":
        zcanpro.write_log("Stop...")
        global stopTask
        stopTask = True


def test_dev_auto_send(busID): #配置发送的报文 包含 can和canfd 2种，
    autoSendFrms = [
        {
            "can_id": 0x10A, #设置can id 和 数据段
            "is_canfd": 0,
            "canfd_brs": 0,
            "data": [0, 1, 2, 3, 4], #设置 can报文 数据段
            "interval_ms": 500  #设置 can报文周期
        },
        {
            "can_id": 0x10B,
            "is_canfd": 1,
            "canfd_brs": 1,
            "data": [1, 2, 3, 4, 5, 6, 7, 8, 9, 0xA, 0xB, 0xC],
            "interval_ms": 1000
        }
    ]

    result = zcanpro.dev_auto_send_start(busID, autoSendFrms) #设置 调用 接口，将 报文和待发送的bus总线绑定
    if result == 0:#设置 判断是否 绑定成功
        zcanpro.write_log("start device auto send failed! ")
    else:
        zcanpro.write_log("device auto send started... ")

    global stopTask
    stopTask = False
    while not stopTask:#监听 是否 按下停止，若没有则 周期执行
        time.sleep(0.1)

    result = zcanpro.dev_auto_send_stop(busID) #设置 can报文 发送
    if result == 0:
        zcanpro.write_log("stop device auto send failed! ")
    else:
        zcanpro.write_log("device auto send stopped. ")


def z_main():
    buses = zcanpro.get_buses()  #设置 获取 can总线 bus
    zcanpro.write_log("Get buses: " + str(buses))
    if len(buses) >= 1:
        test_dev_auto_send(buses[0]["busID"])  #设置 调用接口发送报文到指定的bus


if __name__ == "__main__":
    z_main()