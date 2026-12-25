import datetime
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

from domain.enums import SignalType
from domain.models import Patient, Record, RecordInfo
from services import sleep_classifier as classifier_module
from services.record_archive_reader import _load_metrics
from services.sleep_classifier import SleepClassifier
from utils.export import CLASSIFIER_VERSION, METRICS_FILENAME, get_cache_version, load_cache

EEG_NAME = "C4-M1"
EOG_NAME = "EOGR-EOGL"
FS = 256


class FakePeriods:
    """Минимальная замена результата find_periods() с API pandas.DataFrame."""

    def __init__(self, rows):
        self._rows = list(rows)

    def iterrows(self):
        for index, row in enumerate(self._rows):
            yield index, row


class FakeHypnogram:
    """Минимальная замена yasa.Hypnogram для проверки сборки RawArray."""

    def __init__(self, values=(0, 4, 4, 1), freq="30s"):
        self.freq = freq
        self._values = list(values)

    def find_periods(self, threshold="0sec"):
        rows = [
            {"start": i, "length": 1, "values": value}
            for i, value in enumerate(self._values)
        ]
        return FakePeriods(rows)


class StubAppData:
    def __init__(self, root: Path):
        self.path_to_records = root / "records"
        self.path_to_records.mkdir(parents=True, exist_ok=True)


class CapturingSleepStaging:
    """Перехватывает Raw и аргументы YASA, не запуская модель."""

    captured = None

    def __init__(self, raw, eeg_name=None, eog_name=None, **kwargs):
        CapturingSleepStaging.captured = {
            "raw": raw,
            "eeg_name": eeg_name,
            "eog_name": eog_name,
        }

    def predict(self):
        return FakeHypnogram()


def make_records(eeg_signal=None, eog_signal=None, fs_eeg=FS, fs_eog=FS):
    if eeg_signal is None:
        eeg_signal = np.sin(2 * np.pi * 10 * np.arange(FS * 4) / FS)
    if eog_signal is None:
        eog_signal = np.cos(2 * np.pi * 2 * np.arange(FS * 4) / FS)
    return {
        EEG_NAME: Record(SignalType.EEG, EEG_NAME, fs_eeg, np.asarray(eeg_signal)),
        EOG_NAME: Record(SignalType.EOG, EOG_NAME, fs_eog, np.asarray(eog_signal)),
    }


