import logging
import time
from processor import aateprocessor as ap
from bean.cell import CELL_RESULT
from handler import timehandler, confighandlerate as cfg
from processor import threephaseprocessor as tps
from util import trans

TARGET_ADDR = 1


class Processor(ap.Processor):

    def __init__(self) -> None:
        super().__init__()

    def get_step_list(self):
        if not self.step_list:
            self.step_list = [
                self.step_title_base,
                self.step_record_start_time,
                self.step_record_operator,
                self.step_confirm_setting,
                self.step_title_other,
                self.step_confirm_pressure,
                self.step_title_init,
                self.step_confirm_trun_on,
                StepMeterCommu(self),
                StepDeviceCommu(self),
                self.step_title_sn,
                StepSetOff(self),
                StepSetSn(self),
                StepCheckSn(self),
                self.step_title_model,
                StepSetModel(self),
                StepCheckModel(self),
                StepSetPvFactory(self),
                StepSetBat(self),
                StepSetBatCurrent(self),
                StepSetAgingModeOff(self),
                self.step_title_factory,
                StepCheckFacory(self),
                StepCheckFwVer(self),
                self.step_title_sys_time,
                StepSetSysTime(self),
                StepCheckSysTime(self),
                self.step_title_ntc,
                StepCheckTempInv(self),
                StepCheckTempBuckBoost(self),
                StepCheckMeterCommu(self),
                # voltage calibration
                self.step_title_vol_cali,
                StepSetOff(self),
                StepCheckWorkMode(self),
                StepSetMetertVolRange(self),
                self.step_confirm_load_off_bat_pv_on,
                StepCheckBatVol(self),
                StepCaliBatVol(self),
                StepCheckBatVolAfterCali(self),
                StepCheckPV1Vol(self),
                StepCaliPV1Vol(self),
                StepCheckPV1VolAfterCali(self),
                StepCheckPV2Vol(self),
                StepCaliPV2Vol(self),
                StepCheckPV2VolAfterCali(self),
                StepCheckBusVol(self),
                StepCaliBusVol(self),
                StepCheckBusVolAfterCali(self),
                StepCheckAcRVol(self),
                StepCaliAcRVol(self),
                StepCheckAcRVolAfterCali(self),
                StepCheckAcSVol(self),
                StepCaliAcSVol(self),
                StepCheckAcSVolAfterCali(self),
                StepCheckAcTVol(self),
                StepCaliAcTVol(self),
                StepCheckAcTVolAfterCali(self),
                # current calibration
                self.step_title_current_cali,
                StepSetOff(self),
                StepCheckWorkMode(self),
                StepSetMetertVolCurrRange(self),
                self.step_confirm_bat_load_off_ac_pv_on,
                StepCheckMeterVolForPVCurrCali(self),
                StepSetExportLimit(self),
                StepSetActivePowerPercent(self),
                StepSetOn(self),
                StepCheckPV1Curr(self),
                StepCaliPV1Curr(self),
                StepCheckPV1CurrAfterCali(self),
                StepCheckPV2Curr(self),
                StepCaliPV2Curr(self),
                StepCheckPV2CurrAfterCali(self),
                StepSetOff(self),
                StepCheckWorkMode(self),
                self.step_confirm_pv_off_ac_bat_load_on,
                StepCheckMeterVolForBatCali(self),
                StepSetAcChargeEn(self),
                StepSetChgDchgTime(self),
                StepSetBatChargePower30(self),
                StepSetOn(self),
                StepCheckBatChargeCurr30(self),
                StepCaliBatChargeCurr30(self),
                StepCheckBatChargeCurr30AfterCali(self),
                StepSetInvChargePower30(self),
                StepCheckInvChargePower30(self),
                StepCaliInvChargePower30(self),
                StepCheckInvChargePower30AfterCaliR(self),
                StepCheckInvChargePower30AfterCaliS(self),
                StepCheckInvChargePower30AfterCaliT(self),
                StepSetBatChargePower70(self),
                StepCheckBatChargeCurr70(self),
                StepCaliBatChargeCurr70(self),
                StepCheckBatChargeCurr70AfterCali(self),
                StepSetInvChargePower70(self),
                StepCheckInvChargePower70(self),
                StepCaliInvChargePower70(self),
                StepCheckInvChargePower70AfterCaliR(self),
                StepCheckInvChargePower70AfterCaliS(self),
                StepCheckInvChargePower70AfterCaliT(self),
                StepSetInvDischarge(self),
                self.step_confirm_dc_load_off,
                StepSetBatDischargePower30(self),
                StepCheckBatDischargeCurr30(self),
                StepCaliBatDischargeCurr30(self),
                StepCheckBatDischargeCurr30AfterCali(self),
                StepSetInvDischargePower30(self),
                StepCheckInvDischargePower30(self),
                StepCaliInvDischargePower30(self),
                StepCheckInvDischargePower30AfterCaliR(self),
                StepCheckInvDischargePower30AfterCaliS(self),
                StepCheckInvDischargePower30AfterCaliT(self),
                StepSetBatDischargePower70(self),
                StepCheckBatDischargeCurr70(self),
                StepCaliBatDischargeCurr70(self),
                StepCheckBatDischargeCurr70AfterCali(self),
                StepSetInvDischargePower70(self),
                StepCheckInvDischargePower70(self),
                StepCaliInvDischargePower70(self),
                StepCheckInvDischargePower70AfterCaliR(self),
                StepCheckInvDischargePower70AfterCaliS(self),
                StepCheckInvDischargePower70AfterCaliT(self),
                StepSetOff(self),
                # offline calibration
                self.step_title_offline_cali,
                StepSetOff(self),
                self.step_confirm_pv_ac_off_bat_load_on,
                StepCheckMeterVolForOfflineInputAc(self),
                self.step_confirm_meter2_sw_to_eps,
                StepCheckMeterVolForOfflineInput(self),
                StepSetOn(self),
                self.step_delay_before_offline_mode,
                StepCheckMeterVolForOfflineOutput(self),
                StepCheckMeterFreqForOfflineOutput(self),
                self.step_confirm_r_load_on,
                StepCheckOfflineOpPowerR(self),
                StepCheckOfflineOpPowerS(self),
                StepCheckOfflineOpPowerT(self),
                self.step_confirm_r_load_off,
                StepCheckRLoadOff(self),
                # meter and li bat commu check
                self.step_title_meter_li_bat_check,
                StepSetOff(self),
                StepSetLiBatMode(self),
                StepCheckBatVolSoc(self),
                StepCheckLiBat(self),
                StepClearEnergy(self),
                self.step_title_aging,
                StepSetAgingMode(self),
                StepSetAcidMode(self),
                self.step_title_over,
                self.step_confirm_dc_load_bat_off_sw_to_ac,
                self.step_title_summary,
                self.step_record_time,
                self.step_record_result
            ]
        return self.step_list

    @property
    def step_confirm_bat_on(self):
        return ap.StepConfirm(u"开启BAT Source", self)

    @property
    def step_confirm_pv_on(self):
        return ap.StepConfirm(u"PV侧source设置500V", self, question=u"接入PV")

    @property
    def step_confirm_load_off_bat_pv_on(self):
        return ap.StepConfirm(u"关闭DC load,开启BAT Soucre,PV", self)

    @property
    def step_confirm_bat_load_off_ac_pv_on(self):
        return ap.StepConfirm(u"关闭BAT,DC LOAD,开启AC,PV", self)

    @property
    def step_confirm_pv_off_ac_bat_load_on(self):
        return ap.StepConfirm(u"关闭PV开启AC,BAT和DC Load", self)

    @property
    def step_confirm_meter2_sw_to_eps(self):
        return ap.StepConfirm(u"将功率计2开关拨至EPS", self)

    @property
    def step_confirm_pv_ac_off_bat_load_on(self):
        return ap.StepConfirm(u"关闭PV、AC电源,开启BAT和DC Load", self)

    @property
    def step_confirm_r_load_on(self):
        return ap.StepConfirm(u"投入电阻负载(每相投入1500W)", self)

    @property
    def step_confirm_r_load_off(self):
        return ap.StepConfirm(u"关断电阻负载", self)

    @property
    def step_confirm_pv_on(self):
        return ap.StepConfirm(u"开启PV", self)

    @property
    def step_confirm_dc_load_off(self):
        return ap.StepConfirm(u"关闭DC load", self)

    @property
    def step_confirm_dc_load_bat_off_sw_to_ac(self):
        return ap.StepConfirm(u"关闭DC Load,关闭电池,将功率计开关拨至AC侧", self)

    @property
    def step_delay_before_offline_mode(self):
        return ap.StepDelay(self, cfg.get_std_delay_s_before_offline_mode())


