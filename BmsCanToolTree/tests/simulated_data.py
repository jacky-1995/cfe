import random,re
def decode_response_data(protocol_data):
    """解码响应数据（与您提供的函数相同）"""
    # 步骤1：原始处理（去空格 + 两位分割成列表）
    protocol_data = protocol_data.replace(" ", "")
    data_list = re.findall(r'.{2}', protocol_data)  # 按两位分割，返回列表
    
    # 步骤2：获取需要替换的片段长度（原data_list[16:-2]的长度）
    replace_length = len(data_list[16:-2]) if len(data_list) > 18 else 12
    
    # 步骤3：定义十六进制字符集，随机生成等长的两位十六进制数据片段
    hex_chars = '0123456789abcdef'  # 十六进制基础字符集（小写，与原数据一致）
    # 循环生成replace_length个随机两位十六进制字符串，组成新切片
    random_slice = [
        random.choice(hex_chars) + random.choice(hex_chars)
        for _ in range(replace_length)
    ]
    
    # 步骤4：拼接新的完整数据列表（前16位 + 随机切片 + 最后2位）并转为字符串
    new_data_list = data_list[:16] + random_slice + data_list[-2:]
    main_data_list = "".join(new_data_list)
    
    return main_data_list
def get_simulated_data():
    raw_data = "3204414332323334353637380000003c0000000003e80000000000c6000000000003b073000400030003006400000000000600100000000000000000000000000ba80ba40b140ae2b12e0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000001900030019000e001300327b0b"
    data_to_send = decode_response_data(raw_data)
    bytes_utf8 = bytes.fromhex(data_to_send)
    return bytes_utf8
if __name__ == "__main__":
    data_to_send = get_simulated_data()
    original_hex_str = data_to_send.hex()