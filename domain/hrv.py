import numpy as np
import neurokit2 as nk

from domain.models import Record


def heart_rate(record: Record | None) -> np.ndarray | None:
    """ расчёт кол-ва ударов сердца в минуту """
    if record is None or record.channel_name != "ECG-M1":
        return None

    sig = record.signal
    sig_cleaned = nk.ecg_clean(sig, sampling_rate=record.fs)
    _, info = nk.ecg_peaks(sig_cleaned, sampling_rate=record.fs)
    heart_rate_per_minute = nk.ecg_rate(
        info["ECG_R_Peaks"],
        sampling_rate=record.fs,
        desired_length=len(sig_cleaned),
    )
    return heart_rate_per_minute