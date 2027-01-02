"""Count distinct waits behind each affected pressure sample in T-760."""
import csv
from fractions import Fraction
from pathlib import Path
import runpy
import sys

import numpy as np

lib = runpy.run_path(str(Path(__file__).with_name("check.py")))
H = lib["H"]
DEV, LATE = lib["DEV"], lib["LATE"]


def changed(day, raw, fixed):
    altered, targets, others = set(), 0, 0
    for (line, a), (_, b) in zip(raw, fixed, strict=True):
        # Compare with all waits at least as long, preserving source order.
        threshold, = [w.length for w in day.waits if w.line == line]
        ids = [w.line for w in day.waits if w.length >= threshold]
        assert len(ids) == len(a) and ids[0] == line
        for j in np.flatnonzero((a != b).any(axis=1)):
            altered.add(ids[j])
            if ids[j] == line:
                targets += 1
            else:
                others += 1
    return altered, targets, others


def exclude(day, raw, fixed, altered):
    kept = []
    removed_target = removed_last = removed_choices = 0
    for (line, a), (_, b) in zip(raw, fixed, strict=True):
        if line in altered:
            removed_target += 1
            continue
        threshold, = [w.length for w in day.waits if w.line == line]
        index = [w.line not in altered for w in day.waits if w.length >= threshold]
        if sum(index) < 2:
            removed_last += 1
            continue
        assert np.array_equal(a[index], b[index])
        removed_choices += len(a)-sum(index)
        kept.append((line, a[index]))
    if altered:
        print("Dropped target races, no alternative, alternatives in preserved races",
              removed_target, removed_last, removed_choices)
    return kept


def assess(name, panel):
    print(name)
    for tags in (DEV, LATE):
        daily, slopes, n = [], [], 0
        for tag in tags:
            if tag not in panel:
                continue
            a = [x for k in DEV if k != tag and k in panel for _, x in panel[k]]
            b = [x for _, x in panel[tag]]
            n += len(b)
            assert all(len(x) >= 2 for x in b)
            full = lib["logit"](a, b, None)
            slopes.append(lib["logit"](a, b, None, slopes=True)[11])
            gains = [np.mean(lib["logit"](a, b, j)-full) for j in range(9, 13)]
            daily.append(gains)
        print(n, len(daily), lib["fmt"](np.mean(daily, axis=0)),
              lib["fmt"]([min(slopes), max(slopes)]))


def main(path, root):
    calls = H["read"](path)
    with lib["FAULTS"].open() as f:
        faults = list(csv.DictReader(f))
    raw, fixed, safe, reduced = {}, {}, {}, {}
    print("Tag, padded, distinct waits, targets, alternatives")
    for tag in DEV+LATE:
        day = lib["Date"](root, tag, calls[tag])
        intervals = [(Fraction(x["start_s"]), Fraction(x["end_s"])) for x in faults
                     if x["tag"][-4:] == tag]
        old = day.repair([], False)
        raw[tag] = old[1]
        for pad in (False, True):
            new = day.repair(intervals, pad)
            altered, targets, others = changed(day, old[1], new[1])
            if altered:
                print(tag, int(pad), len(altered), targets, others)
        fixed[tag] = new[1]
        safe[tag] = day.exclude(old, new)[1]
        reduced[tag] = exclude(day, old[1], new[1], altered)
    print("Races, dates, H1 H2 H3 H4 gains in nats, range of fitted H3 slopes")
    assess("Raw", raw)
    assess("Repaired", fixed)
    assess("Drop races", safe)
    assess("Drop waits", reduced)
    assess("Drop 119b entirely", {k:v for k, v in raw.items() if k != "119b"})


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
