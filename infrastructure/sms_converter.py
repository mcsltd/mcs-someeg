import shutil
import subprocess
from pathlib import Path

from config import AppData
from utils.export import export_to_bdf
from utils.preprocessing import preprocessing

PATH_TO_CONVERTER = Path(r"C:\Program Files\MCS\NeoRec\ConverterStandalone.exe")

class SmsToBdfConverter:
    """ Конвертер бинарных SMS файлов в EDF """
    def __init__(self, app_data: AppData):
        self._path_to_converter: Path = PATH_TO_CONVERTER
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
        return processed_bdf