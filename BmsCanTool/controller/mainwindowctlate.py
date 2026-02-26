import logging
import sys
from PySide6.QtWidgets import (QApplication, QMainWindow, QLabel, QDialog,
                               QAbstractItemView, QStyleFactory, QWidget,
                               QMessageBox, QCheckBox, QFileDialog)
from PySide6.QtCore import Signal
from PySide6 import QtGui, QtPrintSupport, QtWidgets, QtCore
from bean.clear import Clear
from bean.event import Event
from bean.select import Select
from bean.barstatus import BarStatus
from util import trans
from view.Ui_mainwindowate import *
import qtawesome as qta
from handler import confighandlerate as cfg
from handler import timehandler
from handler import serialcmdhandler
from processor import processorfactoryate
from functools import partial
import time
from tool.htmltab import HtmlTable
from pattern.aobserve import Observer
from bean.confirm import Confirm, CFM_TYPE
from bean.cell import Cell, CELL_X
from itertools import product
from util import ftpcli
from controller import searchstatusframectl, admindialogctl
import threading
import webbrowser
from util import log


class MainWindow(QMainWindow, Ui_MainWindow, Observer):
    _ui_signal = Signal(tuple)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._restart_flag = False
        self._set_changed_flag = False
        processorfactoryate.reset()
        self._processor = processorfactoryate.get_processor()
        self._processor.register_observer(self)
        self._checkbox_dic = {}
        self._select_all = True
        self._thread = None
        self._frame_search = None
        self.setup_ui()

    def setup_ui(self):
        self._install_translator()
        self.setupUi(self)
        self._ui_signal.connect(self._update_ui)
        # setting
        self._setup_setting()
        # control
        self.pushButtonStop.setVisible(False)
        self.pushButtonStop.clicked.connect(self._on_btn_stop)
        self.pushButtonStart.clicked.connect(self._on_btn_start)
        self.pushButtonReset.clicked.connect(self._on_btn_reset)
        # preview
        self._setup_preview()
        self.retranslate_ui()
        # status bar
        self._frame_search = searchstatusframectl.SearchStatus(
            on_click=self._search_report)
        self.statusBar.addPermanentWidget(self._frame_search)

    def retranslate_ui(self):
        self.retranslateUi(self)

    def closeEvent(self, event):
        super(QMainWindow, self).closeEvent(event)
        if self._restart_flag:
            self._restart_flag = False
        else:
            sys.exit(0)

    def update_observer(self, *args):
        self._ui_signal.emit(args)

    def _set_changed(self):
        self._set_changed_flag = True

    def _is_set_changed(self):
        tmp = self._set_changed_flag
        self._set_changed_flag = False
        return tmp

    def _setup_setting(self):
        # load config file
        self.toolButtonLoad.clicked.connect(self._on_btn_load)
        self.lineEditLoad.setText(cfg.get_current_config_file())
        ports = serialcmdhandler.get_ports()
        # inv port
        self.comboBoxComInv.addItems(ports)
        if cfg.get_device_port() in ports:
            self.comboBoxComInv.setCurrentText(cfg.get_device_port())
        self.comboBoxComInv.currentIndexChanged.connect(
            lambda: (cfg.set_device_port(self.comboBoxComInv.currentText()),
                     self._set_changed()))
        # meter1 port
        self.comboBoxMeter1.addItems(ports)
        if cfg.get_meter1_port() in ports:
            self.comboBoxMeter1.setCurrentText(cfg.get_meter1_port())
        self.comboBoxMeter1.currentIndexChanged.connect(
            lambda: (cfg.set_meter1_port(self.comboBoxMeter1.currentText()),
                     self._set_changed()))
        # meter2 port
        self.comboBoxMeter2.addItems(ports)
        if cfg.get_meter2_port() in ports:
            self.comboBoxMeter2.setCurrentText(cfg.get_meter2_port())
        self.comboBoxMeter2.currentIndexChanged.connect(
            lambda: (cfg.set_meter2_port(self.comboBoxMeter2.currentText()),
                     self._set_changed()))
        # operator
        self.lineEditUser.setText(cfg.get_operator())
        self.lineEditUser.editingFinished.connect(lambda: (cfg.set_operator(
            self.lineEditUser.text()), self._set_changed()))
        # sn
        self.lineEditSn.setText(cfg.get_device_sn())
        self.lineEditSn.editingFinished.connect(lambda: (cfg.set_device_sn(
            self.lineEditSn.text()), self._set_changed()))
        # module
        self.lineEditModel.setText(cfg.get_device_module())
        self.lineEditModel.editingFinished.connect(
            lambda: (cfg.set_device_module(self.lineEditModel.text()),
                     self._set_changed()))
        # fw ver
        self.lineEditFwVer.setText(cfg.get_fw_ver())
        self.lineEditFwVer.editingFinished.connect(lambda: (cfg.set_fw_ver(
            self.lineEditFwVer.text()), self._set_changed()))

    def _setup_preview(self):
        self.tableWidget.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.tableWidget.setSelectionMode(QAbstractItemView.SingleSelection)
        self.tableWidget.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tableWidget.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeToContents)
        # self.tableWidget.horizontalHeader().setMinimumSectionSize(100)
        self.tableWidget.horizontalHeader().setStretchLastSection(True)
        # self.tableWidget.horizontalHeader().setHighlightSections(False)
        # self.tableWidget.setFont(QtGui.QFont('song',12))
        head_h = ['全选', '项目', '目标值', '测试值', '耗时', '结果', '备注']
        items = self._processor.get_item_cells()
        self.tableWidget.setColumnCount(len(head_h))
        self.tableWidget.setRowCount(len(items))
        self.tableWidget.setHorizontalHeaderLabels(head_h)
        self.tableWidget.horizontalHeader().sectionClicked.connect(
            self._on_header_clicked)
        # self.tableWidget.verticalHeader().setVisible(False)
        for i, is_checkable, item, tip in zip(
                range(len(items)), self._processor.get_checkable_list(), items,
                self._processor.get_tip_cells()):
            self._setup_check_widget(i, is_checkable)
            self._set_tab_cell(item)
            self._set_tab_cell(tip)
        # self.tableWidget.setSpan(row_index,0,1,self.tableWidget.columnCount())

    def _setup_check_widget(self, y: int, is_checkable: bool):
        if is_checkable:
            widget = QWidget()
            layout = QHBoxLayout()
            checkbox = QCheckBox()
            self._checkbox_dic[y] = checkbox
            if y + 1 not in cfg.get_ignore_items():
                checkbox.setChecked(True)
                self._processor.set_checked(y,True)
            checkbox.stateChanged.connect(partial(self._on_checkbox_change, y))
            layout.addWidget(checkbox)
            layout.setSpacing(0)
            layout.setContentsMargins(0, 0, 0, 0)
            layout.setAlignment(Qt.AlignCenter)
            widget.setLayout(layout)
            self.tableWidget.setCellWidget(y, CELL_X.ENABLE.value, widget)

    def _get_unchecked_list(self):
        items = []
        for i, box in self._checkbox_dic.items():
            if not box.isChecked():
                items.append(i + 1)
        return items

    def _update_ui(self, args):
        if len(args) > 0:
            if isinstance(args[0], Select):
                self.tableWidget.selectRow(args[0].y)
            elif isinstance(args[0], Confirm):
                if len(args) >= 2:
                    resume = args[1]
                else:
                    resume = True
                self._show_message_box(args[0], is_need_resume=resume)
            elif isinstance(args[0], Cell):
                self._set_tab_cell(args[0])
            elif isinstance(args[0], Clear):
                self._clear_tab_cell(args[0])
            elif isinstance(args[0], Event):
                self._process_event(args[0])
            elif isinstance(args[0], BarStatus):
                self.statusBar.showMessage(args[0].message, args[0].timeout_ms)
            else:
                pass

    def _show_message_box(self, confirm: Confirm, is_need_resume=False):
        if confirm.type == CFM_TYPE.ASK:
            result = QMessageBox.question(self, self.windowTitle(),
                                          confirm.message,
                                          QMessageBox.Yes | QMessageBox.No,
                                          QMessageBox.Yes)
            if is_need_resume:
                self._processor.resume(
                    result == QMessageBox.StandardButton.Yes)
        elif confirm.type == CFM_TYPE.ERROR:
            QMessageBox.critical(self, self.windowTitle(), confirm.message,
                                 QMessageBox.Ok)
            if is_need_resume:
                self._processor.resume()
        else:
            QMessageBox.information(self, self.windowTitle(), confirm.message,
                                    QMessageBox.Ok)
            if is_need_resume:
                self._processor.resume()

    def _clear_tab_cell(self, clear: Clear):
        x_end = clear.x_end if clear.x_end != None else self.tableWidget.columnCount(
        )
        y_end = clear.y_end if clear.y_end != None else self.tableWidget.rowCount(
        )
        enum_x = tuple(i for i in range(clear.x, x_end))
        enum_y = tuple(i for i in range(clear.y, y_end))
        for x_y in list(product(enum_x, enum_y)):
            self.tableWidget.takeItem(x_y[1], x_y[0])

    def _process_event(self, event: Event):
        if event == Event.START:
            self._set_control_status(True)
        elif event == Event.PASS:
            self._save_report(is_pass=True)
            self._set_control_status(False)
        elif event == Event.NG:
            self._save_report(is_pass=False)
            self._set_control_status(False)
        else:
            pass

    def _set_tab_cell(self, cell: Cell):
        item = self.tableWidget.takeItem(cell.y, cell.x)
        if item == None:
            item = QTableWidgetItem()
        # set text
        if cell.text != None:
            if isinstance(cell.text, float):
                text = '{:.2f}'.format(cell.text)
            else:
                text = str(cell.text)
            if cell.is_append and item.text():
                text = item.text() + "|" + text
            item.setText(text)
        # set bold
        if cell.bold != None:
            font = item.font()
            font.setBold(cell.bold)
            item.setFont(font)
        # set color
        if cell.color != None:
            item.setForeground(QBrush(cell.color))
        self.tableWidget.setItem(cell.y, cell.x, item)

    def _set_control_status(self, is_running: bool):
        self.tableWidget.setColumnHidden(CELL_X.ENABLE.value, is_running)
        self.pushButtonStart.setVisible(not is_running)
        self.pushButtonStop.setVisible(is_running)
        self.groupBoxSet.setEnabled(not is_running)
        self.pushButtonReset.setEnabled(not is_running)

    def _check_sn(self, sn):
        if not sn or (len(sn) != 10 and len(sn) != 14):
            self._show_message_box(Confirm(u"输入序列号不正确", type=CFM_TYPE.ERROR))
            return False
        return True

    def _check_input(self):
        result = self._check_sn(self.lineEditSn.text())
        try:
            model = int(self.lineEditModel.text(), 16)
        except:
            self._show_message_box(Confirm(u"输入Model不正确", type=CFM_TYPE.ERROR))
            result = False
        if not self.lineEditFwVer.text():
            self._show_message_box(Confirm(u"输入软件版本不正确", type=CFM_TYPE.ERROR))
            result = False
        return result

    def _on_header_clicked(self, index):
        # select all
        if index == 0:
            if not cfg.is_admin_token():
                if QDialog.Accepted == admindialogctl.AdminDialog().exec():
                    cfg.set_admin_token(True)
                else:
                    return
            if self._select_all:
                self._select_all = False
            else:
                self._select_all = True
            for item in self._checkbox_dic:
                self._checkbox_dic[item].setFocus()
                self._checkbox_dic[item].setChecked(self._select_all)

    def _on_checkbox_change(self, y, status):
        if self._checkbox_dic[y].hasFocus():
            if not cfg.is_admin_token():
                if QDialog.Accepted == admindialogctl.AdminDialog().exec():
                    cfg.set_admin_token(True)
                else:
                    self._checkbox_dic[y].clearFocus()
                    self._checkbox_dic[y].click()
                    return
            self._set_changed()
            self._processor.set_checked(y, self._checkbox_dic[y].isChecked())

    def _on_btn_load(self):
        name, _ = QFileDialog.getOpenFileName(self, u"导入配置", '.',
                                              "Json文件 (*.json)")
        if len(name) > 0:
            cfg.set_config_file(name)
            cfg.save(change_flag=False, save_to_default=True)
            self._restart_flag = True
            self.close()

    def _on_btn_start(self):
        try:
            self._set_control_status(True)
            cfg.set_admin_token(False)
            if self._is_set_changed():
                cfg.set_ignore_items(self._get_unchecked_list())
                cfg.save()
                self._on_btn_reset()
            if not self._check_input():
                raise Exception('Wrong input')
            self._processor = processorfactoryate.get_processor()
            self._processor.start()
        except Exception as e:
            self._set_control_status(False)
            logging.exception(e)

    def _on_btn_stop(self):
        try:
            self._processor.stop()
            while self._processor.is_alive():
                QCoreApplication.processEvents()
                time.sleep(0.01)
            self._processor.reset()
        except Exception as e:
            logging.exception(e)

    def _on_btn_reset(self):
        self._processor.reset()
        self._clear_tab_cell(
            Clear(CELL_X.ITEM.value + 1, 0, x_end=CELL_X.TIP.value))

    def _get_report_title(self):
        return '{} Report'.format(self.windowTitle())

    def _get_report_file_name(self, sn):
        return '{}-{}'.format(
            self._get_report_title().lower().replace(' ', '-'), sn)

    def _save_report(self, is_pdf=False, is_pass=None):
        report_name = self._get_report_file_name(cfg.get_device_sn())
        tab = HtmlTable(self.tableWidget.columnCount() - 1)
        tab.add_title(self._get_report_title())
        for i in range(1, self.tableWidget.columnCount()):
            tab.add_cell(self.tableWidget.horizontalHeaderItem(i).text(),
                         is_bold=True)
        for row in range(self.tableWidget.rowCount()):
            for column in range(1, self.tableWidget.columnCount()):
                widget_item = self.tableWidget.item(row, column)
                cell = '' if not widget_item else widget_item.text()
                tab.add_cell(cell)
        if is_pdf:
            printer = QtPrintSupport.QPrinter()
            printer.setOutputFormat(QtPrintSupport.QPrinter.PdfFormat)
            report_name += ".pdf"
            printer.setOutputFileName(report_name)
            document = QtGui.QTextDocument()
            document.setHtml(tab.to_html())
            document.print_(printer)
        else:
            report_name += ".html"
            tab.to_html_file(report_name)
            if is_pass:
                # protect upload
                self._thread = threading.Thread(target=self._upload_report,
                                                args=(report_name, ),
                                                daemon=True,
                                                name='upload_report')
                self._thread.start()
                while self._thread.is_alive():
                    QCoreApplication.processEvents()
                    time.sleep(0.01)

    def _upload_report(self, report_name):

        if cfg.is_report_upload_enabled():
            # wait file write over
            time.sleep(1)
            self._ui_signal.emit(
                (BarStatus(u"开始上传{}...".format(report_name)), ))
            if (ftpcli.upload_file(report_name,
                                   cfg.get_report_upload_url(),
                                   encoding=cfg.get_report_upload_encoding(),
                                   user=cfg.get_report_upload_user(),
                                   passwd=cfg.get_report_upload_passwd())):
                self._ui_signal.emit(
                    (BarStatus(u"上传{}成功".format(report_name)), ))
            else:
                self._ui_signal.emit(
                    (BarStatus(u"上传{}失败".format(report_name)), ))
                # false means not need resume
                self._ui_signal.emit((Confirm(u"上传{}失败".format(report_name),
                                              type=CFM_TYPE.ERROR), False))
        else:
            self._ui_signal.emit((BarStatus(u"无需上传报告"), ))

    def _download_report(self, sn: str):
        self._frame_search.set_ui_enabled(False)
        report_name = '{}.html'.format(self._get_report_file_name(sn))
        self._ui_signal.emit((BarStatus(u"开始搜索{}...".format(report_name)), ))
        if (ftpcli.download_file(report_name,
                                 cfg.get_report_upload_url(),
                                 encoding=cfg.get_report_upload_encoding(),
                                 user=cfg.get_report_upload_user(),
                                 passwd=cfg.get_report_upload_passwd())):
            self._ui_signal.emit((BarStatus(u"下载{}成功".format(report_name)), ))
            webbrowser.open(report_name)
        else:
            self._ui_signal.emit((BarStatus(u"未找到SN为{}的测试报告!".format(sn)), ))
            # false means not need resume
            self._ui_signal.emit((Confirm(u"未找到SN为{}的测试报告!".format(sn),
                                          type=CFM_TYPE.ERROR), False))
        self._frame_search.set_ui_enabled(True)

    def _search_report(self):
        sn = self._frame_search.get_input()
        if self._check_sn(sn):
            threading.Thread(target=self._download_report,
                             args=(sn, ),
                             daemon=True,
                             name='search_report').start()

    def _install_translator(self):
        app = QApplication.instance()
        self.translator = QtCore.QTranslator()
        if cfg.get_language() == cfg.LANGUAGE_CN:
            self.translator.load('zh_CN')
        else:
            self.translator.load('en')
        app.installTranslator(self.translator)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = MainWindow()
    gui.show()
    sys.exit(app.exec())
