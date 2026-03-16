import csv


class CanConfigTableFileParser:
    """
    CAN报文解析器，整合ASC文件解析、CSV信号定义解析和信号值提取功能
    提供简洁的第三方调用接口
    """

    def __init__(
        self,
        csv_file: str,
        index_pos: int = 1,          # 索引字节在CAN帧中的位置（默认第2个字节）
        data_len: int = 4,            # 每个索引对应的有效数据长度（默认最后4个字节）
        csv_encoding: str = 'gbk',    # CSV文件编码
        addr_multiplier: int = 2       # CSV中Address列的倍数（字地址转字节地址默认×2）
    ):
        self.csv_file = csv_file
        self.index_pos = index_pos
        self.data_len = data_len
        self.csv_encoding = csv_encoding
        self.addr_multiplier = addr_multiplier

    def _parse_csv(self) -> None:
        params = []
        try:
            with open(self.csv_file, 'r', encoding=self.csv_encoding) as f:
                reader = csv.DictReader(f)
                for row_num, row in enumerate(reader, 2):
                    if not row or not row.get('Name'):
                        continue
                    # name = row['Name'].strip()
                    # try:
                    #     addr = int(row['Address']) * self.addr_multiplier
                    # except (ValueError, TypeError, KeyError):
                    #     continue

                    # start_bit = int(row.get('Start bit', 0)) if row.get('Start bit', '').strip() else 0
                    # bit_len = int(row.get('Bit length', 0)) if row.get('Bit length', '').strip() else 0
                    # data_type = row.get('Data type', '').strip()
                    # unit = row.get('Unit', '').strip()

                    # params.append({
                    #     'name': name,
                    #     'addr': addr,
                    #     'start_bit': start_bit,
                    #     'bit_len': bit_len,
                    #     'data_type': data_type,
                    #     'unit': unit
                    # })
                    params.append(row)
        except FileNotFoundError:
            raise f"CSV文件不存在: {self.csv_file}"
        except UnicodeDecodeError:
            raise f"CSV文件不存在: {"CSV文件编码错误（期望{self.csv_encoding}）：{self.csv_file}"}"
        except Exception as e:
            raise f"读取CSV文件时发生错误: {e}"
        return params


def main():
    # 初始化解析器（仅需传入文件路径，可选参数按需调整）
    parser = CanConfigTableFileParser(
        csv_file=r'D:\jacky\CFE\CanTest\ConfigTable\BMUSampData16s.csv'
    )

    try:
        # 执行解析
        data = parser._parse_csv()
        print(data)

    except Exception as e:
        print(f"解析失败：{e}")

if __name__ == '__main__':
    main()