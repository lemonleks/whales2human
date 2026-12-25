"""Second, independent count of openings and clean openings, written from plan.md only.

Usage: python -I second_count.py DATA_DIR [openings_out.csv]

For every train only clicks one to nine are ever touched: a train start is found from the
silence BEFORE it, then the next eight clicks of the source are read and nothing later.
"""
import bisect
import csv
import gzip
import os
import sys
from collections import defaultdict
from statistics import median

EPS = 1e-9  # seconds; times are published to 10 microseconds, so this only absorbs float noise

BASE = dict(
    silence=0.6,         # a train ends with this much silence from its source
    silence_strict=False,  # False: gap >= silence splits; True: gap > silence splits
    min_gap=0.015, max_first=0.230, pace_lo=0.030, pace_hi=0.060, long=0.100,
    pace_rule="after_larger",  # six gaps after the larger of gaps 1-2 when it is long
    no_long_3_8=False,   # extra demand (not in plan): no gap of 100 ms or more in gaps 3-8
    strict_edges=False,  # True: every "at least / at most / 30 to 60" is exclusive
    clean="span",        # span: nothing foreign in [t1 - m, t9 + m]; clicks: nothing within m of any of the nine
    margin=0.005,
)


def read_table(path):
    by_source = defaultdict(list)
    with gzip.open(path, "rt", newline="") as f:
        for r in csv.DictReader(f):
            by_source[r["source"]].append(float(r["t_s"]))
    for ts in by_source.values():
        ts.sort()
    return by_source


def pace_of(g, p):
    first = max(g[0], g[1])
    if first >= p["long"] - EPS:
        if p["pace_rule"] == "after_larger":
            k = 0 if g[0] >= g[1] else 1
            return median(g[k + 1:k + 7])
        if p["pace_rule"] == "after_two":
            return median(g[2:8])
    return median(g[0:6])


def is_opening(g, p):
    e = EPS if not p["strict_edges"] else -EPS
    if min(g) < p["min_gap"] - e:
        return False
    if max(g[0], g[1]) > p["max_first"] + e:
        return False
    if p["no_long_3_8"] and max(g[2:8]) >= p["long"] - EPS:
        return False
    m = pace_of(g, p)
    return p["pace_lo"] - e <= m <= p["pace_hi"] + e


def splits(gap, p):
    return gap > p["silence"] + EPS if p["silence_strict"] else gap >= p["silence"] - EPS


def is_clean(source, nine, by_source, p):
    m = p["margin"] + EPS
    spans = [(nine[0] - m, nine[-1] + m)] if p["clean"] == "span" else [(t - m, t + m) for t in nine]
    for other, ts in by_source.items():
        if other == source or len(ts) < 5:
            continue
        for a, b in spans:
            i = bisect.bisect_left(ts, a)
            if i < len(ts) and ts[i] <= b:
                return False
    return True


def openings(by_source, p):
    out = []
    for source, ts in by_source.items():
        for i in range(len(ts) - 8):
            if i and not splits(ts[i] - ts[i - 1], p):
                continue  # not the first click of a train
            nine = ts[i:i + 9]
            g = [b - a for a, b in zip(nine, nine[1:])]
            if any(splits(x, p) for x in g):
                continue  # the train has fewer than nine clicks
            if is_opening(g, p):
                out.append(dict(source=source, t1=nine[0], t9=nine[-1], gaps=g, pace=pace_of(g, p),
                                clean=is_clean(source, nine, by_source, p)))
    out.sort(key=lambda o: o["t1"])
    return out


def mark_copies(per_tape, date):
    """An opening that repeats one on an earlier-listed tape of the same date is a copy."""
    n = 0
    kept = defaultdict(list)
    for tape, ops in per_tape.items():
        for o in ops:
            o["copy"] = any(t != tape and all(abs(a - b) <= 0.001 + EPS for a, b in zip(o["gaps"], k["gaps"]))
                            for t, k in kept[date[tape]])
            n += o["copy"]
            if not o["copy"]:
                kept[date[tape]].append((tape, o))
    return n


