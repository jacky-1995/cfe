import path
import sys
from PySide6.QtWidgets import (QApplication, QMainWindow, QTableWidget,
                               QAbstractItemView, QTableWidgetItem,
                               QStyleFactory, QWidget, QHBoxLayout,
                               QGridLayout)
from PySide6 import QtGui, QtPrintSupport, QtWidgets, QtCore
from tool.htmltab import HtmlTable


class TableWidgetDemo(QMainWindow):

    def __init__(self):
        super().__init__()

        self.resize(800, 600)
        self.central_widget = QWidget(self)
        self.gridLayout = QGridLayout(self.central_widget)

        self.tableWidget = QTableWidget(self.central_widget)
        self.tableWidget.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.tableWidget.setSelectionMode(QAbstractItemView.SingleSelection)
        self.tableWidget.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tableWidget.horizontalHeader().setStretchLastSection(True)
        # self.tableWidget.horizontalHeader().setHighlightSections(False)
        # self.tableWidget.setFont(QtGui.QFont('song',12))
        self.tableWidget.setRowCount(40)
        self.tableWidget.setColumnCount(5)
        self.tableWidget.setHorizontalHeaderLabels(
            ['Item', 'Target Value', 'Test Value', 'Result', 'Tips'])
        self.tableWidget.verticalHeader().setVisible(False)
        # self.tableWidget.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        row_index = 0
        # self.tableWidget.setSpan(row_index,0,1,self.tableWidget.columnCount())
        item = QTableWidgetItem('一、其他测试项确认')
        # set bold
        font = item.font()
        font.setBold(True)
        item.setFont(font)
        # set color
        item.setForeground(QtCore.Qt.red)
        self.tableWidget.setItem(row_index, 0, item)
        row_index += 1
        self.tableWidget.setItem(row_index, 0,
                                 QTableWidgetItem('1.耐压测试和接地阻抗测试'))
        row_index += 1
        # self.tableWidget.setSpan(row_index,0,1,self.tableWidget.columnCount())
        self.tableWidget.setItem(row_index, 0, QTableWidgetItem('二． 测试初始化'))
        row_index += 1
        self.tableWidget.setItem(row_index, 0, QTableWidgetItem('1. 打开一体机'))
        row_index += 1
        self.tableWidget.setItem(
            row_index, 0,
            QTableWidgetItem(
                '2. 开始功率计、设备通讯检测(WT230/PV Source/BAT Source/ DC Load)'))
        row_index += 1
        self.tableWidget.setItem(row_index, 0,
                                 QTableWidgetItem('3. 一体机通讯检测(SN)'))
        row_index += 1
        self.tableWidget.setItem(row_index, 0,
                                 QTableWidgetItem('4. 设置一体机地址为1'))

        # self.tableWidget.resizeRowsToContents()
        self.tableWidget.resizeColumnsToContents()
        # select row
        self.tableWidget.selectRow(3)
        # change cell value
        item = self.tableWidget.item(1, 0)
        item.setText(item.text() + "(Modify)")
        # buttons
        self.buttonPrint = QtWidgets.QPushButton('Print', self.central_widget)
        self.buttonPrint.clicked.connect(self.handlePrint)
        self.buttonPreview = QtWidgets.QPushButton('Preview',
                                                   self.central_widget)
        self.buttonPreview.clicked.connect(self.handlePreview)
        # layout
        self.gridLayout.addWidget(self.tableWidget, 0, 0, 1, 2)
        self.gridLayout.addWidget(self.buttonPrint, 1, 0)
        self.gridLayout.addWidget(self.buttonPreview, 1, 1)

        self.setCentralWidget(self.central_widget)

    def handlePrint(self):
        dialog = QtPrintSupport.QPrintDialog()
        if dialog.exec() == QtWidgets.QDialog.Accepted:
            self.handlePaintRequest(dialog.printer())

    def handlePreview(self):
        dialog = QtPrintSupport.QPrintPreviewDialog()
        dialog.paintRequested.connect(self.handlePaintRequest)
        dialog.exec()

    def handlePaintRequest(self, printer):
        document = QtGui.QTextDocument()
        tab = HtmlTable(self.tableWidget.columnCount())
        tab.add_title('ATE Report')
        for i in range(self.tableWidget.columnCount()):
            tab.add_cell(self.tableWidget.horizontalHeaderItem(i).text(),
                         is_bold=True)
        for row in range(self.tableWidget.rowCount()):
            for column in range(self.tableWidget.columnCount()):
                widget_item = self.tableWidget.item(row, column)
                cell = '' if not widget_item else widget_item.text()
                tab.add_cell(cell)
        # tab.to_html_file('tab.html')
        document.setHtml(tab.to_html())
        document.print_(printer)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    QApplication.setStyle(QStyleFactory.create('Fusion'))
    gui = TableWidgetDemo()
    gui.show()
    sys.exit(app.exec())