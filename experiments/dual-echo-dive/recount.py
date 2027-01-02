"""Independent replay by time sweep, exact phase moments and decimal geometry."""
from bisect import bisect_right
from csv import reader
from datetime import datetime, timezone
from decimal import Decimal, getcontext
from fractions import Fraction as Q
from hashlib import sha256
from math import isnan
from pathlib import Path
from runpy import run_path
as_published = run_path(str(Path(__file__).resolve().parents[2] / 'tools/as_published.py'))['as_published']
from random import Random

ROOT = Path(__file__).resolve().parents[2]
FOLDER = "experiments/group-turns/new/"
HASHES = {
    "experiments/dual-echo-dive/plan.md": "ba94d404755263cfad769e02a0053d0be268ef8929c17c7e055b982c3f2f23f0",
    FOLDER+"encounters.csv": "2c92bcd37b551d386c976f36fb46df596b8368571be2ae843967b9be2df07b58",
    FOLDER+"moments.csv": "7936b0d5ec379a57d831cf4c295647fc46398c40090a7197c6ff2a9c443c37b0",
    FOLDER+"pieces.csv": "58ae787b6736edf40048f7d3f011691d8a642bb85c3b864dbf6bc635530810fa",
    "experiments/gulf-fast-start/deployments.csv": "3546563e0e06c66ff98c9a58d9aa6fba84fdd5a55991693ec6ebc30bc90cbedb",
    "experiments/deep-gulf/positions.csv": "41646383b02a6304400e6c32430181f2b50f558819864053a9b78d38373d9a54",
    "tools/known-faults.csv": "ed537ed2999cc279830cafca421fe6d26ceda0210f13296c2ba57771d68d4049",
}


def inputs():
    rows = {}
    for name, expected in HASHES.items():
        raw = as_published(ROOT / name, expected).read_bytes()
        if sha256(raw).hexdigest() != expected:
            raise ValueError("Wrong digest for " + name)
        if name.endswith(".csv"):
            rows[Path(name).stem] = list(reader(raw.decode().splitlines()))[1:]
    if rows["known-faults"][87][0] != "gulf-s9-is-s7":
        raise ValueError("S9 warning missing")
    return rows


def inventory(data):
    bottom = {r[1]: int(r[3]) for r in data["deployments"]}
    bottom.update(dep01_s6=685)
    devices = {r[0]: r[-1] for r in data["positions"]}
    dep, days, grid, s9 = {}, {}, {}, []
    for key, _, name, _, stamp, holes, _ in data["encounters"]:
        i = int(key)
        if i in dep or holes or not devices[name] or not bottom[name]:
            raise ValueError("Bad encounter " + key)
        dep[i] = name
        grid[i] = []
        first, last = (datetime.fromtimestamp(float(stamp)+s, timezone.utc).date().isoformat()
                       for s in (-4080, 4320))
        days[i] = sorted({first, last})
        if "s9" in name.lower():
            if last >= "2020-04-02":
                raise ValueError("S9 date invalid")
            s9.append(last)
    for key, offset, whole, *_ in data["moments"]:
        if int(whole) != 1:
            raise ValueError("Missing follow-up")
        grid[int(key)].append(int(offset))
    expected = [180*k for k in range(-16, 19) if abs(k) >= 5 or k == 0]
    if len(dep) != 73 or any(sorted(ms) != expected for ms in grid.values()):
        raise ValueError("Invalid schedule")
    # Flood fill the graph linking encounters to calendar dates.
    remaining = set(dep)
    groups = {}
    while remaining:
        root = min(remaining)
        pending = [root]
        while pending:
            i = pending.pop()
            if i in remaining:
                remaining.remove(i)
                groups[i] = root
                pending.extend(j for j in remaining if set(days[j]).intersection(days[i]))
    print(f"encounters={len(dep)} whole={sum(map(len, grid.values()))} holes=0 "
          f"date_groups={len(set(groups.values()))}")
    print(f"S9 windows={len(s9)} latest_end_UTC={sorted(s9)[-1]} unsafe=0")
    return dep, devices, bottom, days, grid, groups


def select(tracks, grid, shift):
    # Prefix sums and two binary searches give the two matching coordinates.
    features = {}
    controls = []
    for i, rows in tracks.items():
        times, signed = [], [0]
        for t, _, v in rows:
            times.append(t+shift)
            signed.append(signed[-1]+int(v >= Decimal(".3"))-int(v <= Decimal("-.3")))
        for m in grid[i]:
            a, b, c = [bisect_right(times, m-x) for x in (900, 360, 0)]
            features[i, m] = Q(signed[c]-signed[a], c-a+3), c-b
            if m:
                controls.append(features[i, m])

    # N squared times variance. Cross multiply instead of standardizing.
    x, y = (len(col)*sum(v*v for v in col)-sum(col)**2 for col in zip(*controls))
    result = {}
    for i, moments in grid.items():
        base, number = features[i, 0]
        distances = []
        for m in moments:
            if m:
                net, count = features[i, m]
                rank = (base-net)**2*(y or 1) + (number-count)**2*(x or 1)
                distances.append((rank, m))
        result[i] = [m for _, m in sorted(distances)[:3]]
    return result


