"""Independent recount from the saved marks, tracks and converted audio."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import median
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "third-buoy"))
import pulse

RULES = "transfer last median mean trend mirror early late reverse".split()
COS = np.cos(np.pi / 30)


def read(name):
    with (HERE / name).open(encoding="ascii") as f:
        return list(csv.DictReader(f))


def same_cone(view, i, j):
    return np.dot(view["u"][i], view["u"][j]) >= COS


def histories(view):
    t = view["t"].tolist()
    for i in range(bisect_left(t, 128000), bisect_left(t, 3712000)):
        picked = [t[i]]
        for j in range(i-1, -1, -1):
            gap = picked[-1] - t[j]
            if gap > 19200:
                break
            if gap < 2400 or not same_cone(view, i, j):
                continue
            if gap < 5600:
                break
            picked.append(t[j])
            if len(picked) == 5:
                gaps = [a-b for a, b in zip(picked, picked[1:])]
                m = median(gaps)
                if max(abs(d-m) for d in gaps)*5 <= m:
                    yield tuple(reversed(picked))
                break


def excess(left, a, right, b):
    def point(view, t):
        return np.array([np.interp(t/16000, np.arange(240), c) for c in view["xyz"]])
    return 1468*abs(a-b)/16000 - np.linalg.norm(point(left, a)-point(right, b))


def proposals(data, keys):
    seqs = {k: list(histories(data[k])) for k in keys}
    pool = []
    for target, witness in combinations(sorted(keys), 2):
        endings = [s[-1] for s in seqs[witness]]
        for a in seqs[target]:
            lo, hi = bisect_left(endings, a[-1]-32000), bisect_right(endings, a[-1]+32000)
            for b in seqs[witness][lo:hi]:
                errors = [abs((x-y)-(a[-1]-b[-1])) for x, y in zip(a, b)]
                if max(errors) > 96:
                    continue
                worst = max(excess(data[target], x, data[witness], y) for x, y in zip(a, b))
                if worst <= 10:
                    pool.append((a[-1], sum(errors), target, witness, b[-1], a, b, worst))
    floor = 0
    for end, residual, target, witness, last, a, b, worst in sorted(pool):
        if end < floor:
            continue
        floor = end + 192000
        view = data[witness]
        t = view["t"].tolist()
        i = bisect_left(t, last)
        d = next((t[j]-last for j in range(bisect_left(t, last+2400), len(t))
                  if same_cone(view, i, j)), None)
        gaps = [y-x for x, y in zip(a, a[1:])]
        h = median(gaps)
        fields = dict.fromkeys(RULES, "")
        fields.update(target=target, witness=witness, residual=residual, next_w="", median=round(end+h))
        for role, times in (("t", a), ("w", b)):
            fields.update({role+str(i): x for i, x in enumerate(times)})
        m = median(y-x for x, y in zip(b, b[1:]))
        if d is not None and 5600 <= d <= 19200 and 5*abs(d-m) <= m:
            avg = sum(gaps)/4
            # Advance from the mean by 2.5 times the fitted slope.
            trend = avg + sum((j-1.5)*g for j, g in enumerate(gaps))/2
            offsets = [d, gaps[-1], h, avg, trend, 2*h-d, d-1920, d+1920, d]
            fields.update(zip(RULES, (round(end+g) for g in offsets)))
            fields["next_w"] = last+d
        yield fields, worst


def inspect(probe, center, v):
    # Share the band pass and noise traces only. Interpolate on a local grid.
    lags = -16000 * (pulse.lander.VERT @ v) / 1500
    samples = np.array([np.interp(np.arange(-76, 84)+lag, np.arange(-100, 108),
                                  channel[center-100:center+108])
                        for lag, channel in zip(lags, probe.y)])
    beam = samples[:3].sum(axis=0)
    windows = np.lib.stride_tricks.sliding_window_view(beam[8:144], 8)
    power = (windows**2).mean(axis=1)/3
    i = int(power.argmax())
    peak = center+i-64
    baseline = probe.noise[center//16000]
    ratio = power[i]/baseline if baseline > 0 else 0

    def cosine(x, y):
        scale = np.linalg.norm(x)*np.linalg.norm(y)
        return (x @ y)/scale if scale else 0
    a, b, c, top = samples[:, i:i+32]
    low = min(cosine(x, y) for x, y in combinations((a, b, c), 2))
    held = cosine(top, beam[i:i+32])
    clipped = np.any(np.abs(probe.raw[:, peak-32:peak+32]) >= .999)
    hit = ratio >= 4 and low >= .35 and held >= .50 and not clipped
    js = np.arange(center-64, center+65)
    below = np.all(probe.e[js] <= probe.gate[js//16000])
    return peak, int(hit), int(clipped), int(below)


def check(folder, audio):
    data, groups, digests = {}, defaultdict(list), {}
    for row in read("views.csv"):
        k = row["view"]
        digests[k] = row["converted"]
        groups[k[:-1]].append(k)
        with np.load(folder / (k+".npz"), allow_pickle=False) as z:
            data[k] = {field: z[field] for field in ("t", "u", "v", "xyz")}
    assert len(groups) == 32 and len(data) == 121
    planned, outcomes = read("proposals.csv"), read("hits.csv")
    hits = {(r["target"], int(r["t4"]), r["method"]): r for r in outcomes}
    assert len(hits) == len(outcomes)
    by_target = defaultdict(list)
    rebuilt = (p for cut in sorted(groups) for p in proposals(data, groups[cut]))
    for (fields, worst), row in zip(rebuilt, planned, strict=True):
        assert abs(float(row["excess_m"])-worst) < 1e-4
        for key, value in fields.items():
            assert str(value) == row[key], (key, value, row)
        by_target[fields["target"]].append(fields)
    counts = [Counter(), Counter()]
    for k, rows in by_target.items():
        x = np.load(audio / (k+".npy"), allow_pickle=False)
        assert sha256(x.tobytes()).hexdigest() == digests[k]
        probe = pulse.Probe(x)
        t = data[k]["t"]
        for r in rows:
            direction = data[k]["v"][t.searchsorted([r["t3"], r["t4"]])].mean(axis=0)
            found, ordinary = {}, False
            for rule in RULES:
                center = r[rule]
                if center == "":
                    continue
                key = (k, r["t4"], rule)
                result = hits.pop(key)
                sign = -1 if rule == "reverse" else 1
                peak, hit, clip, below = inspect(probe, center, sign*direction)
                near = int(np.any(abs(t-center) <= 64))
                expected = [center, peak-center, hit, clip, below, near]
                assert expected == [int(result[f]) for f in "center delta hit clip below near".split()], key
                if rule == "transfer":
                    margin = excess(data[k], peak, data[r["witness"]], r["next_w"])
                    assert abs(float(result["excess_m"])-margin) < 1e-4, key
                found[rule] = hit
                ordinary |= rule in RULES[:6] and bool(near)
            if r["next_w"] != "":
                for total in counts[:1 if ordinary else 2]:
                    total.update(found)
                    total["issued"] += 1
        del probe
    assert not hits
    print(len(planned), "histories and", len(outcomes), "searches verified")
    for name, tally in zip(("all", "without marks"), counts):
        print(name, tally["issued"], [tally[k] for k in RULES])


if __name__ == "__main__":
    assert __debug__
    check(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else Path("../edges-out"))
