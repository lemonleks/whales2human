"""Independent T01 recount. Run with the directory containing S01/ and S06/."""

import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import accumulate
from math import ceil, floor
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "experiments"
PINS = {
    name: sha for sha, name in (s.split() for s in (EXP / "inputs.sha256").read_text().splitlines())
}


def checked(folder, name):
    path = folder / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != PINS[name]:
        raise ValueError(f"Input mismatch: {name}")
    return path


def rows(path):
    with path.open(encoding="utf-8", newline="") as source:
        yield from csv.DictReader(source)


def prefixes(folder):
    links = [
        (int(r["line"]), int(r["other_line"]), int(r["part"]))
        for r in rows(ROOT / "tools/coda-pairs.csv")
        if r["table"] == "dialogues"
    ]
    uses = Counter(i for a, b, _ in links for i in [a, b])
    path = checked(folder, "S01/sperm-whale-dialogues.csv")
    tags, roles, gaps, times = {}, {}, {}, {}
    pool = defaultdict(list)
    for i, row in enumerate(rows(path), 2):
        tags[i] = tag = row["REC"][2:6]
        roles[i] = int(row["Whale"])
        start = D(row["TsTo"]) - (D("7446.3355") if tag == "133a" else 0)
        gaps[i] = [D(row[f"ICI{k}"]) for k in range(1, int(row["nClicks"]))]
        times[i] = list(accumulate(gaps[i], initial=start))
        pool[tag].extend((t, i) for t in times[i])

    def clash(i):
        return any(
            abs(c - t) <= D(".002")
            for t, j in pool[tags[i]]
            if j != i and t <= times[i][4]
            for c in times[i][:5]
        )

    def ticks(i):
        return tags[i], floor(times[i][0] * 10), floor(times[i][4] * 10)

    kept, excluded = [], Counter()
    for a, b, part in links:
        if roles[b] == 1:
            a, b = b, a
        u, v = gaps[a][:4], gaps[b][:4]
        if max(uses[a], uses[b]) > 1:
            excluded["reused"] += 1
        elif part:
            excluded["partial"] += 1
        elif min(len(u), len(v)) < 4:
            excluded["short"] += 1
        elif min(u + v) < D(".015"):
            excluded["tiny"] += 1
        elif roles[a] != 1 or roles[b] <= 1:
            excluded["roles"] += 1
        elif max(abs(x - y) for x, y in zip(u, v)) > D(".002"):
            excluded["gaps"] += 1
        elif (sum(u) < D(".5")) != (sum(v) < D(".5")):
            excluded["tempo"] += 1
        elif clash(a) or clash(b):
            excluded["clash"] += 1
        else:
            kept.append((a, b, ticks(a), ticks(b), sum(v) < D(".5")))
    print("links", len(links), "excluded", dict(excluded), "directed", len(kept))
    by_source = defaultdict(Counter)
    for _, _, x, y, fast in kept:
        by_source[x[0], y[0]][fast] += 1
    print("before motion: A B fast slow pairs")
    for (a, b), c in sorted(by_source.items()):
        print(a, b, c[True], c[False], min(c[True], c[False]))
    return {tags[i] for i in uses}, kept


def counts(bits):
    return np.r_[0, np.cumsum(bits)]


