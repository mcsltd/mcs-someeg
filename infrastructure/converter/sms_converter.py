import ctypes
import os
import shutil
import subprocess
from pathlib import Path

from PySide6.QtCore import QObject, Signal

from config import AppData
from utils.export import export_to_bdf
from utils.preprocessing import preprocessing

PATH_TO_CONVERTER = Path(r"C:\Program Files\MCS\NeoRec\ConverterStandalone.exe")

class SmsToBdfConverter(QObject):
    """ Конвертер бинарных SMS файлов в EDF """
    signal_sms_converted = Signal(str)

    def __init__(self, app_data: AppData, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self._path_to_converter: Path | str = PATH_TO_CONVERTER
        self._lib = ctypes.CDLL(self._path_to_converter)

        self._app_data: AppData = app_data

    def convert(self, path_to_sms: Path):
        """ перенос и конвертация sms файла в bdf файл """
        # скопировать sms файл в records
        copy_path = self._app_data.path_to_records / path_to_sms.name
        if not copy_path.exists():
            path_to_sms = Path(shutil.copy2(path_to_sms, self._app_data.path_to_records))
        else:
            path_to_sms = self._app_data.path_to_records / path_to_sms.name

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