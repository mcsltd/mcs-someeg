from PySide6.QtWidgets import QApplication

from ui.main_window import MainWindow


def run():
    app = QApplication([])

    main_window = MainWindow()
    main_window.showMaximized()

    app.exec()


if __name__ == "__main__":
    run()