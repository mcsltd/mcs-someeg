import logging

from PySide6.QtWidgets import QDialog, QMessageBox

from config import AppData
from resources.dlg_conclusion import Ui_DlgConclusion

logger = logging.getLogger(__name__)

CONCLUSION_FILENAME = "conclusion.txt"


class DlgConclusion(QDialog, Ui_DlgConclusion):
    """ Диалоговое окно для создания заключения к отчёту """

    def __init__(self, app_data: AppData, record_name: str | None, parent=None, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        self.setupUi(self)
        self._app_data = app_data
        self._record_name = record_name
        self._path = None
        if self._record_name:
            self._path = self._app_data.path_to_records / self._record_name / CONCLUSION_FILENAME
            self.setWindowTitle(f"Заключение - {self._record_name}")

        self.pushButtonSave.clicked.connect(self._save)
        self.pushButtonClear.clicked.connect(self._clear)

        self._load()

    @property
    def record_name(self) -> str | None:
        return self._record_name

    def _load(self) -> None:
        """ загрузка текста в окно заключения """
        if not self._path or not self._path.is_file():
            return
        try:
            text = self._path.read_text(encoding="utf-8")
        except OSError as err:
            logger.warning("Не удалось загрузить заключение %s: %s", self._path, err)
            QMessageBox.warning(self, "Ошибка", f"Не удалось загрузить заключение:\n{err}")
            return
        self.textEditConclusion.setPlainText(text)

    def _save(self) -> None:
        """ сохранение текста в окне Заключение """
        if not self._record_name:
            QMessageBox.warning(self, "Ошибка", "Запись не выбрана.")
            return

        record_dir = self._app_data.path_to_records / self._record_name
        if not record_dir.is_dir():
            QMessageBox.warning(self, "Ошибка", f"Директория записи не найдена:\n{record_dir}")
            return

        text = self.textEditConclusion.toPlainText()
        target = record_dir / CONCLUSION_FILENAME
        tmp = target.with_name(f"{target.name}.tmp")

        try:
            record_dir.mkdir(parents=True, exist_ok=True)
            with tmp.open("w", encoding="utf-8") as file:
                file.write(text)
            tmp.replace(target)
        except OSError as err:
            logger.warning("Не удалось сохранить заключение %s: %s", target, err)
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить заключение:\n{err}")
            return

        logger.debug("Заключение сохранено: %s", target)
        QMessageBox.information(self, "Готово", "Заключение сохранено.")

    def _clear(self) -> None:
        """ очистка текста в окне Заключение """
        self.textEditConclusion.clear()
