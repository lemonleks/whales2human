"""Bound fixed-delay responses, including all alternative pairings of four trains."""

from hashlib import sha256
from math import ceil
from pathlib import Path
import sys

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching

sys.path.insert(0, str(Path(__file__).resolve().parent))
import predict as p  # noqa: E402


def extract(folder):
    a, b = (p.tag.detect(x, p.HZ) for x in p.read(folder))
    accepted, trains = p.tag.match(a, b, 1.190)
    trains, _ = p.tag.echo_screen(accepted, trains, a, b)
    assert (len(accepted), len(trains)) == (921, 29)

    def events(index):
        i, j = np.array([accepted[k][:2] for k in trains[index]]).T.astype(int)
        return np.column_stack((a["onset"][i], b["onset"][j]))

    fixed, free = [], []
    fingerprint = sha256()
    for parent, child, n in [(0, 3, 46), (13, 16, 50)]:
        x, y = events(parent), events(child)
        rows = p.pairing(x, y)
        assert len(rows) == n
        for i, j in rows:
            stamp = ",".join(f"{z:.9f}" for z in (*x[i], *y[j]))
            fingerprint.update((stamp + "\n").encode())
            fixed.append((parent, i, j, *(y[j] - x[i])))
        delta = y[None, :, :] - x[:, None, :]
        valid = ((delta >= 0.0005) & (delta <= 0.300)).all(axis=2)
        for i, j in zip(*np.nonzero(valid), strict=True):
            free.append((parent, i, j, *delta[i, j]))
        print(
            parent,
            child,
            "early late fixed edges",
            len(x),
            len(y),
            len(rows),
            int(valid.sum()),
        )
    assert (
        fingerprint.hexdigest()
        == "97c15eac57347a3cb1d6edbc1b0a180b2e8ce6cdae8c69f45cec5ab5021898ad"
    )
    return np.array(fixed), np.array(free)


def maximum(edges, low, high):
    # Each left and right key combines train ID and event index.
    _, left = np.unique(edges[:, [0, 1]], axis=0, return_inverse=True)
    _, right = np.unique(edges[:, [0, 2]], axis=0, return_inverse=True)
    best = (-1, 0)
    for q in np.unique(np.r_[0, low]):
        ok = (low <= q) & (q <= high)
        if sum(ok) <= best[0]:
            continue
        mat = csr_matrix(
            (np.ones(ok.sum()), (left[ok], right[ok])),
            shape=(max(left) + 1, max(right) + 1),
        )
        n = int(sum(maximum_bipartite_matching(mat) >= 0))
        if n > best[0]:
            best = (n, q)
    return best


def width(lo, hi, n):
    assert (lo <= hi).all()
    return min(max(0, np.sort(lo[hi >= q])[n - 1] - q) for q in hi if sum(hi >= q) >= n)


def analyze(edges, w, e, radius, fixed, body):
    lags = edges[:, 3:]
    short = lags.min(axis=1)
    for role, d in zip(["A", "B", "either"], [*lags.T, short], strict=True):
        low = np.maximum(0, d - e - 2 * radius / (1500 - w))
        if body:
            lag = lags.max(1) if role == "either" else d
            high = lag + e + radius / (1500 - w)
        else:
            high = (short + e) * (1500 + w) / (1500 - w)
        n, q = maximum(edges, low, high)
        print(role, n, f"at {1000 * q:.4f}", end="" if role == "either" else "  ")
        if fixed:
            overlap = sum((low[:, None] <= high) & (high[:, None] >= high))
            assert max(overlap) == n
    print()
    if fixed:
        print(
            "width 75 90 100",
            *(
                f"{1000 * width(low, high, ceil(f * len(low))):.4f}"
                for f in [0.75, 0.90, 1]
            ),
        )


def main(folder, body):
    fixed, free = extract(folder)
    for g, mask in [("early", [0]), ("late", [13]), ("all", [0, 13])]:
        selected = fixed[np.isin(fixed[:, 0], mask)]
        rematched = free[np.isin(free[:, 0], mask)]
        print(
            g,
            "min max lag A B ms",
            *(f"{v * 1000:.5f}" for d in selected[:, 3:].T for v in (min(d), max(d))),
        )
        for w, e, r in [(5, 0.002, 20), (15, 0.004, 20), (15, 0.004, 40)]:
            print("speed lag_error radius", w, e, r)
            print("fixed", end=" ")
            analyze(selected, w, e, r, True, body)
            print("free", end=" ")
            analyze(rematched, w, e, r, False, body)


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2:] == ["--body"])
