from PySide6.QtWidgets import QDialog

from resources.dlg_about_app import Ui_DlgAboutApp


class DlgAboutApp(QDialog, Ui_DlgAboutApp):
    """ Диалоговое окно с информацией о программе SomEEG """
    def __init__(self, version, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setupUi(self)
        self.labelVerValue.setText(str(version))