import datetime
import time


def get_yyyy_mm_dd_hh_mm_ss(date_time: datetime.datetime = None):
    if date_time == None:
        date_time = datetime.datetime.now()
    return date_time.strftime("%Y-%m-%d %H:%M:%S")


def get_yyyymmddhhmmss():
    return datetime.datetime.now().strftime("%Y%m%d%H%M%S")


def get_yyyymmdd():
    return datetime.datetime.now().strftime("%Y%m%d")


def get_hhmmssfff():
    return datetime.datetime.now().strftime('%H:%M:%S.%f')[:-3]


def get_yymmddhhmmss_tuple():
    now = datetime.datetime.now()
    return (now.date().year - 2000, now.date().month, now.date().day,
            now.time().hour, now.time().minute, now.time().second)


def get_eclipse_s(start: float or datetime.datetime) -> int:
    if isinstance(start, datetime.datetime):
        return int((datetime.datetime.now() - start).total_seconds())
    else:
        return int(time.time() - start)


def get_eclipse_hh_mm_ss(start: float) -> str:
    m, s = divmod(int((time.time() - start)), 60)
    h, m = divmod(m, 60)
    return '{:>02d}:{:>02d}:{:>02d}'.format(h, m, s)


def build_datatime(y, month, d, h, m, s):
    return datetime.datetime(y, month, d, h, m, s)


if __name__ == "__main__":
    date_time = build_datatime(2022,12,22,14,20,20)
    print(get_eclipse_s(date_time))