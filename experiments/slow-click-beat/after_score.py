"""Looked at after the score, so exploratory: is the lead for pauses made at the recorder?

    python3 after_score.py > after_score.txt

Counts the hunting clicks around the moment a slow click reaches the recorder. Compared with slow clicks of other days laid over the same hunting clicks.
A whale that reacts does so at a lag that differs with its distance. A slow click that hides or adds clicks in our detector does so at a lag of zero in every case."""
import numpy as np

import beat as B

EDGE = np.arange(-2, 3.01, 0.25)
C = B.read(["2022", "2023", "2024"])
week = np.array([c["week"] for c in C])
rng = np.random.default_rng(1)


def around(t, s):
    d = (t[None] - s[:, None]).ravel()
    return np.histogram(d, EDGE)[0]


def table(C, week, name):
    real = np.array([around(c["hunt"], c["slow"][1:-1]) for c in C], float)
    deaf = np.zeros_like(real)
    for k, c in enumerate(C):
        rows = [x["slow"] for x in C if x["day"] != c["day"]]
        n = 0
        for o in rng.integers(0, len(rows), 40):
            s = B.lay(rows[o], c["slow"][0], c["slow"][-1], rng)
            s = s[(s > c["slow"][0]) & (s < c["slow"][-1])]
            deaf[k] += around(c["hunt"], s)
            n += len(s)
        deaf[k] *= (len(c["slow"]) - 2) / max(n, 1)
    print(f"\n{name}: {len(C)} cases. Hunting clicks found, over what slow clicks of other days give, by s since the slow click reached the recorder")
    for b in range(len(EDGE) - 1):
        r, e = B.error(real[:, b], deaf[:, b], week)
        print(f"  {EDGE[b]:+.2f} to {EDGE[b + 1]:+.2f}  {r:.3f} ± {e:.3f}{'  <<' if abs(r - 1) > 3 * e else ''}")


table(C, week, "all")
snr = np.array([c["snr"] for c in C])
for n, m in (("louder half", snr >= np.median(snr)), ("quieter half", snr < np.median(snr))):
    table([c for c, k in zip(C, m) if k], week[m], n)

print("\nWhere pauses begin")
r, d, n = np.zeros(len(C)), np.zeros(len(C)), np.zeros(len(C))
for k, c in enumerate(C):
    t, _, stop = B.beats(c["hunt"])
    p = t[(stop > 0) & (t >= c["slow"][0]) & (t < c["slow"][-1])]
    n[k] = len(p)
    if not len(p):
        continue
    near = lambda s, a, b: ((p[:, None] - s > a) & (p[:, None] - s <= b)).any(1).sum()
    r[k] = near(c["slow"], -1, 0)
    rows = [x["slow"] for x in C if x["day"] != c["day"]]
    d[k] = np.mean([near(B.lay(rows[o], c["slow"][0], c["slow"][-1], rng), -1, 0) for o in rng.integers(0, len(rows), 40)])
x, e = B.error(r - d, n, week)
print(f"  begin in the second before a slow click arrives: {r.sum():.0f} of {n.sum():.0f}, expected {d.sum():.0f}; excess {x:+.3f} ± {e:.3f}")
