"""Exploratory label replay and timing bounds on the five previously studied dates."""

import argparse
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import accumulate
from math import ceil, floor
from pathlib import Path

import numpy as np
from openpyxl import load_workbook

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as s  # noqa: E402

FILES = {
    "S01": ("sperm-whale-dialogues.csv", s.PINS["S01/sperm-whale-dialogues.csv"]),
    "S19A": (
        "dswp-2014-2016-retagged-maor-2025.csv",
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    ),
    "S81A": (
        "Shane_Annotations.xlsx",
        "88f7651e170b5d067a11f1508b5aa2054669d64722a937ded53b099998f5918d",
    ),
    "S82R": ("Results.xlsx", "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"),
}
CUT = {"078c": 16346, "091a": 6432}
SELECTED = [(1350, 1501), (2157, 2442), (2180, 2468), (2210, 2498)]


def read(root, key):
    name, h = FILES[key]
    p = s.checked(root / key / name, h)
    if p.suffix == ".csv":
        return s.rows(p)
    book = load_workbook(p, read_only=True, data_only=True)
    try:
        table = book.worksheets[0]
        assert table.title.lower() == "allcodas"
        data = table.values
        headers = next(data)
        return [dict(zip(headers, r)) for r in data if r[0] and isinstance(r[1], str)]
    finally:
        book.close()


def adjust(t):
    return D("-7446.3355") if t == "133a" else 0


def clicks(r, key):
    tag = r["REC"][2:6]
    t = D(str(r["TsTo"])) + (adjust(tag) if key == "S01" else 0)
    gaps = [D(str(r[f"ICI{k}"] or 0)) for k in range(1, int(r["nClicks"]))]
    assert all(v >= 0 for v in gaps)
    return list(accumulate(gaps, initial=t)), gaps


def listings(tables, screen):
    every = set()
    original = None
    print("view rows prefixes fast slow ticks new lost hits")
    for key, rows in tables.items():
        marks = set()
        prefixes = n = fast = slow = 0
        for r in rows:
            t = r["REC"][2:6]
            if t not in screen:
                continue
            n += 1
            ts, g = clicks(r, key)
            every.update((t, floor(10 * u)) for u in ts)
            if len(g) >= 4 and min(g[:4]) >= D(".015"):
                prefixes += 1
                k = floor(10 * ts[4])
                ok, yes = screen[t]
                if 0 <= k < len(ok) and ok[k]:
                    marks.add((t, k))
                    fast += int(sum(g[:4]) < D(".5"))
                    slow += int(sum(g[:4]) >= D(".5"))
        if original is None:
            original = marks
        print(
            key,
            n,
            prefixes,
            fast,
            slow,
            len(marks),
            len(marks - original),
            len(original - marks),
            sum(int(screen[t][1][k]) for t, k in marks),
        )
    valid = {(t, k) for t, k in every if 0 <= k < len(screen[t][0]) and screen[t][0][k]}
    target = {t: np.flatnonzero(yes) for t, (_, yes) in screen.items()}
    distance = min((int(abs(target[t] - k).min()), t, k) for t, k in every)
    print(
        "any listed click: distinct ticks, eligible, hits",
        len(every),
        len(valid),
        sum(int(screen[t][1][k]) for t, k in valid),
    )
    print("nearest gap, tag, mark (0.1 s)", *distance)


def timing(calls, edges, records, screen):
    limits = defaultdict(list)
    already = set()
    for r in s.rows(s.LINKS):
        if r["table"] != "dialogues":
            continue
        a, b = r["tag"][2:], r["other_tag"][2:]
        dt = 10 * (D(r["other_tag_later_s"]) + adjust(b) - adjust(a))
        limits[a, b].append(dt)
        limits[b, a].append(-dt)
        already.add((int(r["line"]), b))
        already.add((int(r["other_line"]), a))

    def interval(i, b):
        a, _, tick, _ = calls[i]
        diff = limits[a, b]
        return tick + floor(min(diff)), tick + ceil(max(diff))

    errors = []
    for i, j in edges:
        b, _, t, _ = calls[j]
        lo, hi = interval(i, b)
        errors.append(max(0, lo - t, t - hi))
    print("observed links inside +1 s", sum(v <= 10 for v in errors), "of", len(edges))
    projected = []
    for i, (a, first, t, fast) in calls.items():
        _, g = clicks(records[i - 2], "S01")
        if min(g[:4]) < D(".015"):
            continue
        for x, b in limits:
            if x == a:
                lo, hi = interval(i, b)
                projected.append((i, b, lo, hi))
    positives = {b: np.flatnonzero(yes) for b, (_, yes) in screen.items()}
    print("role_1 unlinked pad_s lines projections eligible with_hit ticks hit_ticks spaced_hits")
    for one in (False, True):
        for missing in (False, True):
            subset = [
                (i, b, lw, up)
                for i, b, lw, up in projected
                if (not one or int(records[i - 2]["Whale"]) == 1)
                and (not missing or (i, b) not in already)
            ]
            nearest = []
            for pad in (10, 600):
                eligible = hits = 0
                masks = {b: np.zeros_like(yes) for b, (_, yes) in screen.items()}
                for i, b, lo, hi in subset:
                    ok, yes = screen[b]
                    if pad == 10:
                        idx = positives[b]
                        dist = int(np.maximum.reduce([lo - idx, idx - hi, idx * 0]).min())
                        nearest.append((dist, i, b, lo, hi))
                    start = max(0, lo - pad)
                    stop = min(len(ok), hi + pad + 1)
                    if start < stop:
                        masks[b][start:stop] = True
                        eligible += int(ok[start:stop].any())
                        hits += int(yes[start:stop].any())
                values = np.zeros(3, int)
                for b, mask in masks.items():
                    ok, yes = screen[b]
                    values += ((mask & ok).sum(), (mask & yes).sum(), s.pack(mask & yes))
                print(
                    int(one),
                    int(missing),
                    pad // 10,
                    len(set(v[0] for v in subset)),
                    len(subset),
                    eligible,
                    hits,
                    *values,
                )
            print("minimum extra ticks, A line, B, unexpanded range", *min(nearest))