def selftest():
    def table(gaps, others=()):
        t, ts = 10.0, [10.0]
        for x in gaps:
            t += x / 1000
            ts.append(t)
        d = {"a": ts}
        for i, o in enumerate(others):
            d["b%d" % i] = list(o)
        return d
    n = lambda d, **k: [(o["clean"]) for o in openings(d, {**BASE, **k})]
    r = [40] * 8
    far = [50, 50.1, 50.2, 50.3]
    assert n(table(r)) == [True]
    assert n(table(r[:7])) == []                                  # eight clicks only
    assert n(table([230, 120] + [40] * 6)) == [True]              # gaps 2-7 used
    assert n(table([231, 120] + [40] * 6)) == []
    assert n(table([40, 40, 14] + [40] * 5)) == []
    assert n(table([61] * 8)) == [] and n(table([60] * 8)) == [True] and n(table([29.9] * 8)) == []
    assert n(table([40] * 3 + [600] + [40] * 8)) == [True]         # four clicks, silence, then nine
    assert n(table([40] * 3 + [599] + [40] * 8)) == [True]         # one train; it starts at click one
    assert n(table(r, [[10.1] + far])) == [False]
    assert n(table(r, [[10.1] + far[:3]])) == [True]               # a source of four is ignored
    assert n(table(r, [[9.996] + far])) == [False] and n(table(r, [[9.994] + far])) == [True]
    assert n(table(r, [[10.324] + far])) == [False] and n(table(r, [[10.326] + far])) == [True]
    assert n(table(r, [[10.1] + far]), clean="clicks") == [True]


VARIANTS = [
    ("base reading", {}),
    ("silence must exceed 0.6 s (not equal)", dict(silence_strict=True)),
    ("all limits exclusive", dict(strict_edges=True)),
    ("pace after a long gap = gaps 3-8 always", dict(pace_rule="after_two")),
    ("pace always gaps 1-6", dict(pace_rule="first_six")),
    ("also no gap >= 100 ms in gaps 3-8", dict(no_long_3_8=True)),
    ("clean = nothing within 5 ms of any of the nine clicks", dict(clean="clicks")),
    ("clean = span without the 5 ms margin", dict(margin=0.0)),
]


def main():
    selftest()
    root = sys.argv[1]
    tapes = list(csv.DictReader(open(os.path.join(root, "tapes.csv"))))
    date = {t["tape"]: t["date"] for t in tapes}
    role = {t["tape"]: t["role"] for t in tapes}
    info = list(csv.DictReader(open(os.path.join(root, "clicks.csv"))))
    pair, trusted = {}, {}
    for t in date:
        rows = [r for r in info if r["table"].split("_")[0] == t]
        chosen = [r for r in rows if r["counted"] == "yes"]
        assert len(chosen) == 1, t
        assert float(chosen[0]["given_to_a_source"]) == max(float(r["given_to_a_source"]) for r in rows), t
        assert chosen[0]["date"] == date[t], t
        pair[t], trusted[t] = chosen[0]["table"], chosen[0]["trusted"]
    data = {t: read_table(os.path.join(root, "clicks", pair[t] + ".csv.gz")) for t in date}
    print("tables with a source under five clicks:", [t for t in data if any(len(x) < 5 for x in data[t].values())])

    for name, change in VARIANTS:
        p = {**BASE, **change}
        res = {t: openings(data[t], p) for t in sorted(date)}
        copies = mark_copies(res, date)
        by_date = defaultdict(int)
        trusted_total = 0
        for t, ops in res.items():
            if role[t] == "scoring":
                c = sum(o["clean"] and not o["copy"] for o in ops)
                by_date[date[t]] += c
                trusted_total += c * (trusted[t] == "yes")
        n_open = sum(len(ops) for t, ops in res.items() if role[t] == "scoring")
        print("\n== %s" % name)
        if not change:
            print("tape   date        role         table     trusted  openings  clean")
            for t, ops in res.items():
                print("%s  %s  %-11s  %-8s  %-7s  %8d  %5d" % (
                    t, date[t], role[t], pair[t], trusted[t], len(ops), sum(o["clean"] for o in ops)))
            if len(sys.argv) > 2:
                with open(sys.argv[2], "w", newline="") as f:
                    w = csv.writer(f)
                    w.writerow(["tape", "source", "t1_s", "t9_s", "pace_ms", "clean", "copy"])
                    for t, ops in res.items():
                        for o in ops:
                            w.writerow([t, o["source"], "%.5f" % o["t1"], "%.5f" % o["t9"],
                                        "%.2f" % (o["pace"] * 1000), int(o["clean"]), int(o["copy"])])
        else:
            print("per tape openings/clean:", "  ".join(
                "%s %d/%d" % (t, len(ops), sum(o["clean"] for o in ops)) for t, ops in res.items() if ops))
        print("copies removed:", copies)
        print("clean on scoring dates:", dict(sorted(by_date.items())))
        print("scoring total: openings %d, clean %d (on tables marked trusted: %d); dates with five or more: %d" % (
            n_open, sum(by_date.values()), trusted_total, sum(v >= 5 for v in by_date.values())))


if __name__ == "__main__":
    main()
