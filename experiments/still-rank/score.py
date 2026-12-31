"""Compare coda length and prior movement on the published T-5072 cases."""
import csv
import hashlib
import sys
from collections import defaultdict
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
from statistics import mean


def checked(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Unexpected version of {path.name}")
    return data.decode("utf-8-sig").splitlines()


def credit(x, y):
    return Fraction(1, 2) if not x or not y else Fraction(int(x * y > 0))


def analyse(label, groups):
    print(label, "line1 line2 count prior growth (credits)")
    dates = defaultdict(list)
    for (date, tag), rows in sorted(groups.items()):
        rows.sort()
        if len(rows) < 2:
            print("singleton", date, tag, rows[0][1])
            continue
        _, lines, counts, prior, after = zip(*rows)
        pairs = list(combinations(range(len(rows)), 2))
        growth = [a - b for a, b in zip(after, prior)]

        def scores(k):
            shifted = counts[k:] + counts[:k]
            return [credit(shifted[i] - shifted[j], growth[i] - growth[j])
                    for i, j in pairs]

        results = []
        for (i, j), g in zip(pairs, scores(0)):
            y = after[i] - after[j]
            row = credit(counts[i] - counts[j], y), credit(prior[i] - prior[j], y), g
            print(tag, lines[i], lines[j], *row)
            results.append(row)
        rotations = [mean(scores(k)) for k in range(len(rows))]
        dates[date].append((list(map(mean, zip(*results))), rotations))
        print("tag", tag, len(pairs), "count ties",
              sum(counts[i] == counts[j] for i, j in pairs))

    daily = {}
    phases = []
    for date, tags in dates.items():
        values, shifts = zip(*tags)
        daily[date] = list(map(mean, zip(*values)))
        phases.extend([[s / len(tags) for s in offsets] for offsets in shifts])

    def report(name, values):
        a, b, g = map(mean, zip(*values))
        print(name, *(f"{float(x):.6f}" for x in (a, b, a-b, g)))

    print("date count prior gain growth")
    for d, v in daily.items():
        report(d, [v])
    report("all", daily.values())
    for d in daily:
        report("omit " + d, [daily[t] for t in daily if t != d])
    observed = sum(v[2] for v in daily.values())
    hits = [sum(p) >= observed for p in product(*phases)]
    print("rotations", sum(hits), len(hits), sum(hits) / len(hits))


table = checked(Path(__file__).resolve().parents[1] / "still-bouts/result.txt",
                "ddfc75cdac2b978e1b145fdbfc18c853cdf5c747e6acf1709b8ef1407bce7caa")
csv_rows = checked(Path(sys.argv[1]),
                   "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
source = dict(enumerate(csv.DictReader(csv_rows), 2))
dates = {}
groups = {key: defaultdict(list) for key in ("other", "wearer", "clear")}
for line in table:
    fields = line.split()
    if line.startswith("tag 20"):
        dates[fields[2]] = fields[1]
    if not line.startswith("case sw"):
        continue
    _, tag, number, role, clear, _, before, after, *_ = fields
    r = source[int(number)]
    assert r["Tag"] == tag and float(r["Focal"]) == int(role)
    end = float(r["TsTo"]) + float(r["Duration"])
    row = end, int(number), int(r["nClicks"]), abs(Fraction(before)), abs(Fraction(after))
    key = dates[tag], tag
    groups["other" if role == "0" else "wearer"][key].append(row)
    if role == "0" and clear == "1":
        groups["clear"][key].append(row)
for name, group in groups.items():
    analyse(name, group)
