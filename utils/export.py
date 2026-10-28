import numpy as np

from pathlib import Path
from pyedflib import EdfWriter, FILETYPE_BDF, FILETYPE_BDFPLUS
from mne.io.edf.edf import RawBDF


def export_to_bdf(raw: RawBDF, bdf_filename: Path)-> Path | None:
    """ функция экспорта отфильтрованного сигнала в BDF файл """
    data: np.ndarray = raw.get_data()
    raw_filt = raw.copy()
    sf = raw_filt.info["sfreq"]
    chan = raw_filt.ch_names

    path_to_write = bdf_filename.parent / f"processed_{bdf_filename.name}"
    writer = EdfWriter(str(path_to_write), n_channels=len(chan), file_type=FILETYPE_BDFPLUS)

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