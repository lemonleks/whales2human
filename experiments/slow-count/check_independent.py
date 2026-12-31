"""From repository root, python3 -I experiments/slow-count/check_independent.py.
Independent count check only. No resampling. Use unordered pairs within files
and exact fractions for both stages of averaging.
"""
import csv
import hashlib
import math
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from statistics import mean

ROOT = Path("experiments")
manifest = (ROOT / "slow-answers/prefix/inputs.sha256").read_text().splitlines()
hashes = {Path(name).name: h for h, name in map(str.split, manifest)}


def rows(year, kind):
    path = ROOT / "slow-listeners" / f"{year}-{kind}.csv"
    if hashlib.sha256(path.read_bytes()).hexdigest() != hashes[path.name]:
        raise ValueError(path)
    with path.open(newline="") as src:
        for record in csv.DictReader(src):
            key = record.pop("recording")
            if not all(math.isfinite(float(x)) for x in record.values()):
                raise ValueError(key)
            yield key, record


def apart(a, b):
    return abs(math.remainder(a - b, 360)) > 15


def load():
    for year in (2022, 2024):
        for key, row in rows(year, "recordings"):
            stamp = re.search(r"\d{8}T\d{6}", key).group()
            start = datetime.strptime(stamp, "%Y%m%dT%H%M%S")
            minute = (start - datetime(1970, 1, 1)) // timedelta(minutes=1)
            if key in files:
                raise ValueError(key)
            files[key] = year, minute, int(row["whales"])
            clock[minute].append(key)
        for key, row in rows(year, "bouts"):
            if files[key][0] != year:
                raise ValueError(key)
            calls[key].append((float(row["begin"]), float(row["bearing"])))


def recount(keys):
    votes, order = Counter(), Counter()
    pairs = positive = total = 0
    paired, uniform, matched = [], [], []
    for key in keys:
        year, m, count = files[key]
        group = sorted(calls[key])
        signs = [set() for _ in group]
        for (i, (t, a)), (j, (u, b)) in combinations(enumerate(group), 2):
            if apart(a, b):
                signs[i].add("later" if t < u else "tie")
                signs[j].add("earlier" if t < u else "tie")
        score = sum(map(bool, signs))
        votes[score] += 1
        for s in signs:
            if s:
                kind = "tie" if "tie" in s else "both" if len(s) == 2 else next(iter(s))
                order[kind] += 1
        total += len(group)
        near = [n for d in range(15, 46) for k in (m-d, m+d) for n in clock[k]]
        if any(files[n][0] != year for n in near):
            raise ValueError("cross-deployment neighbor")
        same_count = [n for n in near if files[n][2] == count]
        for controls, output in ((near, uniform), (same_count, matched)):
            if not controls:
                continue
            hits = [sum(any(apart(a, b) for _, b in calls.get(n, [])) for n in controls)
                    for _, a in group]
            cells = len(group) * len(controls)
            output.append((Fraction(score, len(group)), Fraction(sum(hits), cells)))
            if output is uniform:
                pairs += cells
                positive += sum(hits)
                paired.extend((int(bool(s)), Fraction(h, len(near))) for s, h in zip(signs, hits))

    print(f"positive / occupied files {len(keys) - votes[0]}/{len(keys)}, votes per file {dict(sorted(votes.items()))}")
    print(f"positive / all bouts {sum(order.values())}/{total}, order {dict(order)}, pooled neighbors {positive}/{pairs}")
    for title, sample in [("paired bouts", paired), ("equal files", uniform), ("equal count", matched)]:
        a, b = map(mean, zip(*sample))
        print(f"{title} n={len(sample)} same {float(a):.9f} near {float(b):.9f}")


files, clock, calls = {}, defaultdict(list), defaultdict(list)
load()
for subset in ("all", 2022, 2024):
    print(subset)
    recount([key for key in calls if subset == "all" or files[key][0] == subset])
