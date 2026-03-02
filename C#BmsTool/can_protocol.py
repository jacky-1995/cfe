from can_structs import *

class CanProtocol:
    @staticmethod
    def can_id_analysis(can_id):
        """解析29位扩展CAN ID（对应原Can_id_Analysis）"""
        res = Can_Comm_id_bit()
        if can_id & 0x1FFFFFFF != can_id:  # 29位校验
            return None
        
        # 位分解（按原C#规则：SN(3)/地址(5)/功能码(4)/帧方向(3)/OTA标识(3)/序号(8)）
        res.Dev_SN = (can_id >> 26) & 0x07          # 26-28位：SN(3位)
        res.Dev_Addr = (can_id >> 21) & 0x1F         # 21-25位：地址(5位)
        res.Fun_code = (can_id >> 17) & 0x0F         # 17-20位：功能码(4位)
        res.Data_status = (can_id >> 14) & 0x07      # 14-16位：帧方向(3位)
        res.Boot_Code = (can_id >> 11) & 0x07        # 11-13位：OTA标识(3位)
        res.Num = can_id & 0xFF                      # 0-7位：序号(8位)
        res.Frame_len = (can_id >> 8) & 0x07         # 8-10位：帧长度(3位)
        return res

    @staticmethod
    def boot_id_generate(dev_sn, dev_addr, fun_code, data_status, boot_code, num):
        """生成OTA Boot模式CAN ID（对应原Boot_id_Generate_1）"""
        can_id = 0
        # 拼接29位ID
        can_id |= (dev_sn & 0x07) << 26
        can_id |= (dev_addr & 0x1F) << 21
        can_id |= (fun_code & 0x0F) << 17
        can_id |= (data_status & 0x07) << 14
        can_id |= (boot_code & 0x07) << 11
        can_id |= (0x00 & 0x07) << 8  # Frame_len默认0
        can_id |= num & 0xFF
        return can_id

    @staticmethod
    def create_can_obj(can_id, data, is_extend=True, is_remote=False, send_type=0):
        """创建VCI_CAN_OBJ对象"""
        can_obj = VCI_CAN_OBJ()
        can_obj.ID = can_id
        can_obj.TimeStamp = 0
        can_obj.TimeFlag = 0
        can_obj.SendType = send_type
        can_obj.RemoteFlag = 1 if is_remote else 0
        can_obj.ExternFlag = 1 if is_extend else 0
        can_obj.DataLen = len(data) if len(data) <=8 else 8
        # 填充数据
        for i in range(can_obj.DataLen):
            can_obj.Data[i] = data[i] if i < len(data) else 0
        # 预留位清零
        for i in range(3):
            can_obj.Reserved[i] = 0
        return can_obj
# ==================== 调用示例 ====================
if __name__ == "__main__":
    # 示例1：正常的29位CAN ID解析
    test_can_id_1 = 0x12345678  # 测试用29位CAN ID
    result_1 = CanProtocol.can_id_analysis(test_can_id_1)
    if result_1:
        print("=== 示例1：正常29位CAN ID解析结果 ===")
        print(f"原始CAN ID (十六进制): 0x{test_can_id_1:08X}")
        print(f"设备序列号(Dev_SN): {result_1.Dev_SN}")
        print(f"设备地址(Dev_Addr): {result_1.Dev_Addr}")
        print(f"功能码(Fun_code): {result_1.Fun_code}")
        print(f"帧方向(Data_status): {result_1.Data_status}")
        print(f"OTA标识(Boot_Code): {result_1.Boot_Code}")
        print(f"帧长度(Frame_len): {result_1.Frame_len}")
        print(f"序号(Num): {result_1.Num}\n")
    
    # # 示例2：超出29位范围的CAN ID（预期返回None）
    # test_can_id_2 = 0x20000000  # 超过29位的CAN ID（第30位为1）
    # result_2 = CanProtocol.can_id_analysis(test_can_id_2)
    # print("=== 示例2：超出29位范围的CAN ID ===")
    # print(f"原始CAN ID (十六进制): 0x{test_can_id_2:08X}")
    # print(f"解析结果: {result_2}\n")
    
    # # 示例3：使用boot_id_generate生成的ID进行解析（反向验证）
    # print("=== 示例3：生成ID后反向解析（验证一致性） ===")
    # # 先定义生成ID的参数
    # dev_sn = 5
    # dev_addr = 10
    # fun_code = 8
    # data_status = 3
    # boot_code = 2
    # num = 200
    
    # # 生成CAN ID（这里补充实现boot_id_generate方法）
    # def boot_id_generate(dev_sn, dev_addr, fun_code, data_status, boot_code, num):
    #     can_id = 0
    #     can_id |= (dev_sn & 0x07) << 26
    #     can_id |= (dev_addr & 0x1F) << 21
    #     can_id |= (fun_code & 0x0F) << 17
    #     can_id |= (data_status & 0x07) << 14
    #     can_id |= (boot_code & 0x07) << 11
    #     can_id |= (0x00 & 0x07) << 8  # Frame_len默认0
    #     can_id |= num & 0xFF
    #     return can_id
    
    # generated_id = boot_id_generate(dev_sn, dev_addr, fun_code, data_status, boot_code, num)
    # parsed_result = CanProtocol.can_id_analysis(generated_id)
    
    # print(f"生成的CAN ID: 0x{generated_id:08X}")
    # print(f"解析后Dev_SN: {parsed_result.Dev_SN} (预期: {dev_sn})")
    # print(f"解析后Dev_Addr: {parsed_result.Dev_Addr} (预期: {dev_addr})")
    # print(f"解析后Fun_code: {parsed_result.Fun_code} (预期: {fun_code})")
    # print(f"解析后Data_status: {parsed_result.Data_status} (预期: {data_status})")
    # print(f"解析后Boot_Code: {parsed_result.Boot_Code} (预期: {boot_code})")
    # print(f"解析后Num: {parsed_result.Num} (预期: {num})")
    # print(f"解析后Frame_len: {parsed_result.Frame_len} (预期: 0)")