"""Independent guard check using stored XLSX decimals. Python standard library."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

SHA = "8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e"
SYSTEMATIC = "systematic recordings"
FIRST = "1st clicks"
W = D(".05")


def load(path):
    """B is protocol, D is file name and E is TOA in this pinned release."""
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Unexpected S120 workbook")
    groups = defaultdict(set)
    years = {}
    by_sheet = defaultdict(set)
    with ZipFile(path) as z:
        strings = ["".join(e.itertext()) for e in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        for i in range(1, 8):
            with z.open(f"xl/worksheets/sheet{i}.xml") as stream:
                for _, row in ET.iterparse(stream):
                    if not row.tag.endswith("}row"):
                        continue
                    fields = {}
                    for c in row:
                        v = c.findtext("{*}v")
                        if v is not None:
                            fields[c.get("r")[0]] = strings[int(v)] if c.get("t") == "s" else v
                    row.clear()
                    if fields.get("E") == "TOA" or not fields:
                        continue
                    p = fields["B"].strip().lower()
                    assert p in (SYSTEMATIC, FIRST)
                    k = p, fields["D"].strip()
                    t = D(fields["E"])
                    assert t.is_finite() and t >= 0
                    groups[k].add(t)
                    if p == SYSTEMATIC:
                        by_sheet[i, k].add(t)
                    year = int(fields["A"])
                    assert years.setdefault(k, year) == year
    return groups, years, by_sheet


def interior(data, period):
    """Keep a mark only if its centered period fits between the extrema."""
    a, b = min(data), max(data)
    half = D(period) / 2
    for t in data:
        centre = (t + half) // period * period
        if centre >= period and a <= centre - half and centre + half <= b:
            yield t


def shifted(data, radius):
    """Wrap around at zero by sorting three copies of the phases."""
    phases = sorted(t % 10 for t in data)
    x = [p + offset for offset in (-10, 0, 10) for p in phases]
    out = []
    for k in range(100):
        c = D(k) / 10
        out.append(bisect_left(x, c + radius) - bisect_right(x, c - radius))
    return out


def summary(data):
    phases = [t % 10 for t in data]
    low = min(phases) * 1000
    high = (10 - max(phases)) * 1000
    print("  marks, <50 ms, =50 ms, nearest after/before ms",
          len(data), sum(min(p, 10-p) < W for p in phases),
          sum(min(p, 10-p) == W for p in phases), f"{low:.9f}", f"{high:.9f}")


def periods(rows):
    for half in (5, 10):
        for scope in ("all", "whole"):
            times = [t for data in rows
                     for t in (data if scope == "all" else interior(data, 2*half))]
            phase = [t % (2*half) for t in times]
            even = sum(p < W or p > 2*half - W for p in phase)
            odd = sum(abs(p - half) < W for p in phase)
            print("  period, scope, marks, hits at 0, hits at half-period",
                  2*half, scope, len(times), even, odd)


def grid(data):
    for tol in (D("1e-9"), D("1e-6")):
        hit = fail = on = off = 0
        for t in data:
            u = t * 48000
            edge = min(t % 10, 10 - t % 10) < W
            if abs(u - round(u)) <= 48000*tol:
                on += 1
                hit += int(edge)
            else:
                off += 1
                fail += int(edge)
        print("  grid tolerance s, on, on hits, off, off hits", tol, on, hit, off, fail)


def capacity(rows):
    busy = []
    files = 0
    shortest = []
    for data in rows:
        v = list(Counter(t // 10 for t in data).values())
        busy.extend(v)
        files += int(max(v)>30)
        seq = sorted(data)
        shortest.extend(b-a for a, b in zip(seq, seq[1:]))
    print("  occupied blocks, peak count, blocks and files >30, above 60",
          len(busy), max(busy), sum(n>30 for n in busy), files, sum(n>60 for n in busy))
    print("  adjacent pairs, shortest ms, below 25 ms less 1 ns", len(shortest),
          f"{min(shortest)*1000:.9f}", sum(x < D(".024999999") for x in shortest))


def main(path):
    data, years, by_sheet = load(path)
    for mode in (SYSTEMATIC, FIRST, "first-exclusive"):
        keys = sorted(k for k in data if k[0] == mode or
                      (mode == "first-exclusive" and (SYSTEMATIC, k[1]) not in data))
        rows = [data[k] for k in keys]
        full = [t for row in rows for t in row]
        part = [t for row in rows for t in interior(row, 10)]
        print(mode, "files", len(keys))
        summary(full)
        for yr in sorted({years[k] for k in keys}):
            print("  year", yr)
            summary([t for k in keys if years[k] == yr for t in data[k]])
        for width in (D(".042"), W):
            vector = shifted(part, width)
            print("  radius s, inner, hits, min and sum of controls",
                  width, len(part), vector[0], min(vector[1:]), sum(vector[1:]))
        periods(rows)
        grid(full)
        if mode == SYSTEMATIC:
            capacity(rows)
            print("  separate sheets")
            capacity(by_sheet.values())


if __name__ == "__main__":
    main(Path(sys.argv[1]))
