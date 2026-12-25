"""Is the setting that makes whales of one episode choose the same kinds of coda the stage of the dive? See plan.md.

Usage: python3 -I experiments/setting-dive/setting.py retag.csv S06_DIR --counts | --planted | --score
Needs NumPy and SciPy.
"""
import csv
import hashlib
import math
import pathlib
import re
import sys
from collections import Counter, defaultdict

import numpy as np
from scipy.io import loadmat

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
LIST = pathlib.Path(__file__).parent.parent / "memory-or-dive" / "S06.sha256"
OFF = {"106a": 30625}                  # this tag had probably come off by then, T-298
NEAR, FAR, DRAWS, WORLDS = 15, 300, 10000, 200


def kind(g):
    """The kind of T-1560: number of clicks and which gaps are long."""
    n = len(g) + 1
    if n > 10:
        return "11+"
    if max(g) < 1.5 * min(g):
        return f"{n}R"
    cut = (max(g) * min(g)) ** .5
    return f"{n}" + "".join("L" if x > cut else "s" for x in g)


def dives(folder):
    d = {}
    for line in LIST.read_text().splitlines():
        sha, name = line.split()[0], pathlib.PurePosixPath(line.split()[1].lstrip("*")).name
        f = pathlib.Path(folder) / name
        if hashlib.sha256(f.read_bytes()).hexdigest() != sha:
            sys.exit("unexpected depth file " + name)
        m = loadmat(f, variable_names=["p", "pitch", "fs"])
        d[re.search(r"_(\d+[a-z])", name)[1].lstrip("0")] = np.ravel(m["p"]).astype(float), np.ravel(m["pitch"]).astype(float), float(np.squeeze(m["fs"]))
    return d


def stage(d, t):
    """Of the tag wearer, as in T-2265: the ten seconds before the call only."""
    z, tilt, fs = d
    j, w = int(t * fs), int(10 * fs)
    if j < w or j >= len(z) or not np.isfinite(z[[j - w, j]]).all():
        return None
    v, a = (z[j] - z[j - w]) / 10, np.degrees(np.nanmedian(tilt[j - w:j + 1]))
    return "down" if v > .5 and a < -45 else "up" if v < -.5 and a > 45 else "shallow" if z[j] < 30 else "deep"


def tags(path, folder):
    raw = pathlib.Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        sys.exit("unexpected input file")
    d, out = dives(folder), defaultdict(list)
    for r in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
        tag, t, n = r["Tag"][2:].lstrip("0"), float(r["TsTo"]), int(float(r["nClicks"]))
        if tag not in d or n < 3 or t >= OFF.get(tag, math.inf):
            continue
        g = [float(r[f"ICI{i}"] or 0) for i in range(1, min(n, 41))]
        s = stage(d[tag], t)
        if min(g) > 0 and s:
            out[tag].append((t, r["REC"], r["Whale"], s, kind(g), r["Tag"][:-1]))
    return {k: sorted(v) for k, v in sorted(out.items())}


def masks(rows):
    """Pairs of calls of one tag: other callers of one episode, and calls of other episodes at the same or another stage."""
    t = np.array([r[0] for r in rows])
    rec, who, st = (np.unique([r[i] for r in rows], return_inverse=True)[1] for i in (1, 2, 3))
    apart = np.triu(abs(t[:, None] - t), 1)
    one, alike = rec[:, None] == rec, st[:, None] == st
    return one & (who[:, None] != who) & (apart > NEAR), ~one & alike & (apart > FAR), ~one & ~alike & (apart > FAR)


def table(data, ms, codes):
    """Agreement by day in the three columns, tags of a day averaged. Days with all three only."""
    day = defaultdict(list)
    for tag, rows in data.items():
        c = codes[tag]
        eq = c[:, None] == c
        day[rows[0][5]].append([eq[m].mean() if m.sum() >= 20 else np.nan for m in ms[tag]])
    v = np.array([np.nanmean(np.array(x), 0) if np.isfinite(np.array(x)).any() else [np.nan] * 3 for _, x in sorted(day.items())])
    return v, sorted(day)


def share(v):
    m = v.mean(-2)
    return (m[..., 1] - m[..., 2]) / (m[..., 0] - m[..., 2]), m


