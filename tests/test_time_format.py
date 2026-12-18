import datetime
import unittest

from utils.sleep_metrics import format_clock_time


class TestFormatClockTime(unittest.TestCase):
    def test_start_time(self):
        start = datetime.datetime(2026, 11, 30, 22, 0, 0)
        self.assertEqual(format_clock_time(start, 0), "22:00:00")

    def test_time_from_start(self):
        start = datetime.datetime(2026, 11, 30, 22, 0, 0)
        self.assertEqual(format_clock_time(start, 600), "22:10:00")

    def test_midnight_rollover(self):
        start = datetime.datetime(2026, 11, 30, 23, 50, 0)
        self.assertEqual(format_clock_time(start, 1200), "00:10:00")

    def test_custom_format(self):
        start = datetime.datetime(2026, 11, 30, 22, 0, 0)
        self.assertEqual(
            format_clock_time(start, 600, fmt="%H:%M"),
            "22:10",
        )


if __name__ == "__main__":
    unittest.main()
