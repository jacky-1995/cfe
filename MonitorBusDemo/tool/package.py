import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tool.conf import Conf
from handler import timehandler
# modify build time
# SW_BUILT_TIME = "2022-07-21 14:05:09"
build_time = timehandler.get_yyyy_mm_dd_hh_mm_ss()
print('Set build time to',build_time,'...')
conf = Conf('handler/confighandler.py',split='=')
conf.set('SW_BUILT_TIME',repr(build_time))
conf.save()
# build exe
print('Begin to build exe...')
os.system('pyinstaller -w -i resource\icon.ico -F main.py -n MonitorBus-1.1.4')