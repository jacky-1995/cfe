import html
import sys
from PySide6.QtCore import Signal
from PySide6.QtWidgets import QApplication, QDialog, QFileDialog
from PySide6.QtPrintSupport import QPrinter
from bean.iteminfo import DEF_VAL_TEXT
from bean.unit import UNIT_HZ, UNIT_V
from processor import onephaseprocessor
from view.Ui_autotestdialog import *
from controller import resultdialogctl, itemgroupboxctl
from handler import filehandler, timehandler
import threading
import time
import logging
import qtawesome as qta

TEMPLATE_HEAD = '''<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Auto Testing Report</title>
    <style type="text/css">
        table {
            border: 1px solid #000000;
            border-collapse: collapse;
        }

        td {
            border: 1px solid #6c757d;
            padding: 0 10px;
        }

        .td-l {
            font-weight: bold;
        }

        .title {
            font-weight: bold;
            background-color: #cfe2ff;
            padding: 2px 10px;
        }
    </style>
</head>

<body>'''

TEMPLATE_TITLE = '''<center>
    <h3>{title}</h3>
    </center>
    <center>
        <table width="80%">
'''

TEMPLATE_LABEL_ROW = '''<tr>
    <td colspan="2" class="title">{label}</td>
        </tr>'''
TEMPLATE_ROW = '''<tr>
    <td align="right" class="td-l">{label}</td>
        <td>{value}</td>
    </tr>
'''

TEMPLATE_TAIL = '''</table>
    </center>
</body>
</html>
'''

ORDER_INV_SN = 0
ORDER_DSP_VER = 2
ORDER_ARM_VER = 3
ORDER_TEST_STATUS = 4
ORDER_TEST_PROCESS = 5
ORDER_PROCESS_STATUS = 6
ORDER_PROTECT_POINT = 7
ORDER_TRIGGER_POINT = 8
ORDER_PROTECT_TIME = 11
ORDER_TRIGGER_TIME = 12


