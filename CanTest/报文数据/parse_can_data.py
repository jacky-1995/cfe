import csv
import logging
from typing import List, Dict, Tuple, Optional

# 模块级日志器，由调用方配置日志输出方式
logger = logging.getLogger(__name__)


class CANParserError(Exception):
    """CAN解析相关的自定义异常"""
    pass


class CANParser:
    """
    CAN报文解析器，整合ASC文件解析、CSV信号定义解析和信号值提取功能
    提供简洁的第三方调用接口
    """

    def __init__(
        self,
        asc_file: str,
        csv_file: str,
        index_pos: int = 1,          # 索引字节在CAN帧中的位置（默认第2个字节）
        data_len: int = 4,            # 每个索引对应的有效数据长度（默认最后4个字节）
        asc_encoding: str = 'utf-8',  # ASC文件编码
        csv_encoding: str = 'gbk',    # CSV文件编码
        addr_multiplier: int = 2       # CSV中Address列的倍数（字地址转字节地址默认×2）
    ):
        self.asc_file = asc_file
        self.csv_file = csv_file
        self.index_pos = index_pos
        self.data_len = data_len
        self.asc_encoding = asc_encoding
        self.csv_encoding = csv_encoding
        self.addr_multiplier = addr_multiplier

        # 解析结果缓存
        self._byte_array: Optional[List[int]] = None
        self._signals: Optional[List[Dict]] = None
        self._signal_values: Optional[Dict[str, int]] = None

    def _read_asc_lines(self) -> List[Tuple[int, str]]:
        """读取ASC文件，过滤空行和注释行"""
        valid_lines = []
        try:
            with open(self.asc_file, 'r', encoding=self.asc_encoding) as f:
                for line_num, line in enumerate(f, 1):
                    stripped_line = line.strip()
                    if not stripped_line or stripped_line.startswith('//'):
                        continue
                    valid_lines.append((line_num, stripped_line))
        except FileNotFoundError:
            raise CANParserError(f"ASC文件不存在：{self.asc_file}")
        except UnicodeDecodeError:
            raise CANParserError(f"ASC文件编码错误（期望{self.asc_encoding}）：{self.asc_file}")
        return valid_lines

    @staticmethod
    def _parse_can_line(line_num: int, line: str) -> Optional[List[str]]:
        """解析单行CAN数据，返回字节的十六进制字符串列表"""
        parts = line.split()
        try:
            d_index = parts.index('d')
        except ValueError:
            return None  # 非数据帧跳过

        # 提取DLC
        if d_index + 1 >= len(parts):
            logger.warning(f"第{line_num}行：DLC字段缺失")
            return None
        try:
            dlc = int(parts[d_index + 1])
        except ValueError:
            logger.warning(f"第{line_num}行：DLC不是有效整数：{parts[d_index + 1]}")
            return None

        # 提取数据字节
        data_start = d_index + 2
        data_end = data_start + dlc
        if data_end > len(parts):
            logger.warning(f"第{line_num}行：数据字节数不足（DLC={dlc}，实际{len(parts)-data_start}）")
            return None

        return parts[data_start:data_end]

    def _extract_index_and_data(self, line_num: int, bytes_str: List[str]) -> Optional[Tuple[int, List[int]]]:
        """从字节列表中提取索引和有效数据"""
        min_bytes = self.index_pos + 1 + self.data_len
        if len(bytes_str) < min_bytes:
            logger.warning(f"第{line_num}行：字节数不足（需至少{min_bytes}个，实际{len(bytes_str)}个）")
            return None

        try:
            index = int(bytes_str[self.index_pos], 16)
        except ValueError:
            logger.warning(f"第{line_num}行：索引字节转换失败：{bytes_str[self.index_pos]}")
            return None

        try:
            valid_data = [int(b, 16) for b in bytes_str[-self.data_len:]]
        except ValueError as e:
            logger.warning(f"第{line_num}行：数据字节转换失败：{e}")
            return None
        return index, valid_data

    @staticmethod
    def _build_continuous_data(data_dict: Dict[int, List[int]], data_len: int) -> List[int]:
        # data_dict:{0: [129, 192, 41, 90], 4: [33, 26, 185, 0], 8: [5, 56, 35, 0], 12: [134, 77, 42, 3], 16: [0, 48, 40, 0], 20: [0, 0, 0, 0], 24: [1, 0, 4, 255], 28: [93, 134, 1, 0], 32: [1, 2, 7, 0], 36: [0, 0, 76, 0], 40: [76, 0, 232, 3], 44: [60, 1, 141, 12], 48: [133, 12, 138, 12], 52: [29, 1, 14, 1], 56: [20, 1, 0, 0], 60: [200, 0, 232, 3], 64: [0, 0, 76, 0], 68: [0, 0, 0, 0], 72: [0, 0, 0, 0], 76: [0, 0, 0, 0], 80: [62, 193, 0, 0], 84: [5, 50, 0, 0], 88: [37, 24, 0, 0], 92: [0, 0, 0, 0], 96: [0, 0, 0, 0], 100: [0, 0, 0, 0], 104: [0, 0, 0, 0], 108: [0, 0, 0, 0]}
        """将{索引: 数据列表}转换为连续字节数组"""
        if not data_dict:
            logger.warning("未提取到任何有效CAN数据")
            return []

        max_index = max(data_dict.keys())
        continuous_data = [0] * (max_index + data_len)

        for idx, vals in data_dict.items():
            for i, val in enumerate(vals):
                target_idx = idx + i
                if target_idx < len(continuous_data):
                    continuous_data[target_idx] = val
                else:
                    logger.warning(f"索引 {target_idx} 超出列表范围，忽略该值")

        return continuous_data

    def _parse_asc(self) -> List[int]:
        """解析ASC文件，返回连续字节数组"""
        valid_lines = self._read_asc_lines()
        if not valid_lines:
            return []

        data_dict = {}
        for line_num, line in valid_lines:
            bytes_str = self._parse_can_line(line_num, line)
            if not bytes_str:
                continue

            index_data = self._extract_index_and_data(line_num, bytes_str)
            if not index_data:
                continue

            idx, vals = index_data
            data_dict[idx] = vals  # 同一索引保留最后一次数据

        return self._build_continuous_data(data_dict, self.data_len)

    def _parse_csv(self) -> List[Dict]:
        """解析CSV信号定义文件"""
        params = []
        try:
            with open(self.csv_file, 'r', encoding=self.csv_encoding) as f:
                reader = csv.DictReader(f)
                for row_num, row in enumerate(reader, 2):
                    if not row or not row.get('Name'):
                        continue

                    name = row['Name'].strip()
                    try:
                        addr = int(row['Address']) * self.addr_multiplier
                    except (ValueError, TypeError, KeyError):
                        logger.warning(f"CSV第{row_num}行Address无效: {row.get('Address')}")
                        continue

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
            raise CANParserError(f"CSV文件不存在: {self.csv_file}")
        except UnicodeDecodeError:
            raise CANParserError(f"CSV文件编码错误（期望{self.csv_encoding}）：{self.csv_file}")
        except Exception as e:
            raise CANParserError(f"读取CSV文件时发生错误: {e}")

        return params

    @staticmethod
    def _get_value_from_bytes(
        byte_array: List[int],
        start_byte: int,
        start_bit: int,
        bit_len: int,
        data_type: str
    ) -> int:
        """从字节数组的指定位置提取信号值（小端序）"""
        num_bytes = (start_bit + bit_len + 7) // 8
        if start_byte + num_bytes > len(byte_array):
            logger.warning(f"字节数组长度不足: 起始字节{start_byte}, 需要{num_bytes}字节, 实际长度{len(byte_array)}")
            return 0

        bytes_slice = byte_array[start_byte:start_byte + num_bytes]
        int_val = int.from_bytes(bytes_slice, 'little')

        masked = (int_val >> start_bit) & ((1 << bit_len) - 1)

        if data_type.upper().startswith('INT'):
            if masked >= (1 << (bit_len - 1)):
                masked -= (1 << bit_len)

        return masked

    def parse(self) -> None:
        """
        执行完整解析流程：
        1. 解析ASC文件生成连续字节数组
        2. 解析CSV文件获取信号定义
        3. 提取所有信号值并缓存
        """
        self._byte_array = self._parse_asc()
        if not self._byte_array:
            raise CANParserError("ASC文件未解析到任何有效数据，请检查文件格式或内容。")

        self._signals = self._parse_csv()
        if not self._signals:
            raise CANParserError("CSV文件未解析到任何有效信号定义。")

        self._signal_values = {}
        for signal in self._signals:
            value = self._get_value_from_bytes(
                self._byte_array,
                signal['addr'],
                signal['start_bit'],
                signal['bit_len'],
                signal['data_type']
            )
            self._signal_values[signal['name']] = value

    def get_byte_array(self) -> List[int]:
        """获取解析后的连续字节数组"""
        if self._byte_array is None:
            raise CANParserError("请先调用parse()方法执行解析。")
        return self._byte_array

    def get_signal_definitions(self) -> List[Dict]:
        """获取所有信号定义列表"""
        if self._signals is None:
            raise CANParserError("请先调用parse()方法执行解析。")
        return self._signals

    def get_all_signal_values(self) -> Dict[str, int]:
        """获取所有信号值，返回格式：{信号名称: 值}"""
        if self._signal_values is None:
            raise CANParserError("请先调用parse()方法执行解析。")
        return self._signal_values.copy()

    def get_signal_value(self, signal_name: str) -> int:
        """根据信号名称获取单个信号值"""
        if self._signal_values is None:
            raise CANParserError("请先调用parse()方法执行解析。")
        if signal_name not in self._signal_values:
            raise CANParserError(f"未找到信号名称：{signal_name}")
        return self._signal_values[signal_name]

    def print_signal_report(self) -> None:
        """格式化打印所有信号值（调试用）"""
        if self._signals is None or self._signal_values is None:
            raise CANParserError("请先调用parse()方法执行解析。")

        print(f"字节数组长度: {len(self._byte_array)}")
        print(f"解析到信号个数: {len(self._signals)}")
        print("\n{:<10} {:<30} {:>12} {}".format("地址","信号名称", "值", "单位"))
        print("-" * 50)
        for signal in sorted(self._signals, key=lambda x: (x['addr'], x['start_bit'])):
            value = self._signal_values[signal['name']]
            add = signal['addr']
            unit_str = f" {signal['unit']}" if signal['unit'] else ""
            print(f"{add:12} {signal['name']:30} {value:12} {unit_str}")

def main():
    # 1. 配置日志（可选，根据需要调整级别和格式）
    logging.basicConfig(
        level=logging.WARNING,
        format='%(levelname)s: %(message)s'
    )

    # 2. 初始化解析器（仅需传入文件路径，可选参数按需调整）
    parser = CANParser(
        asc_file=r'D:\jacky\CFE\CanTest\报文数据\asc\can_20260311091952\can_20260311091952.asc',
        csv_file=r'D:\jacky\CFE\CanTest\报文数据\DeviceBasicData.csv'
    )

    try:
        # 3. 执行解析
        parser.parse()

        # 4. 获取结果（多种方式任选）
        # 方式一：直接打印报告
        parser.print_signal_report()

        # 方式二：获取单个信号值
        # try:
        #     speed = parser.get_signal_value('VehicleSpeed')
        #     print(f"车速: {speed} km/h")
        # except CANParserError as e:
        #     print(e)

        # 方式三：获取所有信号值字典
        # all_values = parser.get_all_signal_values()

    except CANParserError as e:
        print(f"解析失败：{e}")

if __name__ == '__main__':
    main()