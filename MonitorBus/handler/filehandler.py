import os

def read(name):
    try:
        with open(name, 'r', encoding='utf-8') as f:
            return f.read()
    except:
        pass
    return None


def save(info:str, name):
    try:
        with open(name, 'w', encoding='utf-8') as f:
            file_no = f.fileno()
            f.write(info)
            os.fsync(file_no)
        return True
    except:
        pass
    return False

def add(info:str, name):
    try:
        with open(name, 'a+', encoding='utf-8') as f:
            file_no = f.fileno()
            f.write(info)
            os.fsync(file_no)
        return True
    except:
        pass
    return False

def is_not_empty(name):
    return os.path.exists(name) and os.path.getsize(name)!=0