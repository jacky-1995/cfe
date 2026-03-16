from controller import globalcontroller
from util import log
from handler import confighandler as cfg



cfg.init()
log.init(cfg)
globalcontroller.run()


















        