def other_list(root, edges, records):
    path = root / "S429C/clall.txt"
    names = {}
    for t in s.TAGS:
        year = {"119": "14", "133": "16"}.get(t[:3], "15")
        names[f"sw{year}_{t}"] = t
    tagname = {('"' + name + '"').encode(): t for name, t in names.items()}
    raw = defaultdict(list)
    h = hashlib.sha256()
    with path.open("rb") as stream:
        h.update(next(stream))
        for line in stream:
            h.update(line)
            _, stamp, name, _ = line.split()
            t = tagname.get(name)
            if t and float(stamp) < CUT.get(t, np.inf):
                raw[t].append(float(stamp))
    assert h.hexdigest() == "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
    times = {t: np.unique(v) for t, v in raw.items()}
    print("S429C distinct before cuts", [(t, len(times.get(t, []))) for t in sorted(s.TAGS)])

    def matched(x, targets):
        return x.searchsorted(targets + 0.005, "right") > x.searchsorted(targets - 0.005)

    reasons = Counter()
    result = np.zeros((2, 9), int)
    for i, j in edges:
        r = records[j - 2]
        t = r["REC"][2:6]
        w = np.array(clicks(r, "S01")[0][:5], float)
        if w[-1] >= CUT.get(t, np.inf):
            reasons["cut " + t] += 1
            continue
        if t not in times:
            reasons["no list " + t] += 1
            continue
        x = times[t]
        anchors = x[x.searchsorted(w[0] - 1) : x.searchsorted(w[0] + 1, "right")]
        relative = any(matched(x, w - w[0] + anchor).all() for anchor in anchors)
        got = matched(x, w)
        row = (
            1,
            x[0] <= w[0] and w[4] <= x[-1],
            got.sum(),
            got.all(),
            matched(x, w - 10).all(),
            matched(x, w + 10).all(),
            bool(anchors.size),
            relative,
            matched(np.union1d(x, w), w).all(),
        )
        result[0] += row
        if (i, j) in SELECTED:
            result[1] += row
    print("excluded", sorted(reasons.items()))
    print("tested bracketed individual five minus10 plus10 anchor aligned injected")
    print("all", *result[0])
    print("retained", *result[1])


def main(root, windows):
    s.check_tables()
    tables = {key: read(root, key) for key in FILES}
    calls, edges = s.linked(tables["S01"], "dialogues")
    alt, pairs = s.linked(tables["S19A"], "S19A")
    tr = {t: s.trace(root, t) for t in s.TAGS}
    for options in ({}, {"shift": -10}, {"shift": 10}, {"pitch": False}, {"reverse": True}):
        s.panel(alt, pairs, tr, **options)
    original = {(calls[i], calls[j]) for i, j in SELECTED}
    print(
        "same A and B first/fifth ticks and tempos",
        len(original & {(alt[i], alt[j]) for i, j in pairs}),
    )
    screen = {t: v.scan(True) for t, v in tr.items()}
    spans = []
    for tag, (ok, _) in screen.items():
        for start, end in np.flatnonzero(np.diff(np.r_[False, ok, False])).reshape(-1, 2):
            spans.append((tag, start, end - 1))
    print(
        "all pressure windows and eligible ticks", len(spans), sum(v - u + 1 for _, u, v in spans)
    )
    if windows:
        with windows.open("x", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(["tag", "first_tick", "last_tick"])
            writer.writerows(spans)
    listings(tables, screen)
    timing(calls, edges, tables["S01"], screen)
    other_list(root, edges, tables["S01"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--windows", type=Path)
    args = parser.parse_args()
    main(args.data, args.windows)
