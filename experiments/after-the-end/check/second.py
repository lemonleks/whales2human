"""The count of plan.md once more. Another AI agent, Claude too, wrote this program from the words of the plan and the columns of follow.py, before it opened tally.py and before the test.
Only the paths and this text have been changed since. Nobody can check the time from outside, because it does not stand in the commit of the plan.

python3 check/second.py real rows.csv test-five.csv,test-more.csv > check/second.txt"""
import csv
import importlib.util
import math
import pathlib
import sys

import numpy as np
from scipy.stats import beta

EXP = pathlib.Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("cover", EXP / "day-intervals" / "cover.py")
cover = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cover)

FIVE = ("louder10", "louder20", "other_louder10", "other_louder20", "fainter10")
MORE_KINDS = ("other", "other_fainter10", "fainter20", "real")
LINES = dict(all=.59, long=.48)                    # they decide
LOOSE = dict(all=.71, long=.67)                    # every row alike: shown only
T3250 = dict(all=(846, 795), long=(193, 171))
SAME_ROWS, FALSE_ENDS, RHO, DRAWS = .95, .80, .15, 20000


def factor(w, memo={}):
    key = tuple(sorted(w, reverse=True))
    if key not in memo:
        memo[key] = float(cover.factor(np.array(key, float)))
    return memo[key]


def sums(units, *values):
    """totals by unit, units in the order in which they come"""
    at = {u: i for i, u in enumerate(dict.fromkeys(units))}
    i = np.array([at[u] for u in units], int)
    return [np.bincount(i, np.asarray(v, float), len(at)) for v in values]


def lots(top, n, seed=11):
    pick = np.random.default_rng(seed).integers(len(n), size=(DRAWS, len(n)))
    return np.quantile(top[pick].sum(1) / n[pick].sum(1), [.025, .975])


def share(top, n):
    """a share, its 95% range (units by lot, wider by T-2716, never shorter than Clopper-Pearson for as many independent rows as these are worth)"""
    keep = n > 0
    top, n = top[keep], n[keep]
    if not len(n):
        return None
    N, p = n.sum(), top.sum() / n.sum()
    if len(n) == 1:
        lo, hi = 0., 1.
    else:
        a, b = lots(top, n)
        f = factor(n)
        lo, hi = p - f * (p - a), p + f * (b - p)
    m = N / (1 + RHO * ((n ** 2).sum() / N - 1))
    x = p * m
    if x < m:
        hi = max(hi, beta.ppf(.975, x + 1, m - x))
    if x > 0:
        lo = min(lo, beta.ppf(.025, x, m - x + 1))
    return dict(p=p, lo=max(0., lo), hi=min(1., hi), top=int(round(top.sum())), n=int(N), units=len(n), worth=m, equal=N ** 2 / (n ** 2).sum())


def excess(a, b, units):
    """after less before, row by row"""
    d, n = sums(units, np.asarray(a, float) - np.asarray(b, float), np.ones(len(a)))
    p = d.sum() / n.sum()
    if len(n) == 1:
        return dict(d=p, lo=-1., hi=1.)
    lo, hi = lots(d, n)
    f = factor(n)
    return dict(d=p, lo=p - f * (p - lo), hi=p + f * (hi - p))


def room(after, seen, less=1.):
    """the largest share of lost hunts that fits: after / seen, upper end"""
    if after is None:
        return 0.
    if seen is None or seen["lo"] <= 0:
        return 1.
    p, lo = seen["p"] * less, seen["lo"] * less
    u = after["hi"] / lo if after["p"] == 0 else after["p"] / p * math.exp(math.hypot(math.log(after["hi"] / after["p"]), math.log(p / lo)))
    return min(1., u)


def read_rows(path):
    out = []
    for r in csv.DictReader(open(path)):
        o = dict(encounter=r["encounter"], file=r["file"], word=r["word"], clicks=int(r["clicks"]), level=float(r["level"]), colour=float(r["colour"]), as_table=r["as_table"] == "1", cut=None if r["cut"] == "" else int(r["cut"]))
        for side in ("after", "before"):
            none = r[side + "_same"] == ""
            o[side] = 1 if none else int(int(r[side + "_same"]) > 0 or int(r[side + "_new"]) > 0)
            o[side + "_any"] = 1 if none else int(int(r[side + "_any"]) > 0)
            o[side + "_none"] = none
        out.append(o)
    return out


def read_tags(paths):
    return [{k: v if k in ("kind", "tag", "length") else int(v) for k, v in r.items()} for p in paths.split(",") for r in csv.DictReader(open(p))]


def seen_of(tags, kind, length=None, what="seen"):
    T = [t for t in tags if t["kind"] == kind and length in (None, t["length"])]
    if not T:
        return None
    top, n = sums([t["tag"] for t in T], [t[what] for t in T], [t["lost"] for t in T])
    return share(top, n)


def after_of(rows, what="after"):
    return share(*sums([r["encounter"] for r in rows], [r[what] for r in rows], np.ones(len(rows)))) if rows else None


