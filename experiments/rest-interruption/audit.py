"""Recount marked codas and stress the T-2447 selection. See plan.md."""

import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from asleep.rest import load, rests
from return_to_rest import TAGS, inputs


def counted(p, q, off):
    spans = rests(p, q)
    spans = spans[(spans.end - spans.start >= 300) & (spans.end < off)]
    mask = np.zeros(len(p), bool)
    for r in spans.itertuples():
        mask[r.start : r.end] = True
    return mask, len(spans)


def reproduce(p, q, on, off, calls):
    mask, n = counted(p, q, off)
    shallow = np.flatnonzero((p > 2) & (p < 40))
    shallow = shallow[(on <= shallow) & (shallow < off)]
    starts = [int(c.start) for c in calls if c.start < off]
    kept = []
    for t in starts:
        i = shallow.searchsorted(t)
        if i < len(shallow) and shallow[i] <= t + 2:
            kept.append(shallow[i])
    return mask, np.array([n, mask.sum(), len(kept), mask[kept].sum()])


def history(p, q, on, off):
    # Indexed by issue second t. The last sample read is t-1.
    signed = np.where((2 < p) & (p < 40) & (abs(q) > 50), np.sign(q), 0)
    signed[: on + 30] = signed[off - 30 :] = 0
    age = np.zeros(len(p), int)
    for t in range(1, len(p)):
        if signed[t - 1]:
            age[t] = 1 + (age[t - 1] if t > 1 and signed[t - 2] == signed[t - 1] else 0)
    return age


def change(q, t):
    weak = np.sign(q[t - 1]) * q[t : t + 30] <= 50
    return int(np.convolve(weak, np.ones(10), "valid").max() == 10)


def prefixes(p, q, age, off, calls):
    totals = Counter(rows=len(calls))
    controls = np.flatnonzero(age >= 60)
    for c in calls:
        if c.claimed:
            totals["self"] += 1
            continue
        if c.n < 3 or not all(math.isfinite(x) and x > 0 for x in c.gaps[:2]):
            totals["invalid"] += 1
            continue
        t = math.floor(c.start + sum(c.gaps[:2])) + 1
        if not 0 < t < len(age) or age[t] < t - math.floor(c.start) + 60:
            totals["history"] += 1
            continue
        if t + 30 > off - 30:
            totals["short"] += 1
            continue
        matches = [
            u
            for u in controls
            if u + 30 <= off - 30
            and 60 <= abs(u - t) <= 1800
            and abs(age[u] - age[t]) <= 60
            and abs(p[u - 1] - p[t - 1]) <= 3
            and abs(q[u - 1] - q[t - 1]) <= 10
            and not any(u - 60 <= x.start < u for x in calls)
        ]
        u = min(matches, key=lambda x: (abs(t - x), x), default=None)
        y = change(q, t)
        print(
            "line",
            c.row,
            "issue",
            t,
            "change",
            y,
            "control",
            u,
            "change",
            "-" if u is None else change(q, u),
        )
        if u is None:
            totals["unmatched"] += 1
        else:
            totals.update(pairs=1, actual=y, control=change(q, u))
    return totals


def probes(tag, p, q, age, off, mask):
    examples = {}
    counts = np.zeros((3, 7), int)
    print(
        tag,
        "eligible grid points without margin",
        sum(int(age[t] >= 60) for t in range(30, len(age), 30) if t > off - 240),
    )
    for t in range(30, off - 30 - 210 + 1, 30):
        if age[t] < 60:
            continue
        band = int(age[t] >= 180) + int(age[t] >= 300)
        base = bool(mask[t - 1])
        outcomes = []
        for length in (180, 10):
            altered = q.copy()
            altered[t + 5 : t + 5 + length] = 0
            after = bool(counted(p, altered, off)[0][t - 1])
            outcomes.extend((base and not after, after and not base))
            if length == 180 and base:
                examples.setdefault((band, after), t)
        counts[band] += [1, change(q, t), base, *outcomes]
    print(tag, "first t by (band, retained) among counted", examples)
    return counts


def report(rows):
    early, _, late = rows
    if not early[2] or not late[2]:
        return "undefined"
    ok = 2 * early[3] >= early[2] and early[3] * late[2] > late[3] * early[2]
    return f"{early[3]}/{early[2]} vs {late[3]}/{late[2]} pass={bool(ok)}"


def main(table, folder):
    files, wear, calls = inputs(table, folder)
    replay = np.zeros(4, int)
    dates, real, series = {}, {}, {}
    for tag in TAGS:
        p, q = load(files[tag])
        on, off = wear[tag]
        mask, reference = reproduce(p, q, on, off, calls[tag])
        print(tag, "spans seconds shallow inside", *reference)
        replay += reference
        series[tag] = p, q, history(p, q, on, off), off, mask
    print("replay", *replay)
    if list(replay) != [31, 31028, 994, 0]:
        raise ValueError("T-2447 replay failed")
    for tag, (p, q, age, off, mask) in series.items():
        day = tag[:3]
        real.setdefault(day, Counter()).update(prefixes(p, q, age, off, calls[tag]))
        dates.setdefault(day, np.zeros((3, 7), int))
    for day, totals in real.items():
        print(day, dict(totals))
        if totals["pairs"]:
            print(
                "paired difference",
                (totals["actual"] - totals["control"]) / totals["pairs"],
            )
    print("all", dict(sum(real.values(), Counter())))
    # Follow-up fixed in 837fd7bbc. No use of click two or three.
    for day in dates:
        prior = []
        for tag, rows in calls.items():
            if tag[:3] != day:
                continue
            on, off = wear[tag]
            age = series[tag][2]
            for c in rows:
                k = math.floor(c.start)
                if not c.claimed and on + 90 <= k <= off - 30:
                    prior.append(age[k])
        print(
            day,
            "covered max_prior_s full_minute",
            len(prior),
            max(prior, default=0),
            sum(int(x >= 60) for x in prior),
        )
    for tag in TAGS:
        dates[tag[:3]] += probes(tag, *series[tag])
    total = sum(dates.values())
    print("age bands 60-179, 180-299, >=300")
    print("day band trials natural counted lost180 gained180 lost10 gained10")
    for day, rows in list(dates.items()) + [("all", total)]:
        for i, row in enumerate(rows):
            print(day, i, *row)
    print("full", report(total))
    for day, rows in dates.items():
        print("without", day, report(total - rows))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
