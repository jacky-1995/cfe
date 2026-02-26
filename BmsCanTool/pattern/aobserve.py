class Observable:

    def __init__(self) -> None:
        self._observer_list = []

    def register_observer(self, observer):
        self._observer_list.append(observer)

    def notify_all(self, *args):
        for o in self._observer_list:
            o.update_observer(*args)


class Observer:

    def update_observer(self,*args):
        pass