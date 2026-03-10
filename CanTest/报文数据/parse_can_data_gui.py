import csv
import logging
import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter import ttk
from typing import List, Dict, Optional, Tuple

# ------------------ 日志配置（可独立调整） ------------------
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.WARNING, format='%(levelname)s: %(message)s')

# ------------------ 自定义异常（语义更清晰） ------------------
class CANParserError(Exception):
    """CAN解析相关的自定义异常"""
    pass

# ------------------ CAN解析核心类（纯逻辑，无GUI依赖） ------------------
class CANParser:
    """
    CAN报文解析器核心类
    负责ASC文件解析、CSV信号定义解析、信号值提取
    与GUI完全解耦，可独立测试/调用
    """
    def __init__(
        self,
        asc_encoding: str = 'utf-8',
        csv_encoding: str = 'gbk',
        addr_multiplier: int = 2,
        index_pos: int = 1,      # 索引字节在CAN帧中的位置（第二个字节）
        data_len: int = 4,       # 每个索引对应的有效数据长度（最后4个字节）
        min_frame_len: int = 6   # CAN帧最小字节数（过滤无效帧）
    ):
        # 配置参数
        self.asc_encoding = asc_encoding
        self.csv_encoding = csv_encoding
        self.addr_multiplier = addr_multiplier
        self.index_pos = index_pos
        self.data_len = data_len
        self.min_frame_len = min_frame_len

        # 解析结果缓存
        self._asc_byte_array: Optional[List[int]] = None
        self._csv_signals: Optional[List[Dict]] = None
        self._signal_values: Optional[Dict[str, Tuple[int, str]]] = None  # (值, 单位)

    # ========== ASC文件解析相关 ==========
    def parse_asc(self, asc_file: str) -> List[int]:
        """解析ASC文件，返回连续字节数组"""
        data_dict = {}
        max_index = -1

        try:
            with open(asc_file, 'r', encoding=self.asc_encoding) as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    if not line or line.startswith('//'):
                        continue

                    # 提取CAN帧数据段
                    bytes_str = self._parse_can_frame_line(line_num, line)
                    if not bytes_str:
                        continue

                    # 提取索引和有效数据
                    index, valid_data = self._extract_index_and_data(line_num, bytes_str)
                    if index is None or valid_data is None:
                        continue

                    data_dict[index] = valid_data
                    if index > max_index:
                        max_index = index

            # 构建连续字节数组
            self._asc_byte_array = self._build_continuous_array(data_dict, max_index)
            return self._asc_byte_array.copy()

        except FileNotFoundError:
            raise CANParserError(f"ASC文件不存在: {asc_file}")
        except Exception as e:
            raise CANParserError(f"解析ASC文件失败: {str(e)}")

    def _parse_can_frame_line(self, line_num: int, line: str) -> Optional[List[str]]:
        """解析单行CAN帧，提取字节字符串列表"""
        parts = line.split()
        try:
            d_index = parts.index('d')  # 找到数据标识位
        except ValueError:
            return None

        # 验证DLC字段
        if d_index + 1 >= len(parts):
            logger.warning(f"第{line_num}行：DLC字段缺失")
            return None
        try:
            dlc = int(parts[d_index + 1])
        except ValueError:
            logger.warning(f"第{line_num}行：DLC不是有效整数: {parts[d_index + 1]}")
            return None

        # 提取数据字节
        data_start = d_index + 2
        data_end = data_start + dlc
        if data_end > len(parts):
            logger.warning(f"第{line_num}行：数据字节数不足（DLC={dlc}，实际{len(parts)-data_start}）")
            return None

        return parts[data_start:data_end]

    def _extract_index_and_data(self, line_num: int, bytes_str: List[str]) -> Tuple[Optional[int], Optional[List[int]]]:
        """从字节列表提取索引和有效数据"""
        if len(bytes_str) < self.min_frame_len:
            logger.warning(f"第{line_num}行：帧字节数不足（需至少{self.min_frame_len}个，实际{len(bytes_str)}个）")
            return None, None

        # 解析索引
        try:
            index = int(bytes_str[self.index_pos], 16)
        except ValueError:
            logger.warning(f"第{line_num}行：索引字节转换失败: {bytes_str[self.index_pos]}")
            return None, None

        # 解析有效数据（最后N个字节）
        try:
            valid_data = [int(b, 16) for b in bytes_str[-self.data_len:]]
        except ValueError as e:
            logger.warning(f"第{line_num}行：数据字节转换失败: {e}")
            return None, None

        return index, valid_data

    def _build_continuous_array(self, data_dict: Dict[int, List[int]], max_index: int) -> List[int]:
        """将{索引:数据}转换为连续字节数组"""
        if max_index < 0:
            return []

        # 初始化数组（长度=最大索引+数据长度）
        continuous_array = [0] * (max_index + self.data_len)
        for idx, vals in data_dict.items():
            for i, val in enumerate(vals):
                target_idx = idx + i
                if target_idx < len(continuous_array):
                    continuous_array[target_idx] = val

        return continuous_array

    # ========== CSV文件解析相关 ==========
    def parse_csv(self, csv_file: str) -> List[Dict]:
        """解析CSV信号定义文件，返回信号列表"""
        signals = []
        try:
            with open(csv_file, 'r', encoding=self.csv_encoding) as f:
                reader = csv.DictReader(f)
                for row_num, row in enumerate(reader, 2):  # 行号从2开始（跳过表头）
                    if not row or not row.get('Name'):
                        continue

                    # 解析基础字段
                    name = row['Name'].strip()
                    try:
                        addr = int(row['Address']) * self.addr_multiplier
                    except (ValueError, TypeError, KeyError):
                        logger.warning(f"CSV第{row_num}行：Address无效: {row.get('Address')}")
                        continue

                    # 解析可选字段（带默认值）
                    start_bit = int(row.get('Start bit', 0)) if row.get('Start bit', '').strip() else 0
                    bit_len = int(row.get('Bit length', 0)) if row.get('Bit length', '').strip() else 0
                    data_type = row.get('Data type', '').strip()
                    unit = row.get('Unit', '').strip()

                    signals.append({
                        'name': name,
                        'addr': addr,
                        'start_bit': start_bit,
                        'bit_len': bit_len,
                        'data_type': data_type,
                        'unit': unit
                    })

            self._csv_signals = signals
            return signals.copy()

        except FileNotFoundError:
            raise CANParserError(f"CSV文件不存在: {csv_file}")
        except Exception as e:
            raise CANParserError(f"解析CSV文件失败: {str(e)}")

    # ========== 信号值提取相关 ==========
    def extract_signals(self) -> Dict[str, Tuple[int, str]]:
        """提取所有信号值，返回{信号名: (值, 单位)}"""
        if self._asc_byte_array is None:
            raise CANParserError("请先调用parse_asc()解析ASC文件")
        if self._csv_signals is None:
            raise CANParserError("请先调用parse_csv()解析CSV文件")

        signal_values = {}
        for signal in self._csv_signals:
            value = self._get_signal_value(
                byte_array=self._asc_byte_array,
                start_byte=signal['addr'],
                start_bit=signal['start_bit'],
                bit_len=signal['bit_len'],
                data_type=signal['data_type']
            )
            signal_values[signal['name']] = (value, signal['unit'])

        self._signal_values = signal_values
        return signal_values.copy()

    def _get_signal_value(self, byte_array: List[int], start_byte: int, start_bit: int, bit_len: int, data_type: str) -> int:
        """从字节数组提取单个信号值（小端序）"""
        # 计算需要的字节数
        num_bytes = (start_bit + bit_len + 7) // 8
        if start_byte + num_bytes > len(byte_array):
            logger.warning(f"字节数组长度不足: 起始字节{start_byte}, 需要{num_bytes}字节, 实际{len(byte_array)}字节")
            return 0

        # 提取字节切片并转换为整数（小端序）
        bytes_slice = byte_array[start_byte:start_byte + num_bytes]
        int_val = int.from_bytes(bytes_slice, 'little')

        # 提取指定位段
        masked = (int_val >> start_bit) & ((1 << bit_len) - 1)

        # 处理有符号整数
        if data_type.upper().startswith('INT'):
            if masked >= (1 << (bit_len - 1)):
                masked -= (1 << bit_len)

        return masked

    # ========== 辅助方法 ==========
    def clear_cache(self):
        """清空解析缓存"""
        self._asc_byte_array = None
        self._csv_signals = None
        self._signal_values = None

