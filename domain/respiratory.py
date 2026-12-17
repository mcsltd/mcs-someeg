from dataclasses import field, dataclass, InitVar

import numpy as np
import neurokit2 as nk

from domain.models import Record

@dataclass
class RespAnalysisResult:
    """Результат анализа респираторного канала """
    channel_label: str = field(default="TrSens", init=False)
    resp_rate: np.ndarray = field(init=False)
    raw_record: InitVar[Record] = None

    def __post_init__(self, raw_record: Record | None):
        self.resp_rate = respiratory_rate(raw_record)
        self.channel_label = raw_record.channel_name


def respiratory_rate(record: Record | None) -> np.ndarray | None:
    """ расчёт кол-ва дыханий в минуту """
    if record is None or record.channel_name != "TrSens":
        return None

    sig = record.signal
    sig_cleaned = nk.rsp_clean(sig, sampling_rate=record.fs)
    rsp_per_minute = nk.rsp_rate(sig_cleaned, sampling_rate=record.fs)
    return rsp_per_minute