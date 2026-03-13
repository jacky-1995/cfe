import os
import os.path

UI_FILE_DIR = './view'
CMD_TRANSLATE = 'pyside6-uic'


def list_ui_file():
    list = []
    files = os.listdir(UI_FILE_DIR)
    for filename in files:
        if os.path.splitext(filename)[1] == '.ui':
            list.append(filename)
    return list


def get_py_name(ui_name):
    return os.path.splitext(ui_name)[0] + '.py'


def do_translate():
    list = list_ui_file()
    os.chdir(UI_FILE_DIR)
    for file in list:
        py_name = get_py_name(file)
        cmd = '{} -o Ui_{} {}'.format(CMD_TRANSLATE, py_name, file)
        print(cmd)
        os.system(cmd)


if __name__ == "__main__":
    do_translate()
