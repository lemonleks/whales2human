"""Do two hunts end together on the Slope array of 2018? See plan.md. The arithmetic is that of T-2599, imported unchanged.

    python score.py count NEW OLD      numbers and power. Lengths are dealt, two real ends are never compared
    python score.py score NEW OLD      the planned score and the readings without a vote

NEW: folder with whales-, pairs-, steps- and edges-slope2018.csv. OLD: folder with the tables of T-2560 (whales-, pairs-, steps-SITE.csv, inputs.csv)."""
import csv
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "joint-silence"))
import joint_silence as js

EVEN, RISE = 0.10, 3.0
OLD = "canyon2018", "rest2018", "canyon2019", "slope2019"


def rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def load(folder, site, seconds=None, rise=None, even=True, quiet=True):
    """per file: name, day, first, last and sine of the tracks that pass the six steps, their numbers, and why the others do not"""
    W = {q["whale"]: (float(q["first"]), float(q["last"]), float(q["sine"]), q["file"]) for q in rows(f"{folder}/whales-{site}.csv")}
    odd = {q["whale"] for q in rows(f"{folder}/steps-{site}.csv") if not float(q["unevenness"]) < EVEN} if even else set()
    echo = set()
    for q in rows(f"{folder}/pairs-{site}.csv"):
        if q["whale"] in odd or q["other"] in odd:
            continue
        if float(q["repeats"]) > js.REPEAT or float(q["twin"]) > js.TWIN:
            echo.add(min((q["whale"], q["other"]), key=lambda k: (W[k][1] - W[k][0], -int(k))))
    files, why, out = defaultdict(list), Counter(), []
    for k, w in W.items():
        files[w[3]].append((k, *w[:3]))
    for f, T in sorted(files.items()):
        a, keep = js.start(f), []
        for k, x, y, z in T:
            why["0 tracks"] += 1
            if k in odd:
                why["1 uneven"] += 1
            elif k in echo:
                why["2 echo"] += 1
            elif x < a + js.EDGE:
                why["3 clicks when the file begins"] += 1
            elif y > seconds[f] - js.AFTER:
                why["4 under ten minutes of file after the end"] += 1
            elif any(y < u <= y + js.AFTER and abs(v - z) < js.SAME for m, u, _, v in T if m != k and m not in echo and m not in odd):
                why["5 another track goes on at that angle"] += 1
            elif quiet and rise.get(k, 0) >= RISE:
                why["6 ends in rising noise"] += 1
            else:
                why["7 kept"] += 1
                keep.append((x, y, z, k))
        if len(keep) > 1:
            keep.sort()
            x, y, z = np.array([q[:3] for q in keep]).T
            out.append((f, datetime.fromtimestamp(a, timezone.utc).strftime("%Y%m%d"), x, y, z, [q[3] for q in keep]))
    return out, why


def new(folder, **k):
    e = rows(f"{folder}/edges-slope2018.csv")
    rise = {q["whale"]: float(q["rise"]) for q in rows(f"{folder}/rise-slope2018.csv")}
    return load(folder, "slope2018", {q["file"]: float(q["end"]) for q in e}, rise, **k)


def old(folder, noise, **k):
    """the tracks of T-2599. Its table of noise holds the ends of pairs only, by file and second"""
    begin = defaultdict(list)
    for q in rows(f"{folder}/inputs.csv"):
        d, n = q["file"].rsplit("/", 1)
        begin[d.split("_ngomexpam_")[1].split("/")[0]].append(n[5:-5])
    N = {(q["file"][5:-5], int(q["end"])): float(q["after"]) - float(q["before"]) for q in rows(noise)}
    out, why = [], Counter()
    for s in OLD:
        B = begin[{"canyon2018": "shru_2018_canyon", "rest2018": "shru_2018_canyon", "canyon2019": "shru_2019_canyon", "slope2019": "shru_2019_slope"}[s]]
        t = np.sort([js.start(n) for n in B])
        end = {n: min([*t[t > js.start(n) + 1][:1], js.start(n) + 13740]) for n in B}
        rise = {q["whale"]: N.get((q["file"], round(float(q["last"]) - js.start(q["file"]))), 0) for q in rows(f"{folder}/whales-{s}.csv")}
        o, w = load(folder, s, end, rise, **k)
        out += [(f"{s}/{q[0]}", *q[1:]) for q in o]
        why += w
    return out, why


def plain(F):
    return [f[1:5] for f in F]


def across(F, G, near=None, deals=4000, seed=3):
    """whales of two arrays 49 km apart heard at once: pairs, and with near given how many end near each other, real and dealt"""
    rng = np.random.default_rng(seed)
    P = [(f, g) for f in F for g in G if f[2].min() < g[3].max() and g[2].min() < f[3].max()]
    O, D = np.zeros(2), np.zeros((2, deals))
    dealt = {id(q): js.deal(q[2], q[3], deals, rng) for q in F + G}
    for f, g in P:
        for real in (True, False):
            a, b = (f[3][None], g[3][None]) if real else (dealt[id(f)], dealt[id(g)])
            both = np.minimum(a[:, :, None], b[:, None]) - np.maximum(f[2][:, None], g[2][None]) >= js.SHARED
            close = both & (abs(a[:, :, None] - b[:, None]) <= (near or 0))
            if real and near:
                O += both.sum(), close.sum()
            elif not real:
                D += both.sum((1, 2)), close.sum((1, 2))
    return O, D


