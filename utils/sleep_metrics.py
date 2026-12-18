import datetime

# Единый формат подписей времени для графика сигнала и дашборда.
CLOCK_TIME_FORMAT = "%H:%M:%S"


def format_clock_time(
        start_time: datetime.datetime,
        seconds_from_start: float,
        fmt: str = CLOCK_TIME_FORMAT,
) -> str:
    """Возвращает время `start_time + seconds_from_start` в формате `fmt`.

    Используется всеми виджетами, чтобы подписи оси сигнала,
    временной шкалы и текущего времени совпадали, включая переход через полночь.
    """
    return (start_time + datetime.timedelta(seconds=seconds_from_start)).strftime(fmt)


def get_total_sleep_time(stages: dict[str, list[tuple[float, float]]]) -> float:
    """ расчёт полного времени сна"""
    exclude_stages = ["WAKE", "ART", "UNS", "channels"]
    total_sleep = sum(
        end - start
        for stage, intervals in stages.items() if stage not in exclude_stages for start, end in intervals
    )
    return total_sleep

def get_sleep_efficiency(stages_dict: dict) -> float:
    """Расчёт показателя эффективности сна."""
    sleep_stages = {'N1', 'N2', 'N3', 'REM'}
    valid_tib_stages = {'WAKE', 'N1', 'N2', 'N3', 'REM',}
    tst = sum(
        end - start
        for stage, intervals in stages_dict.items()
        if stage in sleep_stages
        for start, end in intervals
    )
    tib = sum(
        end - start
        for stage, intervals in stages_dict.items()
        if stage in valid_tib_stages
        for start, end in intervals
    )
    if tib == 0:
        return 0.0
    efficiency = (tst / tib) * 100
    return round(efficiency, 1)


def get_stage_total_time(stages_dict: dict, stage_name) -> float:
    """ расчёт полного времени проведенного в заданной стадии сна """
    stage: list[tuple[float, float]] = stages_dict[stage_name]
    total_sleep = sum(end - start for start, end in stage)
    return total_sleep

def to_hhmmss(seconds: float | int) -> str:
    """ преобразование секунд в текстовую метку времени hh:mm:ss"""
    total_seconds = int(seconds)
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    secs = total_seconds % 60
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def format_minutes(seconds: float | int) -> str:
    """Format a duration given in seconds as minutes with one decimal place."""
    return f"{float(seconds) / 60:.1f}"


def get_general_sleep_metrics(stages: dict) -> list:
    """Return general sleep metrics for the report (English labels)."""
    tst = get_total_sleep_time(stages)
    eff = get_sleep_efficiency(stages_dict=stages)
    metrics = [
        ("Total Sleep Time (TST)", to_hhmmss(tst)),
        ("Sleep Efficiency, %", f"{eff:.1f}"),
    ]
    return metrics


def get_stage_metrics(stages: dict, exclude: list) -> list:
    """Return per-stage duration metrics for the report (English labels, minutes)."""
    metrics = [
        (
            f"{stage_name} duration, min",
            format_minutes(get_stage_total_time(stages, stage_name)),
        )
        for stage_name in stages.keys()
        if stage_name not in exclude
    ]
    return metrics