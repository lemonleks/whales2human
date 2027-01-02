"""T-2265 on the repaired S19A tables of #4592, and how many days would settle it. Written after the first score, so exploratory.

python3 -I mended.py DATA score > results/mended.txt           # every table and naming, 1 minute
python3 -I mended.py DATA redraw > results/redraw.txt          # days needed, from the real gains of the 11 days
python3 -I mended.py DATA vocabulary > results/vocabulary.txt  # rare kinds pooled without the day that is forecast
python3 -I mended.py DATA planted WORLD DAYS RUNS              # days needed, planted answers. WORLD: phase or mem0.1

DATA holds S19A.csv (the published table), clicks.csv and both.csv (made by ../s19a-rows/mend.py) and the folder S06.
The forecast is that of score.py, unchanged. calls() there accepts the published table only, so this file reads the
three tables itself, by the same rules, and checks each against its published SHA-256.
"""
import csv
import glob
import hashlib
import importlib.util
import itertools
import pathlib
import re
import sys
from collections import Counter
import numpy as np
from scipy.stats import t as student
REPO, DATA = pathlib.Path(__file__).resolve().parents[2], pathlib.Path(sys.argv[1])
def load(n, p):
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
S = load("score", REPO / "experiments/memory-or-dive/score.py")
PIN = {"published": ("S19A.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"),
       "clicks": ("clicks.csv", "58f7b080d641f9a0a306d9b752661a390af46ddd032c0a27537c158d257a0071"),
       "both": ("both.csv", "8351d107d0d365ebe27d778b8a428c37c540effe7d870628b4e52e71407d9de4")}
PIN["without the changed rows"] = PIN["published"]

def changed():
    a, b = (open(DATA / f, encoding="utf-8").read().splitlines() for f in ("S19A.csv", "both.csv"))
    return {i + 1 for i in range(len(a)) if a[i] != b[i]}

def read(table, types, pairs):
    if table == "both but line 3137":               # the one row that moves the result, left as published
        return sorted([r for r in read("both", types, pairs) if r["line"] != 3137] + [r for r in read("published", types, pairs) if r["line"] == 3137],
                      key=lambda r: (r["tag"], r["t"]))
    f, sha = PIN[table]; raw = (DATA / f).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == sha, f
    gone = changed() if table == "without the changed rows" else set()
    out = []
    for line, r in enumerate(csv.DictReader(raw.decode("utf-8-sig").splitlines()), 2):
        n, t, tag = int(float(r["nClicks"])), float(r["TsTo"]), r["Tag"][2:].lstrip("0")
        if r["Focal"] != "1.0" or n < 3 or t >= S.OFF.get(tag, np.inf) or line in gone: continue
        g = [float(r[f"ICI{j}"] or 0) for j in range(1, min(n, 41))]
        if min(g) <= 0: continue
        k = S.kind(g) if types == "rhythm" else r["guy_coda_type" if types == "listed" else "decision_tree_coda_type"]
        out.append(dict(line=line, tag=tag, day=r["Tag"][:-1], rec=r["REC"], who=r["Name"], t=t, g=g, kind=k, bad=False))
    out.sort(key=lambda r: (r["tag"], r["t"]))
    if pairs == "list":
        by = {r["line"]: r for r in out}
        for p in csv.DictReader(open(REPO / "tools/coda-pairs.csv")):
            a, b = int(p["line"]), int(p["other_line"])
            if p["table"] == "S19A" and a in by and b in by: by[a]["bad"] = by[b]["bad"] = True
        return out
    bad = set()
    for i, j in itertools.combinations(sorted({(r["day"], r["tag"]) for r in out}), 2):
        if i[0] != j[0]: continue
        m = [(id(a), id(b), b["t"] - a["t"]) for a in out if a["tag"] == i[1] for b in out if b["tag"] == j[1]
             and len(a["g"]) == len(b["g"]) and max(abs(x - y) for x, y in zip(a["g"], b["g"])) < .003]
        if m:
            o = np.array([x[2] for x in m]); best = max(o, key=lambda d: (abs(o - d) < 3).sum())
            if (abs(o - best) < 3).sum() >= 3: bad |= {q for x in m if abs(x[2] - best) < 3 for q in x[:2]}
    for r in out: r["bad"] = id(r) in bad
    return out