# ------------------ GUI应用类（仅负责界面，依赖CANParser） ------------------
class CANSignalExtractorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("CAN信号提取器 - 低耦合版")
        self.root.geometry("900x650")

        # 初始化核心解析器（与GUI解耦）
        self.can_parser = CANParser()

        # 缓存文件路径
        self.asc_file_path = ""
        self.csv_file_path = ""

        # 创建界面
        self.create_widgets()

    def create_widgets(self):
        # ========== ASC文件区域 ==========
        asc_frame = ttk.LabelFrame(self.root, text="ASC 文件", padding=5)
        asc_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(asc_frame, text="文件路径:").grid(row=0, column=0, sticky="w")
        self.asc_entry = ttk.Entry(asc_frame, width=60)
        self.asc_entry.grid(row=0, column=1, padx=5)
        ttk.Button(asc_frame, text="浏览...", command=self.browse_asc).grid(row=0, column=2, padx=5)
        ttk.Button(asc_frame, text="加载ASC", command=self.load_asc).grid(row=0, column=3, padx=5)
        ttk.Button(asc_frame, text="清空", command=self.clear_asc).grid(row=0, column=4, padx=5)

        # ========== CSV文件区域 ==========
        csv_frame = ttk.LabelFrame(self.root, text="CSV 参数文件", padding=5)
        csv_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(csv_frame, text="文件路径:").grid(row=0, column=0, sticky="w")
        self.csv_entry = ttk.Entry(csv_frame, width=60)
        self.csv_entry.grid(row=0, column=1, padx=5)
        ttk.Button(csv_frame, text="浏览...", command=self.browse_csv).grid(row=0, column=2, padx=5)
        ttk.Button(csv_frame, text="加载CSV", command=self.load_csv).grid(row=0, column=3, padx=5)
        ttk.Button(csv_frame, text="清空", command=self.clear_csv).grid(row=0, column=4, padx=5)

        # ========== 解析按钮 ==========
        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(pady=10)
        ttk.Button(btn_frame, text="解析信号", command=self.parse_signals).pack()

        # ========== 状态标签 ==========
        self.status_label = ttk.Label(self.root, text="就绪", relief="sunken", anchor="w")
        self.status_label.pack(fill="x", padx=10, pady=5)

        # ========== 结果表格 ==========
        result_frame = ttk.LabelFrame(self.root, text="解析结果", padding=5)
        result_frame.pack(fill="both", expand=True, padx=10, pady=5)

        # 表格列定义
        columns = ('name', 'value', 'unit')
        self.tree = ttk.Treeview(result_frame, columns=columns, show='headings', height=15)
        self.tree.heading('name', text='信号名称', command=lambda: self.sort_column('name', False))
        self.tree.heading('value', text='值', command=lambda: self.sort_column('value', False))
        self.tree.heading('unit', text='单位', command=lambda: self.sort_column('unit', False))

        # 列宽配置
        self.tree.column('name', width=300, anchor='w')
        self.tree.column('value', width=100, anchor='e')
        self.tree.column('unit', width=100, anchor='w')

        # 滚动条
        vsb = ttk.Scrollbar(result_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(result_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        # 布局
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        result_frame.grid_rowconfigure(0, weight=1)
        result_frame.grid_columnconfigure(0, weight=1)

        # 排序状态
        self.sort_reverse = False

    # ========== GUI辅助方法 ==========
    def browse_asc(self):
        """选择ASC文件"""
        filename = filedialog.askopenfilename(
            title="选择ASC文件",
            filetypes=[("ASC文件", "*.asc"), ("文本文件", "*.txt"), ("所有文件", "*.*")]
        )
        if filename:
            self.asc_entry.delete(0, tk.END)
            self.asc_entry.insert(0, filename)

    def browse_csv(self):
        """选择CSV文件"""
        filename = filedialog.askopenfilename(
            title="选择CSV文件",
            filetypes=[("CSV文件", "*.csv"), ("所有文件", "*.*")]
        )
        if filename:
            self.csv_entry.delete(0, tk.END)
            self.csv_entry.insert(0, filename)

    def clear_asc(self):
        """清空ASC文件相关"""
        self.asc_entry.delete(0, tk.END)
        self.asc_file_path = ""
        self.can_parser.clear_cache()
        self.status_label.config(text="ASC文件已清空")
        self.clear_table()

    def clear_csv(self):
        """清空CSV文件相关"""
        self.csv_entry.delete(0, tk.END)
        self.csv_file_path = ""
        self.can_parser.clear_cache()
        self.status_label.config(text="CSV文件已清空")
        self.clear_table()

    def clear_table(self):
        """清空表格内容"""
        for item in self.tree.get_children():
            self.tree.delete(item)

    def load_asc(self):
        """加载并解析ASC文件"""
        path = self.asc_entry.get().strip()
        if not path:
            messagebox.showwarning("警告", "请先选择或输入ASC文件路径！")
            return

        # 避免重复加载
        if path == self.asc_file_path:
            self.status_label.config(text=f"ASC文件已加载：{path}")
            return

        try:
            byte_array = self.can_parser.parse_asc(path)
            self.asc_file_path = path
            self.status_label.config(text=f"成功加载ASC文件：{path} (字节数组长度：{len(byte_array)})")
        except CANParserError as e:
            messagebox.showerror("错误", f"加载ASC文件失败：{e}")
            self.asc_file_path = ""

    def load_csv(self):
        """加载并解析CSV文件"""
        path = self.csv_entry.get().strip()
        if not path:
            messagebox.showwarning("警告", "请先选择或输入CSV文件路径！")
            return

        # 避免重复加载
        if path == self.csv_file_path:
            self.status_label.config(text=f"CSV文件已加载：{path}")
            return

        try:
            signals = self.can_parser.parse_csv(path)
            self.csv_file_path = path
            self.status_label.config(text=f"成功加载CSV文件：{path} (信号个数：{len(signals)})")
        except CANParserError as e:
            messagebox.showerror("错误", f"加载CSV文件失败：{e}")
            self.csv_file_path = ""

    def parse_signals(self):
        """解析信号并展示到表格"""
        # 校验文件加载状态
        if not self.asc_file_path:
            messagebox.showwarning("警告", "请先加载ASC文件！")
            return
        if not self.csv_file_path:
            messagebox.showwarning("警告", "请先加载CSV文件！")
            return

        # 清空表格
        self.clear_table()

        try:
            # 提取信号值
            signal_values = self.can_parser.extract_signals()

            # 按信号名排序后插入表格
            for name in sorted(signal_values.keys()):
                value, unit = signal_values[name]
                self.tree.insert('', tk.END, values=(name, value, unit))

            self.status_label.config(text=f"解析完成，共 {len(signal_values)} 条信号")
        except CANParserError as e:
            messagebox.showerror("错误", f"解析信号失败：{e}")

    def sort_column(self, col, reverse):
        """表格列排序"""
        # 获取当前数据
        data = [(self.tree.set(child, col), child) for child in self.tree.get_children('')]

        # 针对“值”列尝试数值排序
        if col == 'value':
            try:
                data.sort(key=lambda x: float(x[0]), reverse=reverse)
            except ValueError:
                data.sort(reverse=reverse)
        else:
            data.sort(reverse=reverse)

        # 重新排列行
        for index, (val, child) in enumerate(data):
            self.tree.move(child, '', index)

        # 切换排序方向
        self.tree.heading(col, command=lambda: self.sort_column(col, not reverse))

# ------------------ 主程序入口 ------------------
if __name__ == '__main__':
    root = tk.Tk()
    app = CANSignalExtractorApp(root)
    root.mainloop()