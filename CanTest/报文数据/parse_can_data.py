import csv
import logging
import sys

# 配置日志，便于追踪解析过程中的异常
logging.basicConfig(level=logging.WARNING, format='%(levelname)s: %(message)s')

def parse_can_asc(asc_file):
    """
    解析CANoe ASC文件，提取报文中的索引和数据。
    假设每帧数据的第二个字节为索引xx，最后四个字节为有效数据。
    返回一个列表data，其中data[xx] ~ data[xx+3]依次存放这四个字节。
    若同一xx出现多次，仅保留最后一次的数据。
    """
    data_dict = {}          # 临时字典：key=xx, value=最后四个字节的整数列表
    max_xx = -1

    with open(asc_file, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line or line.startswith('//'):
                continue
            parts = line.split()
            try:
                d_index = parts.index('d')          # 查找数据帧标识符'd'
            except ValueError:
                continue                             # 不是数据帧，跳过

            # 提取DLC（数据长度）
            if d_index + 1 >= len(parts):
                continue
            try:
                dlc = int(parts[d_index + 1])
            except ValueError:
                continue

            data_start = d_index + 2
            data_end = data_start + dlc
            if data_end > len(parts):
                continue

            bytes_str = parts[data_start:data_end]   # 原始字节的十六进制字符串列表
            # 至少需要第二个字节（索引）和最后四个字节，若总字节数少于6则跳过
            if len(bytes_str) < 6:
                continue

            # 提取索引xx（第二个字节）
            try:
                xx = int(bytes_str[1], 16)
            except ValueError:
                logging.warning(f"第{line_num}行第二个字节转换失败: {bytes_str[1]}")
                continue

            # 提取最后四个字节并转换为整数
            try:
                last_four = [int(b, 16) for b in bytes_str[-4:]]
            except ValueError as e:
                logging.warning(f"第{line_num}行数据字节转换失败: {e}")
                continue

            # 存入字典，同一xx只保留最后出现的数据
            data_dict[xx] = last_four
            if xx > max_xx:
                max_xx = xx

    if max_xx < 0:
        return []          # 没有有效数据

    # 构建连续列表，长度为最大索引+4
    data = [0] * (max_xx + 4)
    for xx, vals in data_dict.items():
        for i, v in enumerate(vals):
            idx = xx + i
            if idx < len(data):
                data[idx] = v
            else:
                # 理论上不会发生，因为max_xx保证了idx < max_xx+4
                logging.warning(f"索引 {idx} 超出范围，忽略")
    return data


def parse_csv(csv_file):
    """
    解析信号定义CSV文件（GBK编码），返回参数列表。
    要求CSV包含列：Name, Address, Start bit, Bit length, Data type, Unit
    Address 在CSV中可能以字为单位，此处乘以2转换为字节地址。
    """
    params = []
    try:
        with open(csv_file, 'r', encoding='gbk') as f:
            reader = csv.DictReader(f)
            for row_num, row in enumerate(reader, 2):   # 从第2行开始计数
                # 跳过空行或无名行
                if not row or not row.get('Name'):
                    continue
                name = row['Name'].strip()
                try:
                    addr = int(row['Address']) * 2       # 字地址转字节地址
                except (ValueError, TypeError, KeyError):
                    logging.warning(f"CSV第{row_num}行Address无效: {row.get('Address')}")
                    continue

                # 使用.get()获取可能缺失的字段，并设默认值
                start_bit = int(row.get('Start bit', 0)) if row.get('Start bit', '').strip() else 0
                bit_len = int(row.get('Bit length', 0)) if row.get('Bit length', '').strip() else 0
                data_type = row.get('Data type', '').strip()
                unit = row.get('Unit', '').strip()

                params.append({
                    'name': name,
                    'addr': addr,
                    'start_bit': start_bit,
                    'bit_len': bit_len,
                    'data_type': data_type,
                    'unit': unit
                })
    except FileNotFoundError:
        logging.error(f"CSV文件不存在: {csv_file}")
        sys.exit(1)
    except Exception as e:
        logging.error(f"读取CSV文件时发生错误: {e}")
        sys.exit(1)

    return params


def get_value_from_bytes(byte_array, start_byte, start_bit, bit_len, data_type):
    """
    从字节数组的指定位置提取信号值。
    小端序，支持无符号和带符号（INT前缀）整数。
    若数据不足，返回0并发出警告。
    """
    # 计算需要读取的字节数
    num_bytes = (start_bit + bit_len + 7) // 8
    if start_byte + num_bytes > len(byte_array):
        logging.warning(f"字节数组长度不足: 起始字节{start_byte}, 需要{num_bytes}字节, 实际长度{len(byte_array)}")
        return 0

    # 取出字节切片并转换为整数（小端序）
    bytes_slice = byte_array[start_byte:start_byte + num_bytes]
    int_val = int.from_bytes(bytes_slice, 'little')

    # 掩码提取
    masked = (int_val >> start_bit) & ((1 << bit_len) - 1)

    # 有符号转换（补码）
    if data_type.upper().startswith('INT'):
        if masked >= (1 << (bit_len - 1)):
            masked -= (1 << bit_len)

    return masked


def main():
    # ========== 请根据实际情况修改以下文件路径 ==========
    txt_file = r'D:\jacky\CFE\CanTest\报文数据\can筛选后.txt'
    csv_file = r'D:\jacky\CFE\CanTest\报文数据\DeviceBasicData.csv'
    # =================================================

    # 1. 解析ASC文件，得到字节数组
    byte_array = parse_can_asc(txt_file)
    if not byte_array:
        print("警告：ASC文件未解析到任何有效数据，请检查文件格式或内容。")
        return
    print(f"字节数组长度: {len(byte_array)}")

    # 2. 解析CSV参数
    params = parse_csv(csv_file)
    print(f"解析到参数个数: {len(params)}")

    # 3. 计算并输出每个信号的值
    print("\n{:<30} {:>5} {}".format("信号名称", "值", "单位"))
    print("-" * 50)
    for p in sorted(params, key=lambda x: (x['addr'], x['start_bit'])):
        value = get_value_from_bytes(byte_array, p['addr'], p['start_bit'], p['bit_len'], p['data_type'])
        unit_str = f" {p['unit']}" if p['unit'] else ""
        print(f"{p['name']:30} {value:12} {unit_str}")


if __name__ == '__main__':
    main()