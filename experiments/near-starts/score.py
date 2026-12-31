"""Do whales side by side start codas together? plan.md

    python3 score.py find CLICKS FOUND.pkl JOBS         all rows and pairs, nothing about the seconds is printed
    python3 score.py blind CLICKS FOUND.pkl JOBS        gates 1, 2 and 5: numbers of cases within 10 s, and "pass" or "stop"
    python3 score.py score FOUND.pkl PLANTS.csv.gz CASES.csv   once
    python3 score.py worlds PLANTS.csv.gz               made-up cases with a known answer: does the program find it?
    python3 score.py again FOUND.pkl PLANTS-NEAR.csv.gz   after the score: what an independent check asked for"""

import collections
import csv
import pathlib
import pickle
import sys

import numpy as np
import plants
import voices
from scipy import stats

SEED, DRAWS, TAGS = 20261230, 2000, 2.98


def find(clicks, out, jobs):
    got = voices.every(clicks, jobs)
    pathlib.Path(out).write_bytes(pickle.dumps(got))
    print(len(got), "recordings,", sum(len(s) for _, s, _ in got), "rows,", sum(r["clean"] for _, s, _ in got for r in s), "clean")


def cases(got, hours=48, use=lambda a, b: True):
    """One line for each pair: encounter, recorder, stamp, number of the later row, lag"""
    of = plants.encounters([k[1] for k, _, p in got if p], hours)
    return [(of[k[1]], k[0], k[1], j, s[j]["t"][0] - s[i]["t"][0], i) for k, s, p in got for i, j in p if use(s[i], s[j])]


def later(some):
    return collections.Counter(e for e, *_ in {c[:4] for c in some})


def blind(clicks, found, jobs):
    got = pickle.loads(pathlib.Path(found).read_bytes())
    some = cases(got)
    n = later(some)
    v = sorted(n.values(), reverse=True)
    print(f"{len(got)} recordings. Later codas with another voice in the 10 s before: {sum(v)} in {len(v)} encounters, {v}")
    print("GATE 1:", "pass" if len(got) >= 12900 and sum(v) >= 75 and len(v) >= 15 and v[0] <= 0.3 * sum(v) else "stop")
    chance = [sum(later(cases(voices.every(clicks, jobs, seed))).values()) for seed in (1, 2, 3)]
    print("the same with shuffled cepstra:", *chance)
    print("GATE 2:", "pass" if max(chance) <= 3 else "stop")
    j, w = cells(some)
    print("GATE 5:", "pass" if (j + w).sum() >= 20 and ((j + w) > 0).sum() >= 8 else "stop")


def cells(some, first=0.0):
    """For each encounter: later codas with a partner in the first second, and cells (later coda, second 1 or 2) with one. A cell counts once"""
    names = sorted({c[0] for c in some})
    j, w = np.zeros(len(names)), np.zeros(len(names))
    for e, *_ in {c[:4] for c in some if first <= c[4] < 1}:
        j[names.index(e)] += 1
    for (e, *_), _ in {(c[:4], int(c[4])) for c in some if 1 <= c[4] < 3}:
        w[names.index(e)] += 1
    return j, w


def result(j, w, x, rng, column=4, first=1.0):
    """Ratio, 95% interval, p with the recovery of the plants, p without it. first: length of the first bin, s"""
    r = plants.recovery(x, column)
    rs, ratio = plants.draws(x, DRAWS, rng, column), lambda a, b: a / first / np.maximum(b, 1e-9) * 2
    p = lambda q: float(np.mean(stats.binom.sf(j.sum() - 1, j.sum() + w.sum(), first * q / (first * q + 2))))
    k = rng.integers(0, len(j), (DRAWS, len(j)))
    a, b = j[k].sum(1), w[k].sum(1)
    use = a + b > 0
    lo, hi = np.percentile((ratio(a, b) / rs)[use], [2.5, 97.5])
    return ratio(j.sum(), w.sum()) / r, lo, hi, p(rs), p(np.ones(1))


