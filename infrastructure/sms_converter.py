import subprocess
from pathlib import Path

PATH_TO_CONVERTER = r"C:\Program Files\MCS\NeoRec"

class SmsToBdfConverter:
    """ Конвертатор бинарных SMS файлов в EDF """
    def __init__(self):
        self._path_to_converter = PATH_TO_CONVERTER

    def convert(self, path_to_sms: Path):
        """ конвертация sms файла в bdf файл """
        subprocess.Popen([str(self._path_to_converter), "-s", "-f", "bdf", str(path_to_sms)], shell=True)
        fname = path_to_sms.with_suffix(".bdf")
        return fname