def motion(folder, tag):
    (dep,) = [r for r in rows(EXP / "behaviour-labels/deployments.csv") if r["tag"].endswith(tag)]
    name = dep["tag"]
    mat = checked(folder, f"S06/{name}prh{13 if tag == '133b' else 10}.mat")
    m = loadmat(mat, variable_names=["p", "pitch", "fs"], squeeze_me=True)
    hz = 12.5 if tag == "133b" else 10
    assert m["fs"] == hz
    stop = min(int(dep["off_whale_s"]) - 30, {"078c": 16346, "091a": 6432}.get(tag, 99999))
    k = np.arange(stop * 10)
    take = k * 5 // 4 if hz == 12.5 else k
    p, pitch = (np.asarray(m[x][take], dtype=float) for x in ("p", "pitch"))
    valid = np.isfinite(p) & (k >= (int(dep["on_whale_s"]) + 30) * 10)
    for r in rows(EXP / "pressure-faults/faults.csv"):
        if r["tag"] == name:
            lo, hi = (D(r[x + "_s"]) * 10 for x in ("start", "end"))
            valid &= (k < float(lo - 10)) | (k > float(hi + 10))
    z = np.r_[np.full(4, np.nan), np.sort(sliding_window_view(p, 5), axis=1)[:, 2]]
    # Look forward from each potential start, then invert the start-to-decision relation.
    reaches = np.minimum.accumulate(np.where(z >= 30, k, len(k) + 1201)[::-1])[::-1]
    increasing = z[10:] > z[:-10]
    starts = (z[100:] - z[:-100] >= 5) & (reaches[:-100] <= k[:-100] + 1200)
    for lag in range(0, 100, 10):
        starts &= increasing[lag : lag + len(starts)]
    t = np.flatnonzero(starts)
    positive = t.searchsorted(k + 600, "right") > t.searchsorted(k, "right")
    return valid, z, np.degrees(pitch), positive, t, reaches


def maximum(ticks):
    # Latest feasible decision first, working backwards.
    n, stop = 0, len(ticks)
    while stop:
        stop = ticks.searchsorted(ticks[stop - 1] - 1800, "right")
        n += 1
    return n


def ceiling(data, speed):
    total = np.zeros(6, dtype=int)
    days = Counter()
    print("speed" if speed else "no-speed", "ticks hits max max_hits pairs discordant_bound")
    for tag, (valid, z, _, positive, *_) in sorted(data.items()):
        k = np.arange(604, len(z) - 1800)
        absent, deep = counts(~valid), counts(z > 10)
        keep = (absent[k + 1801] == absent[k - 604]) & (deep[k + 1] == deep[k - 50])
        if speed:
            keep &= z[k] - z[k - 50] < 1
        k = k[keep]
        yes = k[positive[k]]
        n, h = maximum(k), maximum(yes)
        row = len(k), len(yes), n, h, n // 2, min(n // 2, h)
        print(tag, *row)
        total += row
        days[tag[:3]] += n // 2
    print("all", *total, "date ceilings", dict(days))
    print("without largest date", total[4] - max(days.values()))


def replay(edges, data, shift=0, angle=True, swap=False):
    ready, dropped = [], Counter()
    for a, b, x, y, fast in edges:
        if swap:
            a, b, x, y = b, a, y, x
        for tag, first, fifth in (x, y):
            valid, z, pitch, pos, starts, reaches = data[tag]
            i, j = first + shift, fifth + shift
            if i < 604 or j >= len(z) or not valid[i - 604 : j + 1].all():
                dropped["history"] += 1
                break
            if angle and not np.isfinite(pitch[j - 60 : j + 1]).all():
                dropped["pitch missing"] += 1
                break
        else:
            if j + 1800 >= len(z) or not valid[j + 1 : j + 1801].all():
                dropped["follow-up"] += 1
            elif z[i - 50 : j + 1].max() > 10:
                dropped["deep"] += 1
            elif any(z[k] - z[k - 50] >= 1 for k in (i, j)):
                dropped["speed"] += 1
            elif angle and any(pitch[k - 9 : k + 1].mean() <= -5 for k in (i, j)):
                dropped["pitch"] += 1
            else:
                prev = starts[(starts >= i - 600) & (starts + 100 < i)]
                prior = (reaches[prev] < i).any()
                ready.append((j, b, a, tag, x[0], int(fast), int(pos[j]), int(prior)))
    last, support = {}, defaultdict(Counter)
    print("shift", shift, "pitch", angle, "swap", swap)
    for j, b, a, tag, source, fast, hit, prior in sorted(ready):
        if j - last.get(tag, -1800) < 1800:
            dropped["spacing"] += 1
            continue
        last[tag] = j
        support[source, tag][fast] += 1
        print(a, b, source, tag, "fast", fast, "hit", hit, "prior", prior)
    pairs = sum(min(c[0], c[1]) for c in support.values())
    print("excluded", dict(dropped), "kept", len(edges) - sum(dropped.values()), "pairs", pairs)


