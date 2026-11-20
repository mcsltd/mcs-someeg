import numpy as np

from domain.models import ActivityEvents


def get_activity_counts(
    activity: ActivityEvents,
    duration: float,
    scale_sec: float = 60.0,
) -> tuple[np.ndarray, np.ndarray]:
    if scale_sec <= 0:
        raise ValueError("scale_sec должен быть > 0")
    if duration <= 0:
        raise ValueError("duration должен быть > 0")

    event_times = np.asarray(activity.times, dtype=float)
    event_times = event_times[(event_times >= 0) & (event_times <= duration)]

    edges = np.arange(0.0, duration, scale_sec)
    if edges.size == 0 or edges[-1] < duration:
        edges = np.append(edges, duration)

    counts, _ = np.histogram(event_times, bins=edges)
    centers = (edges[:-1] + edges[1:]) / 2
    return centers, counts