def depth(how, tags):
    if how == "file": return S.dives(str(DATA / "S06"), tags)
    s06 = load("s06", REPO / "tools/s06.py"); d = {}
    for f in sorted(glob.glob(str(DATA / "S06/sw*prh*.mat"))):
        tag = re.search(r"sw\d\d_(\d+[a-z])", f)[1].lstrip("0")
        if tag in tags:
            m = s06.loadmat(f, repair=s06.ALL + (("posture",) if how == "posture" else ()))
            d[tag] = tuple(np.ravel(m[k]).astype(float) for k in ("p", "pitch")) + (float(np.squeeze(m["fs"])),)
    return d

def setup(table="both", types="listed", how="file", pairs="rule"):
    rows = read(table, types, pairs); d = depth(how, {r["tag"] for r in rows})
    for r in rows: r["state"] = S.phase(d[r["tag"]], r["t"]) if r["tag"] in d else None
    lost = sum(r["state"] is None for r in rows); rows = [r for r in rows if r["state"]]
    lay, names = S.Layout(rows), sorted({r["state"] for r in rows})
    return rows, d, lay, names, np.array([names.index(r["state"]) for r in rows]), lost


def score(table, types, how, pairs, draws=0):
    rows, d, lay, names, state, lost = setup(table, types, how, pairs)
    code, kinds = S.encode(rows)
    (g0, b0, _), (g1, b1, _) = (S.gain(S.losses(lay, code, state, k)) for k in (False, True))
    f = lambda g: "%+.3f [%+.3f, %+.3f]" % S.interval(g)
    rest, c = [e != "sw103" for e in lay.days], Counter(lay.day)
    print(f"\n{table} | types {types} | depth {how} | codas on two tags by {pairs}: {len(rows)} codas, {lost} without depth, {len(lay.tgt)} targets, {len(lay.days)} days, {len(kinds)} kinds")
    print("  bits per coda: last coda only %.3f, with older codas %.3f; with the phase %.3f and %.3f" % (b0[:, 0].mean(), b0[:, 1].mean(), b1[:, 0].mean(), b1[:, 1].mean()))
    print(f"  saved by older codas: phase unknown {f(g0)}, phase known {f(g1)}, {(g1 > 0).sum()}/{len(g1)} days; taken by the phase {f(g0 - g1)}, {(g0 > g1).sum()}/{len(g1)} days; the rule of the plan: {S.verdict(g0, g1)}")
    print(f"  without sw103: phase known {f(g1[rest])}, {S.verdict(g0[rest], g1[rest])}")
    print("  phase known, by day (targets):", " ".join(f"{e} ({c[i]}) {x:+.3f}" for i, (e, x) in enumerate(zip(lay.days, g1))))
    if draws:
        rng = np.random.default_rng(1)
        drop = np.array([g0.mean() - S.gain(S.losses(lay, code, S.elsewhere(rows, d, names, rng), True))[0].mean() for _ in range(draws)])
        print(f"  taken by a phase read elsewhere on the tag: {drop.mean():+.3f}, p {(1 + (drop >= (g0 - g1).mean()).sum()) / (draws + 1):.3f} of {draws}", flush=True)


