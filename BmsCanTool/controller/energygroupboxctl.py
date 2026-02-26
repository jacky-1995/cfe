from pickle import TRUE
import sys
from PySide6.QtWidgets import QApplication
from view.Ui_energygroupbox import *
from PySide6.QtCharts import (QBarCategoryAxis, QBarSeries, QBarSet, QChart,
                              QChartView, QValueAxis)
from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter
import threading
import time
import random


class EnergyGroupBox(QGroupBox, Ui_EnergyGroupBox):

    def __init__(self):
        super().__init__()
        self._set = None
        self._axis_x = None
        self._axis_y = None
        self.setup_ui()

    def setup_ui(self):
        self.setupUi(self)
        self.setMinimumHeight(250)
        chart = QChart()
        self._set = QBarSet("")
        series = QBarSeries()
        series.setLabelsVisible(True)
        series.append(self._set)
        chart.addSeries(series)
        # self.chart.setTitle("Power Generation")
        chart.setAnimationOptions(QChart.SeriesAnimations)
        self._axis_x = QBarCategoryAxis()
        self._axis_x.setTitleText(u"Month")
        self._axis_x.setTitleVisible(True)
        chart.addAxis(self._axis_x, Qt.AlignBottom)
        series.attachAxis(self._axis_x)
        self._axis_y = QValueAxis()
        self._axis_y.setTitleText(u"KWh")
        self._axis_y.setTitleVisible(True)
        # self._axis_y.setRange(0, 1000)
        chart.addAxis(self._axis_y, Qt.AlignLeft)
        series.attachAxis(self._axis_y)
        # default is visible
        chart.legend().setVisible(False)
        # default is top
        chart.legend().setAlignment(Qt.AlignBottom)
        # disable margin
        chart.layout().setContentsMargins(0,0,0,0)
        chart.setBackgroundRoundness(0);
        chart_view = QChartView(chart)
        chart_view.setRenderHint(QPainter.Antialiasing)
        self.to_default()
        self.verticalLayout.addWidget(chart_view)

    def update_ui(self,current_month:int,value:list):
        self._set_categories(current_month)
        self._set_value(value)

    def to_default(self):
        self.update_ui(12,[0,0,0,0,0,0,0,0,0,0,0,0])

    def _set_categories(self, current_month: int):
        if self._axis_x.count():
            if self._axis_x.at(self._axis_x.count()-1)=='{:>02}'.format(current_month):
                return
        month_list = [
            '{:>02}'.format(i)
            for i in list(range(current_month + 1, 12 + 1)) +
            list(range(1, current_month + 1))
        ]
        self._axis_x.clear()
        self._axis_x.append(month_list)

    def _set_value(self,value:list):
        max_val = max(value)
        if self._axis_y.max()<max_val:
            self._axis_y.setRange(0,max_val)
        for i,item in enumerate(value):
            if self._set.count() <= i:
                self._set.append(item)
            elif item != self._set.at(i):
                self._set.replace(i,item)
            else:
                pass

    def _run(self):
        i = 1;
        while TRUE:
            self._set_categories(i)
            i+=1
            if i >12:
                i=1
            value = []
            for j in range(12):
                value.append(random.randint(1,100))
            self._set_value(value)
            time.sleep(3)

    def _start(self):
        threading.Thread(target=self._run, daemon=True,
                         name='processor').start()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = EnergyGroupBox()
    gui.show()
    gui._start()
    sys.exit(app.exec())