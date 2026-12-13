"""Recompute the full scan using only Python's standard library."""
import csv
import gzip
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def counters():
    values = [None]  # height 0 is excluded
    with gzip.open(ROOT / "data/coinbase.csv.gz", "rt") as source:
        for row in csv.DictReader(source):
            raw = bytes.fromhex(row["scriptSig"])
            if int(row["height"]) != len(values) or raw[0] != 4 or len(raw) != 6 + raw[5] or raw[-1] >= 128:
                raise ValueError(f"Unexpected script or height at {len(values)}")
            values.append(int.from_bytes(raw[6:], "little"))
    if len(values) != 70001:
        raise ValueError("Incomplete interval")
    return values


def scan(values):
    runs = defaultdict(list)
    for h in range(2, len(values) - 1):
        left, middle, right = values[h-1:h+2]
        if right == left + 2:
            runs[middle - left - 1].append(h)
    return runs


def main():
    values = counters()
    runs = scan(values)
    with (ROOT / "scan.csv").open("w", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["middle height", "signed gap", "left", "middle", "right"])
        for gap, heights in sorted(runs.items()):
            for h in heights:
                writer.writerow([h, gap, *values[h-1:h+2]])
    print("Outer matches", sum(map(len, runs.values())), "zero gap", len(runs[0]))
    for minimum in (3, 4, 5):
        largest = max(g for g in runs if g > 0 and len(runs[g]) >= minimum)
        print("Minimum repeats", minimum, "largest positive gap", largest, runs[largest])


if __name__ == "__main__":
    main()
