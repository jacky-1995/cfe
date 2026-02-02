from handler import init as cfg_init
from util import log_init, info
from controller import run


def main():
    cfg = cfg_init()
    log_init(cfg)
    info("MonitorBusTemplate starting")
    # run core controller
    run()
    # optionally launch GUI
    if cfg.get("use_gui"):
        try:
            from view.maingui import launch
            launch()
        except Exception as e:
            info(f"failed to launch GUI: {e}")


if __name__ == '__main__':
    main()
