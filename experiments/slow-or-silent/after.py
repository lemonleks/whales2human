"""Attempts to break the verdict, all chosen after the score.

    python3 -I after.py WORK"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import silence as s
import slow

work, YEARS = Path(sys.argv[1]), ["2022", "2024"]
rng = np.random.default_rng(4)


def files(years):
    for y in years:
        for r in sorted(s.pick(y), key=lambda r: r["recording"]):
            z, q = np.load(work / (r["recording"] + ".npz")), np.load(work / "rows" / (r["recording"] + ".npz"))["forward"]
            yield r["recording"], [z[k].astype(float) for k in ("t", "az", "s", "low")], int(z["seconds"]), q


def callers_only(table):
    """Callers with an uncrowded silence"""
    return int(((table[:, 3] == 1) & (table[:, 8] <= s.CROWD)).sum()) if len(table) else 0


t, _ = s.load(work, YEARS, True)
x, _ = s.matched(t)
print("1. The margin")
v = s.verdict(x, 20000)
print(f"   ratio {v['ratio']:.3f}, range with 20,000 draws {v['rlo']:.3f} to {v['rhi']:.3f}, limit {s.FINDING:.3f}")
low = []
for w in np.unique(x[:, 0]):
    low.append(s.verdict(x[x[:, 0] != w], 2000)["rlo"])
print(f"   without any one week the lower end lies between {min(low):.3f} and {max(low):.3f}. Weeks whose loss turns the verdict: {sum(np.array(low) <= s.FINDING)} of {len(low)}")
print(f"   if callers came back 0.62 times as often, 27 or more of 51: chance {np.mean((rng.random((100000, len(x))) < x[:, 3] * s.FINDING).sum(1) >= x[:, 2].sum()):.3f}. If as often as others, 27 or fewer: {np.mean((rng.random((100000, len(x))) < x[:, 3]).sum(1) <= x[:, 2].sum()):.3f}")

print("2. How many callers are chance rows, or another whale than the one that hunted?")
moved, turned, real = [], [], 0
data = list(files(YEARS))
real = sum(callers_only(np.array([(0, 0, 0, *m) for m in s.recording(*a[:3], n, q, False)], float)) for _, a, n, q in data)
for _ in range(5):
    m1 = m2 = 0
    for _, a, n, q in data:
        T, az, S, low_ = a
        d = low_ > .55                                                        # every low click moved by up to 2 s, as in T-2038
        T2 = np.clip(np.where(d, T + rng.uniform(-2, 2, len(T)), T), 0, n - .01)
        o = np.argsort(T2, kind="stable")
        b = [k[o] for k in (T2, az, S, low_)]
        m1 += callers_only(np.array([(0, 0, 0, *m) for m in s.recording(*b[:3], n, s.slow_rows(*b, n), False)], float))
        q2 = q.copy()                                                         # rows turned to another direction, the hunters stay
        if len(q2):
            q2[:, 1] = s.turn(q2[:, 1] + rng.uniform(20, 340))
            m2 += callers_only(np.array([(0, 0, 0, *m) for m in s.recording(*a[:3], n, q2, False)], float))
    moved.append(m1); turned.append(m2)
print(f"   callers {real}. With every low click moved by up to 2 s: {np.mean(moved):.1f} ({moved}). With the rows turned to another direction: {np.mean(turned):.1f} ({turned})")

print("3. Clear rows only: seven slow clicks or more, steady within 5%, as in T-2038")
clear = {}
for name, a, n, q in data:
    b = [r for r in slow.bouts(*a) if r[2] >= 7 and r[4] < .05]
    clear[name] = np.array([k for k in q if any(abs(s.turn(r[5] - k[1])) < 10 and k[2] <= r[1] and r[0] <= k[3] for r in b)]).reshape(-1, 4)
rest = t[t[:, 3] == 0]
rows = [(int(s.YEAR[name.split(".")[0]]), k, s.week(name), *m) for k, (name, a, n, _) in enumerate(data) for m in s.recording(*a[:3], n, clear[name], True) if m[0] == 1]
s.show("   clear rows", s.verdict(s.matched(np.r_[rest, np.array(rows, float)])[0]))

print("4. With 2023, whose outcomes had been seen (not a test)")
u, _ = s.load(work, ["2023"], True)
y, _ = s.matched(u)
s.show("   2023 by these rules", s.verdict(y))
s.show("   all three years", s.verdict(np.r_[x, y]))
u2, _ = s.load(work, ["2023"], True, when="known")
t2, _ = s.load(work, YEARS, True, when="known")
s.show("   all three, when the row is first known", s.verdict(np.r_[s.matched(t2)[0], s.matched(u2)[0]]))

print("5. Other horizons")
chosen = {y: s.pick(y) for y in YEARS}                                         # the choice of recordings depends on the horizon: keep it as it was
s.pick = chosen.get
for ahead in (60, 180):
    s.AHEAD = ahead
    s.show(f"   {ahead} s", s.verdict(s.matched(s.load(work, YEARS, True)[0])[0]))
s.AHEAD = 120

print("6. Could another whale in the same direction be taken for his return?")
hit = n_ = 0
for _, a, n, q in data:
    b = s.Beams(*a[:3], n)
    for _, _, last in {(round(k[1]), k[2], k[3]) for k in q}:
        i = int(np.ceil((last + s.HUSH) / s.STEP))
        if i > (n - s.AHEAD) // s.STEP:
            continue
        for az in rng.uniform(-180, 180, 30):
            near = (abs(s.turn(b.az - az)) < s.BEAM) & (b.t < i * s.STEP) & (b.t >= i * s.STEP - 80)
            if len(s.hunting(b.t[near])) == 0:
                n_ += 1
                hit += b.again(i, az)
print(f"   any direction without hunting for 80 s, at the same moments: hunting within 120 s in {hit / n_:.1%} of {n_}")

print("7. The verdict with some callers that are none")
for wrong in (3, 5, 7):
    g = wrong / 53
    chance = np.mean((rng.random((100000, len(x))) < x[:, 3] * (g + (1 - g) * s.FINDING)).sum(1) >= x[:, 2].sum())
    print(f"   {wrong} of 53 wrong: lower end for the true callers {(v['rlo'] - g) / (1 - g):.2f}, best value {(v['ratio'] - g) / (1 - g):.2f}. 27 or more at 0.62 for the true ones: chance {chance:.3f}")

print(f"   callers that hunt again: {x[:, 2].mean():.0%}, range over weeks {[f'{q:.0%}' for q in np.percentile([np.concatenate([x[x[:, 0] == w, 2] for w in rng.choice(np.unique(x[:, 0]), 30)]).mean() for _ in range(4000)], [2.5, 97.5])]}")
print("8. Both at once: some callers are none, and some returns are another whale's")
base = hit / n_
u_, k_ = np.unique(x[:, 0], return_inverse=True)
N, A, E = np.bincount(k_).astype(float), np.bincount(k_, x[:, 2]), np.bincount(k_, x[:, 3])
j = np.random.default_rng(0).integers(0, len(u_), (20000, len(u_)))
a, e = A[j].sum(1) / N[j].sum(1), E[j].sum(1) / N[j].sum(1)
for wrong in (0, 3, 5, 7):
    g = wrong / 53
    f = lambda a, e: ((a - base) - g * (e - base)) / ((1 - g) * (e - base))
    q = np.percentile(f(a, e), [2.5, 97.5])
    print(f"   {wrong} of 53 wrong, {base:.1%} foreign returns: ratio {f(A.sum() / N.sum(), E.sum() / N.sum()):.2f} ({q[0]:.2f} to {q[1]:.2f})")
