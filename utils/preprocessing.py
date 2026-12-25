import copy
import logging
from pathlib import Path

import mne.io
from mne.io.edf.edf import RawBDF

from domain.enums import SignalType

anodes = ['TrSens+', 'EMGL', 'EOGR', 'ECG', 'F4', 'C4', 'O2', 'F3', 'C3', 'O1']
cathodes = ['TrSens-', 'EMGR', 'EOGL', 'M1', 'M1', 'M1', 'M1', 'M2', 'M2', 'M2']
ch_names = ['TrSens', 'CHIN', 'EOGR-EOGL', 'ECG-M1', 'C4-M1', 'F4-M1', 'O2-M1', 'F3-M2', 'C3-M2', 'O1-M2']
eeg_chs = [ 'C4-M1', 'F4-M1', 'O2-M1', 'F3-M2', 'C3-M2', 'O1-M2']
eog_ch = ['EOGR-EOGL']
ecg_ch = ['ECG-M1']
emg_ch = ['CHIN']
trsens = ['TrSens+', 'TrSens-']
emgs = ['EMGL', 'EMGR']
ecgs = ['ECG']
eogs = ['EOGL', 'EOGR']
eegs = ['M1', 'M2', 'F3','F4', 'C3', 'C4','O1', 'O2']

ch_renamed = {
    'Fp1': 'TrSens+',
    'Fp2': 'TrSens-',
    'P3': 'EMGL',
    'P4': 'EOGL',
    'T3': 'EMGR',
    'T4': 'EOGR',
    'F8': 'ECG',
    'A1': 'M1',
    'A2': 'M2',
    'Fz': 'O2',
}

logger = logging.getLogger(__name__)

def define_signal_type(label: str) -> SignalType:
    if label.lower() in ["trsens"]:
        return SignalType.RESP
    if label.lower() in ["chin"]:
        return SignalType.EMG
    if label.lower() in ["eogr-eogl"]:
        return SignalType.EOG
    if label.lower() in ["ecg-m1"]:
        return SignalType.ECG
    if label.lower() in ["c4-m1", "f4-m1", "o2-m1", "f3-m2", "c3-m2", "o1-m2"]:
        return SignalType.EEG
    return SignalType.NONE

def preprocessing(path_to_bdf: Path) -> RawBDF | None:
    """ предобработка файла с полисомнографией """
    if path_to_bdf.suffix == ".bdf":
        raw = mne.io.read_raw_bdf(path_to_bdf, preload=True)
    else:
        return None

    # удаление из ch_renamed отсутствующих каналов
    not_use_ch_names_in_mapping = set(ch_renamed.keys()) - set(raw.ch_names)
    ch_renamed_try = copy.copy(ch_renamed)
    for ch_name in not_use_ch_names_in_mapping:
        logger.info(f"Не обнаружен канал: {ch_name}")
        ch_renamed_try.pop(ch_name)

    # переименование каналов и применение фильтрации
    raw.rename_channels(ch_renamed_try)
    raw.notch_filter(
        freqs=50, method="fir", filter_length="auto", phase="zero", fir_window="hamming", fir_design="firwin",
        trans_bandwidth=2.5, n_jobs=1
    )

    # фильтрация
    raw_filt = raw.copy()
    raw_filt.filter(l_freq=0.05, h_freq=None, picks=trsens, verbose='error')
    raw_filt.filter(l_freq=5.0, h_freq=None, picks=emgs, verbose='error')
    raw_filt.filter(l_freq=0.5, h_freq=30, picks=ecgs, verbose='error')
    raw_filt.filter(l_freq=0.5, h_freq=35, picks=eogs, verbose='error')
    raw_filt.filter(l_freq=0.5, h_freq=35, picks=eegs, verbose='error')

    # биполярный референс
    raw_bip = raw_filt.copy()

    raw_bip = mne.set_bipolar_reference(
        raw_bip,
        anode=anodes,
        cathode=cathodes,
        ch_name=ch_names,
        drop_refs=True,
        verbose=False
    )

    # в итоговую запись попадают только каналы биполярной монтажи;
    # остальные (например, F7/T5/T6) могут быть константными и портить BDF-заголовок
    unused_channels = [name for name in raw_bip.ch_names if name not in ch_names]
    if unused_channels:
        logger.info("Удаление неиспользуемых каналов: %s", ", ".join(unused_channels))
    raw_bip = raw_bip.pick(ch_names)

    return raw_bip

