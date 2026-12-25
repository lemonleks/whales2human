"""Turns and effort counted from the step-by-step note at the end of plan.md, to see whether the note is enough.

    python3 -I from_note.py CODAS.csv DIR...

By the agent that wrote the note after reading limit.py, so it tests the words and is not an independent recount. Only the list of
companions' codas that a table lacks (step 8) is taken from limit.py, whose rule for it is under "Caller". Day comparison only."""
import glob
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import limit  # noqa: E402  the coda tables and step 8

W = 30
files = {limit.s06.tag_of(f): f for d in sys.argv[2:] for f in glob.glob(d + "/*prh1*.mat")}
total = {"turns sharply": [0, 0.], "swims harder": [0, 0.]}
for tag in limit.load(sys.argv[1], sys.argv[2:]):
    m = limit.s06.loadmat(files[tag["tag"]])
    fs, p = float(np.ravel(m["fs"])[0]), np.ravel(m["p"]).astype(float)
    n = int(len(p) / fs)
    second = np.floor(np.arange(len(p)) / fs).astype(int)
    edge = np.searchsorted(second, np.arange(n + 1))                                            # 1
    mean = lambda x: np.add.reduceat(x[:edge[n]], edge[:n]) / np.diff(edge)
    a, b = (np.nan_to_num(np.ravel(m[k]).astype(float)) for k in ("pitch", "head"))
    v = np.array([mean(np.cos(a) * np.cos(b)), mean(np.cos(a) * np.sin(b)), mean(np.sin(a))])   # 2
    v /= np.sqrt((v ** 2).sum(0))
    A = np.nan_to_num(np.asarray(m["Aw"] if "Aw" in m else m["A"], float))
    A = A / 9.81 if np.median(np.sqrt((A ** 2).sum(1))) > 5 else A
    h, i = int(10 * fs) // 2, np.arange(len(A))
    lo, hi = np.maximum(i - h, 0), np.minimum(i + h + 1, len(A))
    far = 0
    for x in A.T:                                                                               # 3
        c = np.concatenate([[0], np.cumsum(x)])
        far = far + np.abs(x - (c[hi] - c[lo]) / (hi - lo))
    e, depth = mean(far), mean(p)
    s = np.arange(n - 10)
    value = {"turns sharply": np.degrees(np.arccos(np.clip((v[:, s] * v[:, s + 10]).sum(0), -1, 1))),
             "swims harder": np.array([e[k:k + 10].mean() for k in s])}
    counts = (s >= tag["start"] + 10) & (s <= n - 41)                                           # 4
    band = sum((depth[s] >= x).astype(int) for x in (2, 10, 100, 400))
    change = np.array([depth[k] - depth[k - 10] if k >= 10 else 0. for k in s])
    kind = band + 5 * sum((change >= x).astype(int) for x in (-10, -3, 3, 10))                  # 9
    cover = lambda ends: np.isin(s, [int(np.floor(x)) + 1 + k for x in ends for k in range(W)])
    after = cover([x for x in tag["calls"]])                                                    # 7
    lacks = cover(tag["unlisted"]) & ~after                                                     # 8
    for act, x in value.items():
        high = np.zeros(len(s), bool)
        for g in range(5):                                                                      # 5
            j = counts & (band == g)
            if j.sum() > 200:
                high |= j & (x > np.percentile(x[j], 95))
        clear = np.array([k >= 10 and not high[k - 10:k].any() for k in s])                     # 6
        risk = counts & clear & ~lacks
        for g in np.unique(kind[risk]):
            j = risk & (kind == g)
            if (j & after).any() and (j & ~after).any():
                total[act][0] += (j & after & high).sum()
                total[act][1] += (j & high).sum() * (j & after).sum() / j.sum()
for act, (seen, expected) in total.items():
    print(f"{act}: {seen} seen, {expected:.1f} expected")
