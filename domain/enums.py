from enum import StrEnum


class SignalType(StrEnum):
    NONE = "unknown"
    ECG = "ecg"
    EEG = "eeg"
    EMG = "emg"
    RESP = "resp"
    EOG = "eog"