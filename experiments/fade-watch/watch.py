"""T-1606. Run from repository root with external DATA. Do not redistribute input tables."""

import csv
import hashlib
import sys
from collections import Counter
from itertools import pairwise, permutations
from math import ceil, floor
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path("tools").resolve()))
from s06 import FAULTS

# Native clock, inclusive start, exclusive stop and seconds added to native time.
VIEWS = {
    "119a": (697, 33363, 0),
    "119b": (0, 31572, 1870.160750),
    "078a": (0, 35538, 0),
    "078b": (642, 18930, 1224.2239),
    "078c": (0, 16346, 2466.8383),
    "090a": (0, 36851, 0),
    "090b": (0, 32423, 1449.715),
    "091a": (6433, 31504, 0),
    "091b": (5373, 29500, 2000.202),
    "133a": (0, 22222, 0),
    "133b": (2343, 16260, 109.238),
}


def verified(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path.name)
    return path


def read(root):
    pins = Path("experiments/listing-share/inputs.sha256").read_text().splitlines()
    pin = {name: h for h, name in map(str.split, pins)}
    listing = verified(root / "S19A.csv", pins[-1].split()[0])
    axes = verified(
        Path("experiments/nose-axis/stays.csv"),
        "3a80c4d90513ccc16642bdf53dbbd928e5ab0654a81cfce4dc4714d8a4655c82",
    )
    with listing.open(encoding="latin1") as f, axes.open() as g:
        marks, stays = list(csv.DictReader(f)), list(csv.DictReader(g))
    data = {}
    for key, (lo, hi, offset) in VIEWS.items():
        (name,) = [n for n in pin if key + "prh" in n]
        tag = name[:9]
        mat = loadmat(verified(root / "S06" / name, pin[name]), variable_names=["p", "A", "fs"])
        fs = mat["fs"].item()
        z = mat["p"].ravel()[(np.arange(hi) * fs).astype(int)].astype(float)
        z[:lo] = np.nan
        for a, b in FAULTS.get(tag, []):
            z[max(0, ceil(a - 1)) : floor(b + 1) + 1] = np.nan
        events = []
        for m in marks:
            if m["Tag"] != "sw" + key:
                continue
            s = float(m["TsTo"])
            e = s + float(m["Duration"])
            if lo <= s <= e < hi:
                events.append((s, e, float(m["Focal"] or -1), float(m["nClicks"])))
        directions = [
            (float(r["from_s"]), float(r["to_s"]), [float(r["forward_" + v]) for v in "xyz"])
            for r in stays
            if r["tag"] == tag
        ]
        data[key] = SimpleNamespace(
            z=z, fs=fs, acc=mat["A"], axes=directions, events=events, offset=offset, key=key
        )
    return data


def pressure_grid(B, R, d):
    z = B.z
    i = np.arange(len(z))
    # A stay can only begin at a witnessed upward crossing.
    b = np.maximum.accumulate(np.where((np.roll(z, 1) >= 10) & (z < 10), i, -1))
    broken = np.maximum.accumulate(np.where(~(z < 10), i, -1))
    times = i[(b > broken) & (i - b >= 300) & (z - np.roll(z, 30) < 3)]
    wet = np.r_[0, np.cumsum(z >= 2)]
    bad = np.r_[0, np.cumsum(~np.isfinite(R.z))]
    grid = {}
    for t in times.tolist():
        j, k = floor(t - d), floor(t - 300 - d)
        if k < 0 or j >= len(R.z) or bad[j + 1] != bad[k]:
            continue
        band = int(R.z[j] >= 2) + int(R.z[j] >= 10)
        state = band, wet[t + 1] - wet[t - 299] >= 150
        grid[t] = (int(b[t]), state, z[t], z[t] - z[t - 30])
    return grid


def match(t, grid):
    b, state, p, motion = grid[t]
    options = []
    for w, (a, other, q, change) in grid.items():
        if w + 330 > t:
            break
        if a >= b or other != state:
            continue
        delta = [abs((t - b) - (w - a)) / 60, abs(p - q) / 2, abs(motion - change) / 2]
        if max(delta) <= 1:
            options.append((sum(delta), w))
    return min(options)[1] if options else None


