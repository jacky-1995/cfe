import logging
import time
from bean.clear import Clear
from bean.event import Event
from processor import aprocessor
from bean.confirm import Confirm, CFM_TYPE
from bean.cell import Cell, CELL_X, CELL_RESULT
from bean import color
from bean.select import Select
from bean.input import Input
from handler import timehandler
from pattern.strategy import Step
from handler import timehandler
from functools import partial

TEXT_TEST_PASS = u"测试通过"
TEXT_TEST_NG = u"测试失败"
STEP_DEFAULT = 0


class Processor(aprocessor.Processor):

    def __init__(self) -> None:
        super().__init__()
        self.input = Input()
        self.processor_dev = None
        self.processor_meter1 = None
        self.processor_meter2 = None
        self.pre_target = None
        self.step_list = None
        self._waiting_args = None
        self._current_step = STEP_DEFAULT
        self._ng_step = STEP_DEFAULT
        self._start_time = None
        self._is_ng = False

    def run(self):
        try:
            self._is_ng = False
            if self._start_time == None:
                self._start_time = time.time()
            self.clear()
            self._current_step = self._ng_step
            for step in self.get_step_list()[self._ng_step:]:
                if (not self._is_ng) or step.is_do_even_ng:
                    if (not step.is_checkable) or (step.is_checkable
                                                   and step.is_checked):
                        step.before()
                        if not step.do():
                            self._is_ng = True
                            self._ng_step = self._current_step
                        step.after()
                    else:
                        self.set_result(CELL_RESULT.NA.value)
                self._current_step += 1
        except Exception as e:
            logging.exception(e)
            self._is_ng = True
            self._ng_step = self._current_step
        if self._is_ng:
            self.notify_all(Event.NG)
            self.show_error(TEXT_TEST_NG)
        else:
            self.notify_all(Event.PASS)
            self.show_info(TEXT_TEST_PASS)
            self.reset()

    def reset(self):
        '''reset processor status'''
        self._ng_step = STEP_DEFAULT
        self._start_time = None
        self.processor_dev.stop()
        self.processor_meter1.stop()
        self.processor_meter2.stop()

    def get_step_list(self):
        return []

    def get_checkable_list(self):
        return [step.is_checkable for step in self.get_step_list()]

    def set_checked(self, index: int, value: bool):
        self.get_step_list()[index].is_checked = value

    def get_item_cells(self):
        cells = []
        for i, step in enumerate(self.get_step_list()):
            cells.append(
                Cell(CELL_X.ITEM.value, i, text=step.item, bold=step.is_title))
        return cells

    def get_tip_cells(self):
        cells = []
        for i, step in enumerate(self.get_step_list()):
            cells.append(
                Cell(CELL_X.TIP.value, i, text=step.tip,
                     color=color.TEXT_GREY))
        return cells

    def get_test_result(self):
        return not self._is_ng

    def wait(self):
        while self._waiting_args == None:
            time.sleep(0.01)
        args = self._waiting_args
        self._waiting_args = None
        return args

    def resume(self, *args):
        self._waiting_args = args

    def clear(self):
        '''clear cell preview'''
        self.notify_all(
            Clear(CELL_X.ITEM.value + 1, self._ng_step,
                  x_end=CELL_X.TIP.value))

    def select(self):
        self.notify_all(Select(self._current_step))

    def ask_yes_no(self, message: str):
        self.notify_all(Confirm(message))
        args = self.wait()
        return len(args) > 0 and args[0] == True

    def show_info(self, message: str):
        self.notify_all(Confirm(message, type=CFM_TYPE.INFO))
        self.wait()

    def show_error(self, message: str):
        self.notify_all(Confirm(message, type=CFM_TYPE.ERROR))
        self.wait()

    def set_target(self, text: str, is_append=False):
        self.notify_all(
            Cell(CELL_X.TARGET.value,
                 self._current_step,
                 text=text,
                 color=color.TEXT_PRIMARY,
                 is_append=is_append))

    def set_test(self, text: str, is_append=False):
        self.notify_all(
            Cell(CELL_X.TEST.value,
                 self._current_step,
                 text=text,
                 color=color.TEXT_PRIMARY,
                 is_append=is_append))

    def set_time(self, text: str):
        self.notify_all(
            Cell(CELL_X.TIME.value,
                 self._current_step,
                 text=text,
                 color=color.TEXT_PRIMARY))

    def set_result(self, result: bool or str, is_append=False):
        if isinstance(result, bool):
            cell = Cell(
                CELL_X.RESULT.value,
                self._current_step,
                text=CELL_RESULT.PASS.value
                if result else CELL_RESULT.NG.value,
                color=color.TEXT_SUCCESS if result else color.TEXT_DANGER,
                is_append=is_append)
        else:
            cell = Cell(CELL_X.RESULT.value,
                        self._current_step,
                        text=result,
                        color=color.TEXT_PRIMARY,
                        is_append=is_append)
        self.notify_all(cell)

    # title
    @property
    def step_title_base(self):
        return StepTitle(u"基本信息")

    @property
    def step_title_other(self):
        return StepTitle(u"其他测试项确认")

    @property
    def step_title_init(self):
        return StepTitle(u"测试初始化")

    @property
    def step_title_sn(self):
        return StepTitle(u"设置系列号")

    @property
    def step_title_model(self):
        return StepTitle(u"设置model类型")

    @property
    def step_title_factory(self):
        return StepTitle(u"读取厂商信息")

    @property
    def step_title_sys_time(self):
        return StepTitle(u"设置系统时间")

    @property
    def step_title_ntc(self):
        return StepTitle(u"读取NTC温度")

    @property
    def step_title_vol_cali(self):
        return StepTitle(u"电压校正")

    @property
    def step_title_current_cali(self):
        return StepTitle(u"电流校准")

    @property
    def step_title_offline_cali(self):
        return StepTitle(u"离网功能验证")

    @property
    def step_title_work_test(self):
        return StepTitle(u"工作测试")

    @property
    def step_title_meter_li_bat_check(self):
        return StepTitle(u"电表和锂电池通信检查")

    @property
    def step_title_aging(self):
        return StepTitle(u"老化对拖设置")

    @property
    def step_title_over(self):
        return StepTitle(u"测试结束后提示")

    @property
    def step_title_summary(self):
        return StepTitle(u"总结")

    # record
    @property
    def step_record_start_time(self):
        return StepRecord(u"开始时间", timehandler.get_yyyy_mm_dd_hh_mm_ss, self)

    @property
    def step_record_operator(self):
        return StepRecord(u"操作员", lambda: self.input.operator, self)

    @property
    def step_record_time(self):
        return StepRecord(
            u"总耗时", lambda: timehandler.get_eclipse_hh_mm_ss(self._start_time),
            self)

    @property
    def step_record_result(self):
        return StepRecord(u"测试结果", self.get_test_result, self)

    # confirm
    @property
    def step_confirm_setting(self):
        return StepConfirm(u"检查序列号、Model设置", self)

    @property
    def step_confirm_pressure(self):
        return StepConfirm(u"耐压测试和接地阻抗测试", self,question=u"确认PV螺丝锁好,AC接地线插好")

    @property
    def step_confirm_trun_on(self):
        return StepConfirm(u"打开一体机", self, question=u"接入AC")


