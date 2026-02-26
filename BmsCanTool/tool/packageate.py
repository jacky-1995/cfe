import os
from tool.conf import Conf
from handler import timehandler
# modify build time
# SW_BUILT_TIME = "2022-07-21 14:05:09"
build_time = timehandler.get_yyyy_mm_dd_hh_mm_ss()
print('Set build time to',build_time,'...')
conf = Conf('handler/confighandlerate.py',split='=')
conf.set('SW_BUILT_TIME',repr(build_time))
conf.save()
# build exe
print('Begin to build exe...')
os.system('pyinstaller -w -i resource\icon.ico -F mainate.py -n MonitorBusATE')