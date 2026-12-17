"""Local capacity estimates for a single workload or isolated hosting accounts."""
import argparse
import csv
import sys
from decimal import Decimal, InvalidOperation, ROUND_CEILING


def amount(value, field, *, allow_zero=False):
    try:
        n = Decimal(value or "")
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError(f"{field} must be a number") from None
    if not n.is_finite() or n < 0 or n > 10**9 or (n == 0 and not allow_zero):
        raise ValueError(f"check the range of {field}")
    return n


def ceil(n):
    return int(n.to_integral_value(rounding=ROUND_CEILING))


def plan(reader, buffer, accounts):
    if not 0 <= buffer <= 100:
        raise ValueError("extra capacity must be between 0 and 100 percent")
    factor = Decimal(100 + buffer) / 100
    fields = ["disk_gb"] if accounts else ["cores", "ram_gb", "disk_gb"]
    if reader.fieldnames != fields:
        raise ValueError("expected columns " + ",".join(fields))
    totals = {k: Decimal(0) for k in fields}
    count = 0
    for row in reader:
        count += 1
        if None in row:
            raise ValueError(f"unexpected column on line {reader.line_num}")
        for k in fields:
            n = amount(row[k], f"{k} on line {reader.line_num}", allow_zero=k == "cores")
            totals[k] = totals[k] + n if accounts else max(totals[k], n)
    if not count:
        raise ValueError("at least one data row is required")
    result = {k: ceil(v * factor) for k, v in totals.items()}
    if accounts:
        result["accounts"] = count
    else:
        result["cores"] = max(1, result["cores"])
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=["single", "accounts"])
    p.add_argument("csv_file")
    p.add_argument("--extra", type=int, default=25, help="percentage to add, default 25")
    args = p.parse_args()
    try:
        with open(args.csv_file, encoding="utf-8-sig", newline="") as f:
            result = plan(csv.DictReader(f, strict=True), args.extra, args.mode == "accounts")
    except (OSError, ValueError, csv.Error) as exc:
        print(f"Cannot calculate: {exc}", file=sys.stderr)
        return 2
    if args.mode == "accounts":
        print(f"{result['accounts']} accounts, {result['disk_gb']} GB pooled storage")
    else:
        print(f"{result['cores']} vCPU, {result['ram_gb']} GB RAM, {result['disk_gb']} GB storage")
    return 0


if __name__ == "__main__":
    sys.exit(main())