def sweep(rows, bottom, queries):
    """Index by overlapping fits first, then assign each pair to eligible windows."""
    h = bottom-10
    ratio = (Decimal(120)*1450/(1448*2*h)).exp()
    live = []
    # Statistics per window: total, invalid, steep, qualifying pairs.
    totals = {q: [0]*4 for q in queries}
    for t, delay, rate in rows:
        windows = {q for q in queries if q[0] < t <= q[0]+720}
        for q in windows:
            totals[q][0] += 1
        if rate < Decimal("0.3"):
            continue
        change = 30*rate
        if delay <= change+3 or 1450*(delay+change+3) >= 2000*h:
            for q in windows:
                totals[q][1] += 1
            continue
        if delay+change-3 <= ratio*(delay-change+3):
            continue
        for q in windows:
            totals[q][2] += 1
        intercept = delay-rate*t
        live = [item for item in live if item[0] >= t-60]
        for u, slope, origin, eligible in live:
            for q in eligible & windows:
                start, gap, seconds = q
                left = max(t-30, start)
                right = min(u+30, start+720)
                if right-left < seconds:
                    continue
                # The entire affine difference lies in a band around its midpoint.
                drift = rate-slope
                twice_mid = 2*(intercept-origin) + drift*(right+left)
                if abs(twice_mid) - abs(drift)*(right-left) > 2*gap:
                    totals[q][3] += 1
        live.append((t, rate, intercept, windows))
    return totals


def resample(blocks, score):
    rng = Random(43864404)
    samples = []
    for _ in range(20000):
        drawn = [i for _ in blocks for i in rng.choice(blocks)]
        samples.append(Q(sum(map(score.get, drawn)), 3*len(drawn)))
    samples.sort()
    limits = []
    for tail in (1, 39):
        idx, rem = divmod(tail*(len(samples)-1), 40)
        limits.append(float(samples[idx]+(samples[idx+1]-samples[idx])*rem/40))
    return limits


def decide(ids, scores, categories):
    partitions = {}
    for name, values in categories.items():
        partitions[name] = [[i for i in ids if values[i] == v] for v in sorted(set(values.values()))]
    lo, hi = resample(partitions["date_group"], scores)
    wins = sum(v > 0 for v in scores.values())
    losses = sum(v < 0 for v in scores.values())
    print(f"wins={wins} ties={len(ids)-wins-losses} losses={losses} "
          f"date_bootstrap95=[{lo:+.6f},{hi:+.6f}]")
    total = sum(scores.values())
    checks = []
    for name, sets in partitions.items():
        for members in sets:
            n = len(ids)-len(members)
            d = (total-sum(scores[i] for i in members))/(3*n) if n else float("nan")
            checks.append(d)
            print(f"omit {name} {categories[name][members[0]]} n_removed={len(members)} D={d:+.6f}")
    verdict = "INCONCLUSIVE"
    if wins+losses and not any(isnan(d) for d in checks):
        if total <= 0:
            verdict = "FAIL"
        elif all(d > 0 for d in [lo, *checks]):
            verdict = "PASS"
    print("VERDICT", verdict)


def main():
    getcontext().prec = 50
    data = inputs()
    dep, devices, bottom, days, grid, groups = inventory(data)
    ids = sorted(grid)
    tracks = {i: [] for i in ids}
    for key, at, ms, way, _ in data["pieces"]:
        tracks[int(key)].append((int(at), Decimal(ms), Decimal(way)))
    for rows in tracks.values():
        rows.sort()
    chosen = select(tracks, grid, 30)
    original = select(tracks, grid, 0)
    designs = [
        ("primary", chosen, 360, 28, 30),
        (">20ms >=30s", chosen, 360, 20, 30),
        (">40ms >=30s", chosen, 360, 40, 30),
        (">28ms >=15s", chosen, 360, 28, 15),
        (">28ms >=45s", chosen, 360, 28, 45),
        ("center_phase", original, 360, 28, 30),
        ("prior", chosen, -1080, 28, 30),
    ]
    buckets = {}
    for i in ids:
        queries = {(m+a, g, s) for _, table, a, g, s in designs for m in [0]+table[i]}
        buckets[i] = sweep(tracks[i], bottom[dep[i]], queries)
    instruments = {i: devices[dep[i]] for i in ids}
    sites = {i: dep[i].split("_")[1] for i in ids}
    categories = dict(recorder=instruments, deployment=dep, site=sites, date_group=groups)
    audit = {}
    for label, table, offset, gap, duration in designs:
        calls, others, contrasts = [], [], {}
        for i in ids:
            four = [buckets[i][m+offset, gap, duration] for m in [0]+table[i]]
            calls.append(four[0])
            others.extend(four[1:])
            bits = "".join("1" if x[-1] else "0" for x in four)
            contrasts[i] = 4*int(bits[0])-bits.count("1")
            if label == "primary":
                audit[i] = bits
        a = sum(bool(r[-1]) for r in calls)
        b = sum(bool(r[-1]) for r in others)
        delta = Q(a, len(calls))-Q(b, len(others))
        print(f"{label} call={a}/{len(calls)} control={b}/{len(others)} D={float(delta):+.6f}")
        if label == "primary":
            for name, windows in (("call", calls), ("control", others)):
                pieces, invalid, retained, pairs = map(sum, zip(*windows))
                print(f"{name} pieces={pieces} abstain={invalid} kept={retained} pairs={pairs}")
            decide(ids, contrasts, categories)
            print("Secondary only")
    print("id dates_UTC group recorder deployment controls_s call_and_control_flags")
    for i in ids:
        print(i, ",".join(days[i]), groups[i], instruments[i], dep[i],
              ",".join(str(m) for m in chosen[i]), audit[i])


if __name__ == "__main__":
    main()