class StepMeterCommu(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"开始功率计、设备通讯检测(PA300)"

    def do(self):
        result = False
        self._processor.set_target(
            self._processor.processor_meter1.handler.port)
        self._processor.set_target(
            self._processor.processor_meter2.handler.port, is_append=True)
        try:
            self._processor.processor_meter1.start(is_thread=False)
            if self._processor.processor_meter1.get_vol_range() != None:
                result = True
            self._processor.set_result(result)
            if result:
                result = False
                self._processor.processor_meter2.start(is_thread=False)
                if self._processor.processor_meter2.get_vol_range() != None:
                    result = True
                self._processor.set_result(result, is_append=True)
        except Exception as e:
            self._processor.set_result(result, is_append=True)
            logging.exception(e)
        if not result:
            self._processor.processor_meter1.stop()
            self._processor.processor_meter2.stop()
        return result


class StepDeviceCommu(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"储能一体机通讯检测"

    def do(self):
        result = False
        self._processor.set_target(self._processor.processor_dev.handler.port)
        try:
            self._processor.processor_dev.start(is_thread=False)
            sn = self._processor.processor_dev.get_sn()
            if sn != None:
                result = True
        except Exception as e:
            self._processor.processor_dev.stop()
            logging.exception(e)
        self._processor.set_result(result)
        return result


class StepSetAddress(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"设置一体机地址为1"

    def do(self):
        result = False
        self._processor.set_target(TARGET_ADDR)
        if self._processor.processor_dev.set_com_address(TARGET_ADDR):
            self._processor.processor_dev.protocol.slave_id = TARGET_ADDR
            result = True
        self._processor.set_result(result)
        return result


class StepSetOff(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"进入关机模式"

    def do(self):
        self._processor.set_target(0)
        result = self._processor.processor_dev.set_on_off(is_on=False)
        self._processor.set_result(result)
        return result


class StepSetOn(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"设置开机"

    def do(self):
        self._processor.set_target(1)
        result = self._processor.processor_dev.set_on_off(is_on=True)
        self._processor.set_result(result)
        return result


class StepSetSn(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"设置序列号"

    def do(self):
        self._processor.set_target(self._processor.input.sn)
        result = self._processor.processor_dev.set_sn(self._processor.input.sn)
        self._processor.set_result(result)
        return result


class StepCheckSn(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"读回序列号"

    def do(self):
        result = False
        self._processor.set_target(self._processor.input.sn)
        sn = self._processor.processor_dev.get_sn()
        if sn != None:
            self._processor.set_test(sn)
            if sn == self._processor.input.sn:
                result = True
        self._processor.set_result(result)
        return result


class StepSetModel(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"设置model"

    def do(self):
        result = False
        self._processor.set_target(hex(self._processor.input.model))
        if self._processor.processor_dev.set_module(
                self._processor.input.model):
            result = True
        self._processor.set_result(result)
        return result


class StepCheckModel(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"回读model验证"

    def do(self):
        result = False
        self._processor.set_target(hex(self._processor.input.model))
        module = self._processor.processor_dev.get_module()
        if module != None:
            self._processor.set_test(module)
            if module == hex(self._processor.input.model):
                result = True
        self._processor.set_result(result)
        return result


class StepSetPvFactory(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"设置PV模式为一拖二模式,设置产线模式"
        self._pv_mode = 1
        self._fac_mode = 1

    def do(self):
        pv_result = False
        fac_result = False
        self._processor.set_target(self._pv_mode)
        if self._processor.processor_dev.set_pv_mode(self._pv_mode):
            pv_result = True
        self._processor.set_target(self._fac_mode, is_append=True)
        if self._processor.processor_dev.set_factory_mode(self._fac_mode):
            fac_result = True
        self._processor.set_result(pv_result)
        self._processor.set_result(fac_result, is_append=True)
        return pv_result and fac_result


class StepSetBat(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"设置铅酸模式LV(11.5V)、CV(14.5V)和节数(32)"
        self._lv = 11.5
        self._cv = 14.5
        self._num = 32

    def do(self):
        self._processor.set_target(self._lv)
        result = self._processor.processor_dev.set_bat_lv_vol(self._lv)
        self._processor.set_result(result)
        if result:
            self._processor.set_target(self._cv, is_append=True)
            for i in range(3):
                result = self._processor.processor_dev.set_bat_cv_vol(self._cv)
                if result:
                    break
            self._processor.set_result(result, is_append=True)
            if result:
                self._processor.set_target(self._num, is_append=True)
                result = self._processor.processor_dev.set_bat_num(self._num)
                self._processor.set_result(result, is_append=True)
        return result


class StepSetBatCurrent(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"设置铅酸电池电流"
        self._target = cfg.get_std_acid_bat_current()

    def do(self):
        self._processor.set_target(self._target)
        result = self._processor.processor_dev.set_bat_current(self._target)
        self._processor.set_result(result)
        return result


class StepCheckFacory(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"读取厂商信息"

    def do(self):
        result = False
        module = self._processor.processor_dev.get_module_low()
        if module != None:
            fac = trans.get_bits(module, 12, 4)
            if fac == 0:
                fac = 'GivEnergy'
            else:
                pass
            self._processor.set_test(str(fac))
            result = True
        self._processor.set_result(result)
        return result


class StepCheckFwVer(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"读取软件版本(DPS&M3)"

    def do(self):
        result = False
        self._processor.set_target(self._processor.input.fw_ver)
        ver = self._processor.processor_dev.get_fw_version()
        if ver != None:
            self._processor.set_test(ver)
            if ver == self._processor.input.fw_ver:
                result = True
        self._processor.set_result(result)
        return result


class StepSetSysTime(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"设置一体机时间"

    def do(self):
        result = False
        self._processor.set_target(timehandler.get_yyyy_mm_dd_hh_mm_ss())
        if self._processor.processor_dev.set_sys_time(
                timehandler.get_yymmddhhmmss_tuple()):
            result = True
        self._processor.set_result(result)
        return result


class StepCheckSysTime(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self._delta = 30
        self.item = u"读回一体机时间"

    def do(self):
        result = False
        self._processor.set_target(u"允许误差为{}秒".format(self._delta))
        time_tuple = self._processor.processor_dev.get_sys_time()
        if time_tuple != None:
            date_time = timehandler.build_datatime(*time_tuple)
            self._processor.set_target(timehandler.get_yyyy_mm_dd_hh_mm_ss())
            self._processor.set_test(
                timehandler.get_yyyy_mm_dd_hh_mm_ss(date_time))
            if abs(timehandler.get_eclipse_s(date_time)) < self._delta:
                result = True
        self._processor.set_result(result)
        return result


class StepCheckTempInv(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self._min = cfg.get_std_inv_temp_min()
        self._max = cfg.get_std_inv_temp_max()
        self.item = u"Inverter Temperature"

    def do(self):
        result = False
        self._processor.set_target(u"{}~{}℃".format(self._min, self._max))
        temp = self._processor.processor_dev.get_temp_inv()
        if temp != None:
            self._processor.set_test(temp)
            if temp >= self._min and temp <= self._max:
                result = True
        self._processor.set_result(result)
        return result


class StepCheckTempBuckBoost(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self._min = cfg.get_std_buck_boost_temp_min()
        self._max = cfg.get_std_buck_boost_temp_max()
        self.item = u"Buck-Boost Temperature"

    def do(self):
        result = False
        self._processor.set_target(u"{}~{}℃".format(self._min, self._max))
        temp = self._processor.processor_dev.get_temp_buck_boost()
        if temp != None:
            self._processor.set_test(temp)
            if temp >= self._min and temp <= self._max:
                result = True
        self._processor.set_result(result)
        return result


class StepCheckWorkMode(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"读取返回的工作模式"
        self._mode = 0

    def do(self):
        result = False
        self._processor.set_target(self._mode)
        mode = self._processor.processor_dev.get_work_mode()
        if mode != None:
            self._processor.set_test(mode)
            if mode == self._mode:
                result = True
        self._processor.set_result(result)
        return result


class StepSetMetertVolRange(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"设置DC侧功率计1和AC侧功率计2电压量程"
        self._vol_1 = 600.0
        self._vol_2 = 300.0

    def do(self):
        self._processor.set_target(self._vol_1)
        result = self._processor.processor_meter1.set_vol_range(self._vol_1)
        self._processor.set_result(result)
        if result:
            self._processor.set_target(self._vol_2, is_append=True)
            result = self._processor.processor_meter2.set_vol_range(
                self._vol_2)
            self._processor.set_result(result, is_append=True)
        return result


class StepCheckBatVol(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"电池电压检测"
        self._min = cfg.get_std_bat_vol_min()
        self._max = cfg.get_std_bat_vol_max()
        self._duration = 5

    def do(self):
        result = False
        self._processor.set_target(u"{}~{}V".format(self._min, self._max))
        test_list = []
        time_s = time.time()
        while time.time() < time_s + self._duration:
            test = self._processor.processor_meter1.get_channel_3_vol()
            if test != None:
                self._processor.set_test(test, is_append=True)
                test_list.append(test)
        if len(test_list) != 0:
            test = 0
            for i in test_list:
                test += i
            test = test / len(test_list)
            self._processor.set_test(test, is_append=True)
            if test >= self._min and test <= self._max:
                self._processor.pre_target = round(test, 2)
                result = True
        self._processor.set_result(result)
        return result


class StepCaliBatVol(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"校正BAT电压"
        self._try = 3

    def do(self):
        result = False
        self._processor.set_target(u"{}V".format(self._processor.pre_target))
        for i in range(self._try):
            if self._processor.processor_dev.set_bat_vol_adj(
                    self._processor.pre_target):
                result = True
                break
        self._processor.set_result(result)
        return result


class StepCheckBatVolAfterCali(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"BAT电压校正后检测"
        self._try = 3
        self._percent = cfg.get_std_bat_vol_error()

    def do(self):
        result = False
        self._processor.set_target(u"(测试值-{})的绝对值/{}<{}%".format(
            self._processor.pre_target, self._processor.pre_target,
            self._percent * 100))
        for i in range(self._try):
            test = self._processor.processor_dev.get_bat_vol()
            if test != None:
                self._processor.set_test(test)
                if abs(self._processor.pre_target -
                       test) / self._processor.pre_target < self._percent:
                    result = True
                    break
        self._processor.set_result(result)
        return result


class StepCheckPV1Vol(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"PV1电压检测"
        self._min = cfg.get_std_pv_vol_min()
        self._max = cfg.get_std_pv_vol_max()
        self._duration = 5

    def do(self):
        result = False
        self._processor.set_target(u"{}~{}V".format(self._min, self._max))
        test_list = []
        time_s = time.time()
        while time.time() < time_s + self._duration:
            test = self._processor.processor_meter1.get_channel_1_vol()
            if test != None:
                self._processor.set_test(test, is_append=True)
                test_list.append(test)
        if len(test_list) != 0:
            test = 0
            for i in test_list:
                test += i
            test = test / len(test_list)
            self._processor.set_test(test, is_append=True)
            if test >= self._min and test <= self._max:
                self._processor.pre_target = round(test, 2)
                result = True
        self._processor.set_result(result)
        return result


class StepCaliPV1Vol(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"校正PV1电压"
        self._try = 3

    def do(self):
        result = False
        self._processor.set_target(u"{}V".format(self._processor.pre_target))
        for i in range(self._try):
            if self._processor.processor_dev.set_pv1_vol_adj(
                    self._processor.pre_target):
                result = True
                break
        self._processor.set_result(result)
        return result


class StepCheckPV1VolAfterCali(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"PV1电压校正后检测"
        self._try = 3
        self._percent = cfg.get_std_pv_vol_error()

    def do(self):
        result = False
        self._processor.set_target(u"(测试值-{})的绝对值/{}<{}%".format(
            self._processor.pre_target, self._processor.pre_target,
            self._percent * 100))
        for i in range(self._try):
            test = self._processor.processor_dev.get_pv1_vol()
            if test != None:
                self._processor.set_test(test)
                if abs(self._processor.pre_target -
                       test) / self._processor.pre_target < self._percent:
                    result = True
                    break
        self._processor.set_result(result)
        return result


class StepCheckPV2Vol(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"PV2电压检测"
        self._min = cfg.get_std_pv_vol_min()
        self._max = cfg.get_std_pv_vol_max()
        self._duration = 5

    def do(self):
        result = False
        self._processor.set_target(u"{}~{}V".format(self._min, self._max))
        test_list = []
        time_s = time.time()
        while time.time() < time_s + self._duration:
            test = self._processor.processor_meter1.get_channel_2_vol()
            if test != None:
                self._processor.set_test(test, is_append=True)
                test_list.append(test)
        if len(test_list) != 0:
            test = 0
            for i in test_list:
                test += i
            test = test / len(test_list)
            self._processor.set_test(test, is_append=True)
            if test >= self._min and test <= self._max:
                self._processor.pre_target = round(test, 2)
                result = True
        self._processor.set_result(result)
        return result


class StepCaliPV2Vol(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"校正PV2电压"
        self._try = 3

    def do(self):
        result = False
        self._processor.set_target(u"{}V".format(self._processor.pre_target))
        for i in range(self._try):
            if self._processor.processor_dev.set_pv2_vol_adj(
                    self._processor.pre_target):
                result = True
                break
        self._processor.set_result(result)
        return result


class StepCheckPV2VolAfterCali(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"PV2电压校正后检测"
        self._try = 3
        self._percent = cfg.get_std_pv_vol_error()

    def do(self):
        result = False
        self._processor.set_target(u"(测试值-{})的绝对值/{}<{}%".format(
            self._processor.pre_target, self._processor.pre_target,
            self._percent * 100))
        for i in range(self._try):
            test = self._processor.processor_dev.get_pv2_vol()
            if test != None:
                self._processor.set_test(test)
                if abs(self._processor.pre_target -
                       test) / self._processor.pre_target < self._percent:
                    result = True
                    break
        self._processor.set_result(result)
        return result


class StepCheckBusVol(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"BUS电压检测"
        self._min = cfg.get_std_bus_vol_min()
        self._max = cfg.get_std_bus_vol_max()
        self._duration = 5

    def do(self):
        result = False
        self._processor.set_target(u"{}~{}V".format(self._min, self._max))
        test_list = []
        time_s = time.time()
        while time.time() < time_s + self._duration:
            test = self._processor.processor_meter1.get_channel_1_vol()
            if test != None:
                self._processor.set_test(test, is_append=True)
                test_list.append(test)
        if len(test_list) != 0:
            test = 0
            for i in test_list:
                test += i
            test = test / len(test_list)
            self._processor.set_test(test, is_append=True)
            if test >= self._min and test <= self._max:
                self._processor.pre_target = round(test, 2)
                result = True
        self._processor.set_result(result)
        return result


class StepCaliBusVol(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"校正BUS(BUS_DC和BUS_INV)电压"
        self._try = 3

    def do(self):
        result = False
        self._processor.set_target(u"{}V".format(self._processor.pre_target))
        for i in range(self._try):
            if self._processor.processor_dev.set_bus_vol_adj(
                    self._processor.pre_target):
                result = True
                break
        self._processor.set_result(result)
        return result


class StepCheckBusVolAfterCali(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"BUS电压校正后检测(DC_BUS,INV_BUS)"
        self._try = 3
        self._percent = cfg.get_std_bus_vol_error()

    def do(self):
        result = False
        self._processor.set_target(u"(测试值-{})的绝对值/{}<{}%".format(
            self._processor.pre_target, self._processor.pre_target,
            self._percent * 100))
        for i in range(self._try):
            test = self._processor.processor_dev.get_dc_bus_vol()
            if test != None:
                if abs(self._processor.pre_target -
                       test) / self._processor.pre_target < self._percent:
                    result = True
                    self._processor.set_test(test)
                    break
        self._processor.set_result(result)
        if result:
            result = False
            for i in range(self._try):
                test = self._processor.processor_dev.get_inv_bus_vol()
                if test != None:
                    if abs(self._processor.pre_target -
                           test) / self._processor.pre_target < self._percent:
                        result = True
                        self._processor.set_test(test, is_append=True)
                        break
            self._processor.set_result(result, is_append=True)
        return result


class StepCheckAcRVol(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"Vac电压检测(市电电压) R"
        self._min = cfg.get_std_ac_vol_min()
        self._max = cfg.get_std_ac_vol_max()
        self._duration = 5

    def do(self):
        result = False
        self._processor.set_target(u"{}~{}V".format(self._min, self._max))
        test_list = []
        time_s = time.time()
        while time.time() < time_s + self._duration:
            test = self._processor.processor_meter2.get_channel_1_vol()
            if test != None:
                self._processor.set_test(test, is_append=True)
                test_list.append(test)
        if len(test_list) != 0:
            test = 0
            for i in test_list:
                test += i
            test = test / len(test_list)
            self._processor.set_test(test, is_append=True)
            if test >= self._min and test <= self._max:
                self._processor.pre_target = round(test, 2)
                result = True
        self._processor.set_result(result)
        return result


class StepCaliAcRVol(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"Vac电压校正(市电电压) R"
        self._try = 3

    def do(self):
        result = False
        self._processor.set_target(u"{}V".format(self._processor.pre_target))
        for i in range(self._try):
            if self._processor.processor_dev.set_ac_r_vol_adj(
                    self._processor.pre_target):
                result = True
                break
        self._processor.set_result(result)
        return result


class StepCheckAcRVolAfterCali(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"市电电压校正后检测 R"
        self._try = 3
        self._percent = cfg.get_std_ac_vol_error()

    def do(self):
        result = False
        pre_target = round(self._processor.pre_target * 1.732, 2)
        self._processor.set_target(u"(测试值-{})的绝对值/{}<1%".format(
            pre_target, pre_target))
        for i in range(self._try):
            test = self._processor.processor_dev.get_ac_r_vol()
            if test != None:
                self._processor.set_test(test, is_append=True)
                if abs(pre_target - test) / pre_target < self._percent:
                    result = True
                    break
        self._processor.set_result(result)
        return result


class StepCheckAcSVol(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"Vac电压检测(市电电压) S"
        self._min = cfg.get_std_ac_vol_min()
        self._max = cfg.get_std_ac_vol_max()
        self._duration = 5

    def do(self):
        result = False
        self._processor.set_target(u"{}~{}V".format(self._min, self._max))
        test_list = []
        time_s = time.time()
        while time.time() < time_s + self._duration:
            test = self._processor.processor_meter2.get_channel_2_vol()
            if test != None:
                self._processor.set_test(test, is_append=True)
                test_list.append(test)
        if len(test_list) != 0:
            test = 0
            for i in test_list:
                test += i
            test = test / len(test_list)
            self._processor.set_test(test, is_append=True)
            if test >= self._min and test <= self._max:
                self._processor.pre_target = round(test, 2)
                result = True
        self._processor.set_result(result)
        return result


class StepCaliAcSVol(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"Vac电压校正(市电电压) S"
        self._try = 3

    def do(self):
        result = False
        self._processor.set_target(u"{}V".format(self._processor.pre_target))
        for i in range(self._try):
            if self._processor.processor_dev.set_ac_s_vol_adj(
                    self._processor.pre_target):
                result = True
                break
        self._processor.set_result(result)
        return result


class StepCheckAcSVolAfterCali(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"市电电压校正后检测 S"
        self._try = 3
        self._percent = cfg.get_std_ac_vol_error()

    def do(self):
        result = False
        pre_target = round(self._processor.pre_target * 1.732, 2)
        self._processor.set_target(u"(测试值-{})的绝对值/{}<1%".format(
            pre_target, pre_target))
        for i in range(self._try):
            test = self._processor.processor_dev.get_ac_s_vol()
            if test != None:
                self._processor.set_test(test, is_append=True)
                if abs(pre_target - test) / pre_target < self._percent:
                    result = True
                    break
        self._processor.set_result(result)
        return result


class StepCheckAcTVol(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"Vac电压检测(市电电压) T"
        self._min = cfg.get_std_ac_vol_min()
        self._max = cfg.get_std_ac_vol_max()
        self._duration = 5

    def do(self):
        result = False
        self._processor.set_target(u"{}~{}V".format(self._min, self._max))
        test_list = []
        time_s = time.time()
        while time.time() < time_s + self._duration:
            test = self._processor.processor_meter2.get_channel_3_vol()
            if test != None:
                self._processor.set_test(test, is_append=True)
                test_list.append(test)
        if len(test_list) != 0:
            test = 0
            for i in test_list:
                test += i
            test = test / len(test_list)
            self._processor.set_test(test, is_append=True)
            if test >= self._min and test <= self._max:
                self._processor.pre_target = round(test, 2)
                result = True
        self._processor.set_result(result)
        return result


class StepCaliAcTVol(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"Vac电压校正(市电电压) T"
        self._try = 3

    def do(self):
        result = False
        self._processor.set_target(u"{}V".format(self._processor.pre_target))
        for i in range(self._try):
            if self._processor.processor_dev.set_ac_t_vol_adj(
                    self._processor.pre_target):
                result = True
                break
        self._processor.set_result(result)
        return result


class StepCheckAcTVolAfterCali(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"市电电压校正后检测 T"
        self._try = 3
        self._percent = cfg.get_std_ac_vol_error()

    def do(self):
        result = False
        pre_target = round(self._processor.pre_target * 1.732, 2)
        self._processor.set_target(u"(测试值-{})的绝对值/{}<1%".format(
            pre_target, pre_target))
        for i in range(self._try):
            test = self._processor.processor_dev.get_ac_t_vol()
            if test != None:
                self._processor.set_test(test, is_append=True)
                if abs(pre_target - test) / pre_target < self._percent:
                    result = True
                    break
        self._processor.set_result(result)
        return result


class StepSetMetertVolCurrRange(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"设置功率计1为600V-自动,功率计2为600V-自动"
        self._vol_1 = 600.0
        self._curr_1 = 0.0
        self._vol_2 = 600.0
        self._curr_2 = 0.0

    def do(self):
        self._processor.set_target(self._vol_1)
        result = self._processor.processor_meter1.set_vol_range(self._vol_1)
        self._processor.set_result(result)
        if result:
            self._processor.set_target(self._curr_1, is_append=True)
            result = self._processor.processor_meter1.set_current_range(
                self._curr_1)
            self._processor.set_result(result, is_append=True)
            if result:
                self._processor.set_target(self._vol_2, is_append=True)
                result = self._processor.processor_meter2.set_vol_range(
                    self._vol_2)
                self._processor.set_result(result, is_append=True)
                if result:
                    self._processor.set_target(self._curr_2, is_append=True)
                    result = self._processor.processor_meter2.set_current_range(
                        self._curr_2)
                    self._processor.set_result(result, is_append=True)
        return result


class StepCheckMeterVolForPVCurrCali(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self._bat_v = 50.0
        self._pv_v = 450.0
        self._ac_v = 180.0
        self.item = u"检查功率计BAT电压<{}V,PV电压>{}V,AC各相电压>{}V".format(
            self._bat_v, self._pv_v, self._ac_v)

    def do(self):
        result = False
        self._processor.set_target(u"BAT电压<{}V,PV电压>{}V,AC各相电压>{}V".format(
            self._bat_v, self._pv_v, self._ac_v))
        test = self._processor.processor_meter1.get_channel_3_vol()
        if test != None:
            self._processor.set_test(test)
            if test < self._bat_v:
                result = True
            self._processor.set_result(result)
        if result:
            result = False
            test = self._processor.processor_meter1.get_channel_1_vol()
            if test != None:
                self._processor.set_test(test, is_append=True)
                if test > self._pv_v:
                    result = True
                self._processor.set_result(result)
        if result:
            result = False
            test = self._processor.processor_meter1.get_channel_2_vol()
            if test != None:
                self._processor.set_test(test, is_append=True)
                if test > self._pv_v:
                    result = True
                self._processor.set_result(result)
        if result:
            result = False
            test = self._processor.processor_meter2.get_channel_1_vol()
            if test != None:
                self._processor.set_test(test, is_append=True)
                if test > self._ac_v:
                    result = True
                self._processor.set_result(result)
        if result:
            result = False
            test = self._processor.processor_meter2.get_channel_2_vol()
            if test != None:
                self._processor.set_test(test, is_append=True)
                if test > self._ac_v:
                    result = True
                self._processor.set_result(result)
        if result:
            result = False
            test = self._processor.processor_meter2.get_channel_3_vol()
            if test != None:
                self._processor.set_test(test, is_append=True)
                if test > self._ac_v:
                    result = True
                self._processor.set_result(result)
        return result


class StepSetExportLimit(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"设置防逆流100%"
        self._try = 3
        self._target = 100.0

    def do(self):
        result = False
        self._processor.set_target(u"{}%".format(self._target))
        for i in range(self._try):
            if self._processor.processor_dev.set_export_limit(self._target):
                result = True
                break
        self._processor.set_result(result)
        return result


class StepSetActivePowerPercent(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"设置逆变70%功率工作"
        self._try = 3
        self._target = 70

    def do(self):
        result = False
        self._processor.set_target(u"{}%".format(self._target))
        for i in range(self._try):
            if self._processor.processor_dev.set_active_power_percent(
                    self._target):
                result = True
                break
        self._processor.set_result(result)
        return result


class StepCheckPV1Curr(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"PV1电流检测"
        self._min = cfg.get_std_pv_curr_min()
        self._max = cfg.get_std_pv_curr_max()
        self._timeout = cfg.get_std_pv_curr_timeout()
        self._duration = 5
        self._sample_point = 5
        self.tip = u"超时时间{}秒".format(self._timeout)

    def do(self):
        result = False
        self._processor.set_target(u"{}~{}A".format(self._min, self._max))
        test_list = []
        time_s = time.time()
        time_5s = time_s
        while time.time() < time_s + self._timeout:
            test = self._processor.processor_meter1.get_channel_1_current()
            if test != None and test >= self._min and test <= self._max:
                if time.time() >= time_5s + self._duration:
                    self._processor.set_test(test, is_append=True)
                    test_list.append(test)
                    if len(test_list) >= self._sample_point:
                        break
            else:
                self._processor.set_test('')
                test_list.clear()
                time_5s = time.time()

        if len(test_list) >= self._sample_point:
            test = 0
            for i in range(self._sample_point):
                test += test_list[i]
            test = test / self._sample_point
            self._processor.set_test(test, is_append=True)
            self._processor.pre_target = round(test, 2)
            result = True
        self._processor.set_result(result)
        return result


class StepCaliPV1Curr(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"PV1电流校准"
        self._try = 3

    def do(self):
        result = False
        self._processor.set_target(u"{}A".format(self._processor.pre_target))
        for i in range(self._try):
            if self._processor.processor_dev.set_pv1_curr_adj(
                    self._processor.pre_target):
                result = True
                break
        self._processor.set_result(result)
        return result


class StepCheckPV1CurrAfterCali(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"PV1电流校正后检测"
        self._try = 3
        self._error = cfg.get_std_pv_curr_error()

    def do(self):
        result = False
        self._processor.set_target(u"测试值-{}的绝对值<{}A".format(
            self._processor.pre_target, self._error))
        for i in range(self._try):
            test = self._processor.processor_dev.get_pv1_curr()
            if test != None:
                self._processor.set_test(test)
                if abs(self._processor.pre_target - test) < self._error:
                    result = True
                    break
        self._processor.set_result(result)
        return result


class StepCheckPV2Curr(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"PV2电流检测"
        self._min = cfg.get_std_pv_curr_min()
        self._max = cfg.get_std_pv_curr_max()
        self._timeout = cfg.get_std_pv_curr_timeout()
        self._duration = 5
        self._sample_point = 5
        self.tip = u"超时时间{}秒".format(self._timeout)

    def do(self):
        result = False
        self._processor.set_target(u"{}~{}A".format(self._min, self._max))
        test_list = []
        time_s = time.time()
        time_5s = time_s
        while time.time() < time_s + self._timeout:
            test = self._processor.processor_meter1.get_channel_2_current()
            if test != None and test >= self._min and test <= self._max:
                if time.time() >= time_5s + self._duration:
                    self._processor.set_test(test, is_append=True)
                    test_list.append(test)
                    if len(test_list) >= self._sample_point:
                        break
            else:
                self._processor.set_test('')
                test_list.clear()
                time_5s = time.time()

        if len(test_list) >= self._sample_point:
            test = 0
            for i in range(self._sample_point):
                test += test_list[i]
            test = test / self._sample_point
            self._processor.set_test(test, is_append=True)
            self._processor.pre_target = round(test, 2)
            result = True
        self._processor.set_result(result)
        return result


class StepCaliPV2Curr(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"PV2电流校准"
        self._try = 3

    def do(self):
        result = False
        self._processor.set_target(u"{}A".format(self._processor.pre_target))
        for i in range(self._try):
            if self._processor.processor_dev.set_pv2_curr_adj(
                    self._processor.pre_target):
                result = True
                break
        self._processor.set_result(result)
        return result


class StepCheckPV2CurrAfterCali(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"PV2电流校正后检测"
        self._try = 3
        self._error = cfg.get_std_pv_curr_error()

    def do(self):
        result = False
        self._processor.set_target(u"测试值-{}的绝对值<{}A".format(
            self._processor.pre_target, self._error))
        for i in range(self._try):
            test = self._processor.processor_dev.get_pv2_curr()
            if test != None:
                self._processor.set_test(test)
                if abs(self._processor.pre_target - test) < self._error:
                    result = True
                    break
        self._processor.set_result(result)
        return result


class StepCheckMeterVolForBatCali(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self._bat_v = 380.0
        self._pv_v = 50.0
        self._ac_v = 180.0
        self.item = u"检查功率计PV电压<{}V,BAT电压>{}V,AC各相电压>{}V".format(
            self._pv_v, self._bat_v, self._ac_v)

    def do(self):
        result = False
        self._processor.set_target(u"PV电压<{}V,BAT电压>{}V,AC各相电压>{}V".format(
            self._pv_v, self._bat_v, self._ac_v))
        test = self._processor.processor_meter1.get_channel_1_vol()
        if test != None:
            self._processor.set_test(test, is_append=True)
            if test < self._pv_v:
                result = True
        self._processor.set_result(result, is_append=True)
        if result:
            result = False
            test = self._processor.processor_meter1.get_channel_2_vol()
            if test != None:
                self._processor.set_test(test, is_append=True)
                if test < self._pv_v:
                    result = True
            self._processor.set_result(result, is_append=True)
        if result:
            result = False
            test = self._processor.processor_meter1.get_channel_3_vol()
            if test != None:
                self._processor.set_test(test, is_append=True)
                if test > self._bat_v:
                    result = True
            self._processor.set_result(result, is_append=True)
        if result:
            result = False
            test = self._processor.processor_meter2.get_channel_1_vol()
            if test != None:
                self._processor.set_test(test, is_append=True)
                if test > self._ac_v:
                    result = True
            self._processor.set_result(result, is_append=True)
        if result:
            result = False
            test = self._processor.processor_meter2.get_channel_2_vol()
            if test != None:
                self._processor.set_test(test, is_append=True)
                if test > self._ac_v:
                    result = True
            self._processor.set_result(result, is_append=True)
        if result:
            result = False
            test = self._processor.processor_meter2.get_channel_3_vol()
            if test != None:
                self._processor.set_test(test, is_append=True)
                if test > self._ac_v:
                    result = True
            self._processor.set_result(result, is_append=True)
        return result


class StepSetAcChargeEn(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self._target = 1
        self.item = u"开启AC充电使能"

    def do(self):
        self._processor.set_target(self._target)
        result = self._processor.processor_dev.set_ac_charge_en(True)
        self._processor.set_result(result)
        return result


class StepSetChgDchgTime(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self._start_hour = 0
        self._start_min = 0
        self._end_hour = 23
        self._end_min = 59
        self.item = u"设置{:>02d}:{:>02d}~{:>02d}:{:>02d}充电,{:>02d}:{:>02d}~{:>02d}:{:>02d}放电".format(
            self._start_hour, self._start_min, self._end_hour, self._end_min,
            self._start_hour, self._start_min, self._end_hour, self._end_min)

    def do(self):
        self._processor.set_target('{},{}'.format(self._start_hour,
                                                  self._start_min),
                                   is_append=True)
        result = self._processor.processor_dev.set_chg_start_time(
            self._start_hour, self._start_min)
        self._processor.set_result(result, is_append=True)
        if result:
            self._processor.set_target('{},{}'.format(self._end_hour,
                                                      self._end_min),
                                       is_append=True)
            result = self._processor.processor_dev.set_chg_end_time(
                self._end_hour, self._end_min)
            self._processor.set_result(result, is_append=True)
            if result:
                self._processor.set_target('{},{}'.format(
                    self._start_hour, self._start_min),
                                           is_append=True)
                result = self._processor.processor_dev.set_dchg_start_time(
                    self._start_hour, self._start_min)
                self._processor.set_result(result, is_append=True)
                if result:
                    self._processor.set_target('{},{}'.format(
                        self._end_hour, self._end_min),
                                               is_append=True)
                    result = self._processor.processor_dev.set_dchg_end_time(
                        self._end_hour, self._end_min)
                    self._processor.set_result(result, is_append=True)
        return result


class StepSetInvDischarge(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self._target = 5
        self.item = u"打开电池放电,关闭电池充电,设置逆变功率{}%".format(self._target)

    def do(self):
        self._processor.set_target(self._target, is_append=True)
        result = self._processor.processor_dev.set_active_power_percent(
            self._target)
        self._processor.set_result(result, is_append=True)
        if result:
            self._processor.set_target(0x01)
            result = self._processor.processor_dev.set_discharge_en(True)
            self._processor.set_result(result)
            if result:
                self._processor.set_target(0x00, is_append=True)
                result = self._processor.processor_dev.set_charge_en(False)
                self._processor.set_result(result, is_append=True)
        return result


class StepSetBatDischargePower30(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"设置电池放电电功率为30%"
        self._discharge_rate = 30
        self._auto_proof = 0x06

    def do(self):
        self._processor.set_target(self._auto_proof)
        result = self._processor.processor_dev.set_auto_proof(self._auto_proof)
        self._processor.set_result(result)
        if result:
            self._processor.set_target(self._discharge_rate, is_append=True)
            result = self._processor.processor_dev.set_discharge_power_rate(
                self._discharge_rate)
            self._processor.set_result(result, is_append=True)
        return result


class StepCheckBatDischargeCurr30(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"电池放电30%电流检测"
        self._min = cfg.get_std_bat_discharge_curr_30_min()
        self._max = cfg.get_std_bat_discharge_curr_30_max()
        self._timeout = cfg.get_std_bat_discharge_curr_30_timeout()
        self._duration = 5
        self._sample_point = 5
        self.tip = u"超时时间{}秒".format(self._timeout)

    def do(self):
        result = False
        self._processor.set_target(u"{}~{}A".format(self._min, self._max))
        test_list = []
        time_s = time.time()
        time_5s = time_s
        while time.time() < time_s + self._timeout:
            test = self._processor.processor_meter1.get_channel_3_current()
            if test != None and test >= self._min and test <= self._max:
                if time.time() >= time_5s + self._duration:
                    self._processor.set_test(test, is_append=True)
                    test_list.append(test)
                    if len(test_list) >= self._sample_point:
                        break
            else:
                self._processor.set_test('')
                test_list.clear()
                time_5s = time.time()

        if len(test_list) >= self._sample_point:
            test = 0
            for i in range(self._sample_point):
                test += test_list[i]
            test = test / self._sample_point
            self._processor.set_test(test, is_append=True)
            self._processor.pre_target = round(test, 2)
            result = True
        self._processor.set_result(result)
        return result


class StepCaliBatDischargeCurr30(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"电池放电30%电流校准"
        self._try = 3

    def do(self):
        result = False
        self._processor.set_target(u"{}A".format(self._processor.pre_target))
        for i in range(self._try):
            if self._processor.processor_dev.set_bat_curr_adj(
                    self._processor.pre_target):
                result = True
                break
        self._processor.set_result(result)
        return result


class StepCheckBatDischargeCurr30AfterCali(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"电池放电30%电流校正后校验"
        self._try = 3
        self._error = cfg.get_std_bat_discharge_curr_30_error()

    def do(self):
        result = False
        self._processor.set_target(u"测试值-{}的绝对值<{}A".format(
            self._processor.pre_target, self._error))
        for i in range(self._try):
            test = self._processor.processor_dev.get_bat_curr()
            if test != None:
                self._processor.set_test(test)
                if abs(self._processor.pre_target - test) < self._error:
                    result = True
                    break
        self._processor.set_result(result)
        return result


class StepSetInvDischargePower30(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"设置逆变放电30%校准点"
        self._auto_proof = 0x01

    def do(self):
        self._processor.set_target(self._auto_proof, is_append=True)
        result = self._processor.processor_dev.set_auto_proof(self._auto_proof)
        self._processor.set_result(result, is_append=True)
        return result


class StepCheckInvDischargePower30(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"逆变放电30%功率检测"
        self._min = cfg.get_std_inv_discharge_power_30_min()
        self._max = cfg.get_std_inv_discharge_power_30_max()
        self._timeout = cfg.get_std_inv_discharge_power_30_timeout()
        self._duration = 5
        self._sample_point = 5
        self.tip = u"超时时间{}秒".format(self._timeout)

    def do(self):
        result = False
        self._processor.set_target(u"{}~{}W".format(self._min, self._max))
        test_list = []
        time_s = time.time()
        time_5s = time_s
        while time.time() < time_s + self._timeout:
            test = self._processor.processor_meter2.get_channel_ttl_power()
            if test != None:
                test = abs(test)
                if test >= self._min and test <= self._max:
                    if time.time() >= time_5s + self._duration:
                        self._processor.set_test(test, is_append=True)
                        test_list.append(test)
                        if len(test_list) >= self._sample_point:
                            break
                        else:
                            continue
                    else:
                        continue
            self._processor.set_test('')
            test_list.clear()
            time_5s = time.time()

        if len(test_list) >= self._sample_point:
            test = 0
            for i in range(self._sample_point):
                test += test_list[i]
            test = test / self._sample_point
            self._processor.set_test(test, is_append=True)
            self._processor.pre_target = int(test)
            result = True
        self._processor.set_result(result)
        return result


class StepCaliInvDischargePower30(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"逆变放电30%功率校准"
        self._try = 3

    def do(self):
        result = False
        self._processor.set_target(u"{}W".format(self._processor.pre_target))
        for i in range(self._try):
            if self._processor.processor_dev.set_inv_charge_power(
                    self._processor.pre_target):
                result = True
                break
        self._processor.set_result(result)
        return result


class StepCheckInvDischargePower30AfterCaliR(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"逆变放电30%功率校正后校验 R"
        self._try = 3
        self._error = cfg.get_std_inv_discharge_power_30_error()

    def do(self):
        result = False
        self._processor.set_target(u"差值的绝对值<{}W".format(self._error))
        for i in range(self._try):
            target = self._processor.processor_meter2.get_channel_1_power()
            if target != None:
                target = abs(target)
                self._processor.set_target(target, is_append=True)
                test = self._processor.processor_dev.get_output_r_power()
                if test != None:
                    test = abs(test)
                    self._processor.set_test(test)
                    if abs(target - test) < self._error:
                        result = True
                        break
        self._processor.set_result(result)
        return result


class StepCheckInvDischargePower30AfterCaliS(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"逆变放电30%功率校正后校验 S"
        self._try = 3
        self._error = cfg.get_std_inv_discharge_power_30_error()

    def do(self):
        result = False
        self._processor.set_target(u"差值的绝对值<{}W".format(self._error))
        for i in range(self._try):
            target = self._processor.processor_meter2.get_channel_2_power()
            if target != None:
                target = abs(target)
                self._processor.set_target(target, is_append=True)
                test = self._processor.processor_dev.get_output_s_power()
                if test != None:
                    test = abs(test)
                    self._processor.set_test(test)
                    if abs(target - test) < self._error:
                        result = True
                        break
        self._processor.set_result(result)
        return result


class StepCheckInvDischargePower30AfterCaliT(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"逆变放电30%功率校正后校验 T"
        self._try = 3
        self._error = cfg.get_std_inv_discharge_power_30_error()

    def do(self):
        result = False
        self._processor.set_target(u"差值的绝对值<{}W".format(self._error))
        for i in range(self._try):
            target = self._processor.processor_meter2.get_channel_3_power()
            if target != None:
                target = abs(target)
                self._processor.set_target(target, is_append=True)
                test = self._processor.processor_dev.get_output_t_power()
                if test != None:
                    test = abs(test)
                    self._processor.set_test(test)
                    if abs(target - test) < self._error:
                        result = True
                        break
        self._processor.set_result(result)
        return result


class StepSetBatDischargePower70(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"设置电池放电电功率为70%"
        self._discharge_rate = 70
        self._auto_proof = 0x07

    def do(self):
        self._processor.set_target(self._auto_proof)
        result = self._processor.processor_dev.set_auto_proof(self._auto_proof)
        self._processor.set_result(result)
        if result:
            self._processor.set_target(self._discharge_rate, is_append=True)
            result = self._processor.processor_dev.set_discharge_power_rate(
                self._discharge_rate)
            self._processor.set_result(result, is_append=True)
        return result


class StepCheckBatDischargeCurr70(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"电池放电70%电流检测"
        self._min = cfg.get_std_bat_discharge_curr_70_min()
        self._max = cfg.get_std_bat_discharge_curr_70_max()
        self._timeout = cfg.get_std_bat_discharge_curr_70_timeout()
        self._duration = 5
        self._sample_point = 5
        self.tip = u"超时时间{}秒".format(self._timeout)

    def do(self):
        result = False
        self._processor.set_target(u"{}~{}A".format(self._min, self._max))
        test_list = []
        time_s = time.time()
        time_5s = time_s
        while time.time() < time_s + self._timeout:
            test = self._processor.processor_meter1.get_channel_3_current()
            if test != None and test >= self._min and test <= self._max:
                if time.time() >= time_5s + self._duration:
                    self._processor.set_test(test, is_append=True)
                    test_list.append(test)
                    if len(test_list) >= self._sample_point:
                        break
            else:
                self._processor.set_test('')
                test_list.clear()
                time_5s = time.time()

        if len(test_list) >= self._sample_point:
            test = 0
            for i in range(self._sample_point):
                test += test_list[i]
            test = test / self._sample_point
            self._processor.set_test(test, is_append=True)
            self._processor.pre_target = round(test, 2)
            result = True
        self._processor.set_result(result)
        return result


class StepCaliBatDischargeCurr70(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"电池放电70%电流校准"
        self._try = 3

    def do(self):
        result = False
        self._processor.set_target(u"{}A".format(self._processor.pre_target))
        for i in range(self._try):
            if self._processor.processor_dev.set_bat_curr_adj(
                    self._processor.pre_target):
                result = True
                break
        self._processor.set_result(result)
        return result


class StepCheckBatDischargeCurr70AfterCali(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"电池放电70%电流校正后校验"
        self._try = 3
        self._error = cfg.get_std_bat_discharge_curr_70_error()

    def do(self):
        result = False
        self._processor.set_target(u"测试值-{}的绝对值<{}A".format(
            self._processor.pre_target, self._error))
        for i in range(self._try):
            test = self._processor.processor_dev.get_bat_curr()
            if test != None:
                self._processor.set_test(test)
                if abs(self._processor.pre_target - test) < self._error:
                    result = True
                    break
        self._processor.set_result(result)
        return result


class StepSetInvDischargePower70(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"设置逆变放电70%校准点"
        self._auto_proof = 0x02

    def do(self):
        self._processor.set_target(self._auto_proof, is_append=True)
        result = self._processor.processor_dev.set_auto_proof(self._auto_proof)
        self._processor.set_result(result, is_append=True)
        return result


class StepCheckInvDischargePower70(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"逆变放电70%功率检测"
        self._min = cfg.get_std_inv_discharge_power_70_min()
        self._max = cfg.get_std_inv_discharge_power_70_max()
        self._timeout = cfg.get_std_inv_discharge_power_70_timeout()
        self._duration = 5
        self._sample_point = 5
        self.tip = u"超时时间{}秒".format(self._timeout)

    def do(self):
        result = False
        self._processor.set_target(u"{}~{}W".format(self._min, self._max))
        test_list = []
        time_s = time.time()
        time_5s = time_s
        while time.time() < time_s + self._timeout:
            test = self._processor.processor_meter2.get_channel_ttl_power()
            if test != None:
                test = abs(test)
                if test >= self._min and test <= self._max:
                    if time.time() >= time_5s + self._duration:
                        self._processor.set_test(test, is_append=True)
                        test_list.append(test)
                        if len(test_list) >= self._sample_point:
                            break
                        else:
                            continue
                    else:
                        continue
            self._processor.set_test('')
            test_list.clear()
            time_5s = time.time()

        if len(test_list) >= self._sample_point:
            test = 0
            for i in range(self._sample_point):
                test += test_list[i]
            test = test / self._sample_point
            self._processor.set_test(test, is_append=True)
            self._processor.pre_target = int(test)
            result = True
        self._processor.set_result(result)
        return result


class StepCaliInvDischargePower70(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"逆变放电70%功率校准"
        self._try = 3

    def do(self):
        result = False
        self._processor.set_target(u"{}W".format(self._processor.pre_target))
        for i in range(self._try):
            if self._processor.processor_dev.set_inv_charge_power(
                    self._processor.pre_target):
                result = True
                break
        self._processor.set_result(result)
        return result


class StepCheckInvDischargePower70AfterCaliR(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"逆变放电70%功率校正后校验 R"
        self._try = 3
        self._error = cfg.get_std_inv_discharge_power_70_error()

    def do(self):
        result = False
        self._processor.set_target(u"差值的绝对值<{}W".format(self._error))
        for i in range(self._try):
            target = self._processor.processor_meter2.get_channel_1_power()
            if target != None:
                target = abs(target)
                self._processor.set_target(target, is_append=True)
                test = self._processor.processor_dev.get_output_r_power()
                if test != None:
                    test = abs(test)
                    self._processor.set_test(test)
                    if abs(target - test) < self._error:
                        result = True
                        break
        self._processor.set_result(result)
        return result


class StepCheckInvDischargePower70AfterCaliS(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"逆变放电70%功率校正后校验 S"
        self._try = 3
        self._error = cfg.get_std_inv_discharge_power_70_error()

    def do(self):
        result = False
        self._processor.set_target(u"差值的绝对值<{}W".format(self._error))
        for i in range(self._try):
            target = self._processor.processor_meter2.get_channel_2_power()
            if target != None:
                target = abs(target)
                self._processor.set_target(target, is_append=True)
                test = self._processor.processor_dev.get_output_s_power()
                if test != None:
                    test = abs(test)
                    self._processor.set_test(test)
                    if abs(target - test) < self._error:
                        result = True
                        break
        self._processor.set_result(result)
        return result


class StepCheckInvDischargePower70AfterCaliT(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"逆变放电70%功率校正后校验 T"
        self._try = 3
        self._error = cfg.get_std_inv_discharge_power_70_error()

    def do(self):
        result = False
        self._processor.set_target(u"差值的绝对值<{}W".format(self._error))
        for i in range(self._try):
            target = self._processor.processor_meter2.get_channel_3_power()
            if target != None:
                target = abs(target)
                self._processor.set_target(target, is_append=True)
                test = self._processor.processor_dev.get_output_t_power()
                if test != None:
                    test = abs(test)
                    self._processor.set_test(test)
                    if abs(target - test) < self._error:
                        result = True
                        break
        self._processor.set_result(result)
        return result


class StepSetBatChargePower30(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"设置电池充电功率为30%"
        self._charge_rate = 30
        self._auto_proof = 0x08

    def do(self):
        self._processor.set_target(0)
        result = self._processor.processor_dev.set_discharge_en(False)
        self._processor.set_result(result)
        if result:
            self._processor.set_target(self._charge_rate, is_append=True)
            result = self._processor.processor_dev.set_charge_power_rate(
                self._charge_rate)
            self._processor.set_result(result, is_append=True)
            if result:
                self._processor.set_target(1, is_append=True)
                result = self._processor.processor_dev.set_charge_en(True)
                self._processor.set_result(result, is_append=True)
                if result:
                    self._processor.set_target(self._auto_proof,
                                               is_append=True)
                    result = self._processor.processor_dev.set_auto_proof(
                        self._auto_proof)
                    self._processor.set_result(result, is_append=True)
        return result


class StepCheckBatChargeCurr30(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"电池充电30%电流检测"
        self._min = cfg.get_std_bat_charge_curr_30_min()
        self._max = cfg.get_std_bat_charge_curr_30_max()
        self._timeout = cfg.get_std_bat_charge_curr_30_timeout()
        self._duration = 5
        self._sample_point = 5
        self.tip = u"超时时间{}秒".format(self._timeout)

    def do(self):
        result = False
        self._processor.set_target(u"{}~{}A".format(self._min, self._max))
        test_list = []
        time_s = time.time()
        time_5s = time_s
        while time.time() < time_s + self._timeout:
            test = self._processor.processor_meter1.get_channel_3_current()
            if test != None and abs(test) >= self._min and abs(
                    test) <= self._max:
                test = abs(test)
                if time.time() >= time_5s + self._duration:
                    self._processor.set_test(test, is_append=True)
                    test_list.append(test)
                    if len(test_list) >= self._sample_point:
                        break
            else:
                self._processor.set_test('')
                test_list.clear()
                time_5s = time.time()

        if len(test_list) >= self._sample_point:
            test = 0
            for i in range(self._sample_point):
                test += test_list[i]
            test = test / self._sample_point
            self._processor.set_test(test, is_append=True)
            self._processor.pre_target = round(test, 2)
            result = True
        self._processor.set_result(result)
        return result


class StepCaliBatChargeCurr30(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"电池充电电30%电流校准"
        self._try = 3

    def do(self):
        result = False
        self._processor.set_target(u"{}A".format(self._processor.pre_target))
        for i in range(self._try):
            if self._processor.processor_dev.set_bat_curr_adj(
                    self._processor.pre_target):
                result = True
                break
        self._processor.set_result(result)
        return result


class StepCheckBatChargeCurr30AfterCali(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"电池充电30%电流校正后校验"
        self._try = 3
        self._error = cfg.get_std_bat_charge_curr_30_error()

    def do(self):
        result = False
        self._processor.set_target(u"测试值-{}的绝对值<{}A".format(
            self._processor.pre_target, self._error))
        for i in range(self._try):
            test = self._processor.processor_dev.get_bat_curr()
            if test != None:
                test = abs(test)
                self._processor.set_test(test)
                if abs(self._processor.pre_target - test) < self._error:
                    result = True
                    break
        self._processor.set_result(result)
        return result


class StepSetInvChargePower30(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"设置逆变充电30%校准点"
        self._auto_proof = 0x04

    def do(self):
        self._processor.set_target(self._auto_proof, is_append=True)
        result = self._processor.processor_dev.set_auto_proof(self._auto_proof)
        self._processor.set_result(result, is_append=True)
        return result


class StepCheckInvChargePower30(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"逆变充电30%功率检测"
        self._min = cfg.get_std_inv_charge_power_30_min()
        self._max = cfg.get_std_inv_charge_power_30_max()
        self._timeout = cfg.get_std_inv_charge_power_30_timeout()
        self._duration = 5
        self._sample_point = 5
        self.tip = u"超时时间{}秒".format(self._timeout)

    def do(self):
        result = False
        self._processor.set_target(u"{}~{}W".format(self._min, self._max))
        test_list = []
        time_s = time.time()
        time_5s = time_s
        while time.time() < time_s + self._timeout:
            test = self._processor.processor_meter2.get_channel_ttl_power()
            if test != None:
                test = abs(test)
                if test >= self._min and test <= self._max:
                    if time.time() >= time_5s + self._duration:
                        self._processor.set_test(test, is_append=True)
                        test_list.append(test)
                        if len(test_list) >= self._sample_point:
                            break
                        else:
                            continue
                    else:
                        continue
            self._processor.set_test('')
            test_list.clear()
            time_5s = time.time()

        if len(test_list) >= self._sample_point:
            test = 0
            for i in range(self._sample_point):
                test += test_list[i]
            test = test / self._sample_point
            self._processor.set_test(test, is_append=True)
            self._processor.pre_target = int(test)
            result = True
        self._processor.set_result(result)
        return result


class StepCaliInvChargePower30(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"逆变充电30%功率校准"
        self._try = 3

    def do(self):
        result = False
        self._processor.set_target(u"{}W".format(self._processor.pre_target))
        for i in range(self._try):
            if self._processor.processor_dev.set_inv_charge_power(
                    self._processor.pre_target):
                result = True
                break
        self._processor.set_result(result)
        return result


class StepCheckInvChargePower30AfterCaliR(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"逆变充电30%功率校正后校验 R"
        self._try = 3
        self._error = cfg.get_std_inv_charge_power_30_error()

    def do(self):
        result = False
        self._processor.set_target(u"差值的绝对值<{}W".format(self._error))
        for i in range(self._try):
            target = self._processor.processor_meter2.get_channel_1_power()
            if target != None:
                target = abs(target)
                self._processor.set_target(target, is_append=True)
                test = self._processor.processor_dev.get_output_r_power()
                if test != None:
                    test = abs(test)
                    self._processor.set_test(test)
                    if abs(target - test) < self._error:
                        result = True
                        break
        self._processor.set_result(result)
        return result


class StepCheckInvChargePower30AfterCaliS(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"逆变充电30%功率校正后校验 S"
        self._try = 3
        self._error = cfg.get_std_inv_charge_power_30_error()

    def do(self):
        result = False
        self._processor.set_target(u"差值的绝对值<{}W".format(self._error))
        for i in range(self._try):
            target = self._processor.processor_meter2.get_channel_2_power()
            if target != None:
                target = abs(target)
                self._processor.set_target(target, is_append=True)
                test = self._processor.processor_dev.get_output_s_power()
                if test != None:
                    test = abs(test)
                    self._processor.set_test(test)
                    if abs(target - test) < self._error:
                        result = True
                        break
        self._processor.set_result(result)
        return result


class StepCheckInvChargePower30AfterCaliT(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"逆变充电30%功率校正后校验 T"
        self._try = 3
        self._error = cfg.get_std_inv_charge_power_30_error()

    def do(self):
        result = False
        self._processor.set_target(u"差值的绝对值<{}W".format(self._error))
        for i in range(self._try):
            target = self._processor.processor_meter2.get_channel_3_power()
            if target != None:
                target = abs(target)
                self._processor.set_target(target, is_append=True)
                test = self._processor.processor_dev.get_output_t_power()
                if test != None:
                    test = abs(test)
                    self._processor.set_test(test)
                    if abs(target - test) < self._error:
                        result = True
                        break
        self._processor.set_result(result)
        return result


class StepSetBatChargePower70(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"设置电池充电功率为70%"
        self._charge_rate = 70
        self._auto_proof = 0x09

    def do(self):
        self._processor.set_target(self._auto_proof, is_append=True)
        result = self._processor.processor_dev.set_auto_proof(self._auto_proof)
        self._processor.set_result(result, is_append=True)
        if result:
            self._processor.set_target(self._charge_rate, is_append=True)
            result = self._processor.processor_dev.set_charge_power_rate(
                self._charge_rate)
            self._processor.set_result(result, is_append=True)
        return result


class StepCheckBatChargeCurr70(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"电池充电70%电流检测"
        self._min = cfg.get_std_bat_charge_curr_70_min()
        self._max = cfg.get_std_bat_charge_curr_70_max()
        self._timeout = cfg.get_std_bat_charge_curr_70_timeout()
        self._duration = 5
        self._sample_point = 5
        self.tip = u"超时时间{}秒".format(self._timeout)

    def do(self):
        result = False
        self._processor.set_target(u"{}~{}A".format(self._min, self._max))
        test_list = []
        time_s = time.time()
        time_5s = time_s
        while time.time() < time_s + self._timeout:
            test = self._processor.processor_meter1.get_channel_3_current()
            if test != None and abs(test) >= self._min and abs(
                    test) <= self._max:
                test = abs(test)
                if time.time() >= time_5s + self._duration:
                    self._processor.set_test(test, is_append=True)
                    test_list.append(test)
                    if len(test_list) >= self._sample_point:
                        break
            else:
                self._processor.set_test('')
                test_list.clear()
                time_5s = time.time()

        if len(test_list) >= self._sample_point:
            test = 0
            for i in range(self._sample_point):
                test += test_list[i]
            test = test / self._sample_point
            self._processor.set_test(test, is_append=True)
            self._processor.pre_target = round(test, 2)
            result = True
        self._processor.set_result(result)
        return result


class StepCaliBatChargeCurr70(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"电池充电电70%电流校准"
        self._try = 3

    def do(self):
        result = False
        self._processor.set_target(u"{}A".format(self._processor.pre_target))
        for i in range(self._try):
            if self._processor.processor_dev.set_bat_curr_adj(
                    self._processor.pre_target):
                result = True
                break
        self._processor.set_result(result)
        return result


class StepCheckBatChargeCurr70AfterCali(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"电池充电70%电流校正后校验"
        self._try = 3
        self._error = cfg.get_std_bat_charge_curr_70_error()

    def do(self):
        result = False
        self._processor.set_target(u"测试值-{}的绝对值<{}A".format(
            self._processor.pre_target, self._error))
        for i in range(self._try):
            test = self._processor.processor_dev.get_bat_curr()
            if test != None:
                test = abs(test)
                self._processor.set_test(test)
                if abs(self._processor.pre_target - test) < self._error:
                    result = True
                    break
        self._processor.set_result(result)
        return result


class StepSetInvChargePower70(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"设置逆变充电70%校准点"
        self._auto_proof = 0x05

    def do(self):
        self._processor.set_target(self._auto_proof, is_append=True)
        result = self._processor.processor_dev.set_auto_proof(self._auto_proof)
        self._processor.set_result(result, is_append=True)
        return result


class StepCheckInvChargePower70(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"逆变充电70%功率检测"
        self._min = cfg.get_std_inv_charge_power_70_min()
        self._max = cfg.get_std_inv_charge_power_70_max()
        self._timeout = cfg.get_std_inv_charge_power_70_timeout()
        self._duration = 5
        self._sample_point = 5
        self.tip = u"超时时间{}秒".format(self._timeout)

    def do(self):
        result = False
        self._processor.set_target(u"{}~{}W".format(self._min, self._max))
        test_list = []
        time_s = time.time()
        time_5s = time_s
        while time.time() < time_s + self._timeout:
            test = self._processor.processor_meter2.get_channel_ttl_power()
            if test != None:
                test = abs(test)
                if test >= self._min and test <= self._max:
                    if time.time() >= time_5s + self._duration:
                        self._processor.set_test(test, is_append=True)
                        test_list.append(test)
                        if len(test_list) >= self._sample_point:
                            break
                        else:
                            continue
                    else:
                        continue
            self._processor.set_test('')
            test_list.clear()
            time_5s = time.time()

        if len(test_list) >= self._sample_point:
            test = 0
            for i in range(self._sample_point):
                test += test_list[i]
            test = test / self._sample_point
            self._processor.set_test(test, is_append=True)
            self._processor.pre_target = int(test)
            result = True
        self._processor.set_result(result)
        return result


class StepCaliInvChargePower70(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"逆变充电70%功率校准"
        self._try = 3

    def do(self):
        result = False
        self._processor.set_target(u"{}W".format(self._processor.pre_target))
        for i in range(self._try):
            if self._processor.processor_dev.set_inv_charge_power(
                    self._processor.pre_target):
                result = True
                break
        self._processor.set_result(result)
        return result


class StepCheckInvChargePower70AfterCaliR(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"逆变充电70%功率校正后校验 R"
        self._try = 3
        self._error = cfg.get_std_inv_charge_power_70_error()

    def do(self):
        result = False
        self._processor.set_target(u"差值的绝对值<{}W".format(self._error))
        for i in range(self._try):
            target = self._processor.processor_meter2.get_channel_1_power()
            if target != None:
                target = abs(target)
                self._processor.set_target(target, is_append=True)
                test = self._processor.processor_dev.get_output_r_power()
                if test != None:
                    test = abs(test)
                    self._processor.set_test(test)
                    if abs(target - test) < self._error:
                        result = True
                        break
        self._processor.set_result(result)
        return result


class StepCheckInvChargePower70AfterCaliS(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"逆变充电70%功率校正后校验 S"
        self._try = 3
        self._error = cfg.get_std_inv_charge_power_70_error()

    def do(self):
        result = False
        self._processor.set_target(u"差值的绝对值<{}W".format(self._error))
        for i in range(self._try):
            target = self._processor.processor_meter2.get_channel_2_power()
            if target != None:
                target = abs(target)
                self._processor.set_target(target, is_append=True)
                test = self._processor.processor_dev.get_output_s_power()
                if test != None:
                    test = abs(test)
                    self._processor.set_test(test)
                    if abs(target - test) < self._error:
                        result = True
                        break
        self._processor.set_result(result)
        return result


class StepCheckInvChargePower70AfterCaliT(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"逆变充电70%功率校正后校验 T"
        self._try = 3
        self._error = cfg.get_std_inv_charge_power_70_error()

    def do(self):
        result = False
        self._processor.set_target(u"差值的绝对值<{}W".format(self._error))
        for i in range(self._try):
            target = self._processor.processor_meter2.get_channel_3_power()
            if target != None:
                target = abs(target)
                self._processor.set_target(target, is_append=True)
                test = self._processor.processor_dev.get_output_t_power()
                if test != None:
                    test = abs(test)
                    self._processor.set_test(test)
                    if abs(target - test) < self._error:
                        result = True
                        break
        self._processor.set_result(result)
        return result


class StepCheckMeterVolForOfflineInput(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"检查功率计BAT电压>380V,PV电压<50V,离网各相电压<50V"
        self._bat_v = 380.0
        self._pv_v = 50.0
        self._eps_v = 50.0

    def do(self):
        result = False
        self._processor.set_target(u"BAT电压>{}V,PV电压<{}V,离网各相电压<{}V".format(
            self._pv_v, self._bat_v, self._eps_v))
        test = self._processor.processor_meter1.get_channel_3_vol()
        if test != None:
            self._processor.set_test(test, is_append=True)
            if test > self._bat_v:
                result = True
        self._processor.set_result(result, is_append=True)
        if result:
            result = False
            test = self._processor.processor_meter1.get_channel_1_vol()
            if test != None:
                self._processor.set_test(test, is_append=True)
                if test < self._pv_v:
                    result = True
            self._processor.set_result(result, is_append=True)
        if result:
            result = False
            test = self._processor.processor_meter1.get_channel_2_vol()
            if test != None:
                self._processor.set_test(test, is_append=True)
                if test < self._pv_v:
                    result = True
            self._processor.set_result(result, is_append=True)
        if result:
            result = False
            test = self._processor.processor_meter2.get_channel_1_vol()
            if test != None:
                self._processor.set_test(test, is_append=True)
                if test < self._eps_v:
                    result = True
            self._processor.set_result(result, is_append=True)
        if result:
            result = False
            test = self._processor.processor_meter2.get_channel_2_vol()
            if test != None:
                self._processor.set_test(test, is_append=True)
                if test < self._eps_v:
                    result = True
            self._processor.set_result(result, is_append=True)
        if result:
            result = False
            test = self._processor.processor_meter2.get_channel_3_vol()
            if test != None:
                self._processor.set_test(test, is_append=True)
                if test < self._eps_v:
                    result = True
            self._processor.set_result(result, is_append=True)
        return result


class StepCheckMeterVolForOfflineInputAc(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self._ac_v = 20.0
        self.item = u"检测功率计AC的电压<{}V".format(self._ac_v)

    def do(self):
        result = False
        self._processor.set_target(u"AC电压<{}V".format(self._ac_v))
        test = self._processor.processor_meter2.get_channel_1_vol()
        if test != None:
            self._processor.set_test(test, is_append=True)
            if test < self._ac_v:
                result = True
        self._processor.set_result(result, is_append=True)
        if result:
            result = False
            test = self._processor.processor_meter2.get_channel_2_vol()
            if test != None:
                self._processor.set_test(test, is_append=True)
                if test < self._ac_v:
                    result = True
            self._processor.set_result(result, is_append=True)
        if result:
            result = False
            test = self._processor.processor_meter2.get_channel_3_vol()
            if test != None:
                self._processor.set_test(test, is_append=True)
                if test < self._ac_v:
                    result = True
            self._processor.set_result(result, is_append=True)
        return result


class StepCheckMeterVolForOfflineOutput(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"检测离网口输出R、S、T三相电压"
        self._min = cfg.get_std_eps_vol_min()
        self._max = cfg.get_std_eps_vol_max()

    def do(self):
        result = False
        self._processor.set_target(u"{}V<=输出电压<={}V".format(
            self._min, self._max))
        time.sleep(1)
        test = self._processor.processor_dev.get_eps_r_vol()
        if test != None:
            self._processor.set_test(test, is_append=True)
            if test >= self._min and test <= self._max:
                result = True
        self._processor.set_result(result)
        if result:
            result = False
            test = self._processor.processor_dev.get_eps_s_vol()
            if test != None:
                self._processor.set_test(test, is_append=True)
                if test >= self._min and test <= self._max:
                    result = True
            self._processor.set_result(result)
        if result:
            result = False
            test = self._processor.processor_dev.get_eps_t_vol()
            if test != None:
                self._processor.set_test(test, is_append=True)
                if test >= self._min and test <= self._max:
                    result = True
            self._processor.set_result(result)
        return result


class StepCheckMeterFreqForOfflineOutput(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"检测离网口输出频率"
        self._min = cfg.get_std_eps_freq_min()
        self._max = cfg.get_std_eps_freq_max()

    def do(self):
        result = False
        self._processor.set_target(u"{}Hz<=输出频率<={}Hz".format(
            self._min, self._max))
        test = self._processor.processor_dev.get_eps_freq()
        if test != None:
            self._processor.set_test(test, is_append=True)
            if test >= self._min and test <= self._max:
                result = True
        self._processor.set_result(result)
        return result


class StepCheckOfflineOpPowerR(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"检测离网口输出功率 R"
        self._min = cfg.get_std_eps_power_min()
        self._max = cfg.get_std_eps_power_max()
        self._times = 5

    def do(self):
        result = False
        self._processor.set_target(u"{}W<=输出功率<={}W".format(
            self._min, self._max))
        for i in range(self._times):
            test = self._processor.processor_dev.get_eps_r_power()
            if test != None:
                self._processor.set_test(test, is_append=True)
                if test >= self._min and test <= self._max:
                    result = True
                else:
                    break
            else:
                break
        self._processor.set_result(result)
        if result:
            result = False
            for i in range(self._times):
                test = self._processor.processor_meter2.get_channel_1_power()
                if test != None:
                    self._processor.set_test(test, is_append=True)
                    if test >= self._min and test <= self._max:
                        result = True
                    else:
                        break
                else:
                    break
            self._processor.set_result(result)
        return result


class StepCheckOfflineOpPowerS(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"检测离网口输出功率 S"
        self._min = cfg.get_std_eps_power_min()
        self._max = cfg.get_std_eps_power_max()
        self._times = 5

    def do(self):
        result = False
        self._processor.set_target(u"{}W<=输出功率<={}W".format(
            self._min, self._max))
        for i in range(self._times):
            test = self._processor.processor_dev.get_eps_s_power()
            if test != None:
                self._processor.set_test(test, is_append=True)
                if test >= self._min and test <= self._max:
                    result = True
                else:
                    break
            else:
                break
        self._processor.set_result(result)
        if result:
            result = False
            for i in range(self._times):
                test = self._processor.processor_meter2.get_channel_2_power()
                if test != None:
                    self._processor.set_test(test, is_append=True)
                    if test >= self._min and test <= self._max:
                        result = True
                    else:
                        break
                else:
                    break
            self._processor.set_result(result)
        return result


class StepCheckOfflineOpPowerT(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"检测离网口输出功率 T"
        self._min = cfg.get_std_eps_power_min()
        self._max = cfg.get_std_eps_power_max()
        self._times = 5

    def do(self):
        result = False
        self._processor.set_target(u"{}W<=输出功率<={}W".format(
            self._min, self._max))
        for i in range(self._times):
            test = self._processor.processor_dev.get_eps_t_power()
            if test != None:
                self._processor.set_test(test, is_append=True)
                if test >= self._min and test <= self._max:
                    result = True
                else:
                    break
            else:
                break
        self._processor.set_result(result)
        if result:
            result = False
            for i in range(self._times):
                test = self._processor.processor_meter2.get_channel_3_power()
                if test != None:
                    self._processor.set_test(test, is_append=True)
                    if test >= self._min and test <= self._max:
                        result = True
                    else:
                        break
                else:
                    break
            self._processor.set_result(result)
        return result


class StepCheckRLoadOff(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"检测是否已关断电阻负载"
        self._max = 50.0

    def do(self):
        result = False
        self._processor.set_target(u"输出功率<{}W".format(self._max))
        test = self._processor.processor_meter2.get_channel_1_power()
        if test != None:
            self._processor.set_test(test, is_append=True)
            if test < self._max:
                result = True
        self._processor.set_result(result)
        if result:
            result = False
            test = self._processor.processor_meter2.get_channel_2_power()
            if test != None:
                self._processor.set_test(test, is_append=True)
                if test < self._max:
                    result = True
            self._processor.set_result(result)
        if result:
            result = False
            test = self._processor.processor_meter2.get_channel_3_power()
            if test != None:
                self._processor.set_test(test, is_append=True)
                if test < self._max:
                    result = True
            self._processor.set_result(result)

        return result


class StepCheckMeterCommu(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"检查电表是否报通讯故障"

    def do(self):
        result = False
        self._processor.set_target(0)
        test = self._processor.processor_dev.is_meter_commu_error()
        if test != None:
            self._processor.set_test(1 if test else 0)
            if not test:
                result = True
        self._processor.set_result(result)
        return result


class StepSetLiBatMode(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"设置锂电模式"
        self._target = 1

    def do(self):
        self._processor.set_target(self._target)
        result = self._processor.processor_dev.set_bat_type(self._target)
        self._processor.set_result(result)
        return result


class StepCheckLiBat(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"检测锂电池是否报错"

    def do(self):
        result = False
        self._processor.set_target(0)
        test = self._processor.processor_dev.is_li_bat_error()
        if test != None:
            self._processor.set_test(1 if test else 0)
            if not test:
                result = True
        self._processor.set_result(result)
        return result


class StepCheckBatVolSoc(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"检测电池电压和SOC是否合格"
        self._vol_min = cfg.get_std_li_bat_vol_min()
        self._vol_max = cfg.get_std_li_bat_vol_max()
        self._soc_min = cfg.get_std_li_bat_soc_min()
        self._soc_max = cfg.get_std_li_bat_soc_max()
        self._try = 3

    def do(self):
        self._processor.set_target('{}V<=电压<={}V,{}%<=SOC<={}%'.format(
            self._vol_min, self._vol_max, self._soc_min, self._soc_max))
        result = False
        for _ in range(self._try):
            test = self._processor.processor_dev.get_bat_vol()
            if test != None:
                self._processor.set_test(test)
                if test >= self._vol_min and test <= self._vol_max:
                    result = True
                    break
        self._processor.set_result(result)
        if result:
            result = False
            for _ in range(self._try):
                test = self._processor.processor_dev.get_bat_soc()
                if test != None:
                    self._processor.set_test(test, is_append=True)
                    if test >= self._soc_min and test <= self._soc_max:
                        result = True
                        break
            self._processor.set_result(result, is_append=True)
        return result


class StepClearEnergy(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"清除发电量"
        self._target = 1

    def do(self):
        self._processor.set_target(self._target)
        result = self._processor.processor_dev.clear_flash()
        self._processor.set_result(result)
        return result


class StepSetAgingMode(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"设置机器为老化对拖模式"
        self._target = 1

    def do(self):
        self._processor.set_target(self._target)
        result = self._processor.processor_dev.set_en_aging(True)
        self._processor.set_result(result)
        return result


class StepSetAgingModeOff(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"设置机器退出老化对拖模式"
        self._target = 0

    def do(self):
        self._processor.set_target(self._target)
        result = self._processor.processor_dev.set_en_aging(False)
        self._processor.set_result(result)
        return result


class StepSetAcidMode(ap.StepTiming):

    def __init__(self, processor: Processor) -> None:
        super().__init__(processor)
        self.item = u"设置铅酸模式"
        self._target = 0

    def do(self):
        self._processor.set_target(self._target)
        result = self._processor.processor_dev.set_bat_type(self._target)
        self._processor.set_result(result)
        return result