def behind(rows, tags):
    """how far real rows fall behind laid ones in the trial with false ends"""
    real = [r["cut"] for r in rows if r["cut"] is not None]
    cuts, cut = (sum(t[k] for t in tags if t["kind"] == "constant") for k in ("cuts", "cut"))
    a, b = np.mean(real) if real else 0., cut / cuts if cuts else float("nan")
    return a, len(real), b, cuts, min(1., a / b) if cuts and b else 1.


def answer(rows, tags, say=print, what="after", seen="seen"):
    again = [r for r in rows if r["as_table"]]
    right = [r for r in again if r["word"] == "right"]
    a, na, b, nb, less = behind(again, tags)
    ok = len(again) >= SAME_ROWS * T3250["all"][0], a >= FALSE_ENDS
    say(f"as in the table {len(again)} of 846 = {len(again) / 846:.2%} -> {ok[0]}; false ends of real rows {a:.1%} of {na} -> {ok[1]}, of laid ones {b:.1%} of {nb}; lost whales are taken to be seen {less:.3f} times as often")
    part = dict(long=[r for r in right if r["clicks"] > 25], short=[r for r in right if r["clicks"] <= 25])
    A = {k: after_of(q, what) for k, q in part.items()}
    side = what.replace("after", "before")
    D = {k: excess([r[what] for r in q], [r[side] for r in q], [r["encounter"] for r in q]) if q else None for k, q in part.items()}
    for k in part:
        if A[k]:
            say(f"   {k:5s} {A[k]['top']} of {A[k]['n']} = {A[k]['p']:.3f} ({A[k]['lo']:.3f} to {A[k]['hi']:.3f}), {A[k]['units']} encounters like {A[k]['equal']:.1f} equal ones; less before {D[k]['d']:+.3f} ({D[k]['lo']:+.3f} to {D[k]['hi']:+.3f}); no answer {sum(r[what.split('_')[0] + '_none'] for r in part[k])}")
    U = {}
    n = {k: len(q) for k, q in part.items()}
    for kind in FIVE + MORE_KINDS:
        s = {k: seen_of(tags, kind, k, seen) for k in part}
        if s["long"] is None and s["short"] is None:
            continue
        U[kind] = {k: room(A[k], s[k], less) for k in part}
    most = {k: max(U[q][k] for q in FIVE) for k in part}

    def still(u):
        both = (n["long"] * u["long"] + n["short"] * u["short"]) / (n["long"] + n["short"])
        return dict(all=795 / 846 * (1 - both), long=171 / 193 * (1 - u["long"])), both

    def word(u, lines):
        s, _ = still(u)
        if not all(ok):
            return "no answer"
        return "the difference stays" if all(s[k] > lines[k] for k in lines) else "whales do go on" if any(D[k] is not None and D[k]["lo"] > 0 for k in part) else "open"

    s, both = still(most)
    out = dict(word=word(most, LINES), all=s["all"], long=s["long"], most=most, both=both, loose=word(most, LOOSE), less=less, A=A, D=D, U=U, each={k: (word(u, LINES), still(u)[0]) for k, u in U.items()})
    for k, u in U.items():
        say(f"   {k:16s} at most lost: long {u['long']:.3f}, short {u['short']:.3f}; still right {still(u)[0]['all']:.3f} of all, {still(u)[0]['long']:.3f} of the long -> {word(u, LINES)}{' (shown)' if k not in FIVE else ''}")
    say(f"   ANSWER, any mixture of the five: at most lost {both:.3f} (long {most['long']:.3f}, short {most['short']:.3f}); W01 right in {s['all']:.3f} of all, {s['long']:.3f} of the long -> {out['word'].upper()}; by the upper ends with all rows together: {out['loose']}")
    return out


def practice(rows, tags):
    q = [r for r in rows if r["colour"] <= -7]
    print(f"{len(rows)} rows, {len(q)} no dolphins; somebody after {sum(r['after'] for r in q)}, before {sum(r['before'] for r in q)}; by the second measure after {sum(r['after_any'] for r in q)}, before {sum(r['before_any'] for r in q)}")
    print(f"right {sum(r['word'] == 'right' for r in q)}, long {sum(r['clicks'] > 25 for r in q)}, no answer {sum(r['after_none'] for r in q)}")
    a, na, b, nb, less = behind(q, tags)
    print(f"false ends: real {a * na:.0f} of {na} = {a:.1%}, laid {b * nb:.0f} of {nb} = {b:.1%}, times {less:.3f}")
    for kind in dict.fromkeys(t["kind"] for t in tags):
        T = [t for t in tags if t["kind"] == kind]
        z = {k: sum(t[k] for t in T) for k in ("read", "wrong", "lost", "seen", "seen_any", "ended", "after", "after_any")}
        text = "; ".join(f"{l} {s['top']} of {s['n']} = {s['p']:.2f} ({s['lo']:.2f} to {s['hi']:.2f})" for l in ("long", "short") if (s := seen_of(tags, kind, l)))
        print(f"{kind:16s}lost {z['lost']} of {z['read']}, wrong {z['wrong']}; seen {z['seen']}: {text}; by the second measure {z['seen_any']}; ended {z['ended']}, somebody after them {z['after']}, by the second {z['after_any']}")


if __name__ == "__main__":
    what, a, b = sys.argv[1:4]
    (practice if what == "practice" else answer)(read_rows(a), read_tags(b))
