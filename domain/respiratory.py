import numpy as np
import neurokit2 as nk

from domain.models import Record


def respiratory_rate(record: Record | None) -> np.ndarray | None:
    """ расчёт кол-ва дыханий в минуту """
    if record is None or record.channel_name != "TrSens":
        return None

    sig = record.signal
    sig_cleaned = nk.rsp_clean(sig, sampling_rate=record.fs)
    rsp_per_minute = nk.rsp_rate(sig_cleaned, sampling_rate=record.fs)
    return rsp_per_minute