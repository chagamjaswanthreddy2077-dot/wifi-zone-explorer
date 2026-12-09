import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from wifi_client import parse_readings, process_csv, rank_readings, validate_readings
from wifi_stats import summarize_readings


PROJECT = Path(__file__).resolve().parents[1]
HEADER = "wifi1,wifi2,wifi3,wifi4,wifi5,wifi6,wifi7\n"


class WifiTests(unittest.TestCase):
    def csv_output(self, path):
        output = io.StringIO()
        with redirect_stdout(output):
            process_csv(path)
        return output.getvalue()

    def test_valid_readings(self):
        readings = parse_readings(["-45", "-61", "-70", "-55", "-80", "-65", "-73"])
        self.assertEqual(readings, [-45, -61, -70, -55, -80, -65, -73])
        self.assertIsNone(validate_readings(readings))
        self.assertEqual(rank_readings(readings), ((1, -45), (5, -80)))

    def test_invalid_readings(self):
        cases = [
            (["-45"] * 6, "Expected 7 readings, got 6."),
            ([""] + ["-45"] * 6, "Wi-Fi 1 is missing a reading."),
            (["bad"] + ["-45"] * 6, "Wi-Fi 1 must be an integer. Got 'bad'."),
        ]
        for values, expected in cases:
            with self.subTest(values=values):
                with self.assertRaises(ValueError) as error:
                    parse_readings(values)
                self.assertEqual(str(error.exception), expected)

    def test_range(self):
        self.assertIsNone(validate_readings([-100, 0, -50, -60, -70, -80, -90]))
        for value in (-101, 1):
            with self.subTest(value=value):
                with self.assertRaises(ValueError) as error:
                    validate_readings([value] + [-50] * 6)
                self.assertEqual(
                    str(error.exception),
                    f"Wi-Fi 1 must be between -100 and 0. Got {value}.",
                )

    def test_ties(self):
        strongest, weakest = rank_readings([-45, -45, -70, -55, -80, -65, -80])
        self.assertEqual(strongest, (1, -45))
        self.assertEqual(weakest, (5, -80))

    def test_summary(self):
        summary = summarize_readings([
            [-45, -61, -70, -55, -80, -65, -73],
            [-60, -42, -72, -59, -81, -67, -74],
        ])
        self.assertEqual(len(summary), 7)
        self.assertEqual(summary[0], (2, -60, -45, -52.5))
        self.assertEqual(summary[1], (2, -61, -42, -51.5))
        self.assertEqual(summary[4], (2, -81, -80, -80.5))

    def test_mixed_csv(self):
        output = self.csv_output(PROJECT / "sample_readings.csv")
        self.assertIn("Line 2: Strongest Wi-Fi 1 (-45)", output)
        self.assertIn("Line 3: Wi-Fi 2 must be an integer. Got 'bad'.", output)
        self.assertIn("Line 4: Strongest Wi-Fi 2 (-42)", output)
        self.assertIn("Wi-Fi 1: count=2, min=-60, max=-45, mean=-52.50, missing=0", output)

    def test_missing_csv(self):
        output = self.csv_output(PROJECT / "sample_missing.csv")
        self.assertIn("Line 3: Wi-Fi 2 is missing a reading.", output)
        self.assertIn("Wi-Fi 2: count=1, min=-61, max=-61, mean=-61.00, missing=1", output)

    def test_invalid_csv_headers(self):
        cases = [
            ("", "The CSV file is empty."),
            ("wifi1,wifi2\n", f"The CSV header must be {HEADER.strip()}."),
            (HEADER, "The CSV has a header but no data rows."),
        ]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "input.csv"
            for content, expected in cases:
                with self.subTest(content=content):
                    path.write_text(content, encoding="utf-8")
                    with self.assertRaises(ValueError) as error:
                        self.csv_output(path)
                    self.assertEqual(str(error.exception), expected)

    def test_wrong_column_count_in_csv_row(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "input.csv"
            path.write_text(HEADER + "-45,-61\n", encoding="utf-8")
            output = self.csv_output(path)

        self.assertIn("Line 2: Expected 7 readings, got 2.", output)
        self.assertIn("Wi-Fi 1: count=0", output)