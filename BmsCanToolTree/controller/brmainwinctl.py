from controller import mainwindowctl as mc


class MainWindow(mc.MainWindow):

    def _setup_menu(self):
        super()._setup_menu()
        self.menuView.removeAction(self.menuBMS.menuAction())
        self.menuView.removeAction(self.menuL_BMS.menuAction())

    def _setup_body(self):
        self.treeWidget.currentChanged.connect(self._on_tab_changed)
        self._setup_home_tab()
        self._setup_parallel_tab()
        self._setup_meter_tab()