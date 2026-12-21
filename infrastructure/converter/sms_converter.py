import logging
import os
import shutil
from pathlib import Path

from PySide6.QtCore import QObject, Signal, Slot

from config import AppData
from infrastructure.bdf_reader import BdfReader
from utils.export import export_to_bdf
from utils.preprocessing import preprocessing

from .sms2bdf import (
    ConversionError,
    DllNotFoundError,
    UnsupportedPlatformError,
    convert_sms_to_bdf,
)

logger = logging.getLogger(__name__)

# Разделитель между типом события и значением в аннотациях BDF.
# Один пробел соответствует формату ConverterStandalone.
BDF_DELIMITER = " "


def _unprocessed_bdf_path(path_to_save: Path, stem: str) -> Path:
    """ Промежуточный BDF, который создаёт встроенный конвертер. """
    return path_to_save / f"unprocess_{stem}.bdf"


def _processed_bdf_path(unprocessed_bdf: Path) -> Path:
    """ Итоговый BDF; имя совпадает с тем, что строит utils.export.export_to_bdf. """
    name = unprocessed_bdf.name.replace("unprocess", "").replace("_", "")
    return unprocessed_bdf.parent / name


class SmsToBdfConverter(QObject):
    """ Конвертер бинарных SMS файлов в BDF """
    signal_sms_converted = Signal(str)

    def __init__(self, app_data: AppData, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self._app_data: AppData = app_data

    def convert(self, path_to_sms: Path, progress=None) -> Path | None:
        """ перенос и конвертация sms файла в bdf файл """
        logger.debug(f"Выбран файл для конвертации: {path_to_sms} {type(path_to_sms)=}")

        def report(message: str) -> None:
            if progress is not None:
                progress(message)

        if not isinstance(path_to_sms, Path):
            logger.debug(f"Неправильный тип данных для конвертации: {type(path_to_sms)=}")
            path_to_sms = Path(path_to_sms)

        # создание директории хранения по названию sms файла
        path_to_save = self._app_data.path_to_records / path_to_sms.stem
        copy_path = path_to_save / path_to_sms.name

        try:
            os.makedirs(path_to_save, exist_ok=True)
        except OSError as err:
            logger.error(f"ошибка создания директории хранения: {err}")
            raise

        unprocessed_bdf = _unprocessed_bdf_path(path_to_save, path_to_sms.stem)
        processed_bdf = _processed_bdf_path(unprocessed_bdf)

        if copy_path.exists():
            if processed_bdf.exists():
                if BdfReader.is_valid(processed_bdf):
                    logger.warning("Запись уже существует, пропуск: %s", path_to_sms.name)
                    self.signal_sms_converted.emit(str(processed_bdf))
                    return processed_bdf
                logger.warning(
                    "Существующий BDF повреждён и будет пересоздан: %s",
                    processed_bdf,
                )
            logger.warning(
                "Найден исходный SMS без готового BDF, повторная конвертация: %s",
                path_to_sms.name,
            )

        # скопировать sms файл в records, если он ещё не лежит там
        if copy_path.resolve() != path_to_sms.resolve():
            shutil.copy2(path_to_sms, copy_path)
        else:
            copy_path = path_to_sms

        # преобразование sms в bdf встроенным конвертером (без внешнего exe)
        try:
            report("Конвертация из SMS...")
            result = convert_sms_to_bdf(
                copy_path,
                unprocessed_bdf,
                delimiter=BDF_DELIMITER,
            )
            logger.debug(
                "SMS сконвертирован: %s (%.2f c)", result.output, result.total_seconds
            )
        except (ConversionError, DllNotFoundError, UnsupportedPlatformError, OSError):
            logger.exception("Ошибка конвертации SMS: %s", copy_path)
            raise

        try:
            # обработка конвертированного bdf файла
            report("Обработка сигнала...")
            processed_raw = preprocessing(unprocessed_bdf)
            # создание нового обработанного bdf
            report("Сохранение обработанной записи...")
            processed_bdf = export_to_bdf(processed_raw, old_bdf_filename=unprocessed_bdf)
        finally:
            try:
                os.remove(unprocessed_bdf)  # удаление сырого преобразованного bdf
            except OSError:
                pass

        if processed_bdf is None or not Path(processed_bdf).exists():
            raise RuntimeError(f"Не удалось сохранить обработанный BDF для {path_to_sms.name}")

        self.signal_sms_converted.emit(str(processed_bdf))
        return processed_bdf


class SmsConverterWorker(QObject):
    """ Отдельный поток для выполнения операции конвертации """

    progress = Signal(str)
    finished = Signal(object, object, object, object)
    failed = Signal(str)

    def __init__(self, app_data: AppData, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._app_data = app_data

    @Slot(object)
    def convert(self, path_to_sms: str | Path) -> None:
        try:
            reader = BdfReader()

            logger.debug("Начало конвертации sms в bfd")
            self.progress.emit("Подготовка конвертации...")
            converter = SmsToBdfConverter(self._app_data)
            path_to_bdf = converter.convert(path_to_sms, progress=self.progress.emit)
            if path_to_bdf is None:
                raise RuntimeError(f"Не удалось получить BDF из {path_to_sms}")
            logger.debug(f"sms сконвертирован в {path_to_bdf}")

            self.progress.emit("Чтение записи...")
            patient, info, records, events = reader.load(path_to_bdf)
            self.finished.emit(patient, info, records, events)
        except Exception as err:
            logger.exception("Ошибка конвертации SMS: %s", path_to_sms)
            self.failed.emit(str(err))
