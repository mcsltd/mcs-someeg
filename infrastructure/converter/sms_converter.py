import ctypes
import logging
import os
import shutil
import subprocess
from pathlib import Path

from PySide6.QtCore import QObject, Signal, Slot

from config import AppData
from infrastructure.bdf_reader import BdfReader
from utils.export import export_to_bdf
from utils.preprocessing import preprocessing

logger = logging.getLogger(__name__)

PATH_TO_CONVERTER = Path(r"C:\Program Files\MCS\NeoRec\ConverterStandalone.exe")

class SmsToBdfConverter(QObject):
    """ Конвертер бинарных SMS файлов в EDF """
    signal_sms_converted = Signal(str)

    def __init__(self, app_data: AppData, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self._path_to_converter: Path | str = PATH_TO_CONVERTER
        self._lib = ctypes.CDLL(self._path_to_converter)

        self._app_data: AppData = app_data

    def convert(self, path_to_sms: Path) -> Path:
        """ перенос и конвертация sms файла в bdf файл """
        logger.debug(f"Выбран файл для конвертации: {path_to_sms} {type(path_to_sms)=}")

        if not isinstance(path_to_sms, Path):
            logger.debug(f"Неправильный тип данных для конвертации: {type(path_to_sms)=}")
            path_to_sms = Path(path_to_sms)

        # создание директории хранения по названию sms файла
        path_to_save = self._app_data.path_to_records / path_to_sms.stem
        copy_path = path_to_save / path_to_sms.name
        if copy_path.exists():
            logger.warning("Запись уже существует, пропуск: %s", path_to_sms.name)
            return None

        try:
            os.makedirs(path_to_save, exist_ok=True)
        except Exception as err:
            logger.error(f"ошибка создания директории хранения: {err}")

        # скопировать sms файл в records
        shutil.copy2(path_to_sms, copy_path)
        path_to_sms = copy_path

        # преобразование sms в bdf
        process = subprocess.Popen([self._path_to_converter, "-s", "-f", "bdf", str(path_to_sms)], shell=True)
        process.communicate()
        unprocessed_bdf = path_to_sms.with_suffix(".bdf")
        unprocessed_bdf = unprocessed_bdf.rename(unprocessed_bdf.with_name(f"unprocess_{unprocessed_bdf.name}"))

        # обработка конвертированного bdf файла
        processed_raw = preprocessing(unprocessed_bdf)

        # создание нового обработанного bdf
        processed_bdf = export_to_bdf(processed_raw, old_bdf_filename=unprocessed_bdf)

        try:
            os.remove(unprocessed_bdf)  # удаление сырого преобразованного bdf
            path_to_sm = path_to_sms.with_suffix(".sm")
            os.remove(path_to_sm)  # удаление сырого преобразованного bdf
        except Exception as err:
            pass
        self.signal_sms_converted.emit(str(processed_bdf))

        return processed_bdf

class SmsConverterWorker(QObject):
    """ Отдельный поток для выполнения операции конвертации """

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
            converter = SmsToBdfConverter(self._app_data)
            path_to_bdf = converter.convert(path_to_sms)
            logger.debug(f"sms сконвертирован в {path_to_sms}")

            patient, info, records, events = reader.load(path_to_bdf)
            self.finished.emit(patient, info, records, events)
            # self.finished.emit(path_to_bdf)
        except Exception as err:
            self.failed.emit(err)