def reading(v, without):
    ratio, lo, hi, corrected, plain = v
    word = (
        "found: whales side by side at Blake Escarpment start codas together. It holds without the correction"
        if max(corrected, plain) < 0.05
        else "points to joining, rests on the correction, no claim"
        if corrected < 0.05
        else "weaker than on the tags"
        if hi < TAGS
        else "undetermined"
    )
    return word + (", rests on one encounter" if corrected < 0.05 and without < 1.5 else "")


show = lambda v: f"{v[0]:.2f} ({v[1]:.2f} to {v[2]:.2f}), p {v[3]:.3f} with the correction, {v[4]:.3f} without"


def score(found, planted, out):
    got, x, rng = pickle.loads(pathlib.Path(found).read_bytes()), plants.load(planted), np.random.default_rng(SEED)
    some = cases(got)
    j, w = cells(some)
    names = sorted({c[0] for c in some})
    v = result(j, w, x, rng)
    big = int((j + w).argmax())
    keep = np.arange(len(j)) != big
    alone = j[keep].sum() / max(w[keep].sum(), 1e-9) * 2 / plants.recovery(x)
    print(f"later codas with a partner in the first second: {j.sum():.0f}. Cells of the seconds 1 to 3: {w.sum():.0f}. Encounters {((j + w) > 0).sum()}")
    print("by encounter:", " ".join(f"{a:.0f}/{b:.0f}" for a, b in zip(j, w, strict=True)))
    print(f"recovery {plants.recovery(x):.2f}")
    print("RATIO", show(v))
    print(f"without the largest encounter: {alone:.2f}")
    print("READING:", reading(v, alone))
    print("\nNo vote")
    a, b = cells(some, 0.15)
    print("a. 0.15 to 1 s against 1 to 3 s:", show(result(a, b, x[(x[:, 1] >= 0.15)], rng, first=0.85)))

    def more(name, these, column=4):
        a, b = cells(these)
        print(name, f"{a.sum():.0f} and {b.sum():.0f} cells,", show(result(a, b, x, rng, column)) if a.sum() + b.sum() else "nothing left")

    more("b. spacing more than 0.4 ms apart:", cases(got, use=lambda a, b: abs(a["spacing"] - b["spacing"]) > 0.4))
    more("c. split guard:", cases(got, use=lambda a, b: not 0 <= b["t"][0] - a["t"][-1] < 0.5), 5)
    ones = [(j.sum() - j[i]) / max(w.sum() - w[i], 1e-9) * 2 / plants.recovery(x) for i in range(len(j))]
    print(f"d. each encounter left out: {min(ones):.2f} to {max(ones):.2f}")
    for r in voices.RECORDERS:
        more(f"d. {r} alone:", [c for c in some if c[1] == r])
    lags = np.array([c[4] for c in some])
    print(f"e. pairs for each second: 0 to 1 s {np.sum(lags < 1)}, 1 to 3 s {np.sum((lags >= 1) & (lags < 3)) / 2:.1f}, 3 to 10 s {np.sum(lags >= 3) / 7:.1f}")
    again = {True: [], False: []}
    for key, s, _ in got:
        for c in {c[3]: c for c in sorted(some, key=lambda c: -c[4]) if (c[1], c[2]) == tuple(key) and c[4] < 3}.values():
            b = s[c[3]]
            rest = [r for k, t, _ in got if abs(plants.when(k[1]) - plants.when(key[1])) < 6 * 3600 for r in t if r["clean"] and not (k == key and abs(r["t"][0] - b["t"][0]) < 10)]
            again[bool(c[4] < 1)].append(any(abs(r["spacing"] - b["spacing"]) < 0.12 for r in rest))
    print("f. later voice heard again within 6 h with the same spacing:", ", ".join(f"{'first second' if k else 'seconds 1 to 3'} {sum(q)} of {len(q)}" for k, q in again.items()))
    more("g. encounters by a gap of 6 h:", cases(got, 6))
    with open(out, "w", newline="") as f:
        q = csv.writer(f, lineterminator="\n")
        q.writerow("encounter recorder recording earlier later lag spacing_earlier spacing_later clicks_earlier clicks_later loud_earlier loud_later".split())
        of = {tuple(k): s for k, s, _ in got}
        for e, r, stamp, b, lag, a in sorted(some):
            p, s = of[r, stamp][a], of[r, stamp][b]
            q.writerow((e, r, stamp, f"{p['t'][0]:.3f}", f"{s['t'][0]:.3f}", f"{lag:.3f}", f"{p['spacing']:.3f}", f"{s['spacing']:.3f}", len(p["t"]), len(s["t"]), f"{p['loud']:.1f}", f"{s['loud']:.1f}"))


