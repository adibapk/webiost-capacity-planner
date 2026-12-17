import csv
from io import StringIO
import unittest

from planner import plan


def estimate(data, extra=25, accounts=False):
    return plan(csv.DictReader(StringIO(data)), extra, accounts)


class Estimates(unittest.TestCase):
    def test_independent_peaks(self):
        self.assertEqual(estimate("cores,ram_gb,disk_gb\n2.4,4,40\n0.9,6.3,34\n"),
                         {"cores": 3, "ram_gb": 8, "disk_gb": 50})

    def test_accounts_sum_only_disk(self):
        self.assertEqual(estimate("disk_gb\n5\n9.5\n3\n", accounts=True),
                         {"accounts": 3, "disk_gb": 22})

    def test_no_integer_overrounding(self):
        self.assertEqual(estimate("disk_gb\n0.1\n0.7\n", accounts=True)["disk_gb"], 1)

    def test_idle_sample(self):
        self.assertEqual(estimate("cores,ram_gb,disk_gb\n0,1,2", 0)["cores"], 1)

    def test_bad_rows(self):
        for raw in ["", "-2", "NaN", "Infinity", "abc", "5,7", "0"]:
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                estimate("disk_gb\n" + raw, accounts=True)

    def test_modes_and_bounds(self):
        with self.assertRaises(ValueError):
            estimate("disk_gb\n10")
        for extra in [-1, 101]:
            with self.assertRaises(ValueError):
                estimate("disk_gb\n10", extra, True)


if __name__ == "__main__":
    unittest.main()
