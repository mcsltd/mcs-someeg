import logging
import shutil
import time
from pathlib import Path

from PySide6.QtCore import QObject, QTimer, Signal

from config import AppData
from domain.models import SMS_SUFFIXES

logger = logging.getLogger(__name__)

SKIPPED_DIR_NAMES = {"$RECYCLE.BIN", "System Volume Information"}


class FlashImporter(QObject):
    """ Импорт SMS файлов со съёмного диска в директорию записей """

    signal_file_imported = Signal(object)   # Path к скопированному SMS файлу
    signal_import_done = Signal(int)        # количество файлов, импортированных за сеанс

    def __init__(
        self,
        app_data: AppData,  # конфиги приложения
        readiness_timeout_s: float = 5.0,
        verify_interval_ms: int = 2000,
        *args,
        **kwargs,
    ):
        super().__init__(*args, **kwargs)
        self._app_data = app_data
        self._readiness_timeout_s = readiness_timeout_s

        self._pending: dict[Path, int] = {}
        self._session_imported = 0

        self._verify_timer = QTimer(self)
        self._verify_timer.setInterval(verify_interval_ms)
        self._verify_timer.timeout.connect(self._verify_pass)

    def scan_drive(self, drive_root: str | Path) -> list[Path]:
        """ поиск и копирование готовых SMS файлов с диска drive_root """
        self._session_imported = 0
        imported = []

        for path in self._find_sms_files(Path(drive_root)):
            try:
                stat = path.stat()
            except OSError as err:
                logger.warning("Не удалось получить параметры файла %s: %s", path, err)
                continue

            if not self._is_stale(stat):
                self._pending[path] = stat.st_size
                logger.debug("Файл ещё изменяется, ожидание готовности: %s", path.name)
                continue

            copy_path = self._resolve_copy_path(path, stat.st_size)
            if copy_path is None:
                logger.debug("Файл уже импортирован, пропуск: %s", path.name)
                continue

            copy = self._import(path, copy_path)
            if copy is not None:
                imported.append(copy)

        self._session_imported = len(imported)
        if self._pending:
            self._verify_timer.start()
        else:
            self.signal_import_done.emit(self._session_imported)
        return imported

    def _verify_pass(self):
        """ проверка файлов, ожидающих готовности к копированию """
        ready = []
        for path, prev_size in list(self._pending.items()):
            try:
                stat = path.stat()
            except OSError:
                logger.debug("Файл недоступен, исключён из ожидания: %s", path.name)
                self._pending.pop(path)
                continue
            if stat.st_size != prev_size:
                self._pending[path] = stat.st_size
                continue
            if self._is_stale(stat):
                ready.append(path)

        for path in ready:
            self._pending.pop(path)
            copy_path = self._resolve_copy_path(path, path.stat().st_size)
            if copy_path is None:
                logger.debug("Файл уже импортирован, пропуск: %s", path.name)
                continue
            copy = self._import(path, copy_path)
            if copy is not None:
                self._session_imported += 1

        if self._pending:
            return
        self._verify_timer.stop()
        self.signal_import_done.emit(self._session_imported)

    def _find_sms_files(self, root: Path) -> list[Path]:
        """ рекурсивный поиск SMS файлов на диске """
        try:
            return sorted(
                (
                    path for path in root.rglob("*")
                    if path.is_file()
                    and path.suffix.lower() in SMS_SUFFIXES
                    and not (SKIPPED_DIR_NAMES & set(path.parts))
                ),
                key=lambda path: path.name,
            )
        except OSError as err:
            logger.warning("Ошибка доступа к диску %s: %s", root, err)
            return []

    def _resolve_copy_path(self, path: Path, size: int) -> Path | None:
        """ поиск существующей копии файла (дубликата) или свободного имени """
        records_dir = self._app_data.path_to_records
        target = records_dir / path.name
        index = 0
        while target.exists():
            if target.stat().st_size == size:
                return None
            index += 1
            target = records_dir / f"{path.stem}_{index}{path.suffix}"
        return target

    def _is_stale(self, stat) -> bool:
        """ проверка что файл не изменялся дольше таймаута готовности """
        return (time.time() - stat.st_mtime) >= self._readiness_timeout_s

    def _import(self, path: Path, copy_path: Path) -> Path | None:
        """ копирование SMS файла в директорию записей """
        try:
            shutil.copy2(path, copy_path)
        except OSError as err:
            logger.warning("Не удалось скопировать файл %s: %s", path, err)
            return None
        logger.debug("Импортирован файл: %s -> %s", path, copy_path)
        self.signal_file_imported.emit(copy_path)
        return copy_path
