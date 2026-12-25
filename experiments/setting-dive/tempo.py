"""Does the stage of the dive also explain why one kind of coda has one tempo within an episode? See plan-tempo.md.

Usage: python3 -I experiments/setting-dive/tempo.py retag.csv S06_DIR --counts | --planted | --score
Uses setting.py. The kind of T-1560 does not contain the tempo."""
import csv
import importlib.util
import math
import pathlib
import sys
from collections import Counter, defaultdict

import numpy as np

spec = importlib.util.spec_from_file_location("setting", pathlib.Path(__file__).with_name("setting.py"))
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)
LEAST, WORLDS, MAIN = 20, 200, "5LLss"


def tempos(path, data):
    """Log of the mean gap, for the rows that setting.py keeps."""
    look = {}
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        n = int(float(r["nClicks"]))
        g = [float(r[f"ICI{i}"] or 0) for i in range(1, min(n, 41))]
        if g and min(g) > 0:
            look.setdefault((r["Tag"][2:].lstrip("0"), float(r["TsTo"]), r["Whale"], r["REC"], T.kind(g) if n > 2 else ""), math.log(sum(g) / len(g)))
    return {t: np.array([look[t, r[0], r[2], r[1], r[4]] for r in v]) for t, v in data.items()}


def pairs(data, only=None):
    out = {}
    for t, v in data.items():
        k = np.unique([r[4] for r in v], return_inverse=True)[1]
        same = k[:, None] == k
        if only:
            ok = np.array([r[4] == only for r in v])
            same &= ok[:, None] & ok
        out[t] = [np.nonzero(m & same) for m in T.masks(v)]
    return out


def table(data, ps, x):
    """Mean distance in log tempo by day in the three columns, tags of a day averaged."""
    day = defaultdict(list)
    for t, v in data.items():
        day[v[0][5]].append([abs(x[t][i] - x[t][j]).mean() if len(i) >= LEAST else np.nan for i, j in ps[t]])
    m = np.array([np.nanmean(np.array(d), 0) if np.isfinite(np.array(d)).any() else [np.nan] * 3 for _, d in sorted(day.items())])
    return m, sorted(day)


def result(m, seed, draws):
    # Distances turned round, so that large means alike as in setting.py
    return T.result(-m, np.random.default_rng(seed), draws)


def main():
    data, mode = T.tags(sys.argv[1], sys.argv[2]), sys.argv[3]
    ps = pairs(data)
    if mode == "--counts":
        for name, only in (("all kinds", None), ("1+1+3 only", MAIN)):
            q = pairs(data, only)
            m, days = table(data, q, {t: np.zeros(len(v)) for t, v in data.items()})
            print(f"{name}: days with all three columns {np.isfinite(m).all(1).sum()}: " + ", ".join(d for d, r in zip(days, m) if np.isfinite(r).all()))
            for t in data:
                print(f"  {t}: pairs of one kind in the episode {len(q[t][0][0])}, other episodes at one stage {len(q[t][1][0])}, at another {len(q[t][2][0])}")
        return
    if mode == "--planted":
        for s_part, e_part in ((0, 0), (1, 0), (0, 1), (.5, .5), (.7, .3), (.3, .7)):
            rng, words, est = np.random.default_rng(int(20261240 + 10 * s_part + 100 * e_part)), Counter(), []
            for w in range(WORLDS):   # variance .09 from the stage of the day and from the episode, .02 from the caller in the episode, .03 from the call
                draw = defaultdict(lambda: rng.normal())
                x = {}
                for t, v in data.items():
                    x[t] = np.array([.3 * math.sqrt(s_part) * draw["s", r[5], r[3]] + .3 * math.sqrt(e_part) * draw["e", t, r[1]] + .02 ** .5 * draw["c", t, r[1], r[2]] for r in v]) + rng.normal(0, .03 ** .5, len(v))
                r = result(table(data, ps, x)[0], w, 1000)
                words[r[4]] += 1
                est.append(r[0][0])
            print(f"stage {s_part}, episode {e_part}: share {np.median(est):+.2f} ({np.quantile(est, .1):+.2f} to {np.quantile(est, .9):+.2f}); " + ", ".join(f"{k} {n / WORLDS:.2f}" for k, n in sorted(words.items())), flush=True)
        return
    x = tempos(sys.argv[1], data)
    for name, only in (("all kinds", None), ("1+1+3 only", MAIN)):
        m, days = table(data, pairs(data, only), x)
        (s, a), sci, base, top, word, n = result(m, 20261231, T.DRAWS)
        a = -a
        print(f"{name}, {n} days. Distance in log tempo: other callers of the episode {a[0]:.3f}, other episodes at the same stage {a[1]:.3f}, at another stage {a[2]:.3f}")
        print(f"  another stage minus episode {a[2] - a[0]:+.3f} ({base[0]:+.3f} to {base[1]:+.3f}); another stage minus same stage {a[2] - a[1]:+.3f} ({top[0]:+.3f} to {top[1]:+.3f})")
        print(f"  share of the stage {s:+.2f} ({sci[0]:+.2f} to {sci[1]:+.2f}): {word}")
        ok = np.isfinite(m).all(1)
        for d, r in zip(days, m):
            if np.isfinite(r).all():
                print(f"    {d}: {r[0]:.3f} {r[1]:.3f} {r[2]:.3f}")
        one = [float(T.share(-np.delete(m[ok], i, 0))[0]) for i in range(ok.sum())]
        print(f"  without any one day {min(one):+.2f} to {max(one):+.2f}")


if __name__ == "__main__":
    main()
