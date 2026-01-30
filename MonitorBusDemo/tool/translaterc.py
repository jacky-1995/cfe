import os

def do_translate():
    cmd = 'pyside6-rcc app.qrc -o app_rc.py'
    print(cmd)
    os.system(cmd)


if __name__ == "__main__":
    do_translate()
