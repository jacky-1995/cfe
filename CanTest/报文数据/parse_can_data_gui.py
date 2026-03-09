import csv
import logging
import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter import ttk

# 配置日志
logging.basicConfig(level=logging.WARNING, format='%(levelname)s: %(message)s')

# ------------------ 原有的解析函数（保持不变）------------------
def parse_can_asc(asc_file):
    """解析ASC文件，返回字节列表"""
    data_dict = {}
    max_xx = -1
    try:
        with open(asc_file, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line or line.startswith('//'):
                    continue
                parts = line.split()
                try:
                    d_index = parts.index('d')
                except ValueError:
                    continue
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
                bytes_str = parts[data_start:data_end]
                if len(bytes_str) < 6:
                    continue
                try:
                    xx = int(bytes_str[1], 16)
                except ValueError:
                    logging.warning(f"第{line_num}行第二个字节转换失败: {bytes_str[1]}")
                    continue
                try:
                    last_four = [int(b, 16) for b in bytes_str[-4:]]
                except ValueError as e:
                    logging.warning(f"第{line_num}行数据字节转换失败: {e}")
                    continue
                data_dict[xx] = last_four
                if xx > max_xx:
                    max_xx = xx
        if max_xx < 0:
            return []
        data = [0] * (max_xx + 4)
        for xx, vals in data_dict.items():
            for i, v in enumerate(vals):
                idx = xx + i
                if idx < len(data):
                    data[idx] = v
        return data
    except FileNotFoundError:
        logging.error(f"ASC文件不存在: {asc_file}")
        raise
    except Exception as e:
        logging.error(f"解析ASC文件时出错: {e}")
        raise


def parse_csv(csv_file):
    """解析CSV参数文件，返回参数列表"""
    params = []
    try:
        with open(csv_file, 'r', encoding='gbk') as f:
            reader = csv.DictReader(f)
            for row_num, row in enumerate(reader, 2):
                if not row or not row.get('Name'):
                    continue
                name = row['Name'].strip()
                try:
                    addr = int(row['Address']) * 2
                except (ValueError, TypeError, KeyError):
                    logging.warning(f"CSV第{row_num}行Address无效: {row.get('Address')}")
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
        return params
    except FileNotFoundError:
        logging.error(f"CSV文件不存在: {csv_file}")
        raise
    except Exception as e:
        logging.error(f"读取CSV文件时出错: {e}")
        raise


def get_value_from_bytes(byte_array, start_byte, start_bit, bit_len, data_type):
    """从字节数组提取信号值"""
    num_bytes = (start_bit + bit_len + 7) // 8
    if start_byte + num_bytes > len(byte_array):
        logging.warning(f"字节数组长度不足: 起始字节{start_byte}, 需要{num_bytes}字节")
        return 0
    bytes_slice = byte_array[start_byte:start_byte + num_bytes]
    int_val = int.from_bytes(bytes_slice, 'little')
    masked = (int_val >> start_bit) & ((1 << bit_len) - 1)
    if data_type.upper().startswith('INT'):
        if masked >= (1 << (bit_len - 1)):
            masked -= (1 << bit_len)
    return masked


# ------------------ GUI 应用程序 ------------------
class CANSignalExtractorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("CAN信号提取器 - 表格版")
        self.root.geometry("900x650")

        # 缓存数据
        self.asc_data = None
        self.asc_loaded_path = ""
        self.csv_params = None
        self.csv_loaded_path = ""

        self.create_widgets()

    def create_widgets(self):
        # ---------- ASC 文件区域 ----------
        asc_frame = ttk.LabelFrame(self.root, text="ASC 文件", padding=5)
        asc_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(asc_frame, text="文件路径:").grid(row=0, column=0, sticky="w")

        self.asc_entry = ttk.Entry(asc_frame, width=60)
        self.asc_entry.grid(row=0, column=1, padx=5)

        ttk.Button(asc_frame, text="浏览...", command=self.browse_asc).grid(row=0, column=2, padx=5)
        ttk.Button(asc_frame, text="加载ASC", command=self.load_asc).grid(row=0, column=3, padx=5)
        ttk.Button(asc_frame, text="清空", command=self.clear_asc).grid(row=0, column=4, padx=5)

        # ---------- CSV 文件区域 ----------
        csv_frame = ttk.LabelFrame(self.root, text="CSV 参数文件", padding=5)
        csv_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(csv_frame, text="文件路径:").grid(row=0, column=0, sticky="w")

        self.csv_entry = ttk.Entry(csv_frame, width=60)
        self.csv_entry.grid(row=0, column=1, padx=5)

        ttk.Button(csv_frame, text="浏览...", command=self.browse_csv).grid(row=0, column=2, padx=5)
        ttk.Button(csv_frame, text="加载CSV", command=self.load_csv).grid(row=0, column=3, padx=5)
        ttk.Button(csv_frame, text="清空", command=self.clear_csv).grid(row=0, column=4, padx=5)

        # ---------- 解析按钮 ----------
        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(pady=10)
        ttk.Button(btn_frame, text="解析信号", command=self.parse_signals).pack()

        # ---------- 状态标签 ----------
        self.status_label = ttk.Label(self.root, text="就绪", relief="sunken", anchor="w")
        self.status_label.pack(fill="x", padx=10, pady=5)

        # ---------- 结果表格 ----------
        result_frame = ttk.LabelFrame(self.root, text="解析结果", padding=5)
        result_frame.pack(fill="both", expand=True, padx=10, pady=5)

        # 创建Treeview
        columns = ('name', 'value', 'unit')
        self.tree = ttk.Treeview(result_frame, columns=columns, show='headings', height=15)

        # 定义列标题
        self.tree.heading('name', text='信号名称', command=lambda: self.sort_column('name', False))
        self.tree.heading('value', text='值', command=lambda: self.sort_column('value', False))
        self.tree.heading('unit', text='单位', command=lambda: self.sort_column('unit', False))

        # 设置列宽和对齐
        self.tree.column('name', width=300, anchor='w')
        self.tree.column('value', width=100, anchor='e')
        self.tree.column('unit', width=100, anchor='w')

        # 添加滚动条
        vsb = ttk.Scrollbar(result_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(result_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        result_frame.grid_rowconfigure(0, weight=1)
        result_frame.grid_columnconfigure(0, weight=1)

        # 存储排序状态
        self.sort_reverse = False
        self.last_sort_col = None

    # ---------- 辅助方法 ----------
    def browse_asc(self):
        filename = filedialog.askopenfilename(
            title="选择ASC文件",
            filetypes=[("ASC files", "*.asc"), ("Text files", "*.txt"), ("All files", "*.*")]
        )
        if filename:
            self.asc_entry.delete(0, tk.END)
            self.asc_entry.insert(0, filename)

    def browse_csv(self):
        filename = filedialog.askopenfilename(
            title="选择CSV文件",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if filename:
            self.csv_entry.delete(0, tk.END)
            self.csv_entry.insert(0, filename)

    def clear_asc(self):
        self.asc_entry.delete(0, tk.END)
        self.asc_data = None
        self.asc_loaded_path = ""
        self.status_label.config(text="ASC文件已清空")
        self.clear_table()

    def clear_csv(self):
        self.csv_entry.delete(0, tk.END)
        self.csv_params = None
        self.csv_loaded_path = ""
        self.status_label.config(text="CSV文件已清空")
        self.clear_table()

    def clear_table(self):
        """清空表格内容"""
        for item in self.tree.get_children():
            self.tree.delete(item)

    def load_asc(self):
        path = self.asc_entry.get().strip()
        if not path:
            messagebox.showwarning("警告", "请先选择或输入ASC文件路径！")
            return

        if path == self.asc_loaded_path and self.asc_data is not None:
            self.status_label.config(text=f"ASC文件已加载过（缓存）：{path}")
            return

        try:
            self.asc_data = parse_can_asc(path)
            self.asc_loaded_path = path
            self.status_label.config(text=f"成功加载ASC文件：{path} (字节数组长度：{len(self.asc_data)})")
        except Exception as e:
            messagebox.showerror("错误", f"加载ASC文件失败：{e}")
            self.asc_data = None
            self.asc_loaded_path = ""

    def load_csv(self):
        path = self.csv_entry.get().strip()
        if not path:
            messagebox.showwarning("警告", "请先选择或输入CSV文件路径！")
            return

        if path == self.csv_loaded_path and self.csv_params is not None:
            self.status_label.config(text=f"CSV文件已加载过（缓存）：{path}")
            return

        try:
            self.csv_params = parse_csv(path)
            self.csv_loaded_path = path
            self.status_label.config(text=f"成功加载CSV文件：{path} (参数个数：{len(self.csv_params)})")
        except Exception as e:
            messagebox.showerror("错误", f"加载CSV文件失败：{e}")
            self.csv_params = None
            self.csv_loaded_path = ""

    def parse_signals(self):
        if self.asc_data is None:
            messagebox.showwarning("警告", "请先加载ASC文件！")
            return
        if self.csv_params is None:
            messagebox.showwarning("警告", "请先加载CSV参数文件！")
            return

        # 清空表格
        self.clear_table()

        # 按地址和起始位排序后插入数据
        sorted_params = sorted(self.csv_params, key=lambda x: (x['addr'], x['start_bit']))
        for p in sorted_params:
            value = get_value_from_bytes(
                self.asc_data,
                p['addr'],
                p['start_bit'],
                p['bit_len'],
                p['data_type']
            )
            self.tree.insert('', tk.END, values=(p['name'], value, p['unit']))

        self.status_label.config(text=f"解析完成，共 {len(sorted_params)} 条信号。")

    def sort_column(self, col, reverse):
        """对表格列进行排序"""
        data = [(self.tree.set(child, col), child) for child in self.tree.get_children('')]
        # 尝试数值排序（针对“值”列）
        if col == 'value':
            try:
                data.sort(key=lambda x: float(x[0]), reverse=reverse)
            except ValueError:
                data.sort(reverse=reverse)
        else:
            data.sort(reverse=reverse)

        for index, (val, child) in enumerate(data):
            self.tree.move(child, '', index)

        self.tree.heading(col, command=lambda: self.sort_column(col, not reverse))


# ------------------ 主程序入口 ------------------
if __name__ == '__main__':
    root = tk.Tk()
    app = CANSignalExtractorApp(root)
    root.mainloop()