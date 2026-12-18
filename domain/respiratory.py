from dataclasses import field, dataclass, InitVar

import numpy as np
import neurokit2 as nk

from domain.hrv import _finite_values
from domain.models import Record

@dataclass
class MaxRespRate:
    time: float
    value: float

@dataclass
class MinRespRate:
    time: float
    value: float

def calc_avg_resp_rate(rr: np.ndarray | None) -> float:
    values = _finite_values(rr)
    return int(np.average(values)) if values.size else float("nan")

def get_min_resp_rate(rr: np.ndarray, fs: int | float) -> MinRespRate:
    if rr is None or fs is None or fs <= 0:
        return MinRespRate(value=float("nan"), time=float("nan"))

    values = np.asarray(rr, dtype=float)
    finite = np.isfinite(values)
    if not finite.any():
        return MinRespRate(value=float("nan"), time=float("nan"))

    idx = int(np.nanargmin(np.where(finite, values, np.nan)))
    return MinRespRate(
        value=int(values[idx]),
        time=round(idx / fs, 1),
    )

def get_max_resp_rate(rr: np.ndarray, fs: int | float) -> MaxRespRate:
    if rr is None or fs is None or fs <= 0:
        return MaxRespRate(value=float("nan"), time=float("nan"))

    values = np.asarray(rr, dtype=float)
    finite = np.isfinite(values)
    if not finite.any():
        return MaxRespRate(value=float("nan"), time=float("nan"))

    idx = int(np.nanargmax(np.where(finite, values, np.nan)))
    return MaxRespRate(
        value=int(values[idx]),
        time=round(idx / fs, 1),
    )


@dataclass
class RespAnalysisResult:
    """Результат анализа респираторного канала """
    channel_label: str = field(default="TrSens", init=False)
    resp_rate: np.ndarray = field(init=False)
    min_resp_rate: MinRespRate = field(init=False)
    max_resp_rate: MaxRespRate = field(init=False)
    avg_resp_rate: float = field(init=False)
    raw_record: InitVar[Record] = None

    def __post_init__(self, raw_record: Record | None):
        self.resp_rate = respiratory_rate(raw_record)
        self.channel_label = raw_record.channel_name
        self.min_resp_rate = get_min_resp_rate(self.resp_rate, raw_record.fs)
        self.max_resp_rate = get_max_resp_rate(self.resp_rate, raw_record.fs)
        self.avg_resp_rate = calc_avg_resp_rate(self.resp_rate)

def respiratory_rate(record: Record | None) -> np.ndarray | None:
    """ расчёт кол-ва дыханий в минуту """
    if record is None or record.channel_name != "TrSens":
        return None

    sig = record.signal
    sig_cleaned = nk.rsp_clean(sig, sampling_rate=record.fs)
    rsp_per_minute = nk.rsp_rate(sig_cleaned, sampling_rate=record.fs)
    return rsp_per_minute