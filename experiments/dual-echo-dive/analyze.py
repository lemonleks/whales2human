"""Window-first analysis of anonymous Gulf echo fits. Python 3.11+, offline."""
import csv
import hashlib
import io
import math
import random
import re
from collections import Counter, defaultdict
from datetime import date, timedelta
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from runpy import run_path
as_published = run_path(str(Path(__file__).resolve().parents[2] / 'tools/as_published.py'))['as_published']
from statistics import pvariance

HERE = Path(__file__).resolve().parent
PLAN = "ba94d404755263cfad769e02a0053d0be268ef8929c17c7e055b982c3f2f23f0"
CONTROLS = (*range(-2880, -899, 180), *range(900, 3241, 180))


def checked(path, digest):
    data = as_published(path, digest).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"SHA-256 mismatch: {path.name}")
    return data.decode("utf-8")


def load():
    plan = checked(HERE / "plan.md", PLAN)
    tables = {}
    for digest, name in re.findall(r"^([a-f0-9]{64})  (\S+\.csv)$", plan, re.M):
        data = checked(HERE.parents[1] / name, digest)
        tables[Path(name).stem] = list(csv.DictReader(io.StringIO(data)))
    fault = tables["known-faults"][87]
    if fault["id"] != "gulf-s9-is-s7" or "2 April 2020" not in fault["do"]:
        raise ValueError("Check S9 rule")
    heights = {r["deployment"]: int(r["depth_m"]) - 10 for r in tables["deployments"]}
    heights["dep01_s6"] = 675
    serial = {r["deployment"]: r["instrument"] for r in tables["positions"]}
    dates, labels, s9 = {}, {}, []
    for r in tables["encounters"]:
        i, dep = int(r["encounter"]), r["deployment"]
        if i in dates or r["holes"].strip() or not serial[dep] or dep not in heights:
            raise ValueError("Invalid encounter")
        labels[i] = serial[dep], dep, dep.split("_")[1]
        clock = Fraction(r["clock"])
        dates[i] = {date(1970, 1, 1) + timedelta(days=(clock + x) // 86400)
                    for x in (-4080, 4320)}
        if "s9" in dep:
            s9.append(max(dates[i]))
    if len(dates) != 73 or any(day >= date(2020, 4, 2) for day in s9):
        raise ValueError("Encounter count or S9 date")
    grid = Counter((int(r["encounter"]), int(r["moment"]), r["whole"])
                   for r in tables["moments"])
    if grid != Counter((i, m, "1") for i in dates for m in (0, *CONTROLS)):
        raise ValueError("Incomplete moment grid")
    fits = defaultdict(list)
    for r in tables["pieces"]:
        i, t = int(r["encounter"]), int(r["at"])
        # Integer tenths of milliseconds and tenths of ms/s.
        d, w = (int(Fraction(r[k]) * 10) for k in ("ms", "way"))
        fits[i].append((t, d, w, screen(d, w, heights[labels[i][1]])))
    return dates, labels, s9, fits


def screen(d, w, height):
    if w < 3:
        return False
    low, high = d - 30*w, d + 30*w
    if low <= 30 or (high + 30)*1450 >= 20000*height:
        return None
    return high - 30 > low + 30 and (
        2*height*math.log((high - 30)/(low + 30)) > 120/(1 - 2/1450))


def phase(rows, cutoff):
    slopes = [w for t, _, w, _ in rows if cutoff-900 < t <= cutoff]
    net = sum((w >= 3) - (w <= -3) for w in slopes)
    return Fraction(net, len(slopes)+3), sum(cutoff-360 < r[0] <= cutoff for r in rows)


def match(ids, fits, lag):
    p = {(i, m): phase(fits[i], m-lag) for i in ids for m in (0, *CONTROLS)}
    var = [pvariance(Fraction(p[i, m][j]) for i in ids for m in CONTROLS)
           for j in range(2)]

    def distance(i, m):
        return sum((p[i, m][j]-p[i, 0][j])**2 / v for j, v in enumerate(var) if v)

    return {i: sorted(CONTROLS, key=lambda m: (distance(i, m), m))[:3] for i in ids}


def window(rows, m, gap, duration, start):
    a, b = m+start, m+start+720
    pieces = [r for r in rows if a < r[0] <= b]
    kept = [r for r in pieces if r[3]]
    pairs = 0
    for (t, d, w, _), (u, e, v, _) in combinations(kept, 2):
        left, right = max(a, t-30, u-30), min(b, t+30, u+30)
        if right-left < duration:
            continue
        lo, hi = [d+w*(x-t) - e-v*(x-u) for x in (left, right)]
        pairs += min(lo, hi) > gap*10 or max(lo, hi) < -gap*10
    return len(pieces), sum(r[3] is None for r in pieces), len(kept), pairs


def components(dates):
    groups = []
    for i in sorted(dates):
        group = {i}
        for old in groups.copy():
            if any(dates[i] & dates[j] for j in old):
                group.update(old)
                groups.remove(old)
        groups.append(group)
    return sorted(groups, key=min)


def interval(groups, votes):
    # Votes are in thirds, so resampled totals stay integral.
    blocks = [(sum(votes[i] for i in g), len(g)) for g in groups]
    rng = random.Random(43864404)
    draws = []
    for _ in range(20000):
        total = count = 0
        for _ in groups:
            value, size = blocks[rng.randrange(len(groups))]
            total += value
            count += size
        draws.append(total/(3*count))
    draws.sort()

    def percentile(p):
        k, r = divmod(19999*p, 1000)
        return ((1000-r)*draws[k] + r*draws[k+1])/1000

    return percentile(25), percentile(975)


def main():
    dates, labels, s9, fits = load()
    ids = sorted(dates)
    groups = components(dates)
    matches = match(ids, fits, 30)
    print(f"encounters={len(ids)} whole={27*len(ids)} holes=0 date_groups={len(groups)}")
    print(f"S9 windows={len(s9)} latest_end_UTC={max(s9)} unsafe=0")

    def evaluate(name, controls, gap=28, duration=30, start=360):
        counts = {i: [window(fits[i], m, gap, duration, start)
                      for m in [0, *controls[i]]] for i in ids}
        flags = {i: [int(r[3] > 0) for r in rows] for i, rows in counts.items()}
        votes = {i: 3*f[0]-sum(f[1:]) for i, f in flags.items()}
        hits = sum(f[0] for f in flags.values())
        others = sum(sum(f[1:]) for f in flags.values())
        print(f"{name} call={hits}/{len(ids)} control={others}/{3*len(ids)} "
              f"D={sum(votes.values())/(3*len(ids)):+.6f}")
        return counts, flags, votes

    counts, flags, votes = evaluate("primary", matches)
    for name, columns in (("call", [0]), ("control", [1, 2, 3])):
        sums = [sum(counts[i][c][k] for i in ids for c in columns) for k in range(4)]
        print(f"{name} pieces={sums[0]} abstain={sums[1]} kept={sums[2]} pairs={sums[3]}")
    signs = Counter((v > 0)-(v < 0) for v in votes.values())
    lower, upper = interval(groups, votes)
    print(f"wins={signs[1]} ties={signs[0]} losses={signs[-1]} "
          f"date_bootstrap95=[{lower:+.6f},{upper:+.6f}]")
    partitions = {}
    for j, kind in enumerate(("recorder", "deployment", "site")):
        parts = defaultdict(set)
        for i in ids:
            parts[labels[i][j]].add(i)
        partitions[kind] = dict(sorted(parts.items()))
    partitions["date_group"] = {min(g): g for g in groups}
    deletions = []
    for kind, parts in partitions.items():
        for key, removed in parts.items():
            rest = [votes[i] for i in ids if i not in removed]
            d = sum(rest)/(3*len(rest)) if rest else math.nan
            deletions.append(d)
            print(f"omit {kind} {key} n_removed={len(removed)} D={d:+.6f}")
    if not any(votes.values()) or any(map(math.isnan, deletions)):
        verdict = "INCONCLUSIVE"
    elif sum(votes.values()) <= 0:
        verdict = "FAIL"
    elif lower > 0 and min(deletions) > 0:
        verdict = "PASS"
    else:
        verdict = "INCONCLUSIVE"
    print("VERDICT", verdict)
    print("Secondary only")
    for gap, seconds in ((20, 30), (40, 30), (28, 15), (28, 45)):
        evaluate(f">{gap}ms >={seconds}s", matches, gap, seconds)
    evaluate("center_phase", match(ids, fits, 0))
    evaluate("prior", matches, start=-1080)
    print("id dates_UTC group recorder deployment controls_s call_and_control_flags")
    for i in ids:
        days = ",".join(map(str, sorted(dates[i])))
        group = next(min(g) for g in groups if i in g)
        print(i, days, group, *labels[i][:2], ",".join(map(str, matches[i])),
              "".join(map(str, flags[i])))


if __name__ == "__main__":
    main()