def count(N, why, O):
    for k, v in sorted(why.items()):
        print(f"  {k}: {v}")
    F = plain(N)
    if not F:
        print("no file holds two of them, so there is no pair and nothing to score")
        return
    print(f"{sum(len(f[1]) for f in F)} tracks in {len(F)} files with two or more, {len({f[0] for f in F})} days")
    _, _, D = js.tables(F, [f[2] for f in F], deals=500)
    d = D.mean(2)
    print(f"dealt hunts: {d[:, 0].sum():.0f} pairs, {d[:, 1].sum():.1f} with near ends, {(d[:, 0] > .5).sum()} days, the heaviest day has {d[:, 0].max() / d[:, 0].sum():.0%} of the pairs")
    c = across(N, [q for q in O if q[0].startswith(("canyon2018", "rest2018"))], deals=500)[1]
    print(f"pairs across the two arrays, dealt hunts: {c[0].mean():.0f}")
    rng = np.random.default_rng(5)
    for name, S in (("new alone", F), ("both sets", F + plain(O))):
        for follow in (0.0, 0.05, 0.1, 0.2, 0.3):
            R = []
            for k in range(100):
                _, o, e = js.tables(S, js.plant(S, follow, rng), seed=k, deals=300)
                r = js.result(o, e, draws=300)
                h = o[:, 0].argmax()
                q = js.result(np.delete(o, h, 0), np.delete(e, h, 0), draws=300)
                R.append((r[3] <= .05 and r[1] > 0 and q[3] <= .05 and q[1] > 0, r[2] < 6.3, r[0], r[2] - r[1]))
            R = np.array(R, float)
            print(f"{name}, {follow:.0%} follow: repeats {R[:, 0].mean():.0%}, upper end below 6.3 {R[:, 1].mean():.0%}, middle {np.median(R[:, 2]):+.1f}, width {np.median(R[:, 3]):.1f}", flush=True)


def show(name, F, **k):
    print(f"{name}:", js.text(js.result(*js.tables(plain(F), [f[3] for f in F], **k)[1:])), flush=True)


def heavy(name, F):
    d, o, e = js.tables(plain(F), [f[3] for f in F])
    h = o[:, 0].argmax()
    print(f"{name} without the day with most pairs ({d[h]}):", js.text(js.result(np.delete(o, h, 0), np.delete(e, h, 0))))


def score(folder, other, noise):
    N, O = new(folder)[0], old(other, noise)[0]
    show("PLANNED, new array", N)
    heavy("PLANNED, new array", N)
    show("no vote, T-2599 with the six steps", O)
    show("no vote, both together", N + O)
    heavy("no vote, both together", N + O)
    for name, k in (("ends within 2 minutes", dict(near=120.0)), ("ends within 10 minutes", dict(near=600.0)), ("begun under 3 minutes apart", dict(band=(0, 180))), ("begun 3 to 15 minutes apart", dict(band=(180, 900))), ("begun 15 minutes apart or more", dict(band=(900, 1e9)))):
        show("no vote, new, " + name, N, **k)
    show("no vote, new, rising noise left in", new(folder, quiet=False)[0])
    show("no vote, new, uneven tracks left in", new(folder, even=False)[0])
    C = [q for q in O if q[0].startswith(("canyon2018", "rest2018"))]
    n = across(N, C, deals=500)[1][0].mean()
    if n >= 30:
        o, d = across(N, C, near=js.NEAR)
        s = d[1] / np.maximum(d[0], 1)
        print(f"across the arrays: {o[1]:.0f} of {o[0]:.0f} pairs, {o[0] * d[1].mean() / d[0].mean():.1f} expected, p {(1 + (s >= o[1] / max(o[0], 1) - 1e-12).sum()) / (1 + len(s)):.3f}")
    else:
        print(f"across the arrays: {n:.0f} pairs in dealt hunts, fewer than 30, not scored")
    print("day, pairs, near ends, expected")
    days, o, e = js.tables(plain(N), [f[3] for f in N])
    for d, a, b in zip(days, o, e.mean(2)):
        if a[0]:
            print(f"  {d} {a[0]:.0f} {a[1]:.0f} {a[0] * b[1] / max(b[0], 1e-9):.1f}")


if __name__ == "__main__":
    noise = Path(__file__).resolve().parents[1] / "joint-silence" / "noise.csv"
    if sys.argv[1] == "count":
        count(*new(sys.argv[2]), old(sys.argv[3], noise)[0])
    else:
        score(sys.argv[2], sys.argv[3], noise)
