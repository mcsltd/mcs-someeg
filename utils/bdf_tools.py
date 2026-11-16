import ctypes
from datetime import datetime
from pathlib import Path

from pyedflib import EdfReader


def get_general_bdf_params(path_to_bdf: Path) -> dict[str, str | datetime]:
    """ Функция для извлечения основных параметров BDF файла """
    with EdfReader(str(path_to_bdf), annotations_mode=1) as f:
        general_header = f.getHeader()
        return general_header

