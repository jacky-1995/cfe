import sys
from PySide6.QtWidgets import (
    QApplication, QGroupBox, QVBoxLayout, QTableWidget,
    QTableWidgetItem, QHeaderView
)
from PySide6.QtCore import QCoreApplication

from bean.tableinfo import TableInfo, CTYPE


class TableGroupBox(QGroupBox):
    """A simple group box containing a table widget.

    The class mimics the behaviour of :class:`ItemGroupBox` but
    presents data in a grid (``QTableWidget``) instead of
    label+input pairs.  It provides helpers for setting headers and
    updating the table contents.
    """

    def __init__(self, headers: list[str] | TableInfo, rows: list[list] | None = None):
        super().__init__()
        # accept either a TableInfo instance or explicit headers+rows
        if isinstance(headers, TableInfo):
            info = headers
            self._headers = info.headers
            self._rows = info.rows or []
            self._types = info.types
        else:
            self._headers = headers
            self._rows = rows or []
            self._types = []
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        self._table = QTableWidget(self)
        self._table.setColumnCount(len(self._headers))
        self._table.setHorizontalHeaderLabels(self._headers)
        # stretch columns to fill available space
        self._table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch)
        self._table.setAlternatingRowColors(True)
        layout.addWidget(self._table)
        self.retranslate_ui()
        if self._rows:
            self.update_data(self._rows)

    def retranslate_ui(self):
        # headers may need translation when the language changes
        self._table.setHorizontalHeaderLabels([
            QCoreApplication.translate("object", h, None)
            for h in self._headers
        ])

    # keep compatibility with ItemGroupBox which exposes the same
    # helper.  many callers invoke ``set_frame`` on whichever group
    # box they are using, so providing the method here avoids special
    # casing in the controllers.
    def set_frame(self, show: bool, title: str = ""):
        if show:
            self.setStyleSheet("")
        else:
            self.setStyleSheet('QGroupBox{border:none}')
        # titles are unlikely but allow them for completeness
        self.setTitle(QCoreApplication.translate("object", title, None))

    def update_data(self, rows: list[list]):
        """Replace the entire contents of the table.

        ``rows`` should be a list of row lists; each inner list must have
        the same length as the headers list.  Values are converted to
        ``QTableWidgetItem``.  If the user supplied ``self._types`` (from
        a ``TableInfo``), formatting will be applied accordingly.
        """
        self._rows = rows
        self._table.setRowCount(len(rows))
        for i, row in enumerate(rows):
            for j, value in enumerate(row):
                # formatting based on declared cell type or python type
                cell_type = None
                if j < len(self._types):
                    cell_type = self._types[j]

                # guard against None early to avoid exceptions when
                # converting to int/float
                if value is None:
                    text = ''
                else:
                    try:
                        if cell_type == CTYPE.INT:
                            text = str(int(value))
                        elif cell_type == CTYPE.FLOAT:
                            text = f"{float(value):.1f}"
                        elif cell_type == CTYPE.TEXT or cell_type is None:
                            # fall back to automatic typing
                            if isinstance(value, float):
                                text = f"{value:.1f}"
                            else:
                                text = str(value)
                        else:
                            text = str(value)
                    except Exception:
                        # if conversion fails fall back to a safe string
                        text = '' if value is None else str(value)

                item = QTableWidgetItem(text)
                self._table.setItem(i, j, item)


if __name__ == "__main__":
    # quick standalone test with random data using TableInfo bean
    import random

    app = QApplication(sys.argv)
    headers = ["Index", "Random Int", "Random Float"]
    rows = [[i, random.randint(0, 100), random.random()] for i in range(5)]
    from bean.tableinfo import TableInfo, CTYPE
    info = TableInfo(headers, rows, types=[CTYPE.INT, CTYPE.INT, CTYPE.FLOAT])
    widget = TableGroupBox(info)
    widget.setTitle("Demo Table")
    widget.show()
    sys.exit(app.exec())
