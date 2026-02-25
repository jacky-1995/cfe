import logging


def init(cfg):
    LOG_FORMAT = "%(asctime)s - %(levelname)s - %(message)s"
    DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
    args = {
        'level': eval('logging.{}'.format(cfg.get_log_level())),
        'format': LOG_FORMAT,
        'datefmt': DATE_FORMAT
    }
    if cfg.get_log_file() != cfg.LOG_FILE_STDOUT:
        args['filename'] = cfg.get_log_file()
    logging.basicConfig(**args)


if __name__ == "__main__":
    # Usage: After init() just import logging
    init()
    logging.debug("This is a debug log.")
    logging.info("This is a info log.")
    logging.warning("This is a warning log.")
    logging.error("This is a error log.")
    logging.critical("This is a critical log.")
