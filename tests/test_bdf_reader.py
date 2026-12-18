import datetime
import unittest
from pathlib import Path

import pyedflib.data

from infrastructure.bdf_reader import (
    BdfReader,
    EdfLoadError,
    _parse_age,
    _parse_date,
    _parse_gender,
)


class FakeReader:
    code = ""
    name = ""
    sex = ""
    birthdate = ""
    additional = ""
    start = None
    file_duration = 0.0
    datarecords_in_file = 0
    datarecord_duration = 0.0

    def __init__(self, **values):
        for name, value in values.items():
            setattr(self, name, value)

    def getPatientCode(self):
        return self.code

    def getPatientName(self):
        return self.name

    def getSex(self):
        return self.sex

    def getBirthdate(self):
        return self.birthdate

    def getPatientAdditional(self):
        return self.additional

    def getStartdatetime(self):
        return self.start

    def getFileDuration(self):
        return self.file_duration


class BrokenReader(FakeReader):
    def getPatientCode(self):
        raise RuntimeError("broken header")

    def getPatientName(self):
        raise RuntimeError("broken header")

    def getSex(self):
        raise RuntimeError("broken header")

    def getBirthdate(self):
        raise RuntimeError("broken header")

    def getStartdatetime(self):
        raise RuntimeError("broken header")


class ParseDateTests(unittest.TestCase):
    def test_supported_formats(self):
        expected = datetime.date(2000, 7, 5)
        for raw in ("05-JUL-2000", "05 jul 2000", "2000-07-05", "05.07.2000"):
            with self.subTest(raw=raw):
                self.assertEqual(_parse_date(raw), expected)

    def test_two_digit_years(self):
        self.assertEqual(_parse_date("05-JUL-85"), datetime.date(1985, 7, 5))
        self.assertEqual(_parse_date("05-JUL-00"), datetime.date(2000, 7, 5))

    def test_invalid_values(self):
        for raw in ("", "X", "?", "2000-13-40", "not a date"):
            with self.subTest(raw=raw):
                self.assertIsNone(_parse_date(raw))


class ParseAgeTests(unittest.TestCase):
    def test_age_from_birthdate(self):
        start = datetime.datetime(2026, 9, 11, 16, 18, 40)
        self.assertEqual(_parse_age("05-SEP-1980", start), 46)
        self.assertEqual(_parse_age("12-SEP-1980", start), 45)

    def test_future_birthdate(self):
        start = datetime.datetime(2026, 9, 11)
        self.assertIsNone(_parse_age("07-FEB-2106", start))

    def test_age_as_number(self):
        self.assertEqual(_parse_age("45", None), 45)
        self.assertIsNone(_parse_age("150", None))
        self.assertIsNone(_parse_age("X", None))


class ParseGenderTests(unittest.TestCase):
    def test_supported_values(self):
        self.assertEqual(_parse_gender("M"), "Male")
        self.assertEqual(_parse_gender("Male"), "Male")
        self.assertEqual(_parse_gender("F"), "Female")
        self.assertEqual(_parse_gender("female"), "Female")

    def test_unknown_values(self):
        for raw in ("", "X", "?", "unknown"):
            with self.subTest(raw=raw):
                self.assertIsNone(_parse_gender(raw))


class ReadPatientTests(unittest.TestCase):
    def setUp(self):
        self.reader = BdfReader()
        self.start = datetime.datetime(2026, 9, 11, 16, 18, 40)

    def test_patient_fields(self):
        reader = FakeReader(
            code="PAT-1",
            name="Ivan Ivanov",
            sex="M",
            birthdate="05-SEP-1980",
            start=self.start,
        )

        patient = self.reader.read_patient(reader)

        self.assertEqual(patient.code, "PAT-1")
        self.assertEqual(patient.name, "Ivan Ivanov")
        self.assertEqual(patient.gender, "Male")
        self.assertEqual(patient.age, 46)
        self.assertIsNone(patient.bmi)

    def test_unknown_patient_fields(self):
        reader = FakeReader(
            code="X",
            name="",
            sex="X",
            birthdate="07-FEB-2106",
            start=self.start,
        )

        patient = self.reader.read_patient(reader)

        self.assertIsNone(patient.code)
        self.assertIsNone(patient.name)
        self.assertIsNone(patient.gender)
        self.assertIsNone(patient.age)
        self.assertIsNone(patient.bmi)

    def test_broken_header_does_not_raise(self):
        patient = self.reader.read_patient(BrokenReader())

        self.assertIsNone(patient.code)
        self.assertIsNone(patient.name)
        self.assertIsNone(patient.gender)
        self.assertIsNone(patient.age)
        self.assertIsNone(patient.bmi)


class ReadRecordInfoTests(unittest.TestCase):
    def setUp(self):
        self.reader = BdfReader()
        self.start = datetime.datetime(2026, 9, 11, 16, 18, 40)

    def test_start_end_duration(self):
        reader = FakeReader(start=self.start, file_duration=4181.0)

        info = self.reader.read_record_info(reader)

        self.assertEqual(info.start_time, self.start)
        self.assertEqual(info.duration, datetime.timedelta(seconds=4181))
        self.assertEqual(info.end_time, datetime.datetime(2026, 9, 11, 17, 28, 21))

    def test_duration_fallback(self):
        reader = FakeReader(
            start=self.start,
            file_duration=0.0,
            datarecords_in_file=10,
            datarecord_duration=1.5,
        )

        info = self.reader.read_record_info(reader)

        self.assertEqual(info.duration, datetime.timedelta(seconds=15))

    def test_missing_start_or_duration(self):
        reader = FakeReader(start=None, file_duration=0.0)

        info = self.reader.read_record_info(reader)

        self.assertIsNone(info.start_time)
        self.assertIsNone(info.end_time)
        self.assertIsNone(info.duration)


class LoadTests(unittest.TestCase):
    def test_missing_file(self):
        with self.assertRaises(EdfLoadError):
            BdfReader().load(Path("does-not-exist.edf"))

    def test_real_edf_file(self):
        path = pyedflib.data.get_generator_filename()

        patient, info = BdfReader().load(path)

        self.assertIsNotNone(patient)
        self.assertIsNotNone(info)
        self.assertIsNone(patient.code)
        self.assertIsNone(patient.name)
        self.assertIsNone(patient.gender)
        self.assertEqual(patient.age, 41)
        self.assertIsNone(patient.bmi)
        self.assertEqual(info.start_time, datetime.datetime(2011, 4, 4, 12, 57, 2))
        self.assertEqual(info.duration, datetime.timedelta(seconds=600))
        self.assertEqual(info.end_time, datetime.datetime(2011, 4, 4, 13, 7, 2))


if __name__ == "__main__":
    unittest.main()
