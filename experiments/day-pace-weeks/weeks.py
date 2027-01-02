"""Does the answer of T-4060 depend on the day on which a week starts? See plan.md. Needs numpy.

  python3 -I weeks.py gate    reproduce the published ranges only
  python3 -I weeks.py         the gate, then all boundaries
"""
import csv
import datetime as dt
import gzip
import hashlib
import io
import math
import pathlib
import sys
from bisect import bisect_left
from collections import defaultdict

import numpy as np

TABLE = pathlib.Path(__file__).resolve().parent.parent / "day-pace-canada" / "recordings.csv.gz"
SHA = "eb01b590b21ff9d88c2b2e760b4ce76d04924ff9eae32c0faf08904e47cdf2ed"
EAST = {"386": -54.19047, "507": -54.19012, "376": -53.46022, "504": -53.46050, "377": -49.19638, "506": -49.19592,
        "384": -53.27441, "510": -53.27477, "383": -48.73373, "505": -48.73358, "385": -49.38087, "509": -46.52543}
NEAR, BEFORE = 180 * 3600, 3780  # s: the usual pace, and the hour before (1.05 h)
LINE, COMPANY, NOISE = math.log(0.965), 0.18, 0.0032
BATCHES, DRAWS, SEED = 20, 10_000, 20270102
DAYS = "Friday Saturday Sunday Monday Tuesday Wednesday Thursday".split()


def load():
    text = gzip.decompress(TABLE.read_bytes())
    assert hashlib.sha256(text).hexdigest() == SHA, "another version of recordings.csv.gz"
    recorders = defaultdict(list)
    for r in csv.DictReader(io.StringIO(text.decode())):
        start = dt.datetime.strptime(r["recording"].split(".")[2], "%Y%m%dT%H%M%SZ")
        t = int((start - dt.datetime(2016, 1, 1)).total_seconds()) + 339  # whole seconds, so that 180 h is exact
        asked = float(r["asked_minutes"] or 0)
        recorders[r["station"], r["deployment"]].append(
            (t, int(r["shots"]), r["unreadable"] == "1", float(r["pace"]) if r["pace"] else None,
             float(r["second_minutes"]) / asked if asked > 0 else None))
    return {k: sorted(v, key=lambda x: x[0]) for k, v in sorted(recorders.items())}


def centred(points):
    """(time, value less the mean of all values nearer than 180 h), where there are five or more."""
    out, times = [], [t for t, _ in points]
    for t, v in points:
        near = []
        i = bisect_left(times, t - NEAR + 1)
        while i < len(points) and times[i] < t + NEAR:
            near.append(points[i][1])
            i += 1
        if len(near) >= 5:
            out.append((t, v - math.fsum(near) / len(near)))
    return out


def measures(recorders):
    """Two lists of (recorder, time, side, value). Side 0 is day, 1 is evening."""
    found = [], []
    for key, rows in recorders.items():
        times = [r[0] for r in rows]
        pace, company = [], []
        for i, (t, shots, unreadable, p, c) in enumerate(rows):
            first = bisect_left(times, t - BEFORE)
            if p is not None and not unreadable and i - first >= 3 and all(r[1] < 8 for r in rows[first:i + 1]):
                pace.append((t, p))
            if c is not None:
                company.append((t, c))
        for out, points in zip(found, (pace, company)):
            for t, v in centred(points):
                hour = (t / 3600 + EAST[key[1]] / 15) % 24
                side = 0 if 6 <= hour < 15 else 1 if hour >= 18 else None
                if side is not None:
                    out.append((key, t, side, v))
    return found


def blocks(rows, shift, days=7):
    """Count and sum by day, count and sum in the evening, one row for each block of a recorder."""
    sums = defaultdict(lambda: [0, 0.0, 0, 0.0])
    for key, t, side, v in rows:
        b = sums[" ".join(key) + f" {(t - 86400 * shift) // (86400 * days)}"]
        b[2 * side] += 1
        b[2 * side + 1] += v
    return np.array([sums[k] for k in sorted(sums)])  # the order of T-4060, which its seed needs


def contrast(s):
    return s[..., 1] / s[..., 0] - s[..., 3] / s[..., 2]


def published(s):
    drawn = np.random.default_rng(0).integers(len(s), size=(4000, len(s)))
    return contrast(s.sum(0)), *np.percentile(contrast(s[drawn].sum(1)), [2.5, 97.5])


def ends(s, rng):
    """Percentiles in every batch. Drawing n blocks with replacement is one multinomial count."""
    n = len(s)
    return np.array([np.percentile(contrast(rng.multinomial(n, np.full(n, 1 / n), DRAWS) @ s), [2.5, 97.5])
                     for _ in range(BATCHES)])


def corrected(pace_low, company_low):
    return pace_low + np.minimum(0, COMPANY * company_low) - NOISE


def gate(pace, company):
    p, c = blocks(pace, 0), blocks(company, 0)
    a, b = published(p), published(c)
    low = corrected(a[1], b[1])
    print("pace    {:+.6f} ({:+.6f} to {:+.6f}), {} weeks, {:.0f} by day, {:.0f} in the evening".format(*a, len(p), *p.sum(0)[[0, 2]]))
    print("company {:+.6f} ({:+.6f} to {:+.6f}), {} weeks, {:.0f} by day, {:.0f} in the evening".format(*b, len(c), *c.sum(0)[[0, 2]]))
    print(f"corrected lower end {low:+.6f}, line {LINE:+.6f}, room {low - LINE:+.6f}")
    want = -0.009256, -0.024880, 0.005054, -0.021129, -0.040242, -0.001982, -0.035323
    off = max(abs(x - y) for x, y in zip((*a, *b, low), want))
    assert off < 3e-6 and (len(p), len(c)) == (239, 184), "GATE FAILED"
    print(f"GATE PASS, at most {off:.7f} from the published numbers")


def scan(pace, company, days):
    answers = []
    for shift in range(days):
        rng = np.random.default_rng(SEED + shift)
        p, c = blocks(pace, shift, days), blocks(company, shift, days)
        a, b = ends(p, rng), ends(c, rng)
        low = corrected(a[:, 0], b[:, 0])
        room, error = low.mean() - LINE, low.std(ddof=1) / math.sqrt(BATCHES)
        answers.append("no" if room > 3 * error else "not clear" if room < -3 * error else "on the line")
        name = DAYS[shift % 7] + (" +7" if shift > 6 else "")
        print(f"{name:13s} {len(p):3d} {len(c):3d}  pace {a[:, 0].mean():+.6f} to {a[:, 1].mean():+.6f}  company {b[:, 0].mean():+.6f}"
              f"  corrected {low.mean():+.6f}  room {room:+.6f} (error {error:.6f})  {answers[-1]}")
    return answers


if __name__ == "__main__":
    pace, company = measures(load())
    gate(pace, company)
    if "gate" not in sys.argv:
        print("\nWeeks, by the day on which they start (UTC): blocks for pace and company, ends of the range")
        got = set(scan(pace, company, 7))
        print("VERDICT", "ROBUST" if got == {"no"} else "NOT SUPPORTED" if got == {"not clear"}
              else "DEPENDS ON THE BOUNDARY" if {"no", "not clear"} <= got else "UNRESOLVED")
        print("\nBlocks of 14 days, no vote")
        scan(pace, company, 14)
