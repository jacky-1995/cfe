import sys
from PySide6.QtWidgets import QGroupBox
from PySide6.QtCore import Signal
from view.Ui_scrollgroupbox import *

class AScrollTableGroupBox(QGroupBox, Ui_ScrollGroupBox):
    _ui_signal = Signal()

    def __init__(self, processor):
        super().__init__()
        self._processor = processor
        # 修复：赋值为None（原代码直接赋值类，错误）
        self._table_box = None
        self.setup_ui()

    def setup_ui(self):
        self.setupUi(self)
        self.scrollArea.setStyleSheet('QScrollArea{border:none}')
        self.verticalLayout.setContentsMargins(0, 0, 0, 0)
        self.verticalLayout_2.setContentsMargins(0, 0, 0, 0)

    def retranslate_ui(self):
        pass


    # 修复：删除多余的 _table_box 参数（用实例自身的 self._table_box 即可）
    def update_ui(self):
        """父类基础更新方法，子类可重写并自定义参数。

        Table 页面和 Item 页面不同点在于：Item 页通常会在刷新前调用
        processor.pdu_set_check(...) 触发必要的 poll/check；Table 页如果只
        直接 pdu_get，很容易因为尚未 poll 到对应寄存器而得到 None。
        """
        if not self._table_box or not hasattr(self._table_box, '_items_list'):
            return

        items_obj = self._table_box._items_list
        # 兼容：items 可能是 list 或 dict（dict 迭代默认返回 key）
        if isinstance(items_obj, dict):
            items = list(items_obj.values())
        else:
            items = list(items_obj or [])

        # 1) 收集 id（优先使用 ItemInfo.id，其次兼容 _id 字段）
        ids = []
        for it in items:
            pid = getattr(it, 'id', None)
            if pid is None:
                pid = getattr(it, '_id', None)
            if pid is not None:
                ids.append(pid)

        # 2) 触发必要的 check/poll，让 pdu_get 不是一直读到 None
        if ids and hasattr(self._processor, 'pdu_set_check'):
            try:
                self._processor.pdu_set_check(ids)
            except Exception:
                # 某些 processor/协议未实现或不需要 check，忽略即可
                pass

        # 2.1) canprotocol 的综合信息需要显式 poll 才会入库到 _data_dic
        # SUMMARIZED_INFORMATION_* 本身通常不在 cmd_dic 里（只是数据 key），
        # 所以 pdu_set_check(ids) 不会触发对应的 POLL_*。
        try:
            need_summarized_poll = any(
                getattr(pid, "name", "").startswith("SUMMARIZED_INFORMATION_")
                for pid in ids
            )
            if need_summarized_poll and ids:
                enum_cls = ids[0].__class__
                poll_id = getattr(enum_cls, "POLL_SUMMARIZED_INFORMATION_0_50", None)
                if poll_id is not None and hasattr(self._processor, "pdu_set"):
                    self._processor.pdu_set(poll_id)
        except Exception:
            pass

        # 3) 回填表格 Value 列
        value_col = getattr(self._table_box, "_value_col_index", 2)
        new_values = []
        for it, pid in zip(items, ids):
            val = None
            try:
                val = self._processor.pdu_get(pid)
            except Exception:
                val = None

            # 与 processor.make_table_from_items 的展示一致：优先输出字符串
            disp = None
            if val is not None:
                try:
                    decimals = getattr(it, 'decimals', 0) or 0
                    if decimals:
                        disp = f"{val / (10 ** decimals):.{decimals}f}"
                    else:
                        disp = str(val)
                except Exception:
                    disp = str(val)
            new_values.append(disp)
        print(new_values)
        try:
            # 逐行更新 Value 列
            self._table_box.update_specific_columns(
                row_indices=list(range(len(new_values))),
                col_indices=value_col,
                new_data=new_values,
            )
        except Exception:
            # 回退：不影响 UI 主流程
            pass