def result(v, rng, draws):
    v = v[np.isfinite(v).all(1)]
    d = v[rng.integers(len(v), size=(draws, len(v)))]
    s, m = share(d)
    top, base = m[:, 1] - m[:, 2], m[:, 0] - m[:, 2]
    half = top - base / 2                # above zero: the stage gives more than half
    lo, hi = np.quantile(half, (.025, .975))
    a, b = np.quantile(base, (.025, .975))
    word = "NOTHING TO DIVIDE" if a <= 0 else "MOSTLY THE STAGE" if lo > 0 else "MOSTLY NOT THE STAGE" if hi < 0 else "UNDECIDED"
    return share(v), np.quantile(s, (.025, .975)), (a, b), np.quantile(top, (.025, .975)), word, len(v)


def main():
    data, mode = tags(sys.argv[1], sys.argv[2]), sys.argv[3]
    ms = {t: masks(r) for t, r in data.items()}
    if mode == "--counts":
        print(f"{sum(map(len, data.values()))} calls on {len(data)} tags")
        ok = Counter()
        for t, rows in data.items():
            n = [int(m.sum()) for m in ms[t]]
            ok[rows[0][5]] += 1
            print(f"  {t}: {len(rows)} calls, {len({r[1] for r in rows})} episodes, stages {dict(Counter(r[3] for r in rows))}; pairs in one episode {n[0]}, others at one stage {n[1]}, at another {n[2]}")
        v, days = table(data, ms, {t: np.zeros(len(r), int) for t, r in data.items()})
        print(f"days with all three columns: {np.isfinite(v).all(1).sum()} of {len(days)}: " + ", ".join(d for d, x in zip(days, v) if np.isfinite(x).all()))
        return
    if mode == "--planted":
        for by_stage, by_episode in ((0, 0), (1, 0), (0, 1), (.5, .5), (.7, .3), (.3, .7)):
            rng, words, est = np.random.default_rng(int(20261230 + 10 * by_stage + 100 * by_episode)), Counter(), []
            K = 12
            for _ in range(WORLDS):        # a call takes its kind from the mix of its stage that day, of its episode, or from the general mix
                base, codes = np.cumsum(rng.dirichlet(np.full(K, .7))), {}
                stages = {k: np.cumsum(rng.dirichlet(np.full(K, .25))) for k in sorted({(r[5], r[3]) for v in data.values() for r in v})}
                for t, rows in data.items():
                    episodes = {k: np.cumsum(rng.dirichlet(np.full(K, .25))) for k in sorted({r[1] for r in rows})}
                    u = rng.random(len(rows))
                    by_s, by_e, plain = np.array([stages[r[5], r[3]] for r in rows]), np.array([episodes[r[1]] for r in rows]), np.tile(base, (len(rows), 1))
                    a = .8 * by_stage
                    mix = np.where((u < a)[:, None], by_s, np.where((u < a + .8 * by_episode)[:, None], by_e, plain))
                    codes[t] = np.minimum((mix < rng.random((len(rows), 1))).sum(1), K - 1)
                r = result(table(data, ms, codes)[0], rng, 1000)
                words[r[4]] += 1
                est.append(r[0][0])
            print(f"stage {by_stage}, episode {by_episode}: share {np.median(est):+.2f} ({np.quantile(est, .1):+.2f} to {np.quantile(est, .9):+.2f}); " + ", ".join(f"{w} {n / WORLDS:.2f}" for w, n in sorted(words.items())), flush=True)
        return
    rng = np.random.default_rng(20261230)
    kinds = sorted({r[4] for v in data.values() for r in v})
    v, days = table(data, ms, {t: np.array([kinds.index(r[4]) for r in rows]) for t, rows in data.items()})
    (s, m), sci, base, top, word, n = result(v, rng, DRAWS)
    print(f"{n} days. Agreement: other callers of the episode over {NEAR} s away {m[0]:.3f}, calls of other episodes at the same stage {m[1]:.3f}, at another stage {m[2]:.3f}")
    print(f"episode over another stage {m[0] - m[2]:+.3f} ({base[0]:+.3f} to {base[1]:+.3f}); same stage over another {m[1] - m[2]:+.3f} ({top[0]:+.3f} to {top[1]:+.3f})")
    print(f"share of the stage {s:+.2f} ({sci[0]:+.2f} to {sci[1]:+.2f}): {word}")
    for d, x in zip(days, v):
        if np.isfinite(x).all():
            print(f"  {d}: {x[0]:.3f} {x[1]:.3f} {x[2]:.3f}")
    ok = v[np.isfinite(v).all(1)]
    one = [float(share(np.delete(ok, i, 0))[0]) for i in range(len(ok))]
    print(f"without any one day {min(one):+.2f} to {max(one):+.2f}")


if __name__ == "__main__":
    main()
