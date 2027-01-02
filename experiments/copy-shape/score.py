"""Search for translated subsequences, with no inference of silence."""
from bisect import bisect_left, bisect_right
from collections import Counter
import csv
from decimal import Decimal as D
from hashlib import file_digest, sha1
from itertools import accumulate
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
TOLS = tuple(map(D, (".001", ".005", ".020")))
NAMES = ("other", "minus60", "plus60", "own6", "own1")


def inputs(table, clicks):
    for p, digest in [
        (table, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"),
        (clicks, "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"),
    ]:
        with p.open("rb") as f:
            assert file_digest(f, "sha256").hexdigest() == digest
    stream = {"a": set(), "b": set()}
    with clicks.open("rb") as f:
        for row in f:
            if b'"sw15_100' in row:
                _, t, tag, _ = row.split()
                if tag in (b'"sw15_100a"', b'"sw15_100b"'):
                    stream[chr(tag[-2])].add(D(t.decode()))
    stream = {k: sorted(v) for k, v in stream.items()}
    assert list(map(len, stream.values())) == [11118, 28462]
    raw = (ROOT / "missing-copy-clock/result.txt").read_bytes().replace(b"\r\n", b"\n")
    assert sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest() == "465b05d4f589f8396d5e8f25c052b5d1aa86963d"
    with table.open(encoding="utf-8-sig", newline="") as f:
        calls = dict(enumerate(csv.DictReader(f), 2))
    with (ROOT / "s19a-rows/rows.csv").open(encoding="utf-8-sig") as f:
        flags = {int(row["line"]) for row in csv.DictReader(f)}
    cases = []
    for row in raw.decode().splitlines()[3:44]:
        num, bout, _, stable, _, label, *_ = row.split()
        r = calls[int(num)]
        tag = bout[0]
        assert stable == "1" and r["Tag"] == "sw100"+tag and D(r["Focal"]) == 1
        gaps = [D(r[f"ICI{k}"]) for k in range(1, int(D(r["nClicks"])))]
        assert len(gaps) >= 2 and all(g > 0 for g in gaps)
        times = tuple(accumulate(gaps, initial=D(0)))
        cases.append((num, bout, label, int(num) in flags, times, D(r["TsTo"])))
    assert len(cases) == 41
    return cases, stream


def search(x, y, width, tol):
    # Each feasible triple has a leftmost translation at a closed boundary.
    starts = {-width} | {v-u-tol for v in y for u in x if -width <= v-u-tol <= width}
    for shift in starts:
        j = matched = 0
        for u in x:
            j = bisect_left(y, u+shift-tol, j)
            if j == len(y):
                break
            if y[j] <= u+shift+tol:
                j += 1
                matched += 1
                if matched == 3:
                    return True
    return False


def evaluate(x, stream, start, width, tol):
    lo, hi = start-width-tol, start+width+x[-1]+tol
    y = [v-start for v in stream[bisect_left(stream, lo):bisect_right(stream, hi)]]
    room = any(b-a <= x[-1]+2*tol for a, b in zip(y, y[2:]))
    return 0 if not room else 1+int(search(x, y, width, tol))


def main(table, clicks):
    cases, streams = inputs(table, clicks)
    print("calls clicks flags", len(cases), sum(len(c[4]) for c in cases), sum(c[3] for c in cases))
    groups = {}
    for num, bout, label, flag, x, t in cases:
        a = bout[0]
        b, u = ("b", t-2751) if a == "a" else ("a", t+2751)
        windows = [(b, u+s, 6) for s in (0, -60, 60)] + [(a, t, 6), (a, t, 1)]
        codes = ["".join(str(evaluate(x, streams[tag], start, w, tol)) for tol in TOLS)
                 for tag, start, w in windows]
        print("case", num, bout, label, int(flag), *codes)
        for key in ("total", label, bout, "omit-"+bout):
            groups.setdefault(key, Counter())
            if not key.startswith("omit-"):
                groups[key].update((name, k, value) for name, code in zip(NAMES, codes)
                                   for k, value in enumerate(code))
    for key in sorted(groups):
        counts = groups["total"]-groups[key[5:]] if key.startswith("omit-") else groups[key]
        for name in NAMES:
            print(key, name, *(f"{counts[name,k,'2']}/{counts[name,k,'1']+counts[name,k,'2']}"
                               for k in range(3)))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
