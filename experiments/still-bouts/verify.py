"""Recount independently from the original files. Run at repository root."""
import csv
import hashlib
import math
import re
import sys
from collections import defaultdict, namedtuple
from pathlib import Path
from statistics import mean

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path("tools").resolve()))
from s06 import END, FAULTS  # constants only

root = Path(sys.argv[1])
text = Path("experiments/still-listener-coda/plan.md").read_text()
files = re.findall(r"`([^`]+\.(?:mat|csv))` \| `([a-f0-9]{64})`", text)
if len(files) != 23:
    raise ValueError("Check input list")
paths = [root / (f if f.startswith("S06/") else "S19A/" + f) for f, _ in files]
for path, (_, expected) in zip(paths, files):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(path.name)
with open("experiments/behaviour-labels/deployments.csv") as f:
    bounds = {r["tag"]: (float(r["on_whale_s"]), float(r["off_whale_s"])) for r in csv.DictReader(f)}
events = defaultdict(list)
with paths[0].open(newline="", encoding="utf-8") as f:
    for line, r in enumerate(csv.DictReader(f), 2):
        if float(r["nClicks"]) >= 3 and r["Focal"] and float(r["Focal"]) in (0, 1):
            start = float(r["TsTo"])
            events[r["Tag"]].append((start, start + float(r["Duration"]), line, int(float(r["Focal"]))))


def maximum(times):
    # Latest first: reverse schedule, independent of the chronological forecast.
    stop, n = math.inf, 0
    for t in sorted(times, reverse=True):
        if stop - t >= 60:
            stop, n = t, n + 1
    return n


def read_tag(path):
    tag = path.name[:9]
    mat = loadmat(path, variable_names=["p", "fs"])
    fs = float(mat["fs"].item())
    p = mat["p"].ravel().astype(float)
    limit = END.get(tag, len(p) / fs)
    p = p[:int(limit * fs)]
    clean = np.ones(p.size, bool)
    for a, b in FAULTS.get(tag, []):
        clean[max(round(a * fs) - round(fs), 0):round(b * fs) + round(fs) + 1] = False
    bad, good = np.flatnonzero(~clean), np.flatnonzero(clean)
    p[bad] = np.interp(bad, good, p[good])
    clean &= np.isfinite(p)
    on, off = bounds[tag]

    def covered(a, b):
        i, j = math.floor(a * fs), math.floor(b * fs)
        if tag == "sw15_091a" and a <= 6432 <= b or tag == "sw15_078c" and b >= 16346:
            return False
        return on <= a <= b < off and 0 <= i <= j < len(p) and clean[i:j+1].all()

    def depth(t):
        return float(p[math.floor(t * fs)])

    rows = events["sw" + tag[-4:]]
    prior, kept, last = [], 0, -math.inf
    for _, t, line, role in sorted(rows):
        if role or (tag == "sw14_106a" and t > 30625) or t - last < 60:
            continue
        kept += 1
        last = t
        if t - 30 >= 0 and t + 30 <= limit:
            ticks = range(math.ceil(t - 30 - 1e-12), math.floor(t + 30 + 1e-12) + 1)
            pre = [depth(k) for k in ticks if k <= math.floor(t + 1e-12)]
            if all(10 <= depth(k) <= 400 for k in [*ticks, t]) and max(pre) - min(pre) <= 2:
                prior.append(line)

    qualified, last, picked = [[], []], [-math.inf] * 2, [[], []]
    for _, t, line, role in sorted(rows, key=lambda x: x[1:3]):
        if not covered(t - 30, t):
            continue
        pre = [depth(t - 30), depth(t)] + [depth(k) for k in range(math.ceil(t - 30), math.floor(t) + 1)]
        if min(pre) < 10 or max(pre) > 400 or max(pre) - min(pre) > 2:
            continue
        qualified[role].append(t)
        if t - last[role] < 60:
            continue
        last[role] = t
        if covered(t, t + 30):
            b, y = pre[1] - pre[0], depth(t + 30) - pre[1]
            picked[role].append(Case(line, t, pre[1], b, y - b, abs(y - b) - abs(y - b - 2)))
    cap = min(maximum(qualified[0]), maximum(qualified[1]), maximum(qualified[0] + qualified[1]) // 2)
    return prior, kept, picked, cap


def pair(zero, one):
    used = []
    for a in zero:
        choices = [(abs(a.b-b.b), abs(a.d-b.d), abs(a.t-b.t), b.line, b) for b in one
                   if abs(a.t-b.t) >= 60 and abs(a.d-b.d) <= 20
                   and all(min(abs(a.t-u), abs(b.t-u)) >= 60 for u in used)]
        if choices:
            b = min(choices)[-1]
            used.extend([a.t, b.t])
            yield a, b


Case = namedtuple("Case", "line t d b residual gain")
scores = defaultdict(lambda: defaultdict(list))
total, ceiling, old = 0, 0, []
for path in paths[1:]:
    prior, kept, picked, cap = read_tag(path)
    old.extend(prior)
    total += kept
    ceiling += cap
    tag = path.name[:9]
    for role, cases in enumerate(picked):
        if cases:
            print(tag, role, *(x.line for x in cases))
            scores[f"gain{role}"][tag[:-1]].append(mean(x.gain for x in cases))
            scores[f"positive{role}"][tag[:-1]].append(mean(x.residual > 0 for x in cases))
    pairs = list(pair(*picked))
    if pairs:
        print(tag, "pairs", *(f"{a.line}-{b.line}" for a, b in pairs))
        scores["paired gain"][tag[:-1]].append(mean(a.gain - b.gain for a, b in pairs))
        scores["paired residual"][tag[:-1]].append(mean(a.residual - b.residual for a, b in pairs))
print("parent", total, len(old), *old)
print("pair ceiling", ceiling)
for key, days in sorted(scores.items()):
    print(key, len(days), f"{mean(map(mean, days.values())):.9f}")
