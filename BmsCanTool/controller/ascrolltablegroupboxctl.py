import sys
from PySide6.QtWidgets import QGroupBox
from PySide6.QtCore import Signal
from view.Ui_scrollgroupbox import *
from controller.tablegroupboxctl import TableGroupBox


class AScrollTableGroupBox(QGroupBox, Ui_ScrollGroupBox):
    """Scroll container base class used for tables and similar widgets.

    Mirroring the structure of the previous ``ScrollGroupBox`` which
    combined a scrollable area with an update signal, this class is
    kept lightweight and free of dependencies on ``ItemGroupBox``.
    
    Subclasses simply implement ``update_ui`` to refresh their
    contents when ``_ui_signal`` is emitted.
    """

    _ui_signal = Signal()

    def __init__(self, processor):
        super().__init__()
        self._processor = processor
        # mirror item container pattern
        self._table_box: TableGroupBox = None
        self.setup_ui()

    def setup_ui(self):
        self.setupUi(self)
        self._ui_signal.connect(self.update_ui)
        self.scrollArea.setStyleSheet('QScrollArea{border:none}')
        self.verticalLayout.setContentsMargins(0, 0, 0, 0)
        self.verticalLayout_2.setContentsMargins(0, 0, 0, 0)

    def retranslate_ui(self):
        """Hook for subclasses to update text if the language changes."""
        pass

    def update_ui(self):
        """Fetch fresh table data from processor and update widget.

        The default implementation looks for a ``get_test_table_data``
        method on the processor (matching the helper added in
        ``onephaseprocessor.py``).  If the processor provides the data
        and ``_table_box`` has been created by a subclass, the rows are
        pushed into the table widget.  This mirrors the behaviour of
        :class:`AScrollItemGroupBox.update_ui` which iterates over
        ``_item_box`` entries.
        """
        if self._table_box is not None and self._processor is not None:
            # try to obtain data using a conventional method name;
            # callers may override by providing their own update method
            if hasattr(self._processor, "get_test_table_data"):
                try:
                    headers, rows = self._processor.get_test_table_data()
                except Exception:
                    headers, rows = None, None
                if rows is not None:
                    # update header labels if returned
                    if headers and len(headers) == self._table_box._table.columnCount():
                        self._table_box._table.setHorizontalHeaderLabels(headers)
                    self._table_box.update_data(rows)
            # else: subclasses may override update_ui themselves


if __name__ == "__main__":
    from PySide6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    gui = AScrollTableGroupBox(None)
    gui.show()
    sys.exit(app.exec())
