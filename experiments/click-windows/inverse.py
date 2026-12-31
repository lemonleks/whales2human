"""Independent bound in boat seconds. Integer arithmetic and one vote per tag mark."""
from collections import defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import sys

import openpyxl

PINS = (
    "8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e",
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
)
SEC = 10**18
PPM = 10**6
ERR = SEC//100


def ticks(x):
    t = Decimal(str(x))*SEC
    assert int(t) == t
    return int(t)


def inputs(book, table, tags):
    for p, check in zip((book, table, tags), PINS):
        if sha256(p.read_bytes()).hexdigest() != check:
            raise ValueError("Unexpected source release")
    files = defaultdict(set)
    w = openpyxl.load_workbook(book, data_only=True, read_only=True)
    for _, kind, _, name, t, *_ in w["F&U"].iter_rows(min_row=2, values_only=True):
        if kind.strip().lower() == "systematic recordings" and name.strip().startswith("D15_20150331_"):
            files[name.strip()[-6:]].add(ticks(t))
    w.close()
    assert len(files) == 12 and len(files["195623"]) == 549 and len(files["165950"]) == 431
    assert min(min(v) for v in files.values()) > 0 and max(max(v) for v in files.values()) < 1000*SEC
    with table.open(encoding="utf-8") as f:
        r = list(csv.DictReader(f))[2161]
    zero = ticks(r["TsTo"]) + sum(ticks(r[f"ICI{i}"]) for i in range(1, 13)) - (3600+19*60+49)*SEC
    assert zero == ticks("24282.5921618")
    with tags.open(encoding="utf-8") as f:
        c = sorted(ticks(l.split()[1])-zero for l in f if '"sw15_090c"' in l)
    gap = [t for t in c if -20*SEC <= t <= 30*SEC]
    assert len(gap) == 110
    return files, gap


def upper(gap, boat, a, b, width):
    """At scales s in [a/PPM, b/PPM], bound h=d/s in x-(t±ERR)/s."""
    # Multiply h by a*b so that both endpoint calculations are integral.
    den = a*b
    assert 0 < a <= b
    ranges = [(y*den, y*den) for y in boat]
    if width is not None:
        # Any observed match gives -31 < h < 1021. Otherwise translate
        # h to [40,50) by grid periodicity. In either case 1100 suffices.
        ranges += [((i*10*SEC-width)*den, (i*10*SEC+width)*den) for i in range(111)]
    ranges.sort()
    events = []
    for t in gap:
        lo = min(-(t+ERR)*PPM*a, -(t+ERR)*PPM*b)
        hi = max(-(t-ERR)*PPM*a, -(t-ERR)*PPM*b)
        left, right = None, None
        for x, y in ranges:
            start, end = x+lo, y+hi
            if left is None:
                left, right = start, end
            elif start > right:
                # Merge per mark before counting. At ties, even (start)
                # sorts before odd (end), preserving exact contacts.
                events.extend((2*left, 2*right+1))
                left, right = start, end
            else:
                right = max(right, end)
        events.extend((2*left, 2*right+1))
    active = best = 0
    for v in sorted(events):
        active += 1 - 2*(v % 2)
        best = max(best, active)
    assert active == 0
    return best


def bound(gap, boat, width, step=1000, start=996000, end=1004000):
    best = 0
    for r in range(start, end, step):
        n = upper(gap, boat, r, r+step, width)
        if n > 43 and step >= 10:
            n = bound(gap, boat, width, step//10, r, r+step)
        best = max(best, n)
    return best


def main(*paths):
    files, gap = inputs(*paths)
    print("Gap", len(gap), "files", len(files))
    witness = sum(any(abs(PPM*(t+ticks("97.171")) - 999710*y) <= PPM*ERR
                      for y in files["195623"]) for t in gap)
    print("Direct witness at -290 ppm and 97.171 s", witness)
    print("Only edge intervals, 50 ms, upper", bound(gap, [], SEC//20))
    print("File, direct upper, augmented upper")
    for k in sorted(files):
        print(k, bound(gap, files[k], None), bound(gap, files[k], SEC//20))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
