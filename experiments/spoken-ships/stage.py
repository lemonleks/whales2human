"""Stage of the voyage, asked for in review by @DenisSergeevitch. Chosen AFTER the score, 25 December 2026.
python -I stage.py COML ATLAS [TABLE]     TABLE: also write the counts of every voyage to this file

A quiet day has no other ship within 3 days and, like a talk day, three logged days at sea on both sides.
Days 1 to 3 "before" a quiet day can still be days 1 to 3 after a ship. So "far days" have no other ship within 10 days.
Day 0 of a voyage is the first logged day. Gains and ranges as in spoken.py, voyages drawn 4,000 times."""
import csv
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spoken as S  # noqa: E402

V = S.load_both(sys.argv[1], sys.argv[2])
rng = np.random.default_rng(2773)
names = sorted(V)
talk, quiet = {v: S.meetings(V[v], "every") for v in names}, {v: S.quiet(V[v]) for v in names}
far = {v: np.flatnonzero(S.whole(V[v], S.W) & ~V[v]["meet"] & ~S.near(V[v]["meet"], 10)) for v in names}


def ba(v, t, what="hunted"):
    """Whale days on days 1 to 3 before and after each day of t."""
    x = V[v][what]
    return np.array([sum(x[t + s * k].astype(float) for k in (1, 2, 3)) for s in (-1, 1)])


def gain(b, a):
    return 2 * (a - b) / (a + b)


print("1. The same measure on talk days and on quiet days, by stage of the voyage")
print(f"{'':34s} days voy. before after  gain (95%)")
cuts = (("whole voyage", 0, 9999), ("first year", 0, 365), ("later", 365, 9999),
        ("days 0 to 90", 0, 91), ("days 91 to 180", 91, 181), ("days 181 to 364", 181, 365), ("second year", 365, 730), ("third year on", 730, 9999))
for name, lo, hi in cuts:
    for kind, days in (("talks", talk), ("quiet days", quiet), ("far days", far)):
        T = []
        for v in names:
            t = days[v][(days[v] >= lo) & (days[v] < hi)]
            if len(t):
                b, a = ba(v, t).sum(1)
                T.append((len(t), a, b, V[v]["set"]))
        S.row(f"{name}: {kind}", np.array(T, float), rng)

print("\n2. Talks less days without a ship at the same stage. Those days weighted to the talks' days of the voyage, in steps of 30 days")
STEP, LAST = 30, 50  # all days from 1,500 on in one step


def tables(days):
    """voyage x step: number of days, whale days before, after"""
    M = np.zeros((3, len(names), LAST + 1))
    for i, v in enumerate(names):
        k, y = np.minimum(days[v] // STEP, LAST), ba(v, days[v])
        for j, w in enumerate((np.ones(len(k)), y[0], y[1])):
            M[j, i] = np.bincount(k, w, LAST + 1)
    return M


Tk = tables(talk)


def both(pick, sel, Qu):
    t, q = Tk[:, pick][:, :, sel].sum(1), Qu[:, pick][:, :, sel].sum(1)
    ok = q[0] > 0
    w = np.where(ok, t[0], 0) / np.maximum(q[0], 1)
    return gain(t[1].sum(), t[2].sum()), gain((w * q[1]).sum(), (w * q[2]).sum())


n = len(names)
for label, days in (("quiet days", quiet), ("far days", far)):
    Qu = tables(days)
    for name, sel in (("whole voyage", slice(None)), ("first 360 days", slice(0, 12)), ("later", slice(12, None))):
        g, h = both(np.arange(n), sel, Qu)
        b = np.array([both(rng.integers(0, n, n), sel, Qu) for _ in range(4000)])
        q1, q2 = np.percentile(b[:, 1], (2.5, 97.5)), np.percentile(b[:, 0] - b[:, 1], (2.5, 97.5))
        print(f"   {name:15s} talks {g:+.3f}   {label} {h:+.3f} ({q1[0]:+.3f} to {q1[1]:+.3f})   difference {g - h:+.3f} ({q2[0]:+.3f} to {q2[1]:+.3f}), above 0 in {100 * np.mean(b[:, 0] > b[:, 1]):.1f}% of draws")

print("\n3. Is the first year really different from later? Same voyages drawn together")
R = np.array([[ba(v, talk[v][(talk[v] < 365) == early]).sum(1) for early in (True, False)] for v in names if len(talk[v])])
f = lambda X: gain(X[..., 0, 0].sum(-1), X[..., 0, 1].sum(-1)) - gain(X[..., 1, 0].sum(-1), X[..., 1, 1].sum(-1))
b = f(R[rng.integers(0, len(R), (4000, len(R)))])
print(f"   gain in the first year less gain later {f(R):+.3f} ({np.percentile(b, 2.5):+.3f} to {np.percentile(b, 97.5):+.3f})")

if len(sys.argv) > 3:
    with open(sys.argv[3], "w", newline="", encoding="utf-8") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow("voyage set talks whales_before whales_after none_harpooned_before none_harpooned_after finbacks_before finbacks_after".split())
        for v in names:
            if len(talk[v]):
                w.writerow([v, V[v]["set"] + 1, len(talk[v])] + [int(x) for what in ("hunted", "nostrike", "fin") for x in ba(v, talk[v], what).sum(1)])
