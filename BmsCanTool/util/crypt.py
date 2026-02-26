import hashlib


def get_sha256(msg: str):
    hash = hashlib.sha256()
    hash.update(msg.encode(encoding='utf-8'))
    return hash.hexdigest()
