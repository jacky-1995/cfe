import csv
import logging
import struct
from typing import List, Dict, Tuple, Optional

logger = logging.getLogger(__name__)


class CANParserError(Exception):
    """CAN解析相关的自定义异常"""
    pass


class CANParser:
    """
    CAN报文解析器
    """

    def __init__(
        self,
        asc_file: str,
        csv_file: str,
        index_pos: int = 1,
        data_len: int = 4,
        asc_encoding: str = 'utf-8',
        csv_encoding: str = 'gbk',
        addr_multiplier: int = 2
    ):
        self.asc_file = asc_file
        self.csv_file = csv_file
        self.index_pos = index_pos
        self.data_len = data_len
        self.asc_encoding = asc_encoding
        self.csv_encoding = csv_encoding
        self.addr_multiplier = addr_multiplier

        self._byte_array: Optional[List[int]] = None
        self._signals: Optional[List[Dict]] = None
        self._signal_values: Optional[Dict[str, int]] = None

    # -------------------------------------------------------------------------
    # 1. 直接插入你提供的 _read_int64 方法 (保持原样)
    # -------------------------------------------------------------------------
    def _read_int64(self,
                    buf,
                    pos,
                    dic,
                    id,
                    auto_add_pos=True,
                    count=1,
                    signed: bool = True,
                    big_endian: bool = True):
        value = struct.unpack_from('{}{}{}'.format('>' if big_endian else '<',
                                                   count,
                                                   'h' if signed else 'H'),
                                   buf,
                                   offset=pos)
        if count == 1:
            dic[id] = value[0]
        else:
            dic[id] = value
        if auto_add_pos:
            pos += count << 1
        return pos

    # -------------------------------------------------------------------------
    # 原有文件解析逻辑
    # -------------------------------------------------------------------------
    def _read_asc_lines(self) -> List[Tuple[int, str]]:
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
            raise CANParserError(f"ASC文件编码错误：{self.asc_file}")
        return valid_lines

    @staticmethod
    def _parse_can_line(line_num: int, line: str) -> Optional[List[str]]:
        parts = line.split()
        try:
            d_index = parts.index('d')
        except ValueError:
            return None
        if d_index + 1 >= len(parts): return None
        try: dlc = int(parts[d_index + 1])
        except ValueError: return None
        data_start = d_index + 2
        data_end = data_start + dlc
        if data_end > len(parts): return None
        return parts[data_start:data_end]

    def _extract_index_and_data(self, line_num: int, bytes_str: List[str]) -> Optional[Tuple[int, List[int]]]:
        min_bytes = self.index_pos + 1 + self.data_len
        if len(bytes_str) < min_bytes: return None
        try:
            index = int(bytes_str[self.index_pos], 16)
            valid_data = [int(b, 16) for b in bytes_str[-self.data_len:]]
        except ValueError: return None
        return index, valid_data

    @staticmethod
    def _build_continuous_data(data_dict: Dict[int, List[int]], data_len: int) -> List[int]:
        if not data_dict: return []
        max_index = max(data_dict.keys())
        continuous_data = [0] * (max_index + data_len)
        for idx, vals in data_dict.items():
            for i, val in enumerate(vals):
                target_idx = idx + i
                if target_idx < len(continuous_data):
                    continuous_data[target_idx] = val
        return continuous_data

    def _parse_asc(self) -> List[int]:
        valid_lines = self._read_asc_lines()
        data_dict = {}
        for line_num, line in valid_lines:
            bytes_str = self._parse_can_line(line_num, line)
            if not bytes_str: continue
            index_data = self._extract_index_and_data(line_num, bytes_str)
            if not index_data: continue
            idx, vals = index_data
            data_dict[idx] = vals
        return self._build_continuous_data(data_dict, self.data_len)

    def _parse_csv(self) -> List[Dict]:
        params = []
        try:
            with open(self.csv_file, 'r', encoding=self.csv_encoding) as f:
                reader = csv.DictReader(f)
                for row_num, row in enumerate(reader, 2):
                    if not row or not row.get('Name'): continue
                    name = row['Name'].strip()
                    try:
                        addr = int(row['Address']) * self.addr_multiplier
                    except Exception: continue
                    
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
        return params

    @staticmethod
    def _get_value_from_bytes(
        byte_array: List[int],
        start_byte: int,
        start_bit: int,
        bit_len: int,
        data_type: str
    ) -> int:
        """原有的位操作解析逻辑"""
        num_bytes = (start_bit + bit_len + 7) // 8
        if start_byte + num_bytes > len(byte_array):
            logger.warning(f"字节数组长度不足: {start_byte}")
            return 0

        bytes_slice = byte_array[start_byte:start_byte + num_bytes]
        int_val = int.from_bytes(bytes_slice, 'little')
        masked = (int_val >> start_bit) & ((1 << bit_len) - 1)

        if data_type.upper().startswith('INT'):
            if masked >= (1 << (bit_len - 1)):
                masked -= (1 << bit_len)

        return masked

    def parse(self) -> None:
        self._byte_array = self._parse_asc()
        if not self._byte_array:
            raise CANParserError("ASC文件未解析到数据。")
        self._signals = self._parse_csv()
        if not self._signals:
            raise CANParserError("CSV文件未解析到定义。")

        self._signal_values = {}
        
        # 将 List[int] 转为 bytes，以便传给 _read_int64 使用
        buffer = bytes(self._byte_array)
        
        for signal in self._signals:
            temp_dict = {}
            self._read_int64(
                buf=buffer,
                pos=signal['addr'],
                dic=temp_dict,
                id='val', 
                count=1,
                signed=True,      # 可根据CSV调整，这里默认True
                big_endian=True   # 可根据CSV调整，这里默认True
            )
            self._signal_values[signal['name']] = temp_dict['val']
            # -----------------------------------------------------------------
            # if signal['data_type'] == 'USE_INT64':
            #     # 调用原生 _read_int64
            #     # 注意：原方法是通过字典传值，这里我们传一个临时字典
            #     temp_dict = {}
            #     # 调用后 pos 会自动增加，但我们这里是单信号解析，主要为了取值
            #     self._read_int64(
            #         buf=buffer,
            #         pos=signal['addr'],
            #         dic=temp_dict,
            #         id='val', 
            #         count=1,
            #         signed=True,      # 可根据CSV调整，这里默认True
            #         big_endian=True   # 可根据CSV调整，这里默认True
            #     )
            #     self._signal_values[signal['name']] = temp_dict['val']
            # else:
            #     # 否则使用原有的位操作逻辑
            #     value = self._get_value_from_bytes(
            #         self._byte_array,
            #         signal['addr'],
            #         signal['start_bit'],
            #         signal['bit_len'],
            #         signal['data_type']
            #     )
            #     self._signal_values[signal['name']] = value

    # -------------------------------------------------------------------------
    # 公共接口
    # -------------------------------------------------------------------------
    def get_byte_array(self) -> List[int]:
        if self._byte_array is None: raise CANParserError("请先调用parse()")
        return self._byte_array

    def get_all_signal_values(self) -> Dict[str, int]:
        if self._signal_values is None: raise CANParserError("请先调用parse()")
        return self._signal_values.copy()

    def print_signal_report(self) -> None:
        if self._signals is None or self._signal_values is None: raise CANParserError("请先调用parse()")
        print(f"字节数组长度: {len(self._byte_array)}")
        print(f"解析到信号个数: {len(self._signals)}")
        print("\n{:<10} {:<30} {:>12} {}".format("地址","信号名称", "值", "单位"))
        print("-" * 65)
        for signal in sorted(self._signals, key=lambda x: (x['addr'], x['start_bit'])):
            value = self._signal_values[signal['name']]
            add = signal['addr']
            unit_str = f" {signal['unit']}" if signal['unit'] else ""
            print(f"{add:12} {signal['name']:30} {value:12} {unit_str}")


def main():
    logging.basicConfig(level=logging.WARNING, format='%(levelname)s: %(message)s')
    
    parser = CANParser(
        asc_file=r'D:\jacky\CFE\CanTest\报文数据\asc\can_20260311091952\can_20260311091952.asc',
        csv_file=r'D:\jacky\CFE\CanTest\报文数据\DeviceBasicData.csv'
    )

    try:
        parser.parse()
        # parser.print_signal_report()
    except CANParserError as e:
        print(f"解析失败：{e}")


if __name__ == '__main__':
    main()