def verdict(tag, t):
    """- incomplete, . no crossing, x transient/too shallow, n tilt fails, ? tilt unknown, + supported."""
    if t is None or t + 330 >= len(tag.z) or not np.isfinite(tag.z[t : t + 331]).all():
        return "-"
    ahead = tag.z[t + 1 : t + 301] >= 10
    if not ahead.any():
        return "."
    c = t + 1 + ahead.argmax()
    p = tag.z[c : c + 31]
    if p.min() < 10 or p.max() < 30:
        return "x"
    for a, b, axis in tag.axes:
        if a <= c - 3 and c <= b:
            medians = []
            for s in range(c - 3, c):
                v = tag.acc[ceil(s * tag.fs) : ceil((s + 1) * tag.fs)]
                norm = np.linalg.norm(v, axis=1)
                if not np.isfinite(norm).all() or not norm.all():
                    return "?"
                medians.append(np.median(np.degrees(np.arcsin(np.clip(v @ axis / norm, -1, 1)))))
            return "+" if max(medians) <= -5 else "n"
    return "?"


def moving(z, s):
    if s < 5 or not np.isfinite(z[s - 5 : s + 1]).all():
        return "?"
    return "1" if z[s] - z[s - 5] >= 1 else "0"


def issue(t, b, remote, local, reverse):
    r = [m for m in remote if m[1] <= t]
    l = [m for m in local if m[1] <= t]
    stream = [m for m in l if m[2] == 0] if reverse else [m for m in r if m[2] == 1]
    if any(e > t - 300 for _, e, _, _ in stream):
        return
    for s, e, _, n in sorted(stream, key=lambda x: -x[1]):
        if e < b or ceil(e + 300) != t:
            continue
        if not reverse and any(f == 1 and k == n and abs(u - s) <= 1 for u, _, f, k in l):
            continue
        earlier = any(f == 0 and max(b, e - 300) <= u < e - 2 for _, u, f, _ in r)
        recent = [[m for m in view if m[1] > t - 300] for view in (r, l)]
        return s, earlier, recent


def replay(data, reverse=False, shift=0):
    rows, counts = [], Counter()
    for B, R in permutations(data.values(), 2):
        if B.key[:3] != R.key[:3]:
            continue
        d = R.offset - B.offset + shift
        remote = [(s + d, e + d, f, n) for s, e, f, n in R.events]
        grid = pressure_grid(B, R, d)
        counts["pair_seconds"] += len(grid)
        counts["pair_stays"] += len({v[0] for v in grid.values()})
        stream = B.events if reverse else remote
        counts["anchor_rows"] += sum(f == (0 if reverse else 1) for _, _, f, _ in stream)
        times = {ceil(e + 300) for _, e, f, _ in stream if f == (0 if reverse else 1)}
        counts["candidate_times"] += len(times)
        seen = set()
        for t in sorted(times & grid.keys()):
            counts["pressure_ok"] += 1
            b = grid[t][0]
            args = t, b, remote, B.events, reverse
            signal = issue(*args)
            if not signal:
                counts["later_or_disputed"] += 1
                continue
            if b in seen:
                counts["repeat"] += 1
                continue
            seen.add(b)
            s, earlier, (r, l) = signal
            # Rebuild on the prefix, then add a mark on the anchor stream.
            u, v = [[m for m in view if m[1] <= t] for view in (remote, B.events)]
            anchor = v if reverse else u
            anchor.append((t, t + 0.01, int(not reverse), 5))
            assert issue(t, b, u, v, reverse) == signal
            anchor.append((t - 1, t, int(not reverse), 5))
            assert not issue(t, b, u, v, reverse)
            w = match(t, grid)
            j = floor(t - d)
            rows.append(
                SimpleNamespace(
                    B=B.key,
                    R=R.key,
                    t=t,
                    b=b,
                    w=w,
                    r=len(r),
                    l=len(l),
                    focal=sum(m[2] == 1 for m in l),
                    other=sum(m[2] == 0 for m in l + r),
                    gap=not (l or r),
                    guard=not any(m[1] > t - 298 for m in l + r),
                    earlier=earlier,
                    motion=moving(B.z, ceil(s) - 1) + moving(B.z, t),
                    y=verdict(B, t),
                    control=verdict(B, w),
                    partner=verdict(R, j) if R.z[j] < 10 else "deep",
                )
            )
    print("B proxy" if reverse else "R proxy", shift, dict(counts))
    return rows