def costs(table):
    """What each scored coda of sw103 costs in bits, phase known: line:type last coda only/with older codas."""
    rows, d, lay, names, state, _ = setup(table)
    code, kinds = S.encode(rows)
    L, i, N = S.losses(lay, code, state, True), lay.days.index("sw103"), len(lay.days)
    fit = L[i][[e for e in range(N) if e != i]].mean(0)
    grid = [(*x, b, k) for x in itertools.product(S.TAU, S.FLOOR, S.LAM) for b in S.BETA for k in S.KAPPA]
    o, b = np.unravel_index(np.argmin(fit), fit.shape)
    use = [e for e in sorted(set(lay.rday)) if e != "sw103"]
    per = np.zeros((len(use), len(names), len(kinds)))
    for r, s, c in zip(rows, state, code):
        if r["day"] in use:
            per[use.index(r["day"]), s, c] += 1
    share = per.sum(1) + .5
    mix, tab, both = (share / share.sum(1, keepdims=True)).mean(0), per.sum(0), []
    for om, (tau, fl, lam, beta, kap) in ((0, grid[np.argmin(fit[0])]), (S.OMEGA[o], grid[b])):
        q, out = (tab + kap * mix) / (tab.sum(1, keepdims=True) + kap), []
        for x in np.flatnonzero(lay.day == i):
            j, m = lay.tgt[x], lay.owner == x
            w = (fl + (1 - fl) * np.exp(-lay.dt[m] / tau)) * np.where(state[lay.flat[m]] != state[j], lam, 1) * np.where(lay.last[m], 1, om)
            out.append(-np.log2((beta * q[state[j], code[j]] + w @ (code[lay.flat[m]] == code[j])) / (beta + w.sum())))
        both.append(out)
    assert np.allclose(np.mean(both, 1), [L[i, i, 0, np.argmin(fit[0])], L[i, i, o, b]])
    print(f"\n{table}, sw103, bits by coda: " + " ".join(f"{rows[j]['line']}:{rows[j]['kind']} {u:.1f}/{v:.1f}" for j, u, v in zip(lay.tgt[lay.day == i], *both)))


def trained(rows, lay, state):
    """Gains when the rare kinds are pooled without the day that is forecast: a kind stays if it has ten codas on the other days."""
    out = []
    for i, e in enumerate(lay.days):
        c = Counter(r["kind"] for r in rows if r["day"] != e)
        k = [r["kind"] if c[r["kind"]] >= 10 else "other" for r in rows]
        code = np.unique(k, return_inverse=True)[1]
        out.append([S.gain(S.losses(lay, code, state, u))[1][i] for u in (False, True)])
    out = np.array(out)                                 # day, phase unknown or known, last coda only or with older codas
    return out[:, 0, 0] - out[:, 0, 1], out[:, 1, 0] - out[:, 1, 1]


def vocabulary():
    for table in ("published", "without the changed rows", "clicks", "both", "both but line 3137"):
        rows, d, lay, names, state, _ = setup(table)
        code, kinds = S.encode(rows)
        old = S.gain(S.losses(lay, code, state, True))[0]
        g0, g1 = trained(rows, lay, state)
        c = Counter(r["kind"] for r in rows)
        f = lambda g: "%+.3f [%+.3f, %+.3f]" % S.interval(g)
        print(f"{table}: 9R {c['9R']} codas, {sum(r['kind'] == '9R' and r['day'] == 'sw103' for r in rows)} of them on sw103")
        print(f"  rare kinds pooled over all days: phase known {f(old)}")
        print(f"  rare kinds pooled over the training days: phase unknown {f(g0)}, phase known {f(g1)}, {(g1 > 0).sum()}/{len(g1)} days; the rule of the plan: {S.verdict(g0, g1)}")
        print("  phase known, by day, all days/training days:", " ".join(f"{e} {x:+.3f}/{y:+.3f}" for e, x, y in zip(lay.days, old, g1)))


