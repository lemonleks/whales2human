"""Check the geometry without audio or a far-field assumption."""

import csv
import hashlib
from math import dist, hypot, sqrt
from pathlib import Path

ROOT = Path("01_data/ground_truth_optical/localization_optical_dataset.csv")
LENGTH = hypot(21.5, 30.29)
BASES = (51.3, hypot(LENGTH, 25.65), hypot(LENGTH, 25.65))
NORMAL = (1, -1, 1)


def load():
    pins = Path(__file__).resolve().parent.parent / "sparring-raw.sha256"
    expected = next(
        line.split()[0]
        for line in pins.read_text().splitlines()
        if line.split()[1] == str(ROOT)
    )
    table = Path("inputs") / ROOT
    assert hashlib.sha256(table.read_bytes()).hexdigest() == expected
    with table.open() as fp:
        return list(csv.DictReader(fp))


def check(row, speed):
    b = [
        float(row[f"B{key}_samples"]) * speed * 100 / 256000
        for key in ("01", "02", "12")
    ]
    slip = b[0] - b[1] + b[2]
    p = [value - slip * sign / 3 for value, sign in zip(b, NORMAL)]
    excess = max(0.0, max(abs(x) - d for x, d in zip(p, BASES)))
    lower = sqrt(slip**2 / 3 + 1.5 * excess**2)
    norm2 = (p[0] / 51.3) ** 2 + ((p[1] + p[2]) / (2 * LENGTH)) ** 2
    return lower, norm2


def main():
    table = load()
    observed = [
        float(table[1022][f"B{key}_samples"]) * 154100 / 256000
        for key in ("01", "02", "12")
    ]
    a, b, c = [dist((0, 1037), point) for point in ((0, 0), (51.3, 0), (25.65, LENGTH))]
    print(
        "row 1023 hypothetical nearest cm",
        f"{min(a, b, c):.5f}",
        "error cm",
        f"{dist((b - a, c - a, c - b), observed):.5f}",
    )
    for speed in (1541, 1500, 1450):
        print("speed", speed)
        bad = []
        groups = {"all": [], "optical": [], "name": [], "both": []}
        for i, row in enumerate(table, 1):
            floor, sq = check(row, speed)
            optical = float(row["optical_subset"]) == 1
            name = row["final_ID"] in ("Ali", "Daren")
            for group, keep in zip(groups, (True, optical, name, optical and name)):
                if keep:
                    groups[group].append(sq)
            if floor > 10:
                bad.append((i, optical and name, floor))
        for label, values in groups.items():
            print(
                label,
                len(values),
                "outside",
                sum(z > 1 for z in values),
                "max squared",
                f"{max(values):.6f}",
            )
        print("exclusions", len(bad), "named", sum(named for i, named, b in bad))
        for i, named, b in bad:
            print("row", i, "named", named, "bound cm", f"{b:.5f}")


if __name__ == "__main__":
    main()
