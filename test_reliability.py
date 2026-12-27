import io
import unittest
from reliability import summarise


def run_rows(text):
    return list(summarise(io.StringIO("series,outcome,ttfb_ms\n" + text)))


class ReliabilityTests(unittest.TestCase):
    def test_mixed(self):
        self.assertEqual(run_rows("A,ok,340\nA,reset,\nA,ok,310\nA,quic,\nA,ok,320"),
                         ["A | OK 3/5 (60.0%) | failures: quic=1, reset=1 | median successful TTFB: 320.0 ms"])

    def test_only_failures(self):
        self.assertIn("0/2 (0.0%)", run_rows("A,reset,\nA,timeout,")[0])
        self.assertIn("unavailable", run_rows("B,http_error,")[0])

    def test_independent_groups(self):
        a, b = run_rows("A,ok,1\nB,ok,500\nA,ok,4")
        self.assertIn("2.5 ms", a)
        self.assertIn("500.0 ms", b)

    def test_malformed(self):
        for row in ("", "X,bad,", "X,ok,", ",ok,10", "X,quic,10", "X,ok,5,2",
                    "X,reset", "X,ok,-1", "X,ok,0", "X,ok,inf", "X,ok,NaN", "X,ok,abc"):
            with self.subTest(row=row), self.assertRaises(ValueError):
                run_rows(row)

    def test_columns(self):
        with self.assertRaises(ValueError):
            list(summarise(io.StringIO("url,latency\nA,5")))


if __name__ == "__main__":
    unittest.main()
