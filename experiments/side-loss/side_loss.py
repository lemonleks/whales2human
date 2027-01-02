"""Audit which local delay checks remove four-pulse Norway histories."""

import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from math import comb, log, prod
from pathlib import Path
from statistics import median
import sys
from typing import NamedTuple

import numpy as np
from scipy.signal import sosfiltfilt

GROUPS = ("excluded", "feasible", "open")


def load_prior(ref):
    for name, digest in {
        "side-jumps/side_jumps.py": "48535a9875ffb7533e4592ff736bf9aeac1ec24304d212ce0453b964ac49eb1a",
        "side-jumps/jump_windows.py": "4abc46eb72e485f8cf9a1efe08f1f169b8048ffea49e08d4428d99d1641006c9",
        "lead_download.py": "236d0a28aa62299183086ec6f449fe4fe156baf42daf62b07dddf8a2d080c6fe",
    }.items():
        if sha256((ref / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest() != digest:
            raise ValueError(f"changed input {name}")
    sys.path.insert(0, str(ref.resolve() / "side-jumps"))
    import side_jumps
    return side_jumps


class Mark(NamedTuple):
    flags: str
    level: float = 0
    score: float = 0
    margin: float = float("inf")
    strong: bool = False
    edge: bool = False

    @property
    def rival(self):
        return self.margin < .04


def classify(level, rows, lags):
    # Evaluate every edge even if another condition would already reject it.
    peaks, winners, margins = [], [], []
    strong = False
    for row in rows:
        j = int(row.argmax())
        if not np.isfinite(row[j]):
            return Mark("V")
        peaks.append(row[j])
        winners.append(int(lags[j]))
        other = row[abs(lags - lags[j]) >= 6].max()
        margins.append(row[j] - other)
        strong |= bool(margins[-1] < .04 and other >= .55)
    ab, ac, bc = winners
    far = max(map(abs, winners))
    flags = ("L" if level < 3 else "") + ("C" if min(peaks) < .55 else "")
    flags += ("D" if far > 28 else "") + ("T" if abs(ab + bc - ac) > 2 else "")
    return Mark(flags, level, min(peaks), min(margins), strong, far == 45)


def diagnose(cut, prior):
    if not np.isfinite(cut).all() or np.any(np.ptp(cut, axis=1) == 0):
        return Mark("V")
    y = sosfiltfilt(prior.SOS, cut.astype(float), axis=1)
    rms = np.sqrt(np.mean(y.reshape(3, 160, 50)**2, axis=2))
    baseline = np.median(np.hstack((rms[:, :70], rms[:, 90:])), axis=1)
    if np.any(baseline <= 0):
        return Mark("V")
    level = min(rms[:, 77:83].max(axis=1) / baseline)
    rows = [prior.correlation(a, b) for a, b in combinations(y, 2)]
    return classify(level, rows, prior.LAGS)


def stratum(key):
    buoy, tick = key
    return buoy, (tick - 500000) // 2900000


def control(key, marks, by_level):
    def distance(other):
        return abs(other[1] - key[1]), other[1]

    candidates = [k for k, m in marks.items() if not m.flags and stratum(k) == stratum(key)]
    if by_level:
        level = marks[key].level
        return min((k for k in candidates if level / 2 <= marks[k].level <= 2 * level),
                   key=lambda k: (abs(log(marks[k].level / level)), distance(k)), default=None)
    return min(candidates, key=distance, default=None)


def compare(marks):
    failed = [k for k, m in marks.items() if m.flags and m.flags != "V"]
    print("sample n rival strong boundary median_level median_score median_gap")
    for name, group in [("failed", failed), ("passed", [k for k, m in marks.items() if not m.flags])]:
        rows = [marks[k] for k in group]
        if rows:
            print(name, len(rows), sum(m.rival for m in rows), sum(m.strong for m in rows),
                  sum(m.edge for m in rows), *(f"{median(getattr(m, key) for m in rows):.6f}"
                                              for key in ("level", "score", "margin")))
    for rule in ("time", "level"):
        pairs = [(k, control(k, marks, rule == "level")) for k in failed]
        valid = [(a, b) for a, b in pairs if b is not None]
        print(rule, "matched unique_controls unmatched", len(valid),
              len({b for a, b in valid}), len(pairs) - len(valid))
        if not valid:
            continue
        for field in ("level", "margin"):
            print(field, "medians failed control",
                  *(f"{median(getattr(marks[k], field) for k in group):.6f}" for group in zip(*valid)))
        print("metric both failed_only control_only neither difference_pp")
        for field in ("rival", "strong"):
            counts = Counter((getattr(marks[a], field), getattr(marks[b], field)) for a, b in valid)
            x, y = counts[True, False], counts[False, True]
            print(field, counts[True, True], x, y, counts[False, False], f"{100*(x-y)/len(valid):.4f}")


def distribution(rows, survive):
    # Sum joint survival over all k-subsets, then invert the binomial moments.
    n = len(rows)
    pmf = [Fraction(0)] * (n + 1)
    for k in range(n, -1, -1):
        moment = sum(survive(set().union(*s)) for s in combinations(rows, k))
        pmf[k] = moment - sum(comb(j, k) * pmf[j] for j in range(k+1, n+1))
    if min(pmf) < 0 or sum(pmf) != 1:
        raise ArithmeticError("invalid complete-count distribution")
    return pmf


def placement(groups, missing, split):
    reuse = Counter(key for rows in groups.values() for row in rows for key in row)
    strata = {k: (*stratum(k), reuse[k] if split else 0) for k in reuse}
    size = Counter(strata.values())
    losses = Counter(strata[k] for k in missing)

    def survive(keys):
        used = Counter(strata[k] for k in keys)
        return prod((Fraction(comb(size[s] - q, losses[s]), comb(size[s], losses[s]))
                     for s, q in used.items()), start=Fraction(1))

    fixed = [s for s in size if losses[s] in (0, size[s])]
    print("reuse_split strata fixed_strata fixed_marks fixed_losses", int(split), len(size),
          len(fixed), sum(size[s] for s in fixed), sum(losses[s] for s in fixed))
    print("group observed_lost expected_lost")
    for group, rows in groups.items():
        print(group, sum(bool(r & missing) for r in rows),
              f"{float(sum(1 - survive(r) for r in rows)):.6f}")
    pmf = distribution(groups["excluded"], survive)
    print("P(complete=0..9)", *(f"{float(p):.10g}" for p in pmf))
    tail = sum(pmf[:3])
    print("P(complete<=2)", f"{float(tail):.10g}")
    return tail


def describe(name, keys, marks):
    bad = [k for k in keys if marks[k].flags]
    print(name, len(keys), len(set(keys)), max(Counter(keys).values(), default=0),
          len(bad), len(set(bad)),
          max(Counter(bad).values(), default=0),
          *(sum(flag in marks[k].flags for k in set(bad)) for flag in "VLCDT"))


def audit(name, rows, marks):
    groups = {g: [] for g in GROUPS}
    print(name, "uses unique max_reuse failed_uses distinct_failed max_failed_reuse V L C D T")
    pooled = [k for _, row in rows for k in row]
    describe("all", pooled, marks)
    for b in "BCDA":
        describe(b, [k for k in pooled if k[0] == b], marks)
    for i in range(4):
        describe(i+1, pooled[i::4], marks)
    for g, row in rows:
        groups[g].append(set(row))
    for g, histories in groups.items():
        describe(g, [k for r in histories for k in r], marks)
    print("group n complete one_missing multiple_missing clear_if_drop_L C D T")
    for g, histories in groups.items():
        failed = [[marks[k].flags for k in r if marks[k].flags] for r in histories]
        print(g, len(histories), sum(not f for f in failed), sum(len(f) == 1 for f in failed),
              sum(len(f) > 1 for f in failed),
              *(sum(set(f) == {flag} for f in failed) for flag in "LCDT"))
    return groups


def report(rows, kept, marks):
    missing = {k for k, m in marks.items() if m.flags}
    complete = Counter(g for g, row in rows if missing.isdisjoint(row))
    if (len(marks) != 759 or len(missing) != 18 or len(kept) != 39
            or complete != {"excluded": 2, "feasible": 81}
            or any(len(set(r)) != 16 for _, r in rows)):
        raise ValueError("changed history or side mask counts")
    print("flags n rival strong")
    for flags, n in sorted(Counter(m.flags for m in marks.values()).items()):
        subset = [m for m in marks.values() if m.flags == flags]
        print(flags or "pass", n, sum(m.rival for m in subset), sum(m.strong for m in subset))
    compare(marks)
    groups = audit("full", rows, marks)
    audit("disjoint", [rows[i] for i in kept], marks)
    tails = [placement(groups, missing, split) for split in (False, True)]
    print("Unusual under both placements", max(tails) <= Fraction(1, 20))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="original S87M WAV and CSVs")
    parser.add_argument("experiments", type=Path, help="pinned #5493, #5498 and #5502 files")
    parser.add_argument("track", type=Path, help="decoded tracks from #5498")
    parser.add_argument("cache", type=Path, help="new or verified external f32 file")
    parser.add_argument("--local", type=Path, help="read S09 HDF5 instead of HTTP ranges")
    args = parser.parse_args()
    prior = load_prior(args.experiments)
    windows = prior.windows
    events, labels, kept = windows.panel(args.directory, args.experiments, args.track)
    keys = windows.roster(events)
    cuts = windows.frames(keys, args.cache, args.local)
    marks = {}
    for key, cut in zip(keys, cuts, strict=True):
        marks[key] = diagnose(cut, prior)
        if bool(marks[key].flags) != (prior.measure(cut) is None):
            raise ValueError("different rejection mask from #5502")
    rows = [(g, [(b, t) for b, times in zip(windows.BUOYS, e, strict=True) for t in times])
            for g, e in zip(labels, events, strict=True)]
    report(rows, kept, marks)
