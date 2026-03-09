
import csv
import json
from typing import Dict, Any
from enum import Enum

# 解析hex字符串
def process_hex_string_list(origin_data_list,bytes_length):
    """
    处理带空格的十六进制字符串列表，按指定规则转换后返回最终整数值
    
    参数:
        origin_data_list (list): 包含多个带空格十六进制字符串的列表，例如 ["cf 00 00 00 81 c0 29 5a", "cf 04 00 00 21 1a b9 00"]
    
    返回:
        int: 处理后的最终整数值
    """
    # 输入验证：确保输入是列表且元素都是字符串
    if not isinstance(origin_data_list, list):
        raise TypeError("输入必须是列表类型")
    for item in origin_data_list:
        if not isinstance(item, str):
            raise TypeError("列表中的每个元素必须是字符串类型")
    
    # 存储每个字符串处理后的结果
    processed_parts = []
    # 遍历列表中的每个字符串进行处理
    for origin_data in origin_data_list:
        # 第一步：去除当前字符串的空格
        clean_data = origin_data.replace(" ", "")
        # 第二步：截取后8位字符（若长度不足8位，取全部，避免索引越界）
        last_8_chars = clean_data[-8:]  # 改用负数索引更安全
        
        # 第三步：按两位一组拆分
        bytes_list = [last_8_chars[i:i+2] for i in range(0, len(last_8_chars), 2)]
        # 第四步：反转字节顺序
        bytes_list.reverse()
        bytes_list = bytes_list[:bytes_length]
        # 第五步：拼接当前字符串处理后的结果，加入列表
        processed_part = "".join(bytes_list)
        processed_parts.append(processed_part)
    
    # 拼接所有处理后的部分（第二个元素结果在前，第一个在后）
    final_hex_str = "0x" + "".join(reversed(processed_parts))
    # 转换为整数并返回
    final_int = int(final_hex_str, 16)

    return final_int


def read_csv_to_dict(file_path: str, encoding: str = "gbk") -> Dict[str, Dict[str, Any]]:
    """
    读取CSV表格数据并转换为字典
    :param file_path: CSV文件路径
    :param encoding: 文件编码（默认GBK，适配中文CSV）
    :return: 结构化字典（键：参数名称，值：参数详情子字典）
    """
    bms_dict = {}
    # 记录重复的参数名称，用于添加序号区分
    duplicate_keys = {}

    try:
        with open(file_path, mode='r', encoding=encoding, newline='', errors='ignore') as f:
            # 读取CSV并获取表头（第一行作为键名）
            csv_reader = csv.DictReader(f)
            header = csv_reader.fieldnames  # 表头列表（如：参数名称、Address、Data type等）
            
            if not header:
                raise ValueError("CSV文件无表头数据，无法解析")
            
            # 遍历每一行数据，构建字典
            for row_num, row in enumerate(csv_reader, start=1):
                # 1. 确定字典的键（优先用“参数名称”，无则用“Name”或行号）
                if "参数名称" in header and row["参数名称"].strip():
                    main_key = row["参数名称"].strip()
                elif "Name" in header and row["Name"].strip():
                    main_key = row["Name"].strip()
                else:
                    main_key = f"未命名参数_{row_num}"
                
                # 2. 处理重复键（添加序号，如“软件版本_2”）
                if main_key in bms_dict:
                    duplicate_keys[main_key] = duplicate_keys.get(main_key, 1) + 1
                    main_key = f"{main_key}_{duplicate_keys[main_key]}"
                else:
                    duplicate_keys[main_key] = 1
                
                # 3. 清理行数据（去除空值和多余空格）
                clean_row = {
                    col: val.strip() if isinstance(val, str) else val 
                    for col, val in row.items() 
                    if val is not None and val.strip() != ""
                }
                
                # 4. 添加行号（便于溯源）
                clean_row["行号"] = row_num
                
                # 5. 加入最终字典
                bms_dict[main_key] = clean_row

        print(f"成功读取CSV文件，共生成 {len(bms_dict)} 个键的字典")
        return bms_dict

    except FileNotFoundError:
        raise FileNotFoundError(f"文件不存在：{file_path}")
    except UnicodeDecodeError:
        # 若GBK编码失败，尝试UTF-8
        return read_csv_to_dict(file_path, encoding="utf-8")
    except Exception as e:
        raise Exception(f"读取CSV失败：{str(e)}")