def extended(root, records):
    """Independent post hoc check by projecting half-open intervals."""

    def adjust(tag):
        return D("-7446.3355") if tag == "133a" else 0

    ranges = defaultdict(list)
    for row in rows(ROOT / "tools/coda-pairs.csv"):
        if row["table"] == "dialogues":
            a, b = row["tag"][2:], row["other_tag"][2:]
            dt = (D(row["other_tag_later_s"]) + adjust(b) - adjust(a)) * 10
            ranges[a, b].append(dt)
            ranges[b, a].append(-dt)
    spans, allowed = {}, {}
    for tag, (valid, z, *_) in records.items():
        edges = np.flatnonzero(np.diff(np.r_[0, valid, 0]))
        spans[tag] = [
            (left + 604, right) for left, right in edges.reshape(-1, 2) if right > left + 604
        ]
        allowed[tag] = ok = np.zeros(len(valid), bool)
        for left, right in spans[tag]:
            if left < right - 1800:
                t = np.arange(left, right - 1800)
                shallow = sliding_window_view(z[left - 50 : right - 1800], 51).max(axis=1) <= 10
                ok[t] = shallow & (z[t] - z[t - 50] < 1)

    marks = {tag: ([], []) for tag in records}
    prefixes_seen = 0
    for row in rows(root / "S01/sperm-whale-dialogues.csv"):
        tag = row["REC"][2:6]
        if tag in marks and int(row["nClicks"]) >= 5:
            gaps = [D(row[f"ICI{i}"]) for i in range(1, 5)]
            if min(gaps) >= D(".015"):
                prefixes_seen += 1
                t = floor(10 * (D(row["TsTo"]) + adjust(tag) + sum(gaps)))
                if 0 <= t < len(allowed[tag]) and allowed[tag][t]:
                    marks[tag][int(sum(gaps) >= D(".5"))].append(t)
    print("listed prefixes", prefixes_seen, "fast slow ticks positive max pairs")
    total = np.zeros(6, int)
    for tag, (fast, slow) in marks.items():
        f, s, right = [np.unique(np.asarray(v, int)) for v in (fast, slow, fast + slow)]
        n = maximum(right)
        line = (
            len(fast),
            len(slow),
            len(right),
            records[tag][3][right].sum(),
            n,
            min(maximum(f), maximum(s), n // 2),
        )
        print(tag, *line)
        total += line
    print("total", *total)

    for pad in (10, 600):
        total = np.zeros(6, int)
        for b, ok in allowed.items():
            covered = np.zeros_like(ok)
            for (i, a), d in ranges.items():
                if i == b:
                    lo, hi = floor(min(d)) - pad, ceil(max(d)) + pad
                    for left, right in spans[a]:
                        # [left,right) on A minus [lo,hi] in A-B time.
                        covered[max(0, left - hi) : max(0, right - lo)] = True
            t = np.flatnonzero(covered & ok)
            y = t[records[b][3][t]]
            n, h = maximum(t), maximum(y)
            total += (len(t), len(y), n, h, n // 2, min(h, n // 2))
        print("margin_s", pad // 10, "total", *total)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    tags, edges = prefixes(root)
    records = {tag: motion(root, tag) for tag in sorted(tags)}
    for use_speed in (True, False):
        ceiling(records, use_speed)
    for offset in (0, -10, 10):
        replay(edges, records, shift=offset)
    replay(edges, records, angle=False)
    replay(edges, records, swap=True)
    extended(root, records)
