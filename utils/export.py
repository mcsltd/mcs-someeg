import json
import logging

import numpy as np

from pathlib import Path
from pyedflib import EdfWriter, FILETYPE_BDF, FILETYPE_BDFPLUS
from mne.io.edf.edf import RawBDF

from utils.bdf_tools import get_general_bdf_params
from utils.code_metrics import calc_execution_time

logger = logging.getLogger(__name__)

METRICS_FILENAME = "metrics.json"
# Версия алгоритма классификации: 2 — EEG (C4-M1) + EOG (EOGR-EOGL)
CLASSIFIER_VERSION = 2
METRICS_META_KEYS = ("patient", "start_time", "duration", "classifier_version")


def export_to_bdf(raw: RawBDF, old_bdf_filename: Path)-> Path | None:
    """ функция экспорта отфильтрованного сигнала в BDF файл """

    general_bdf_params = get_general_bdf_params(old_bdf_filename)

    data: np.ndarray = raw.get_data()
    raw_filt = raw.copy()
    sf = raw_filt.info["sfreq"]
    chan = raw_filt.ch_names

    path_to_write = old_bdf_filename.parent / f"{old_bdf_filename.name.replace('unprocess', '').replace("_", "")}"
    writer = EdfWriter(str(path_to_write), n_channels=len(chan), file_type=FILETYPE_BDFPLUS)
    writer.setHeader(general_bdf_params)

    signals_headers = []
    for idx_ch in range(len(chan)):
        sig = data[idx_ch, :]
        phys_min = float(np.min(sig))
        phys_max = float(np.max(sig))

        signals_headers.append(
            {
                'label': chan[idx_ch],
                'dimension': 'V',
                'sample_frequency': sf,
                'physical_min': phys_min,
                'physical_max': phys_max,
                'digital_min': -8388608,  # 24-bit signed: -2^23
                'digital_max': 8388607,  # 2^23 - 1
                'prefilter': '',
                'transducer': ''
            }
        )
    writer.setSignalHeaders(signals_headers)
    writer.writeSamples(data)

    for ann in raw_filt.annotations:
        onset_sec = float(ann['onset'])
        duration_sec = float(ann.get('duration', 0))
        description = str(ann['description'])
        writer.writeAnnotation(onset_sec, duration_sec, description)
    writer.close()
    return Path(path_to_write)


def save_metrics(record_dir: Path, metrics: dict) -> Path:
    """ сохранение рассчитанных метрик в records/<record_name>/metrics.json """
    record_dir = Path(record_dir)
    record_dir.mkdir(parents=True, exist_ok=True)

    target = record_dir / METRICS_FILENAME
    tmp = target.with_name(f"{target.name}.tmp")

    with tmp.open("w", encoding="utf-8") as file:
        json.dump(metrics, file, ensure_ascii=False, indent=4)

    tmp.replace(target)
    logger.debug("Метрики сохранены: %s", target)
    return target


def get_cache_version(path_to_json) -> int | None:
    """ версия классификатора, которой создан кеш (None — кеш отсутствует или повреждён) """
    try:
        with open(path_to_json, "r", encoding="utf-8") as file:
            data = json.load(file)
    except (OSError, ValueError):
        return None

    if not isinstance(data, dict):
        return None
    version = data.get("classifier_version")
    return version if isinstance(version, int) else None


@calc_execution_time
def load_cache(path_to_json) -> dict:
    """ загрузка кешированных данных (гипнограмма) """
    with open(path_to_json, "r", encoding="utf-8") as file:
        data = json.load(file)

    for key in METRICS_META_KEYS:
        data.pop(key, None)

    return data
