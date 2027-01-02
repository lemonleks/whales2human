"""Rebuild from the pin-checked sheets. No imports from the primary analysis."""
from collections import Counter, defaultdict
from datetime import date, timedelta
from fractions import Fraction as F
import csv
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
import zipfile
import xlrd

YEAR = dict(zip([106, 114, 119, 61, 78, 85, 90], [2014]*3 + [2015]*4))


def estimate(label, day, gaps):
    # Nanosecond integer comparisons. Cell 0 = sharp quick, 3 = mild slow.
    if len(gaps) < 4:
        return
    x, y, z, t = gaps[:4]
    if x < 220000000 or y < 220000000 or z < 15000000 or z >= 160000000:
        return
    cell = 2 * (z * 6 >= x + y) + (t >= 130000000)
    yield label, day, cell, int(len(gaps) > 5)


def launch(root):
    seen = defaultdict(list)
    with (root / "S01/sperm-whale-dialogues.csv").open() as f:
        csv_rows = csv.reader(f)
        next(csv_rows)
        for i, row in enumerate(csv_rows, 2):
            day = int(row[0][2:5])
            if day not in YEAR:
                continue
            sensor = row[0][5]
            g = [round(F(t) * 10**9) for t in row[3:2+int(row[1])]]
            pool = seen[day, len(g)]
            if any(k != sensor and max(map(lambda x,y: abs(x-y), v, g), default=0)
                   <= 2000000 for k, v in pool):
                continue
            pool.append((sensor, g))
            d = date(YEAR[day], 1, 1) + timedelta(days=day-1)
            yield from estimate(str(i), d.isoformat(), g)


def archive(root):
    # Sheet index and numerical columns specific to the pinned release.
    with zipfile.ZipFile(root / "S82R/Results.xlsx") as book:
        with book.open("xl/worksheets/sheet1.xml") as source:
            for _, row in ET.iterparse(source, events=("end",)):
                if not row.tag.endswith("}row") or row.get("r") == "1":
                    continue
                cells = {c.get("r").rstrip("0123456789"): c.findtext("{*}v") for c in row}
                row.clear()
                if not cells.get("A"):
                    continue
                d = date(1899, 12, 30) + timedelta(days=int(float(cells["AX"])))
                if 2005 <= d.year <= 2012 and int(cells["C"]) >= 5:
                    values = [round(F(cells[k]) * 10**9) for k in "EFGH"]
                    # No other intervals needed besides known total length.
                    values.extend([None] * (int(cells["C"])-5))
                    yield from estimate(cells["A"], d.isoformat(), values)


def modern(root, historical=False):
    past = defaultdict(list)
    for path in sorted((root / "Remote").glob("CETI*.xls")):
        d = path.stem[:10]
        b = xlrd.open_workbook(file_contents=path.read_bytes())
        sheet = b.sheets()[0]
        for j in range(sheet.nrows):
            clicks = [v for v in sheet.row_values(j) if v != ""]
            dif = [round(10**6 * (v-u)) for u, v in zip(clicks, clicks[1:])]
            if min(dif, default=1) < 1:
                continue
            g = [k*1000 for k in dif]
            prev = past["*" if historical else d, len(g)]
            if historical:
                same = any(all(abs(u/10**9 - v/10**9) < .002 for u,v in zip(g,w))
                           for w in prev)
            else:
                same = any(max((abs(u-v) for u, v in zip(g,w)), default=0)
                           <= 2000000 for w in prev)
            if not same:
                prev.append(g)
                yield from estimate(f"{path.stem}:{j}", d, g)


def summarize(observations):
    total = Counter()
    wins = Counter()
    for _, _, k, y in observations:
        total[k] += 1
        wins[k] += y
    return [(wins[i], total[i]) for i in range(4)]


def gain(records, test):
    cells = summarize(records)
    probs = []
    for i, (hits, n) in enumerate(cells):
        other, count = cells[i ^ 1]
        probs.append((F(hits + other + 1, n + count + 2), F(hits + 1, n + 2)))
    differences = defaultdict(F)
    sizes = Counter(d for _, d, _, _ in test)
    raw = F(0)
    for _, d, k, y in test:
        a, b = probs[k]
        amount = (a - b) * (a + b - 2*y)
        differences[d] += amount / sizes[d]
        raw += amount
    return sum(differences.values()) / len(sizes), raw / len(test), differences


def reproduce(root):
    panels = [list(launch(root)), list(archive(root)), list(modern(root)),
              list(modern(root, True))]
    for rows in panels:
        print("groups", len(set(x[1] for x in rows)), "cells", summarize(rows))
    records = panels[0]
    for test in panels[1:]:
        pooled, raw, day = gain(records, test)
        erase = [(sum(day.values())-v) / (len(day)-1) for v in day.values()]
        models = [gain([r for r in records if r[1] != d], test)[0]
                  for d in sorted(set(r[1] for r in records))]
        print("group %.10f row %.10f positive %d/%d" %
              (pooled, raw, sum(v > 0 for v in day.values()), len(day)))
        print("omit test %.10f %.10f train %.10f %.10f" %
              (min(erase), max(erase), min(models), max(models)))
    return panels


if __name__ == "__main__":
    reproduce(Path(sys.argv[1]))
