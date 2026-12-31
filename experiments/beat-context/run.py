"""Build the ordinary replay and two competing witnesses for each middle."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from pathlib import Path
import sys

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import panel
from panel import VIEWS, E
from probe import Probe
sys.path.insert(0, str(E/"wrong-day"))
try:
    from match import envelopes, unique
finally:
    sys.path.pop(0)

FLOW = "t wday files trains trials unique repeat crowded visible gaps".split()
LINKS = "id t w P A M B N p a b n m q sample hit".split()
PAIRS = ("id bank offers timed exact choice w P A M B N q "
         "t_left t_right s_left s_right d_left d_right").split()


def day(k):
    return VIEWS[k]["date"]


def forecast(s, f):
    _, A, M, B, _ = s
    _, a, b, _ = f
    return round(a + Fraction((b-a)*(M-A), B-A))


def exterior(d, f):
    p, a, _, n = f
    i = d.t.searchsorted(a)
    assert d.t[i] == a
    left = d.near(i, p-38400, p-2400)
    right = d.near(i, n+2400, n+38400)
    return (p-int(d.t[left[-1]]) if len(left) else 0,
            int(d.t[right[0]])-n if len(right) else 0)


def build_index(data, dev):
    items = [(w, tuple(map(int, s))) for w, (_, seq) in data.items()
             if w.endswith(dev) for s in seq]
    xyz = np.array([(p-a, b-a, n-a) for _, (p,a,_,b,n) in items], dtype=int).reshape(-1, 3)
    return items, xyz, cKDTree(xyz)


def candidates(t, d, lookup):
    items, xyz, tree = lookup
    boxes = list(envelopes(d.t, d.u, 172*16000))
    offers, replacements = defaultdict(list), defaultdict(list)
    if not boxes:
        return offers, replacements
    hits = tree.query_ball_point([b[2] for b in boxes], r=96, p=np.inf)
    for (f, m, center, lo, hi), ids in zip(boxes, hits, strict=True):
        for j in ids:
            w, s = items[j]
            if any(v < x or v > y for v,x,y in zip(xyz[j],lo,hi)):
                continue
            if w[0] == "C" and abs(f[1]-s[1]) <= 32000 and (t[:-3] == w[:-3] or day(t) != day(w)):
                offers[w].append((s, f, m))
            if m >= 0 and day(t) != day(w):
                replacements[f, w[0]].append((w, s))
    return offers, replacements


def options_for_middle(idx, s, w, t, f, m, sample, pool, probe, data):
    # No exterior marks enter the ranking. The same center on the same
    # target bracket always has the same waveform result.
    p, a, b, n = f
    ext = exterior(data[t][0], f) + exterior(data[w][0], (s[0], s[1], s[3], s[4]))
    for group in "CB":
        others = pool[f, group]
        timed = 0
        qualified = []
        for k, seq in others:
            q = forecast(seq, f)
            if abs(q-sample) > 64:
                continue
            timed += 1
            if m == 0 and probe(q) != (1, sample):
                continue
            P, A, M, B, N = seq
            distance = abs((p-a)-(P-A))+abs((b-a)-(B-A))+abs((n-a)-(N-A))
            qualified.append((distance, k, seq, q))
        base = idx, group, len(others), timed, len(qualified)
        if not qualified:
            yield dict(zip(PAIRS, base+("none",)))
            continue
        first = min(qualified, key=lambda r:(r[1], r[2][1]))
        near = min(qualified, key=lambda r:(r[0], r[1], r[2][1]))
        picks = [("both", first)] if first == near else [("first", first), ("nearest", near)]
        for how, (_, k, seq, q) in picks:
            edge = exterior(data[k][0], (seq[0], seq[1], seq[3], seq[4]))
            row = base + (how, k, *seq, q, *ext, *edge)
            yield dict(zip(PAIRS, row, strict=True))


def analyze(t, data, lookup, dirs, results):
    d = data[t][0]
    offers, pool = candidates(t, d, lookup)
    totals = defaultdict(Counter)
    seen = set()
    seeds = {}
    wave = None
    for w, (_, trains) in data.items():
        if not w.startswith("C") or t[-3:] == w[-3:] or (t[:-3] != w[:-3] and day(t) == day(w)):
            continue
        simultaneous = day(t) == day(w)
        cnt = totals[day(w)]
        keep = unique(offers[w])
        cnt.update(files=1, trains=len(trains), trials=len(offers[w]), unique=len(keep))
        for s, f, m in keep:
            p, a, b, n = f
            key = simultaneous, a, b
            if key in seen:
                cnt["repeat"] += 1
                continue
            seen.add(key)
            if m < 0:
                cnt["crowded"] += 1
                continue
            q = forecast(s, f)
            if m:
                cnt["visible"] += 1
                sample, hit = m, int(abs(m-q) <= 64)
            else:
                cnt["gaps"] += 1
                if wave is None:
                    wave = Probe(panel.sound(t, dirs)[0], int(VIEWS[t]["origin"]))
                i, j = d.t.searchsorted([a, b])
                v = (d.v[i]+d.v[j])/2
                hit, off = wave.score(q, v)[:2]
                sample = q+off
            idx = len(results["links"])+1
            results["links"].append(dict(zip(LINKS,(idx, t, w, *s, *f, m, q, sample, hit), strict=True)))
            if hit and simultaneous:
                seeds.setdefault((bool(m), sample), []).append(((a,b), idx, w, s, f, m))
    for date, cnt in sorted(totals.items()):
        results["flow"].append(dict(t=t, wday=date, **{k:cnt[k] for k in FLOW[2:]}))
    for (_, sample), records in seeds.items():
        _, idx, w, s, f, m = min(records)
        i, j = d.t.searchsorted(f[1:3])
        v = (d.v[i]+d.v[j])/2
        cache = {}

        def probe(when):
            if when not in cache:
                passed, off = wave.score(when, v)[:2]
                cache[when] = passed, when+off
            return cache[when]

        results["pairs"].extend(options_for_middle(idx, s, w, t, f, m, sample, pool, probe, data))


def main(out, dirs):
    data = {k:panel.marks(out, k) for k in VIEWS}
    indices = {"384":build_index(data,"705"), "705":build_index(data,"384")}
    tables = {"flow":FLOW, "links":LINKS, "pairs":PAIRS}
    results = {k:[] for k in tables}
    for i, t in enumerate((k for k in data if k.startswith("C")), 1):
        analyze(t, data, indices[t[-3:]], dirs, results)
        if i%16 == 0:
            print(i, "targets", flush=True)
    for name, fields in tables.items():
        with (out/(name+".csv")).open("w", newline="", encoding="ascii") as f:
            writer = csv.DictWriter(f, fields, lineterminator="\n")
            writer.writeheader()
            writer.writerows(results[name])
        print(name, len(results[name]))


if __name__ == "__main__":
    main(*panel.options(sys.argv))