class StepNull(Step):
    pass


class StepTitle(Step):

    def __init__(self, title: str) -> None:
        super().__init__()
        self.item = title
        self.is_title = True


class StepTiming(Step):

    def __init__(self, processor: Processor) -> None:
        super().__init__()
        self._processor = processor
        self.is_checkable = True

    def before(self):
        self._start_time = time.time()
        self._processor.select()

    def after(self):
        self._processor.set_time(
            timehandler.get_eclipse_hh_mm_ss(self._start_time))


class StepConfirm(StepTiming):

    def __init__(self,
                 item: str,
                 processor: Processor,
                 question: str = None) -> None:
        super().__init__(processor)
        self.item = item
        self.question = question
        self.tip = u"操作员确认项"

    def do(self):
        if self._processor.ask_yes_no(
                self.question if self.question != None else self.item):
            result = True
        else:
            result = False
        self._processor.set_result(result)
        return result


class StepDelay(StepTiming):

    def __init__(self,
                 processor: Processor,
                 sec: int = 3) -> None:
        super().__init__(processor)
        self._sec = sec
        self.item = u'延迟{}秒'.format(self._sec)

    def do(self):
        result = True
        time.sleep(self._sec)
        self._processor.set_result(result)
        return result


class StepRecord(Step):

    def __init__(self, item: str, value: str or callable,
                 processor: Processor) -> None:
        super().__init__()
        self.is_do_even_ng = True
        self.item = item
        self._processor = processor
        self._value = value

    def before(self):
        self._processor.select()

    def do(self):
        if callable(self._value):
            value = self._value()
        else:
            value = self._value
        self._processor.set_result(value)
        return True
