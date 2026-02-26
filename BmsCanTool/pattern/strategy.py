class Step:

    def __init__(self) -> None:
        self.item = ''
        self.tip = ''
        self.is_title = False
        self.is_do_even_ng = False
        self.is_checkable = False
        self.is_checked = False

    def before(self):
        pass

    def do(self):
        return True

    def after(self):
        pass