import re
import os
import shutil


class Conf:
    def __init__(self, name, split=' '):
        self._name = name
        self._split = split
        self._text = None
        with open(name, 'r', encoding='utf-8') as f:
            self._text = f.read()

    def get(self, key):
        match = re.search(
            r'^\s*{}\s+{}\s+([^#\r\n]+)'.format(key, self._split), self._text, flags=re.M | re.I)
        if match:
            return match.group(1).rstrip()
        return None

    def get_all(self, key):
        return re.findall(r'^\s*{}\s+{}\s+([^#\r\n]+)'.format(key, self._split), self._text, flags=re.M | re.I)

    def set(self, key, value, count=1):
        def replace(matched):
            return '{}{}'.format(matched.group(1), value)

        pattern = r'(^\s*{}\s+{}\s+)[^#\r\n]+'.format(key, self._split)
        new_text, n = re.subn(pattern, replace, self._text,
                              flags=re.M | re.I, count=count)
        if n:
            self._text = new_text

    def comment(self, key, count=1):
        def replace(matched):
            return '#{}'.format(matched.group())

        pattern = r'^\s*{}\s+{}\s+[^#\r\n]+'.format(key, self._split)
        new_text, n = re.subn(pattern, replace, self._text,
                              flags=re.M | re.I, count=count)
        if n:
            self._text = new_text

    def uncomment(self, key):
        def replace(matched):
            return matched.group().replace('#', '')

        pattern = r'^\s*#\s*{}\s+{}\s+[^#\r\n]+'.format(key, self._split)
        new_text, n = re.subn(pattern, replace, self._text, flags=re.M | re.I)
        if n:
            self._text = new_text

    def save(self):
        tmp_file = '{}.tmp'.format(self._name)
        with open(tmp_file, 'w', encoding='utf-8') as f:
            f.write(self._text)
        if os.path.exists(self._name):
            os.remove(self._name)
        shutil.move(tmp_file, self._name)


if __name__ == '__main__':
    pass
    # conf = Conf('appweb.conf')
    # print('[', conf.get('listen'), ']', sep='')
    # conf.set('listen', 7000)
    # print('[', conf.get('listen'), ']', sep='')
    # conf.comment('listen')
    # print('[', conf.get('#listen'), ']', sep='')
    # conf.uncomment('listen')
    # print('[', conf.get('listen'), ']', sep='')
    # conf.save()

    # conf = Conf('auth.conf')
    # print('[', conf.get_all('User'), ']', sep='')