def summary(rows):
    for gap in (True, False):
        group = [r for r in rows if r.gap == gap]
        print(
            "G" if gap else "V",
            len(group),
            dict(Counter(r.y for r in group)),
            "paired",
            dict(Counter(r.y + r.control for r in group if r.w is not None)),
        )


def limits(rows):
    # All unknown outcomes may switch. Gains use +1 for a correction, -1 for a lost hit.
    return tuple(sum(sign if r.y in "?-" else 1 if r.y == "+" else -1 for r in rows) for sign in (-1, 1))


def contrast(rows, reverse):
    g = [r for r in rows if r.gap]
    v = [r for r in rows if not r.gap]
    extra = [r for r in v if (r.l if reverse else r.r) == 0]
    print(
        "gain over stay",
        limits(g),
        "over leave",
        tuple(-x for x in limits(v)[::-1]),
        "extra vetoes",
        len(extra),
        "extra gain",
        tuple(-x for x in limits(extra)[::-1]),
    )
    once = [limits([r for r in g if r is not lost]) for lost in g]
    if once:
        print(
            "vs stay, one hidden veto",
            min(x for x, y in once),
            max(y for x, y in once),
            "arbitrary vetoes",
            -sum(r.y != "+" for r in g),
            sum(r.y in "+?-" for r in g),
        )


def details(rows, data, reverse):
    print("all")
    contrast(rows, reverse)
    for date in sorted({r.B[:3] for r in rows}):
        print("omit", date)
        contrast([r for r in rows if not r.B.startswith(date)], reverse)
    first = {}
    crossings = set()
    for r in sorted(rows, key=lambda x: (x.t, x.R)):
        first.setdefault((r.B, r.b), r)
        if r.y in "+?nx":
            B, R = data[r.B], data[r.R]
            c = r.t + 1 + int(np.argmax(B.z[r.t + 1 : r.t + 301] >= 10))
            crossings.add((r.B, c))
            if not reverse and r.y == "+":
                d = R.offset - B.offset
                j = floor(r.t - d)
                k = j + 1 + int(np.argmax(R.z[j + 1 : j + 301] >= 10))
                marks = sorted((s + d, e + d) for s, e, _, _ in R.events if r.t - 300 < e + d <= r.t)
                last = max(e + d for _, e, f, _ in R.events if f == 1 and e + d <= r.t)
                print(
                    "joint B/R lag, separation",
                    c - r.t,
                    round(k + d - r.t),
                    round(abs(c - k - d), 2),
                    "R intervals from A end",
                    [(round(s - last), round(e - last)) for s, e in marks],
                    "overlap",
                    any(a[1] > b[0] for a, b in pairwise(marks)),
                )
    print("distinct followed crossings", len(crossings))
    print("first per B stay")
    summary(list(first.values()))
    contrast(list(first.values()), reverse)


if __name__ == "__main__":
    data = read(Path(sys.argv[1]))
    for reverse, shift in [(False, 0), (True, 0), (False, -1), (False, 1), (False, 120)]:
        rows = replay(data, reverse, shift)
        summary(rows)
        if not shift:
            for day in ("119", "078", "090", "091", "133"):
                print("date", day)
                summary([r for r in rows if r.B.startswith(day)])
            print("2s guard: retained outcomes", dict(Counter(r.y for r in rows if r.guard)))
            print("B R age Rmarks Bmarks Bown other earlier motion outcome control R_outcome")
            for r in rows:
                print(
                    r.B,
                    r.R,
                    r.t - r.b,
                    r.r,
                    r.l,
                    r.focal,
                    r.other,
                    int(r.earlier),
                    r.motion,
                    r.y,
                    r.control if r.w is not None else "NA",
                    r.partner,
                )
            print(
                "distinct stays, controls",
                len({(r.B, r.b) for r in rows}),
                len({(r.B, r.w) for r in rows if r.w is not None}),
            )
            print("guard changes", sum(r.guard != r.gap for r in rows))
            print("earlier competing")
            summary([r for r in rows if r.earlier])
            print("no motion flags")
            summary([r for r in rows if r.motion == "00"])
            details(rows, data, reverse)