def worlds(planted):
    """Encounters as large as those found before the score. Pairs fall at any time, those of the first second more often by a known factor, and are found as often as plants"""
    x, rng = plants.load(planted), np.random.default_rng(SEED)
    sizes, a, b = [20, 11, 10, 9, 5, 4, 3, 3, 3, 3, 2, 2, 2, 1, 1, 1], x[x[:, 1] < 1, 4].mean(), x[x[:, 1] >= 1, 4].mean()
    for true in (1, 1.6, 2.54, 3.58):
        words = collections.Counter()
        for _ in range(400):
            share = np.array([true * a, 2 * b, 7 * b])
            k = np.array([rng.multinomial(n, 0.85 * share / share.sum() + 0.15 * np.array([0, 2, 7]) / 9) for n in sizes])
            j, w = k[:, 0].astype(float), k[:, 1].astype(float)
            if j.sum() + w.sum():
                words[reading(result(j, w, x, rng), 9)] += 1
        print(f"true ratio {true}:", ", ".join(f"{100 * n / 400:.0f}% {k}" for k, n in words.most_common()), flush=True)


def again(found, near):
    """After the score. The plan's plants were not held to the 4 degrees that every pair must keep. These are"""
    got, x = pickle.loads(pathlib.Path(found).read_bytes()), plants.load(near)
    rng, some = np.random.default_rng(SEED), cases(got)

    def line(name, these):
        a, b = cells(these)
        print(name, f"{a.sum():.0f} and {b.sum():.0f} cells, as counted {2 * a.sum() / b.sum():.2f}, corrected", show(result(a, b, x, rng)).replace("p 0.000", "p below 0.001"))

    lo, hi = np.percentile(plants.draws(x, DRAWS, rng), [2.5, 97.5])
    print(f"recovery of planted pairs less than 4 degrees apart: {plants.recovery(x):.2f} ({lo:.2f} to {hi:.2f}), {len(np.unique(x[:, 0]))} encounters")
    print(f"of all these plants told apart: {x[:, 4].mean():.0%}")
    line("all pairs:", some)
    pace = lambda r: np.median(np.diff(r["t"]))
    calm = cases(got, use=lambda a, b: min(pace(a), pace(b)) >= 0.1)
    line("both rows with a usual gap of 0.1 s or more:", calm)
    lags = np.array([c[4] for c in calm])
    print(f"these pairs for each second: 0 to 1 s {np.sum(lags < 1)}, 1 to 3 s {np.sum((lags >= 1) & (lags < 3)) / 2:.1f}, 3 to 10 s {np.sum(lags >= 3) / 7:.1f}")
    a, b = cells(some, 0.15)
    print("0.15 to 1 s against 1 to 3 s, all pairs:", show(result(a, b, x[x[:, 1] >= 0.15], np.random.default_rng(SEED), first=0.85)))
    of = plants.encounters([k[1] for k, *_ in got])
    n = sorted(collections.Counter(of[c[2]] for c in {c[1:4]: (0, *c[1:4]) for c in some}.values()).values(), reverse=True)
    print(f"encounters if every recording read makes the chain, not only those with a pair: {len(n)}, {n}")
    edge = sum(r["clean"] and r["spacing"] < 2.25 for _, s, _ in got for r in s)
    print(f"clean rows with a spacing at the lower end of the search, under 2.25 ms: {edge}")
    print(f"false second voices, 0 of 261: upper limit {100 * (1 - 0.05 ** (1 / 261)):.1f}% (one-sided 95%), of {sum(r['clean'] for _, s, _ in got for r in s)} clean rows {sum(r['clean'] for _, s, _ in got for r in s) * (1 - 0.05 ** (1 / 261)):.0f}")


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    steps = {"find": (find, 3), "blind": (blind, 3), "score": (score, 3), "worlds": (worlds, 1), "again": (again, 2)}
    steps[step][0](*rest) if step in steps and len(rest) == steps[step][1] else sys.exit(__doc__)
