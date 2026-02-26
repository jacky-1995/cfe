import os
import re

DIR_UI_FILE = './view/'
DIR_LIST_PY_FILE = ['./processor/', './controller/','./handler/']
FILE_TMP_TRANSLATE_PY = './view/globalstrtmp.py'
FILE_DES_TS = 'zh_CN.ts'
FILE_UI_EXCLUDE = ['demodialog.ui']
FILE_PY_EXCLUDE = ['__init__.py']
CMD_TRANSLATE = 'pyside6-lupdate'
CMD_OPEN_LINGUIST = 'pyside6-linguist'


def list_ui_file():
    list = []
    files = os.listdir(DIR_UI_FILE)
    for name in files:
        if os.path.splitext(name)[1] == '.ui' and not name in FILE_UI_EXCLUDE:
            list.append(DIR_UI_FILE+name)
    return list


def list_py_file():
    list = []
    for dir in DIR_LIST_PY_FILE:
        files = os.listdir(dir)
        for name in files:
            if os.path.splitext(name)[1] == '.py' and not name in FILE_PY_EXCLUDE:
                list.append(dir+name)
    return list


def grep_translate_str(file_name):
    with open(file_name, 'r') as f:
        text = f.read()
        return re.findall(r'u(".*")', text, flags=re.M | re.I)


def create_tmp_translate_py():
    text = 'from PySide6.QtCore import QCoreApplication\n\n'
    for file in list_py_file():
        str_list = grep_translate_str(file)
        for info in str_list:
            text += 'QCoreApplication.translate("object",{}, None)\n'.format(
                info)
    with open(FILE_TMP_TRANSLATE_PY, 'w') as f:
        f.write(text)


def do_translate():
    create_tmp_translate_py()
    files = list_ui_file()
    files.append(FILE_TMP_TRANSLATE_PY)
    print(files)
    cmd = 'pyside6-lupdate {} -ts {}'.format(' '.join(files), FILE_DES_TS)
    print(cmd)
    os.system(cmd)
    # open linguist
    os.system(CMD_OPEN_LINGUIST + ' ' + FILE_DES_TS)


if __name__ == "__main__":
    do_translate()
