"""Summarise attempted page loads offline. Python 3.9+, standard library only."""
import argparse
import csv
from collections import Counter
from decimal import Decimal, InvalidOperation
from statistics import median

FIELDS = ["series", "outcome", "ttfb_ms"]
OUTCOMES = {"ok", "reset", "quic", "timeout", "http_error", "other"}


def summarise(stream):
    rows = csv.DictReader(stream)
    if rows.fieldnames != FIELDS:
        raise ValueError("expected " + ",".join(FIELDS))
    groups = {}
    for row in rows:
        line = rows.line_num
        if None in row or None in row.values():
            raise ValueError(f"line {line}: expected three columns")
        series, outcome, latency = (row[k].strip() for k in FIELDS)
        if not series or outcome not in OUTCOMES:
            raise ValueError(f"line {line}: missing group or unknown outcome")
        counts, times = groups.setdefault(series, (Counter(), []))
        counts[outcome] += 1
        if outcome == "ok":
            try:
                value = Decimal(latency)
            except InvalidOperation:
                raise ValueError(f"line {line}: expected TTFB in ms") from None
            if not value.is_finite() or not 0 < value <= 86400000:
                raise ValueError(f"line {line}: expected a positive TTFB up to one day")
            times.append(value)
        elif latency:
            raise ValueError(f"line {line}: leave TTFB empty for failed loads")
    if not groups:
        raise ValueError("no attempted loads")
    for name, (counts, times) in groups.items():
        total = sum(counts.values())
        failures = ", ".join(f"{k}={counts[k]}" for k in sorted(counts) if k != "ok")
        timing = f"{median(times):.1f} ms" if times else "unavailable"
        yield (f"{name} | OK {len(times)}/{total} ({100 * len(times) / total:.1f}%)"
               f" | failures: {failures or 'none'} | median successful TTFB: {timing}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file")
    args = parser.parse_args()
    try:
        with open(args.csv_file, encoding="utf-8-sig", newline="") as stream:
            for line in summarise(stream):
                print(line)
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
