from PySide6.QtWidgets import QWidget


class HypnogramWidget(QWidget):
    """ Виджет для отображения гипнограммы """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        pass

    def load(self, data):
        """ загрузка и отображение данных """
        pass

    def paintEvent(self, event, /):
        """ отрисовка стадий сна """
        pass