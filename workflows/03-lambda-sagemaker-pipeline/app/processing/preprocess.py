"""Processing step 1: drop incomplete rows and write one clean CSV for training."""

import csv
import glob
import os

INPUT_DIR = os.environ.get("INPUT_DIR", "/opt/ml/processing/input")
OUTPUT_DIR = os.environ.get("OUTPUT_DIR", "/opt/ml/processing/output")


def main() -> None:
    rows, header = [], None
    for path in sorted(glob.glob(os.path.join(INPUT_DIR, "*.csv"))):
        with open(path, newline="") as handle:
            reader = csv.DictReader(handle)
            header = header or reader.fieldnames
            rows.extend(row for row in reader if all(row[name] not in ("", None) for name in header))
    if not rows:
        raise ValueError("no complete rows after cleaning")

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(os.path.join(OUTPUT_DIR, "clean.csv"), "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=header)
        writer.writeheader()
        writer.writerows(rows)
    print(f"kept {len(rows)} rows")


if __name__ == "__main__":
    main()
