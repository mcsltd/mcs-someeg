from dataclasses import dataclass, field

import neurokit2 as nk
import numpy as np

from domain.models import Record

@dataclass
class MaxAsystole:
    time: float
    value: float

@dataclass
class MaxHR:
    time: float
    value: float

@dataclass
class MinHR:
    time: float
    value: float


@dataclass
class EcgAnalysisResult:
    """Результат анализа ЭКГ-сигнала канала ECG-M1."""

    heart_rate: np.ndarray
    max_asystole_sec: MaxAsystole
    max_hr: MaxHR
    min_hr: MinHR
    avg_hr: float
    std_deviation_hr: float
    channel_label: str = field(default="ECG-M1")


def get_r_peaks(record: Record | None) -> np.ndarray | None:
    """Возвращает индексы R-пиков для канала ECG-M1."""
    if record is None or record.channel_name != "ECG-M1":
        return None
    if record.fs is None or record.fs <= 0:
        return np.array([], dtype=int)

    sig = np.asarray(record.signal, dtype=float)
    if sig.size == 0 or not np.isfinite(sig).any():
        return np.array([], dtype=int)

    try:
        sig_cleaned = nk.ecg_clean(sig, sampling_rate=record.fs)
        _, info = nk.ecg_peaks(sig_cleaned, sampling_rate=record.fs)
    except (TypeError, ValueError, IndexError):
        return np.array([], dtype=int)
    return np.asarray(info.get("ECG_R_Peaks", []), dtype=int)


def _signal_length(record: Record) -> int:
    """Длина сигнала в отсчётах."""
    if record.signal is None:
        return 0
    return np.asarray(record.signal).size


def _heart_rate_from_peaks(
        r_peaks: np.ndarray | None,
        fs: int | float,
        desired_length: int,
) -> np.ndarray:
    """ЧСС в уд/мин, интерполированная на всю длину сигнала."""
    desired_length = int(desired_length)
    if desired_length <= 0:
        return np.array([], dtype=float)

    peaks = np.asarray(r_peaks, dtype=int) if r_peaks is not None else np.array([], dtype=int)
    peaks = peaks[(peaks >= 0) & (peaks < desired_length)]
    if peaks.size <= 3 or fs is None or fs <= 0:
        return np.full(desired_length, np.nan)

    return np.asarray(
        nk.ecg_rate(peaks, sampling_rate=fs, desired_length=desired_length),
        dtype=float,
    )


def get_analysis_hr(record: Record | None) -> EcgAnalysisResult | None:
    """Расчёт метрик анализа ЭКГ по записи канала ECG-M1."""
    if record is None or record.channel_name != "ECG-M1":
        return None

    r_peaks = get_r_peaks(record)
    hr = _heart_rate_from_peaks(r_peaks, record.fs, _signal_length(record))

    return EcgAnalysisResult(
        heart_rate=hr,
        max_asystole_sec=get_max_asystole(r_peaks, record.fs),
        max_hr=get_max_hr(hr, record.fs),
        min_hr=get_min_hr(hr, record.fs),
        avg_hr=calc_avg_hr(hr),
        std_deviation_hr=calc_std_deviation_hr(hr),
        channel_label=record.channel_name,
    )


def heart_rate(record: Record | None) -> np.ndarray | None:
    """ расчёт кол-ва ударов сердца в минуту """
    r_peaks = get_r_peaks(record)
    if r_peaks is None:
        return None
    return _heart_rate_from_peaks(r_peaks, record.fs, _signal_length(record))


def get_idx_peaks_and_time(record: Record | None) -> np.ndarray | None:
    """Возвращает индексы R-пиков (совместимый алиас `get_r_peaks`)."""
    return get_r_peaks(record)


def get_longest_asystole(r_peaks: np.ndarray | None, fs: int | float) -> float:
    """Максимальный интервал между соседними R-пиками, в секундах."""
    if r_peaks is None or fs is None or fs <= 0:
        return 0.0

    peaks = np.asarray(r_peaks, dtype=float)
    if peaks.size < 2:
        return 0.0
    return np.round(float(np.max(np.diff(peaks)) / fs), 1)


def get_max_asystole(r_peaks: np.ndarray | None, fs: int | float) -> MaxAsystole:
    """Максимальная асистолия и время её начала в секундах от начала записи."""
    value = get_longest_asystole(r_peaks, fs)
    if r_peaks is None or fs is None or fs <= 0:
        return MaxAsystole(value=value, time=float("nan"))

    peaks = np.asarray(r_peaks, dtype=float)
    if peaks.size < 2:
        return MaxAsystole(value=value, time=float("nan"))

    idx = int(np.argmax(np.diff(peaks)))
    return MaxAsystole(
        value=value,
        time=round(float(peaks[idx]) / fs, 1),
    )


def _finite_values(values: np.ndarray | None) -> np.ndarray:
    """Только конечные числовые значения для расчёта статистик."""
    if values is None:
        return np.array([], dtype=float)
    arr = np.asarray(values, dtype=float)
    return arr[np.isfinite(arr)]


def calc_max_hr(hr: np.ndarray | None) -> float:
    values = _finite_values(hr)
    return int(np.max(values)) if values.size else float("nan")


def get_max_hr(hr: np.ndarray | None, fs: int | float) -> MaxHR:
    """Максимальная ЧСС и время её достижения в секундах от начала записи."""
    if hr is None or fs is None or fs <= 0:
        return MaxHR(value=float("nan"), time=float("nan"))

    values = np.asarray(hr, dtype=float)
    finite = np.isfinite(values)
    if not finite.any():
        return MaxHR(value=float("nan"), time=float("nan"))

    idx = int(np.nanargmax(np.where(finite, values, np.nan)))
    return MaxHR(
        value=int(values[idx]),
        time=round(idx / fs, 1),
    )


def calc_min_hr(hr: np.ndarray | None) -> float:
    values = _finite_values(hr)
    return int(np.min(values)) if values.size else float("nan")


def get_min_hr(hr: np.ndarray | None, fs: int | float) -> MinHR:
    """Минимальная ЧСС и время её достижения в секундах от начала записи."""
    if hr is None or fs is None or fs <= 0:
        return MinHR(value=float("nan"), time=float("nan"))

    values = np.asarray(hr, dtype=float)
    finite = np.isfinite(values)
    if not finite.any():
        return MinHR(value=float("nan"), time=float("nan"))

    idx = int(np.nanargmin(np.where(finite, values, np.nan)))
    return MinHR(
        value=int(values[idx]),
        time=round(idx / fs, 1),
    )


def calc_avg_hr(hr: np.ndarray | None) -> float:
    values = _finite_values(hr)
    return int(np.average(values)) if values.size else float("nan")


def calc_std_deviation_hr(hr: np.ndarray | None) -> float:
    values = _finite_values(hr)
    return np.round(float(np.std(values)), 1) if values.size else float("nan")