class AutoTestDialog(QDialog, Ui_AutoTestDialog):
    _result_signal = Signal(tuple)
    _ui_signal = Signal()

    def __init__(self, processor: onephaseprocessor.Processor):
        super().__init__()
        self._processor = processor
        self._item_box = None
        self._is_running = False
        self._thread = None
        self._report_list = []
        self._report_text = None
        self.setup_ui()

    def setup_ui(self):
        self.setupUi(self)
        self.pushButtonH5.setIcon(qta.icon('fa5b.html5'))
        self.pushButtonPdf.setIcon(qta.icon('fa5s.file-pdf'))
        self.pushButtonStart.clicked.connect(self._on_start_click)
        self.pushButtonStop.clicked.connect(self._on_stop_click)
        self.pushButtonH5.clicked.connect(self._on_html_click)
        self.pushButtonPdf.clicked.connect(self._on_pdf_click)
        self._setup_item_box()
        self._result_signal.connect(self._on_result)
        self._ui_signal.connect(self.update_ui)
        self._init_report()

    def closeEvent(self, event):
        if self._is_running:
            event.ignore()
            resultdialogctl.show(False,
                                 message=QCoreApplication.translate(
                                     "object",
                                     resultdialogctl.FALSE_TIP_STOP_FIRST,
                                     None))
        else:
            super().closeEvent(event)

    def update_ui(self):
        id = self._item_box.id_list[ORDER_TEST_PROCESS]
        process = self._processor.pdu_get(id)
        pre_process = self._item_box.get_info_value(id)
        logging.debug("process: {} --- {}".format(pre_process, process))
        id = self._item_box.id_list[ORDER_PROCESS_STATUS]
        status = self._processor.pdu_get(id)
        pre_status = self._item_box.get_info_value(id)
        logging.debug("status: {} --- {}".format(pre_status, status))
        if pre_process != process:
            self._item_box.update_items(self._processor.get_real_auto_test_info(),
                                     update_value=False)
        # update value
        self._update_item_box_value()
        if pre_status != status:
            if self._processor.is_at_status_ok:
                logging.debug('is_at_status_ok')
                self._insert_report_step()
                if self._processor.is_at_step_last:
                    logging.debug('is_at_step_last')
                    self._update_report_conclusion(True)
                    self._update_report_end_time()
                    self._is_running = False
                    self._result_signal.emit((True, ))
            elif self._processor.is_at_status_fail:
                logging.debug('is_at_status_fail')
                self._insert_report_step()
                self._update_report_conclusion(False)
                self._update_report_end_time()
                self._is_running = False
                self._result_signal.emit((False, ))
            else:
                pass
            self._update_report_preview()

    def run(self):
        self._processor.stop_poll = True
        try:
            # shit, this command don't have return
            self._processor.set_en_auto_test(True)
            while self._is_running:
                self._processor.poll_real_auto_test()
                self._ui_signal.emit()
                time.sleep(0.1)
        except Exception as e:
            self._result_signal.emit((False, ))
            logging.exception(e)
        self._processor.set_en_auto_test(False)
        self._processor.stop_poll = False
        self._set_running_status(False)

    def _update_item_box_value(self):
        for id in self._item_box.id_list:
            self._item_box.update_ui(id, self._processor.pdu_get(id))

    def _setup_item_box(self):
        info_list = self._processor.get_real_auto_test_info()
        box = itemgroupboxctl.ItemGroupBox(info_list)
        box.set_frame(True, title=u"Status")
        self.horizontalLayout.insertWidget(0, box)
        if self._item_box:
            self._item_box.setVisible(False)
            self.horizontalLayout.removeWidget(self._item_box)
            self._item_box.setParent(None)
        self._item_box = box

    def _clear_status(self):
        self._item_box.update_ui(self._item_box.id_list[ORDER_TEST_PROCESS],
                                    None)
        self._item_box.update_ui(
            self._item_box.id_list[ORDER_PROCESS_STATUS], None)

    def _on_start_click(self):
        if self._processor.is_running:
            if self._processor.is_data_ready:
                self._update_item_box_value()
                self._clear_status()
                self._init_report()
                self._update_report_start_time()
                self._update_report_preview()
                self._set_running_status(True)
                self._thread = threading.Thread(target=self.run,
                                                daemon=True,
                                                name='auto-test-dialog')
                self._thread.start()
            else:
                self._result_signal.emit((
                    False,
                    QCoreApplication.translate(
                        "object",
                        u"Please wait until the initialization data is ready.",
                        None)))
        else:
            self._result_signal.emit(
                (False,
                 QCoreApplication.translate(
                     "object", resultdialogctl.FALSE_TIP_START_FIRST, None)))

    def _on_stop_click(self):
        self._set_running_status(False, wait=True)

    def _on_html_click(self):
        name, _ = QFileDialog.getSaveFileName(
            self,
            QCoreApplication.translate("object", u"Save To HTML", None),
            dir=self._get_report_file_name() + ".html",
            filter="html(*.html)")
        if name:
            filehandler.save(self._report_text, name)

    def _on_pdf_click(self):
        name, _ = QFileDialog.getSaveFileName(
            self,
            QCoreApplication.translate("object", u"Save To PDF", None),
            dir=self._get_report_file_name() + ".pdf",
            filter="pdf(*.pdf)")
        if name:
            printer = QPrinter()
            printer.setOutputFormat(QPrinter.PdfFormat)
            printer.setOutputFileName(name)
            self.textBrowser.print_(printer)

    def _on_result(self, args):
        if len(args) == 2:
            resultdialogctl.show(args[0], message=args[1])
        else:
            resultdialogctl.show(args[0])

    def _set_running_status(self, status: bool, wait: bool = False):
        self._is_running = status
        if wait and not status:
            while self._thread.is_alive():
                QCoreApplication.processEvents()
                time.sleep(0.1)
        self.pushButtonStart.setEnabled(not status)
        self.pushButtonStop.setEnabled(status)
        self.pushButtonH5.setEnabled(not status)
        self.pushButtonPdf.setEnabled(not status)

    def _init_report(self):
        self._report_list.clear()
        # 0 head
        self._report_list.append(TEMPLATE_HEAD)
        # 1 title
        self._report_list.append(
            TEMPLATE_TITLE.format(title=QCoreApplication.translate(
                "object", u"Automatic Testing Report", None)))
        # 2 summary label
        self._report_list.append(
            TEMPLATE_LABEL_ROW.format(
                label=QCoreApplication.translate("object", u"Summary", None)))
        # 3 start time
        self._report_list.append(self._get_report_time(default=True))
        # 4 end time
        self._report_list.append(
            self._get_report_time(start=False, default=True))
        # 5 sn
        self._report_list.append(
            TEMPLATE_ROW.format(
                label=self._item_box.get_label_by_order(ORDER_INV_SN),
                value=self._item_box.get_value_by_order(ORDER_INV_SN)))
        # 6 dsp ver
        self._report_list.append(
            TEMPLATE_ROW.format(
                label=self._item_box.get_label_by_order(ORDER_DSP_VER),
                value=self._item_box.get_value_by_order(ORDER_DSP_VER)))
        # 7 arm ver
        self._report_list.append(
            TEMPLATE_ROW.format(
                label=self._item_box.get_label_by_order(ORDER_ARM_VER),
                value=self._item_box.get_value_by_order(ORDER_ARM_VER)))
        # ? conclusion
        self._report_list.append(self._get_report_conclusion())
        # ?+1 details label
        self._report_list.append(
            TEMPLATE_LABEL_ROW.format(
                label=QCoreApplication.translate("object", u"Details", None)))
        # ?+2 tail
        self._report_list.append(TEMPLATE_TAIL)
        self._update_report_preview()

    def _get_report_time(self, start: bool = True, default: bool = False):
        if default:
            value = DEF_VAL_TEXT
        else:
            value = timehandler.get_yyyy_mm_dd_hh_mm_ss()
        if start:
            label = u"Start Time"
        else:
            label = u"End Time"
        return TEMPLATE_ROW.format(label=QCoreApplication.translate(
            "object", label, None),
                                   value=value)

    def _get_report_conclusion(self, result=None):
        if result == None:
            value = DEF_VAL_TEXT
        elif result:
            value = QCoreApplication.translate("object", u"PASS", None)
        else:
            value = QCoreApplication.translate("object", u"NG", None)
        return TEMPLATE_ROW.format(label=QCoreApplication.translate(
            "object", u"Conclusion", None),
                                   value=value)

    def _update_report_start_time(self):
        self._report_list[3] = self._get_report_time()

    def _update_report_end_time(self):
        self._report_list[4] = self._get_report_time(start=False)

    def _update_report_conclusion(self, result: bool):
        self._report_list[8] = self._get_report_conclusion(result)

    def _update_report_preview(self):
        report = ''
        for value in self._report_list:
            report += value
        self._report_text = report
        self.textBrowser.setHtml(self._report_text)
        vs_bar = self.textBrowser.verticalScrollBar()
        vs_bar.setValue(vs_bar.maximum())

    def _insert_report_step(self):
        info = ''
        info += TEMPLATE_ROW.format(
            label=self._item_box.get_label_by_order(ORDER_TEST_PROCESS),
            value=html.escape(
                self._item_box.get_value_by_order(ORDER_TEST_PROCESS)))
        info += TEMPLATE_ROW.format(
            label=QCoreApplication.translate("object", u"Protection", None),
            value='{}{}--{}{}'.format(
                self._item_box.get_value_by_order(ORDER_PROTECT_POINT),
                self._item_box.get_unit_by_order(ORDER_PROTECT_POINT),
                self._item_box.get_value_by_order(ORDER_PROTECT_TIME),
                self._item_box.get_unit_by_order(ORDER_PROTECT_TIME)))
        info += TEMPLATE_ROW.format(
            label=QCoreApplication.translate("object", u"Trigger", None),
            value='{}{}--{}{}'.format(
                self._item_box.get_value_by_order(ORDER_TRIGGER_POINT),
                self._item_box.get_unit_by_order(ORDER_TRIGGER_POINT),
                self._item_box.get_value_by_order(ORDER_TRIGGER_TIME),
                self._item_box.get_unit_by_order(ORDER_TRIGGER_TIME)))
        info += TEMPLATE_ROW.format(
            label=self._item_box.get_label_by_order(ORDER_PROCESS_STATUS),
            value=self._item_box.get_value_by_order(ORDER_PROCESS_STATUS))
        info += TEMPLATE_ROW.format(label='&nbsp;', value='&nbsp;')
        self._report_list.insert(-1, info)

    def _get_report_file_name(self):
        return QCoreApplication.translate(
            "object", u"automatic-test-report-{}",
            None).format(timehandler.get_yyyymmddhhmmss())


if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = AutoTestDialog(processor=None)
    gui.show()
    sys.exit(app.exec())
