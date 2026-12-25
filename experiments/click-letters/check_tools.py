"""k-means with numpy: best of four starts."""
import numpy as np


def centres(x, k, r):
    best = None
    for _ in range(4):
        c = x[r.choice(len(x), 1)]
        while len(c) < k: d = ((x[:, None] - c[None]) ** 2).sum(2).min(1); c = np.r_[c, x[r.choice(len(x), 1, p=d / d.sum())]]
        for _ in range(60):
            l = (x @ c.T * 2 - (c ** 2).sum(1)).argmax(1); n = np.stack([x[l == j].mean(0) if (l == j).any() else c[j] for j in range(k)])
            if np.abs(n - c).max() < 1e-5: break
            c = n
        e = ((x - c[l]) ** 2).sum()
        if best is None or e < best[0]: best = (e, c)
    return best[1]
