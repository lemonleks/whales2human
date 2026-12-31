"""Independently recount the Blake proposals and waveform checks, adapted from T-5224."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from itertools import combinations
from pathlib import Path
from statistics import median
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from source import wave
sys.path.insert(0, str(HERE.parent / "across-the-gap"))
from probe import Probe, lander

RULES = "transfer last median mean trend mirror early late reverse".split()
COS = np.cos(np.pi / 30)


def read(name):
    with (HERE / name).open(encoding="ascii") as f:
        return list(csv.DictReader(f))


def same_cone(view, i, j):
    return np.dot(view["u"][i], view["u"][j]) >= COS


def histories(view):
    t = view["t"].tolist()
    for i in range(bisect_left(t, 128000), bisect_left(t, 2752000)):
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


def proposals(data, target, witness):
    view = data[witness]
    t = view["t"].tolist()
    candidates = list(histories(view))
    endings = [b[-1] for b in candidates]
    floor = 0
    for a in histories(data[target]):
        end = a[-1]
        if end < floor:
            continue
        lo, hi = bisect_left(endings, end-32000), bisect_right(endings, end+32000)
        options = []
        for b in candidates[lo:hi]:
            errors = [abs((x-y)-(end-b[-1])) for x, y in zip(a, b)]
            if max(errors) <= 96:
                options.append((sum(errors), b[-1], b))
        if not options:
            continue
        residual, last, b = min(options)
        floor = end + 192000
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
        yield fields


def inspect(probe, center, v):
    # Share the band pass and noise traces only. Interpolate on a local grid.
    lags = -16000 * (lander.VERT @ v) / 1500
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
    return peak, int(hit), int(clipped), int(below), ratio, low, held


def read_marks(folder, key):
    with np.load(folder / (key+".npz"), allow_pickle=False) as z:
        data = {field: z[field] for field in ("t", "u", "v")}
    assert np.all(np.diff(data["t"]) > 0)
    return data


def check(out):
    reference = {(r["target"], r["t4"]): r["reference"] for r in read("withheld.csv")}
    known = defaultdict(Counter)
    planned, outcomes = read("proposals.csv"), read("hits.csv")
    hits = {(r["target"], int(r["t4"]), r["method"]): r for r in outcomes}
    assert len(hits) == len(outcomes)
    counts = defaultdict(lambda: [Counter(), Counter(), Counter()])
    expected = iter(planned)
    for row in sorted(read("views.csv"), key=lambda r: r["pair"]):
        k, w = row["target"], row["witness"]
        data = {key: read_marks(out, key) for key in (k, w)}
        totals = counts[row["panel"]]
        rows = list(proposals(data, k, w))
        if not rows:
            continue
        probe = Probe(wave(out, k), 0)
        t = data[k]["t"]
        for r in rows:
            assert {a: str(b) for a, b in r.items()} == next(expected), (k, r["t4"])
            direction = data[k]["v"][t.searchsorted([r["t3"], r["t4"]])].mean(axis=0)
            answer = None
            if r["next_w"] != "":
                i = bisect_left(t, r["t4"])
                answer = next((int(t[j]) for j in range(i+1, len(t))
                               if 2400 <= t[j]-t[i] <= 19200 and same_cone(data[k], i, j)), None)
                assert reference.pop((k, str(r["t4"]))) == (str(answer) if answer else "")
                if answer:
                    known[k[0]]["n"] += 1
            found, distances = {}, []
            for rule in RULES:
                center = r[rule]
                if center == "":
                    continue
                key = (k, r["t4"], rule)
                result = hits.pop(key)
                sign = -1 if rule == "reverse" else 1
                peak, hit, clip, below, ratio, low, held = inspect(probe, center, sign*direction)
                nearest = int(t[np.argmin(abs(t-center))])
                gap = abs(nearest-center)
                values = [center, peak-center, hit, clip, below, int(gap <= 64), nearest]
                fields = "center delta hit clip below near nearest".split()
                assert values == [int(result[f]) for f in fields], key
                for name, val, digits in [("ratio", ratio, 4), ("low", low, 5), ("top", held, 5)]:
                    assert abs(float(result[name])-val) < .501*10**(-digits), key
                if answer and max(abs(center-answer), abs(peak-answer)) <= 64:
                    known[k[0]][rule] += hit
                found[rule] = hit
                if rule in RULES[:6]:
                    distances.append(gap)
            if r["next_w"] != "":
                assert len(distances) == 6
                for radius, tally in zip((-1, 64, 2464), totals):
                    if min(distances) > radius:
                        tally.update(found)
                        tally["issued"] += 1
        del probe
    assert next(expected, None) is None and not hits and not reference
    print(len(planned), "histories and", len(outcomes), "searches verified")
    print("panel subset issued", *RULES)
    for panel, totals in sorted(counts.items()):
        print(panel, "known", known[panel]["n"], *[known[panel][k] for k in RULES])
        for name, tally in zip(("all", "without_64", "without_2464"), totals):
            print(panel, name, tally["issued"], *[tally[k] for k in RULES])


if __name__ == "__main__":
    assert __debug__
    check(Path(sys.argv[1]))