class SleepClassifierTests(unittest.TestCase):
    def setUp(self):
        self.classifier = SleepClassifier(StubAppData(Path(tempfile.mkdtemp())))
        CapturingSleepStaging.captured = None
        self.staging_patcher = patch.object(classifier_module, "SleepStaging", CapturingSleepStaging)
        self.staging_patcher.start()
        self.addCleanup(self.staging_patcher.stop)

    def test_classify_uses_separate_eeg_and_eog_signals(self):
        eeg = np.sin(2 * np.pi * 10 * np.arange(FS * 4) / FS)
        eog = np.linspace(-1.0, 1.0, FS * 4)
        records = make_records(eeg, eog)

        stages = self.classifier.classify(records)

        captured = CapturingSleepStaging.captured
        self.assertIsNotNone(captured)
        raw = captured["raw"]
        np.testing.assert_allclose(raw.get_data()[0], eeg)
        np.testing.assert_allclose(raw.get_data()[1], eog)
        self.assertFalse(np.array_equal(raw.get_data()[0], raw.get_data()[1]))
        self.assertEqual(raw.ch_names, [EEG_NAME, EOG_NAME])
        self.assertEqual(raw.get_channel_types(), ["eeg", "eog"])
        self.assertEqual(raw.info["sfreq"], FS)
        self.assertEqual(captured["eeg_name"], EEG_NAME)
        self.assertEqual(captured["eog_name"], EOG_NAME)
        self.assertEqual(stages["WAKE"], [(0.0, 30.0)])
        self.assertEqual(stages["REM"], [(30.0, 60.0), (60.0, 90.0)])
        self.assertEqual(stages["N1"], [(90.0, 120.0)])

    def test_classify_rejects_different_sampling_rates(self):
        with self.assertRaisesRegex(ValueError, "Разная частота оцифровки"):
            self.classifier.classify(make_records(fs_eog=128))

    def test_classify_rejects_invalid_signals(self):
        cases = [
            ("нулевая частота", make_records(fs_eeg=0)),
            ("пустой сигнал", make_records(eeg_signal=np.array([]))),
            ("двумерный сигнал", make_records(eog_signal=np.zeros((2, FS * 4)))),
            ("NaN в сигнале", make_records(eeg_signal=np.full(FS * 4, np.nan))),
            ("разная длина", make_records(eog_signal=np.zeros(FS * 3))),
        ]
        for label, records in cases:
            with self.subTest(label=label):
                with self.assertRaises(ValueError):
                    self.classifier.classify(records)

    def test_classify_rejects_missing_channel(self):
        records = make_records()
        del records[EOG_NAME]
        with self.assertRaisesRegex(ValueError, EOG_NAME):
            self.classifier.classify(records)

    def test_to_report_keeps_unknown_stage(self):
        stages = self.classifier._to_report(FakeHypnogram(values=(0, 99, 4)))
        self.assertEqual(stages["UNKNOWN"], [(30.0, 60.0)])
        self.assertEqual(stages["WAKE"], [(0.0, 30.0)])

    def test_epoch_seconds_supports_common_formats(self):
        cases = [
            ("30s", 30.0),
            ("30S", 30.0),
            ("15s", 15.0),
            ("1min", 60.0),
            (datetime.timedelta(seconds=30), 30.0),
            (type("Freq", (), {"total_seconds": lambda self: 30.0})(), 30.0),
            (np.timedelta64(30, "s"), 30.0),
        ]
        for freq, expected in cases:
            with self.subTest(freq=freq):
                self.assertEqual(classifier_module._epoch_seconds(freq), expected)

    def test_epoch_seconds_rejects_invalid_format(self):
        with self.assertRaisesRegex(ValueError, "Unsupported hypnogram freq format"):
            classifier_module._epoch_seconds("half-minute")

    def test_process_data_writes_versioned_cache(self):
        app_data = StubAppData(Path(tempfile.mkdtemp()))
        classifier = SleepClassifier(app_data)
        info = RecordInfo(
            filename="rec1",
            start_time=datetime.datetime(2026, 1, 1, 23, 0),
            end_time=datetime.datetime(2026, 1, 2, 0, 0),
            duration=datetime.timedelta(hours=1),
        )
        patient = Patient(name="Тест", gender=None)

        eeg = np.sin(2 * np.pi * 10 * np.arange(FS * 4) / FS)
        eog = np.linspace(-1.0, 1.0, FS * 4)
        records = [
            Record(SignalType.EEG, EEG_NAME, FS, eeg),
            Record(SignalType.EOG, EOG_NAME, FS, eog),
        ]

        with patch.object(classifier_module, "SleepStaging", CapturingSleepStaging):
            classifier.process_data(patient, info, records)

        cache_path = app_data.path_to_records / "rec1" / METRICS_FILENAME
        self.assertEqual(get_cache_version(cache_path), CLASSIFIER_VERSION)
        with cache_path.open("r", encoding="utf-8") as file:
            raw_cache = json.load(file)
        self.assertEqual(raw_cache["channels"], [EEG_NAME, EOG_NAME])
        self.assertEqual(raw_cache["classifier_version"], CLASSIFIER_VERSION)

        hypno = load_cache(cache_path)
        self.assertNotIn("classifier_version", hypno)
        self.assertNotIn("patient", hypno)
        self.assertEqual(hypno["REM"], [(30.0, 60.0), (60.0, 90.0)])

        np.testing.assert_allclose(CapturingSleepStaging.captured["raw"].get_data()[1], eog)

    def test_stale_cache_is_not_used_as_metrics(self):
        record_dir = Path(tempfile.mkdtemp()) / "rec1"
        record_dir.mkdir()
        cache_path = record_dir / METRICS_FILENAME
        cache_path.write_text(
            json.dumps({"REM": [[0, 3600]], "classifier_version": CLASSIFIER_VERSION - 1}),
            encoding="utf-8",
        )
        self.assertIsNone(get_cache_version(cache_path))
        self.assertIsNone(_load_metrics(record_dir))

        cache_path.write_text(
            json.dumps({"REM": [[0, 3600]], "classifier_version": CLASSIFIER_VERSION}),
            encoding="utf-8",
        )
        self.assertEqual(get_cache_version(cache_path), CLASSIFIER_VERSION)
        self.assertEqual(_load_metrics(record_dir), 3600.0)


if __name__ == "__main__":
    unittest.main()
