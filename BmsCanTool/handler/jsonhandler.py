import json
import os

def get_obj_from_json(name):
    try:
        with open(name, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        pass
    return None


def save_obj_to_json(obj, name):
    try:
        with open(name, 'w', encoding='utf-8') as f:
            file_no = f.fileno()
            json.dump(obj, f, indent=4)
            os.fsync(file_no)
        return True
    except:
        pass
    return False