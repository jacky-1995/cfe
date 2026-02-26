# from functools import partial

# class A:
#     def __init__(self) -> None:
#         pass
#         self.f = partial(self.add,3)
        
#     def add(self,a):
#         print(a+1)

# a = A()
# a.f()


# def _get_usb_type(value):
#     if value == 0x02:
#         return 'USB_CDCC%s'%2
#     elif value == 0x08:
#         return 'USB_MSC%s'%2
#     else:
#         return 'USB_NO %s'%str(2).zfill(2)
# print(_get_usb_type(0x01))

# value = 65535
# kind = value & 0xf000
# print(kind)

# a=0
# for i in range(2):
#     a = a+1
#     print(a)

# my_dict = {7: 'a', 9: 'b', 10: 'c', 11: 'd', 12: 'e', 13: 'f', 14: 'g', 15: 'h'}  
  
# # 将字典的键转换为列表  
# keys_list = list(my_dict.keys())  
  
# # 获取最后两个键  
# last_two_keys = keys_list[-2:], keys_list[-1:]  
  
# # 输出结果  
# print(last_two_keys)
# from PySide6.QtWidgets import QApplication, QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton, QDialogButtonBox  
# from PySide6.QtCore import Qt  
  
# class MeasurementDialog(QDialog):  
#     def __init__(self, parent=None):  
#         super().__init__(parent)  
  
#         self.setWindowTitle("手动测量")  
  
#         # 创建布局和控件  
#         layout = QVBoxLayout(self)  
#         self.label = QLabel("请手动测量并输入值：")  
#         self.line_edit = QLineEdit()  
#         self.ok_button = QPushButton("确定")  
#         self.cancel_button = QPushButton("取消")  
  
#         # 添加控件到布局  
#         layout.addWidget(self.label)  
#         layout.addWidget(self.line_edit)  
  
#         # 创建按钮框并添加到布局  
#         button_box = QDialogButtonBox(  
#             QDialogButtonBox.Ok | QDialogButtonBox.Cancel,  
#             Qt.Horizontal, self)  
#         button_box.accepted.connect(self.accept)  
#         button_box.rejected.connect(self.reject)  
#         layout.addWidget(button_box)  
  
#         # 连接到按钮的信号  
#         self.ok_button.clicked.connect(self.accept)  
#         self.cancel_button.clicked.connect(self.reject)  
  
#     def get_measurement(self):  
#         # 如果对话框被接受，返回测量值  
#         if self.result() == QDialog.Accepted:  
#             return self.line_edit.text()  
#         return None  
  
# # 使用示例  
# app = QApplication([])  
# dialog = MeasurementDialog()  
# if dialog.exec_():  # 显示对话框并等待用户响应  
#     measurement_value = dialog.get_measurement()  
#     print(f"测量值为: {measurement_value}")

# def set_bit(val: int, bit: int):
#     val |= 1 << bit
#     return val

# def set_bits(target: int, start_bit: int, count: int, val: int):
#     mask = 0
#     for i in range(count):
#         mask += 1 << (start_bit + i)
#     target &= ~mask
#     target += (val << start_bit) & mask
#     return target

# print(set_bits(0, 0, 0, 15))



print( "0b{:0{}b}".format(14,6))

