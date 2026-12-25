"""Asked for in the second review, chosen AFTER the score: how much does the slope of review_trials.py rest on single calls?

    python3 -I experiments/goat-calls/slope.py FILE
"""
import importlib.util
import pathlib
import sys

import numpy as np

sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("review_trials", pathlib.Path(__file__).resolve().parent / "review_trials.py")
R = importlib.util.module_from_spec(spec)
sys.modules["review_trials"] = R
spec.loader.exec_module(R)
S = R.S

days = S.load(sys.argv[1])
H, _ = S.prepare(days, False)
real = [h["real"] for h in H]
r = S.herd_rows(H, real)[0]
k = len(r)
one = np.array([R.slope(np.delete(r, j, 0)) for j in range(k)])
print(f"seen walk for each metre expected, {k} calls: {R.slope(r):.2f}")
print(f"each call left out in turn: {one.min():.2f} to {one.max():.2f}")
order = np.argsort(-abs(r[:, 4] - r[:, 4].mean()))
w = (r[order, 4] - r[:, 4].mean()) ** 2
print("weight in the slope of the 1, 3, 5, 10 calls whose expected walk is furthest from the mean:", *(f"{w[:n].sum() / w.sum():.0%}" for n in (1, 3, 5, 10)))
for n in (3, 5, 10):
    print(f"without those {n}: {R.slope(r[order[n:]]):.2f}")
g = np.random.default_rng([S.SEED, 70])
b = [R.slope(r[g.integers(0, k, k)]) for _ in range(5000)]
d = r[:, 0].astype(int)
by = [np.flatnonzero(d == q) for q in sorted(set(d))]
c = [R.slope(r[np.concatenate([by[a] for a in g.integers(0, len(by), len(by))])]) for _ in range(5000)]
print(f"95% range, calls drawn again: {np.percentile(b, 2.5):.2f} to {np.percentile(b, 97.5):.2f}; dates drawn again: {np.percentile(c, 2.5):.2f} to {np.percentile(c, 97.5):.2f}")
