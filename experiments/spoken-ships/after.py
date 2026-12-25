"""Checks chosen AFTER the score. python -I after.py COML ATLAS"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spoken as S  # noqa: E402

V = S.load_both(sys.argv[1], sys.argv[2])
rng = np.random.default_rng(99)
D = range(-7, 8)
for o in V.values():
    o["strike"] = o["struck"]
    o["other"] = o["meet"] & ~o["talk"] & S.whole(o, 3)

print("1. Share of days with whales, day by day around a talk (talk days with 7 logged days each side)")
print("   day      " + " ".join(f"{d:+6d}" for d in D))
for what in ("hunted", "sperm", "strike", "nostrike", "fin", "small", "meet"):
    c, n = np.zeros(15), 0
    for o in V.values():
        t = S.meetings(o, "every", 7)
        n += len(t)
        for i, d in enumerate(D):
            c[i] += o[what][t + d].sum()
    print(f"   {what:9s}" + " ".join(f"{x:6.3f}" for x in c / n), " talks", n)


def rows(pick, what="hunted", lags=(1, 2, 3)):
    P = {v: pick(o) for v, o in V.items()}
    return S.table(V, what, lags=lags, picks=P)


print("\n2. Other choices of days                      talks voy. before after  gain")
ev = lambda o: S.meetings(o, "every")
for w in ("hunted", "fin"):
    S.row(f"another ship, NO proof of talk, every day: {w}", rows(lambda o: np.flatnonzero(o["other"]), w), rng)
    S.row(f"any other ship, every day: {w}", rows(lambda o: np.flatnonzero(o["meet"] & S.whole(o, 3)), w), rng)
near = lambda o, t: sum(o["strike"][t + k].astype(int) for k in (-3, -2, -1, 1, 2, 3)) > 0
S.row("no whale struck within 3 days either side", rows(lambda o: (lambda t: t[~near(o, t)])(ev(o))), rng)
S.row("days with a struck whale", S.table(V, "strike", "every"), rng)
S.row("whales on the talk day itself: no", rows(lambda o: (lambda t: t[~o["hunted"][t]])(ev(o))), rng)
S.row("whales on the talk day itself: yes", rows(lambda o: (lambda t: t[o["hunted"][t]])(ev(o))), rng)
for name, cut in (("first year of the voyage", (0, 365)), ("later", (365, 9999))):
    for w in ("hunted", "fin"):
        S.row(f"{name}: {w}", rows(lambda o: (lambda t: t[(t >= cut[0]) & (t < cut[1])])(ev(o)), w), rng)

print("\n3. Single voyages")
T = S.table(V, "hunted", "every")
names = [v for v in sorted(V) if len(ev(V[v]))]
d = T[:, 1] - T[:, 2]
print("   voyages with more after", int((d > 0).sum()), "fewer", int((d < 0).sum()), "same", int((d == 0).sum()))
loo = [(S.ratio(np.delete(T, i, 0)), S.flip_p(np.delete(d, i), rng, 4999), names[i]) for i in range(len(T))]
print("   leave one voyage out: gain", round(min(loo)[0], 3), "to", round(max(loo)[0], 3), "; largest p", max(x[1] for x in loo), "without", max(loo, key=lambda x: x[1])[2], "; p above .05 in", sum(x[1] > .05 for x in loo))
f = S.table(V, "fin", "every")
fd = f[:, 1] - f[:, 2]
k = np.argsort(fd)[:5]
print("   finbacks, largest falls:", [(names[i], int(f[i, 2]), int(f[i, 1])) for i in k])

print("\n4. What planted gain gives the seen one, and how many talks would be needed")
se = np.std(S.boot(T, rng, 4000))
g = S.ratio(T)
n = T[:, 0].sum()
for power, z in ((50, 1.96), (80, 2.80)):
    print(f"   {power}% of tries would find a gain of {g:.3f} with {n * (z * se / g) ** 2:.0f} talks (now {int(n)}, error {se:.3f})")
from math import erf, sqrt  # noqa: E402
phi = lambda x: .5 * (1 + erf(x / sqrt(2)))
for m in (100, 300, 1000, 3000):
    s = se * sqrt(n / m)
    print(f"   with {m} talks: {100 * (phi(g / s - 1.96) + phi(-g / s - 1.96)):.0f}%")
