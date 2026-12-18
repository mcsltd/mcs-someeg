import logging
import sys

from PySide6.QtCore import QObject, QTimer, Signal

logger = logging.getLogger(__name__)

DRIVE_REMOVABLE = 2


def get_removable_drives() -> set[str]:
    """ получение множества корней съёмных дисков (Windows) """
    if sys.platform != "win32":
        return set()

    import ctypes

    kernel32 = ctypes.windll.kernel32
    drives = set()
    bitmask = kernel32.GetLogicalDrives()
    for letter_index in range(26):
        if not (bitmask >> letter_index) & 1:
            continue
        root = f"{chr(ord('A') + letter_index)}:\\"
        if kernel32.GetDriveTypeW(ctypes.c_wchar_p(root)) == DRIVE_REMOVABLE:
            drives.add(root)
    return drives


class UsbWatcher(QObject):
    """ Слежение за подключением съёмных дисков (флешек) """

    DRIVE_NAME = "NB2-EEG21"

    signal_drive_connected = Signal(str)
    signal_drive_disconnected = Signal(str)

    def __init__(self, interval_ms: int = 3000, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._drives: set[str] = set()

        self._timer = QTimer(self)
        self._timer.setInterval(interval_ms)
        self._timer.timeout.connect(self._check_drives)

    def start(self):
        """ запуск слежения за съёмными дисками """
        self._drives = get_removable_drives()
        self._timer.start()
        logger.debug(
            "Слежение за съёмными дисками запущено, интервал: %s мс, найдено дисков: %s",
            self._timer.interval(), len(self._drives),
        )

    def stop(self):
        """ остановка слежения за съёмными дисками """
        self._timer.stop()
        logger.debug("Слежение за съёмными дисками остановлено")

    def _check_drives(self):
        """ опрос съёмных дисков и генерация сигналов об изменениях """
        current = get_removable_drives()

        for drive in sorted(current - self._drives):
            logger.debug("Подключён съёмный диск: %s", drive)

            if drive.startswith(self.DRIVE_NAME):
                logger.info("Обнаружена флешка NB2")
                self.signal_drive_connected.emit(drive)

        for drive in sorted(self._drives - current):
            logger.debug("Отключён съёмный диск: %s", drive)
            self.signal_drive_disconnected.emit(drive)

        self._drives = current
