"""Reused Dominica data only. See plan.md. Times in samples on a 10 Hz grid."""

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import accumulate
from math import floor
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import maximum_filter1d, median_filter

EXP = Path(__file__).resolve().parents[1]
PINS = {
    name: h for h, name in (s.split() for s in (EXP / "inputs.sha256").read_text().splitlines())
}
LINKS = EXP.parent / "tools/coda-pairs.csv"
WEAR = EXP / "behaviour-labels/deployments.csv"
FAULTS = EXP / "pressure-faults/faults.csv"
TAGS = [
    group[:3] + c for group in ("119ab", "078abc", "090ab", "091ab", "133ab") for c in group[3:]
]


def checked(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Unrecognized file: {path.name}")
    return path


def rows(file):
    with file.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def openings(root):
    path = "S01/sperm-whale-dialogues.csv"
    return linked(rows(checked(root / path, PINS[path])), "dialogues")


def linked(records, table):
    """Apply the same exclusions to either release and its own #3074 links."""
    assert table in ("dialogues", "S19A")
    edges = [r for r in rows(LINKS) if r["table"] == table]
    counts = Counter(int(r[k]) for r in edges for k in ("line", "other_line"))
    clicks = defaultdict(list)
    calls = {}
    for i, r in enumerate(records, 2):
        tag = r["REC"][2:6]
        if tag not in TAGS:
            continue
        t = D(r["TsTo"]) - (D("7446.3355") if table == "dialogues" and tag == "133a" else 0)
        gaps = [D(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"]))]
        times = list(accumulate(gaps, initial=t))
        clicks[tag].extend((u, i) for u in times)
        calls[i] = tag, int(r["Whale"]), gaps[:4], times[:5]

    def conflict(i):
        tag, _, _, times = calls[i]
        return any(
            j != i and u <= times[-1] and abs(t - u) <= D(".002")
            for t in times
            for u, j in clicks[tag]
        )

    reasons, keep = Counter(), []
    for r in edges:
        i, j = int(r["line"]), int(r["other_line"])
        a, ra, ga, ta = calls[i]
        b, rb, gb, tb = calls[j]
        assert ("sw" + a, "sw" + b) == (r["tag"], r["other_tag"])
        if counts[i] > 1 or counts[j] > 1 or int(r["part"]):
            reasons["shared/partial"] += 1
        elif min(len(ga), len(gb)) < 4:
            reasons["short"] += 1
        elif min(ga + gb) < D(".015"):
            reasons["tiny"] += 1
        elif min(ra, rb) != 1 or max(ra, rb) <= 1:
            reasons["roles"] += 1
        elif max(abs(x - y) for x, y in zip(ga, gb)) > D(".002"):
            reasons["gaps"] += 1
        elif (sum(ga) < D(".5")) != (sum(gb) < D(".5")):
            reasons["class"] += 1
        elif conflict(i) or conflict(j):
            reasons["competing"] += 1
        else:
            keep.append((i, j) if ra == 1 else (j, i))
    print(
        "S01 rows" if table == "dialogues" else "S19A rows",
        len(records),
        "edges",
        len(edges),
        "excluded",
        sorted(reasons.items()),
    )
    print("Directed", len(keep))
    assert len(keep) + sum(reasons.values()) == len(edges)
    return {
        i: (a, floor(ts[0] * 10), floor(ts[4] * 10), sum(g) < D(".5"))
        for i, (a, _, g, ts) in calls.items()
        if len(g) == 4
    }, keep


def ahead(values, width):
    """Maximum on [i, i+width], truncate at the end."""
    return maximum_filter1d(values, width + 1, origin=-((width + 1) // 2), mode="nearest")


def after(depth):
    """Whether a qualifying start occurs at offsets 1 through 600."""
    n = len(depth)
    starts = np.zeros(n, bool)
    ok = starts[: n - 100]
    ok[:] = depth[100:] - depth[:-100] >= 5
    for j in range(0, 100, 10):
        ok &= depth[j + 10 : n - 90 + j] > depth[j : n - 100 + j]
    starts &= ahead(depth, 1200) >= 30
    return np.r_[ahead(starts, 599)[1:], False]


class Trace:
    def __init__(self, pressure, pitch):
        valid = np.isfinite(pressure)
        self.raw = pressure
        self.bad = np.cumsum(np.r_[0, ~valid], dtype=np.int64)
        # Fill invalid samples for the running filters only. The coverage
        # gate vetoes every window that could use them.
        self.d = median_filter(np.where(valid, pressure, 0.0), 5, origin=2)
        self.speed = (self.d - np.roll(self.d, 50)) / 5
        self.pitch = pitch
        self.event = after(self.d)

    def complete(self, i, j):
        return 0 <= i <= j < len(self.d) and self.bad[j + 1] == self.bad[i]

    def status(self, first, last, use_pitch, listener):
        if not self.complete(first - 604, last):
            return "prior"
        if use_pitch and not np.isfinite(self.pitch[last - 60 : last + 1]).all():
            return "pitch_gap"
        if listener:
            if not self.complete(last, last + 1800):
                return "followup"
            if self.d[first - 50 : last + 1].max() > 10:
                return "deep"
            for t in (first, last):
                if self.speed[t] >= 0.2:
                    return "speed"
                if use_pitch and self.pitch[t - 9 : t + 1].mean() <= -5:
                    return "pitch"
        return None

    def prior(self, first):
        # Only starts, runs and reaches completed strictly before click one.
        z = self.d[first - 600 : first]
        return any(
            z[i + 100] - z[i] >= 5
            and z[i:].max() >= 30
            and np.all(np.diff(z[i : i + 101 : 10]) > 0)
            for i in range(500)
        )

    def scan(self, use_speed):
        # Coverage inclusive on [i-604, i+1800].
        valid = np.zeros(len(self.d), bool)
        valid[604:-1800] = self.bad[2405:] == self.bad[:-2405]
        valid &= maximum_filter1d(self.d, 51, origin=25) <= 10
        if use_speed:
            valid &= self.speed < 0.2
        return valid, valid & self.event


def trace(root, tag):
    year = {"119": "14", "133": "16"}.get(tag[:3], "15")
    full = f"sw{year}_{tag}"
    name = f"S06/{full}prh{13 if tag == '133b' else 10}.mat"
    m = loadmat(
        checked(root / name, PINS[name]), squeeze_me=True, variable_names=["p", "pitch", "fs"]
    )
    fs = m["fs"]
    assert fs == (12.5 if tag == "133b" else 10)
    t = np.arange(int(len(m["p"]) * 10 / fs))
    k = (5 * t) // 4 if fs == 12.5 else t
    raw = m["p"][k].astype(float)
    pitch = np.degrees(m["pitch"][k].astype(float))
    (r,) = [r for r in rows(WEAR) if r["tag"] == full]
    end = min(int(r["off_whale_s"]) - 30, {"078c": 16346, "091a": 6432}.get(tag, 10**6))
    raw[(t < (int(r["on_whale_s"]) + 30) * 10) | (t >= end * 10)] = np.nan
    for r in rows(FAULTS):
        if r["tag"] == full:
            lo, hi = (int(D(r[x]) * 10) for x in ("start_s", "end_s"))
            raw[max(0, lo - 10) : hi + 11] = np.nan
    return Trace(raw, pitch)


def pack(mask):
    indexes = np.flatnonzero(mask)
    count = pos = 0
    while pos < len(indexes):
        count += 1
        pos = indexes.searchsorted(indexes[pos] + 1800)
    return count


def capacity(traces, use_speed):
    daily = defaultdict(lambda: np.zeros(6, dtype=int))
    print("speed", use_speed, "tag ticks positive_ticks decisions positives pairs discordant_bound")
    for tag, tr in traces.items():
        valid, yes = tr.scan(use_speed)
        m, p = pack(valid), pack(yes)
        values = [valid.sum(), yes.sum(), m, p, m // 2, min(m // 2, p)]
        print(tag, *values)
        daily[tag[:3]] += values
    total = sum(daily.values())
    largest = max(daily, key=lambda day: daily[day][4])
    print("all", *total)
    print("without", largest, *(total - daily[largest]))
    return total[4]


def panel(calls, edges, traces, shift=0, pitch=True, reverse=False):
    order = [(j, i) if reverse else (i, j) for i, j in edges]
    last = defaultdict(lambda: -(10**9))
    rejected = Counter()
    retained = []
    raw = defaultdict(Counter)
    kept = defaultdict(Counter)
    for i, j in sorted(order, key=lambda ij: (calls[ij[1]][2], ij[1], ij[0])):
        a, t1, t5, fast = calls[i]
        b, u1, u5, _ = calls[j]
        raw[a, b][fast] += 1
        t = u5 + shift
        fail = traces[a].status(t1 + shift, t5 + shift, pitch, False) or traces[b].status(
            u1 + shift, t, pitch, True
        )
        if fail:
            rejected[fail] += 1
        elif t - last[b] < 1800:
            rejected["overlap"] += 1
        else:
            last[b] = t
            kept[a, b][fast] += 1
            retained.append(
                (
                    i,
                    j,
                    a,
                    b,
                    "fast" if fast else "slow",
                    int(traces[b].prior(u1 + shift)),
                    int(traces[b].event[t]),
                )
            )
    print("shift_ticks", shift, "pitch", pitch, "reverse", reverse)
    print("rejected", sorted(rejected.items()))
    print(
        "kept",
        len(retained),
        "fast",
        sum(v[True] for v in kept.values()),
        "starts",
        sum(r[-1] for r in retained),
    )
    print("A_line B_line A B tempo prior outcome")
    for row in retained:
        print("rows", *row)
    if not shift and pitch and not reverse:
        print("direction eligible_before_motion_F_S retained_F_S")
        for key in sorted(raw):
            print(*key, raw[key][True], raw[key][False], kept[key][True], kept[key][False])
    days = {a[:3] for (a, b), v in kept.items() if v[True] and v[False]}
    num = sum(min(v[True], v[False]) for v in kept.values())
    pos_days = {r[2][:3] for r in retained if r[-1]}
    print("pairs", num, "paired_dates", len(days), "dates_with_starts", len(pos_days))
    if len(days) >= 3 and len(pos_days) >= 2:
        raise RuntimeError("Support changed: run the model in plan.md before any verdict")
    print("insufficient support; no Brier score")
    assert len(retained) + sum(rejected.values()) == len(edges)
    return num


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    root = parser.parse_args().data
    check_tables()
    calls, edges = openings(root)
    traces = {tag: trace(root, tag) for tag in TAGS}
    for options in ({}, {"shift": -10}, {"shift": 10}, {"pitch": False}, {"reverse": True}):
        panel(calls, edges, traces, **options)
    for use_speed in (True, False):
        capacity(traces, use_speed)


def check_tables():
    checked(LINKS, "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
    checked(WEAR, "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")
    checked(FAULTS, "2d242b05a197c5f1ded51ba5e954e2a51449c26ae0b501f3f56786501e67a9f2")


if __name__ == "__main__":
    main()
