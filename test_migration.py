import csv
import io
import unittest
from decimal import Decimal
from migration import FIELDS, estimate


def budget(data, growth=20):
    return estimate(csv.DictReader(io.StringIO(",".join(FIELDS) + "\n" + data)), growth)


class MigrationTests(unittest.TestCase):
    def test_mix(self):
        self.assertEqual(budget("A,5,1,2,yes\nB,3.5,0.5,0,no"),
                         (2, 10, 6, 20, 2))

    def test_mail_does_not_consume_web_storage(self):
        self.assertEqual(budget("Shop,1,0.1,40,no", 0), (1, Decimal("1.1"), 0, 2, 40))

    def test_reject_missing_extra_and_invalid_fields(self):
        for data in ["", "A,1,2,0", "A,1,1,0,no,1", ",1,1,0,no", "A,1,NaN,0,no",
                     "A,1,2,-1,yes", "A,1,1,0,y", "A,1,1,0,no\n a,2,1,0,yes"]:
            with self.subTest(data=data), self.assertRaises(ValueError):
                budget(data)

    def test_require_units(self):
        with self.assertRaises(ValueError):
            estimate(csv.DictReader(io.StringIO("site,files_mb\na,4")), 5)

    def test_invalid_headroom(self):
        for growth in [-1, 101]:
            with self.assertRaises(ValueError):
                budget("A,1,1,0,no", growth)