def read_can_data(file_path):
    """
    读取CAN总线数据文件，解析每行数据并返回结构化列表
    
    参数:
        file_path: 数据文件路径（本地文件路径或读取后的字符串缓冲区）
    
    返回:
        list: 结构化的CAN数据列表，每个元素为字典
    """
    can_data = []
    
    # 读取文件内容（如果是字符串形式的数据流，可直接按行分割）
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    # 解析每一行数据
    for line_num, line in enumerate(lines, 1):
        line = line.strip()
        
        # 按空格分割字段（处理多个连续空格）
        fields = line.split()
        fields = fields[-8:]
        fields = (" ").join(fields)
        # 结构化解析（根据数据格式定义字段）
        try:
            # can_data.insert(0,fields)
            can_data.append(fields)
        except (IndexError, ValueError) as e:
            print(f"警告：第{line_num}行数据格式异常 - {e}，跳过该行")
            print(f"异常行内容：{line}")
    # can_data = list(set(can_data))
    return can_data


def analyze_final_data(bms_reg_table_data_dict,receive_data):
    # data_type_dict = {
    #     "UINT64":64,
    #     "UINT32":32,
    #     "UINT16":16,
    #     "UINT8":8,
    #     "INT16":16,
    #     "INT8":8
    # }
    frame_and_datalength_num_dict = {
        "UINT64": {"frame":2,'bytes_length':4},  
        "UINT32": {"frame":1,'bytes_length':4},  
        "UINT16": {"frame":1,'bytes_length':2},    
        "UINT8": {"frame":1,'bytes_length':1},  
        "INT16": {"frame":1,'bytes_length':2},  
        "INT8": {"frame":1,'bytes_length':1},  
    }
    
    index = 0
    for name ,items in bms_reg_table_data_dict.items():
        data_type = items["Data type"]
        Address = items["Address"]
        bit_length = items["Bit length"]
        _name = items["Name"]
        data_length = frame_and_datalength_num_dict.get(data_type,{}).get("frame",None)
        bytes_length = frame_and_datalength_num_dict.get(data_type,{}).get("bytes_length",None)
        original_data = receive_data[index:index+data_length]
        if(original_data):
            # process_hex_string_list(original_data,bytes_length)
            print(f"Name：{_name}、最终数据：{process_hex_string_list(original_data,bytes_length)}、Address：{Address}、Data type：{data_type}、帧数：{data_length}、原始数据：{original_data}")
        index += data_length



# ------------------- 调用示例 -------------------
if __name__ == "__main__":


    # # 测试数据
    # # origin_data_list = ["cf 00 00 00 81 c0 29 5a", "cf 04 00 00 21 1a b9 00"]
    # origin_data_list = ["cf 0c 00 00 86 4d 2a 03"]
    # # # 调用函数
    # result = process_hex_string_list(origin_data_list)
    # # # 输出结果
    # print(f"处理后的最终整数值：{result}")
    # # 也可以输出十六进制形式对比
    # print(f"对应的十六进制形式：0x{result:X}")

    # 1. 读取CSV并转字典（需替换为你的CSV文件路径）
    txt_file_path = r"D:\jacky\CFE\CanTest\报文数据\can筛选后.txt"
    csv_file_path = r"D:\jacky\CFE\CanTest\报文数据\DeviceBasicData.csv"
    bms_reg_table_data_dict = read_csv_to_dict(csv_file_path)
    can_data = read_can_data(txt_file_path)
    analyze_final_data(bms_reg_table_data_dict,can_data)
    