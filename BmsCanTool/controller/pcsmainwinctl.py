from controller import threephasemainwinctl as tc


class MainWindow(tc.MainWindow):

    def _setup_menu(self):
        super()._setup_menu()
        # self.actionCalibration.setVisible(False)
        # self.actionCombine_Setting.setVisible(False)