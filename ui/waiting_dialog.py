from PySide6.QtWidgets import QDialog, QStyleFactory

from resources.dlg_waiting import Ui_DlgWaiting


class DlgWaiting(QDialog, Ui_DlgWaiting):
    """ Окно ожидания для выполнения длительных операций """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setupUi(self)

        self.progressBarWaiting.setRange(0, 0)
        self.progressBarWaiting.setStyle(QStyleFactory.create("Fusion"))
