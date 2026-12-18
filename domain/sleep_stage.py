from dataclasses import dataclass, field, InitVar

"""
 Модуль расчёта метрик сна
"""


def total_sleep_time(hypno) -> float:
    """Расчёт полного времени сна (секунды)."""
    hypno = hypno or {}
    exclude_stages = ["WAKE", "ART", "UNS", "channels"]
    total_sleep = sum(
        end - start
        for stage, intervals in hypno.items() if stage not in exclude_stages for start, end in intervals
    )
    return total_sleep


def sleep_efficiency(hypno) -> float:
    """Расчёт эффективности сна (%)."""
    hypno = hypno or {}
    sleep_stages = {'N1', 'N2', 'N3', 'REM'}
    valid_tib_stages = {'WAKE', 'N1', 'N2', 'N3', 'REM'}
    tst = sum(
        end - start
        for stage, intervals in hypno.items()
        if stage in sleep_stages
        for start, end in intervals
    )
    tib = sum(
        end - start
        for stage, intervals in hypno.items()
        if stage in valid_tib_stages
        for start, end in intervals
    )
    if tib == 0:
        return 0.0
    efficiency = (tst / tib) * 100
    return round(efficiency, 1)


def total_dur_sec_stage(hypno: dict, stage: str) -> float:
    """Полная длительность стадии (секунды)."""
    hypno = hypno or {}
    if stage not in hypno:
        return 0.0
    dur_stage_sec = sum(end - start for start, end in hypno[stage])
    return dur_stage_sec


def latency_sec_stage(hypno: dict, stage: str) -> float:
    """Латентность до первой эпохи стадии (секунды от начала записи)."""
    hypno = hypno or {}
    if stage not in hypno:
        return 0.0
    if len(hypno[stage]) == 0:
        return 0.0
    latency_sec = hypno[stage][0][0]
    return latency_sec


@dataclass
class SleepAnalysisResult:
    """Результат вычисления метрик стадий сна.

    Все длительности/латентности хранятся в секундах, эффективность — в процентах.
    """

    channel_labels: list[str] = field(default_factory=list, init=False)
    total_sleep_time_sec: float = field(init=False)
    sleep_efficiency: float = field(init=False)

    total_dur_sec_n1: float = field(init=False)
    total_dur_sec_n2: float = field(init=False)
    total_dur_sec_n3: float = field(init=False)
    total_dur_sec_rem: float = field(init=False)

    latency_sec_n1: float = field(init=False)
    latency_sec_n2: float = field(init=False)
    latency_sec_n3: float = field(init=False)
    latency_sec_rem: float = field(init=False)

    sleep_stage: dict = field(init=False)
    hypno: InitVar[dict | None] = None

    def __post_init__(self, hypno: dict | None = None):
        hypno = hypno or {}
        self.channel_labels = ["C4-M1", "EOGR-EOGL"]

        self.total_sleep_time_sec = total_sleep_time(hypno)
        self.sleep_efficiency = sleep_efficiency(hypno)

        self.total_dur_sec_n1 = total_dur_sec_stage(hypno, stage="N1")
        self.total_dur_sec_n2 = total_dur_sec_stage(hypno, stage="N2")
        self.total_dur_sec_n3 = total_dur_sec_stage(hypno, stage="N3")
        self.total_dur_sec_rem = total_dur_sec_stage(hypno, stage="REM")

        self.latency_sec_n1 = latency_sec_stage(hypno, stage="N1")
        self.latency_sec_n2 = latency_sec_stage(hypno, stage="N2")
        self.latency_sec_n3 = latency_sec_stage(hypno, stage="N3")
        self.latency_sec_rem = latency_sec_stage(hypno, stage="REM")

        self.sleep_stage = hypno