def redraw():
    """Gains of the real days, moved to a chosen true mean and drawn again with replacement, 20,000 studies each."""
    rng = np.random.default_rng(1)
    for table, own in (("published", 0), ("without the changed rows", 0), ("both", 0), ("both but line 3137", 0), ("without the changed rows", 1), ("both", 1)):
        rows, d, lay, names, state, _ = setup(table)
        g = trained(rows, lay, state)[1] if own else S.gain(S.losses(lay, S.encode(rows)[0], state, True))[0]
        print(f"{table}{', rare kinds pooled over the training days' if own else ''}: gain with the phase known {g.mean():+.3f}, spread between days {g.std(ddof=1):.3f}")
        for true in (0., .05, .07, .1, .13):
            line = []
            for n in (11, 16, 22, 33, 44, 66, 88, 132, 200):
                x = rng.choice(g - g.mean() + true, (20000, n))
                m = x.mean(1)
                h = student.ppf(.975, n - 1) * x.std(1, ddof=1) / n ** .5
                line.append(f"{n}: {((m >= S.BAR) & (m - h > 0)).mean():.0%}/{(m + h < S.BAR).mean():.0%}")
            print(f"  true gain {true:.2f}, days: not absorbed/upper end below 0.05   " + "  ".join(line))


def planted(world, n, runs):
    """Kinds drawn from the phase alone, or also from older codas, on the timetables of real days drawn with replacement."""
    rows, d, lay, names, state, _ = setup("both")
    code, kinds = S.encode(rows)
    S.interval = lambda g: (lambda m, h: (m, m - h, m + h))(g.mean(), student.ppf(.975, len(g) - 1) * g.std(ddof=1) / len(g) ** .5)  # T975 ends at 15 days
    of = {e: [i for i, r in enumerate(rows) if r["day"] == e] for e in lay.days}
    tab = np.zeros((len(names), len(kinds)))
    np.add.at(tab, (state, code), 1)
    tab = (tab + 5 * tab.sum(0) / tab.sum()) / (tab.sum(1, keepdims=True) + 5)
    v, mean, spread = Counter(), [], []
    for seed in range(runs):
        rng = np.random.default_rng([seed, n])
        new, src = [], []
        for c, e in enumerate(rng.choice(lay.days, n) if n != len(lay.days) else lay.days):
            for i in of[e]:
                new.append(dict(rows[i], day=f"{c:03d}{e}", tag=f"{c:03d}{rows[i]['tag']}"))
                src.append(i)
        L, st = S.Layout(new), state[src]
        k = np.array([rng.choice(len(kinds), p=tab[s]) for s in st]) if world == "phase" else S.plant(L, code[src], st, rng, float(world[3:]))
        k = np.unique(k, return_inverse=True)[1]
        g0, g1 = (S.gain(S.losses(L, k, st, u))[0] for u in (False, True))
        v[S.verdict(g0, g1)] += 1
        mean.append(g1.mean())
        spread.append(g1.std(ddof=1))
    print(f"{world}, {n} days, {runs} runs: gain with the phase known {np.mean(mean):+.3f}; spread between days {np.median(spread):.3f}, in 95% below {np.quantile(spread, .95):.3f}; "
          + ", ".join(f"{x} {v[x] / runs:.0%}" for x in ("ABSORBED", "NOT ABSORBED", "NO ANSWER")))


if __name__ == "__main__":
    if sys.argv[2] == "redraw":
        redraw()
    elif sys.argv[2] == "vocabulary":
        vocabulary()
    elif sys.argv[2] == "planted":
        planted(sys.argv[3], int(sys.argv[4]), int(sys.argv[5]))
    else:
        for x in (("published", "listed", "file", "rule"), ("clicks", "listed", "file", "rule"), ("both", "listed", "file", "rule", 200), ("both but line 3137", "listed", "file", "rule"),
                  ("without the changed rows", "listed", "file", "rule"), ("both", "listed", "file", "list"), ("both", "listed", "repaired", "rule"), ("both", "listed", "posture", "rule"), ("both", "rhythm", "file", "rule")):
            score(*x)
        costs("published")
        costs("both")
