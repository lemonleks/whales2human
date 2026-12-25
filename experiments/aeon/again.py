"""Do whales of one recording swim the same way at three more recorders inside the Gulf of Maine? again-plan.md

    python3 again.py count tracks.csv.gz [...]       recordings, whales, pairs and weeks. No drift is used
    python3 again.py score tracks.csv.gz [...]       the planned score, once"""
import sys
from datetime import date

import numpy as np

sys.path.insert(0, __file__.rsplit("/", 1)[0] + "/../adeon" if "/" in __file__ else "../adeon")
import far as F                                       # noqa: E402

REPS, SEED, WEEKS, AWAY, NEAR = 4000, 0, 10, 3, 20.0  # draws, seed, weeks needed, days to a stranger, degrees to its bearing


def when(day):
    return date.fromisoformat(f"{day[-8:-4]}-{day[-4:-2]}-{day[-2:]}").toordinal()


def week(day):
    return np.array([(when(d) - date(2017, 1, 2).toordinal()) // 7 for d in day])          # Monday 0:00 UTC


def interval(day, n, m):
    u, i = np.unique(week(day), return_inverse=True)
    N, M = np.bincount(i, n), np.bincount(i, m)
    k = np.random.default_rng(SEED).integers(0, len(u), (REPS, len(u)))
    return np.percentile(N[k].sum(1) / np.maximum(M[k].sum(1), 1e-9), [2.5, 97.5]), len(u)


def line(name, day, n):
    c, w = interval(day, n, abs(n))
    s = n.sum() / abs(n).sum()
    print(f"  {name:44s} {s:+.2f} ({c[0]:+.2f} to {c[1]:+.2f}), {len(n)} pairs, {len(set(day))} days, {w} weeks")
    return s, c, w


def strangers(files, day, x):
    """One whale of every pair is replaced by a whale of the same recorder, three days away or more, heard within 20 degrees of its bearing"""
    pool = [(d[:-8], when(d), w[:, 1].mean(), F.drift(w)[0]) for (_, d), v in files.items() for w in v]
    ps, pd, pb, pz = (np.array([p[k] for p in pool]) for k in range(4))
    rng, choice = np.random.default_rng(SEED), []
    for d, (c, a, b, x1, x2) in zip(day, x):
        near = [pz[(ps == d[:-8]) & (abs(pd - when(d)) >= AWAY) & (abs(F.turn(pb - y)) < NEAR)] for y in (x1, x2)]
        choice.append([(c * keep, z) for keep, z in ((b, near[0]), (a, near[1])) if len(z)])
    out = np.zeros(REPS // 2)
    for r in range(len(out)):
        y = np.array([k * rng.choice(z) for k, z in (o[rng.integers(len(o))] for o in choice if o)])
        out[r] = y.sum() / abs(y).sum()
    return out


if __name__ == "__main__":
    files = {}
    for path in sys.argv[2:]:
        files.update(F.read(path)[0])
    day, x = F.pairs(files)
    if sys.argv[1] == "count":
        for s in ["", *sorted({d[:-8] for _, d in files})]:
            k = np.array([s in ("", d[:-8]) for d in day])
            v = [w for (_, d), w in files.items() if s in ("", d[:-8])]
            print(f"  {s or 'together':12s} {len(v)} recordings, {sum(map(len, v))} whales, {sum(len(w) > 1 for w in v)} with two or more, {k.sum()} pairs on {len(set(day[k]))} days, {len(set(week(day[k])))} weeks")
        sys.exit()
    c, a, b = x[:, 0], x[:, 1], x[:, 2]
    s, q, w = line("COURSE OF WHALES IN ONE RECORDING", day, c * a * b)
    z = strangers(files, day, x)
    p = (1 + (z >= s).sum()) / (len(z) + 1)
    print(f"  {'whales of other days in their place':44s} {z.mean():+.2f}, 95% below {np.percentile(z, 95):+.2f}, as high in {p:.2%}")
    print("  ->", "no verdict" if w < WEEKS else "HELD" if q[0] > 0 and p <= .025 else "not confirmed")
    line("drifts alone, no angle", day, a * b)
    for name, k in (("bearings less than 90 degrees apart", c > 0), ("more than 90 degrees apart", c < 0), ("25 degrees apart or more", c < np.cos(np.radians(25)))):
        line(name, day[k], (c * a * b)[k])
    u, i = np.unique(week(day), return_inverse=True)
    m = np.bincount(i, abs(c * a * b))
    line("without the heaviest week", day[i != m.argmax()], (c * a * b)[i != m.argmax()])
    for lab, g in (("every week alike", i), ("every day alike", np.unique(day, return_inverse=True)[1])):
        line(lab, day, c * a * b / np.bincount(g, abs(c * a * b))[g])
    line("every pair alike", day, np.sign(c * a * b))
    for t in sorted({d[:-8] for d in day}):
        k = np.array([d[:-8] == t for d in day])
        line(t, day[k], (c * a * b)[k])
