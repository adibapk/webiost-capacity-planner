"""Budget for a multi-site move using aggregate sizes only, with no network access."""
import argparse
import csv
import sys
from decimal import Decimal
from planner import amount, ceil

FIELDS = ["site", "files_gb", "database_gb", "mail_gb", "staging"]


def estimate(rows, growth):
    if not 0 <= growth <= 100:
        raise ValueError("growth must be between 0 and 100")
    if rows.fieldnames != FIELDS:
        raise ValueError("expected columns " + ",".join(FIELDS))
    live = staged = mail = Decimal(0)
    names = set()
    for line, row in enumerate(rows, 2):
        name = (row["site"] or "").strip().casefold()
        flag = (row["staging"] or "").strip().lower()
        if not name or name in names or None in row or flag not in ("yes", "no"):
            raise ValueError(f"check unique site label, columns and staging on row {line}")
        names.add(name)
        size = amount(row["files_gb"], "files_gb") + amount(row["database_gb"], "database_gb")
        mail += amount(row["mail_gb"], "mail_gb", allow_zero=True)
        live += size
        if flag == "yes":
            staged += size
    if not names:
        raise ValueError("add at least one site")
    target = ceil((live + staged) * (100 + growth) / 100)
    return len(names), live, staged, target, mail


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("csv_file")
    cli.add_argument("--growth", type=int, default=20, help="website growth percent (default 20)")
    args = cli.parse_args()
    try:
        with open(args.csv_file, newline="", encoding="utf-8-sig") as f:
            count, live, staged, target, mail = estimate(csv.DictReader(f, strict=True), args.growth)
    except (OSError, ValueError, csv.Error) as exc:
        print(exc, file=sys.stderr)
        return 2
    print(f"{count} live sites using {live:g} GB, plus {staged:g} GB for preview copies")
    print(f"Website storage including {args.growth}% growth: {target} GB")
    print(f"Mail to move separately: {mail:g} GB")
    print("Confirm staging quotas, backups and mailbox limits separately.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
