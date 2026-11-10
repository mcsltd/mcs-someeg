import mne
import numpy as np
import pandas as pd
from yasa import SleepStaging, Hypnogram

from domain.models import Record



class SleepClassifier:
    """ Классификатор стадий сна """
    SLEEP_STAGES = ("WAKE", "N1", "N2", "N3", "REM", "ART", "UNS")

    def __init__(self):
        pass

    def classify(self, records: list[Record], ch_name: str = "C4-M1") -> dict:
        """ классификация стадий сна по записям records и названию канала ch_name """
        for rec in records:
            if rec.channel_name == ch_name:
                samples = np.asarray(rec.signal, dtype=np.float64).reshape(1, -1)
                raw = mne.io.RawArray(
                    samples, mne.create_info([ch_name], rec.fs, ch_types="eeg"), verbose=False,
                )
                hypno = SleepStaging(raw, eeg_name=ch_name).predict()
                hypno_stages = self._to_report(hypno)
                return hypno_stages
        return None

    def _to_report(self, hypno: Hypnogram) -> dict:
        """ получение структуры с отчётом """
        epoch_seconds = float(pd.Timedelta(hypno.freq).total_seconds())
        stages: dict[str, list[tuple[float, float]]] = {stage: [] for stage in self.SLEEP_STAGES}

        for _, row in hypno.find_periods(threshold="0sec").iterrows():
            onset = float(row["start"]) * epoch_seconds
            stages[str(row["values"])].append((onset, onset + float(row["length"]) * epoch_seconds))

        return stages

    def load_bdf(self, path_to_bdf: str):
        """ загрузка bdf файла и расчёт метрик """
