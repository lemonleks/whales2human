"""Post-review check of the four first stretches. Only GULF/accessory.csv.zip is needed."""
from fractions import Fraction
from itertools import product
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import cohort
from panels import gulf
from trend import choices


def exact(items):
    # All four rows have the same scale, 9 * mean(r**2) = 297.
    hist = np.array([1], dtype=object)
    cut = 0
    for counts, origin in items:
        hist = np.convolve(hist, counts)
        cut += origin
    return Fraction(int(sum(hist[cut:])), int(sum(hist)))


def replay(data):
    first, seen = {}, set()
    for tag in sorted(data):
        first.setdefault(cohort(tag), tag)
    selected = list(first.values())
    pools = {}
    full = np.random.default_rng(20261225)
    subset = np.random.default_rng(20261225)
    draws = np.zeros((3, 49999), dtype=np.int64)
    observed = 0
    total = 0
    for tag, rows in data.items():
        for row in np.array(rows).reshape(-1, 10, 7):
            total += 1
            r = row[:, 4].astype(int)
            assert sorted(r) == list(range(-9, 10, 2))
            indices = next(choices(r))
            pick = full.integers(len(indices), size=49999)
            if tag in seen:
                continue
            seen.add(tag)
            orders = r[indices]
            b = (orders[:, :-1]*orders[:, 1:]).sum(axis=1)
            obs = int(r[:-1] @ r[1:])
            counts = np.bincount(b-b.min()).astype(object)
            pools.setdefault(cohort(tag), {})[tag] = (counts, obs-int(b.min()))
            if tag in selected:
                observed += obs
                draws[0] += b[pick]
                draws[1] += b[subset.integers(len(b), size=49999)]
                draws[2] += np.sort(b)[pick]
                print(tag, "admissible orders", len(b), "observed numerator", obs)
    assert (len(data), total, len(selected)) == (9, 206, 4)
    print("NumPy", np.__version__, "selected", *selected, "observed", observed/(4*297))
    for label, sample in zip(("full", "subset only", "full, sorted scores"), draws):
        hits = int((sample >= observed).sum())
        print(label, "hits", hits, "add-one", (hits+1)/50000)
    primary = exact([pools[k][tag] for k, tag in first.items()])
    all_choices = [exact(items) for items in product(*(v.values() for v in pools.values()))]
    if primary != Fraction(13821345794127379, 377220043917424224):
        raise ValueError("check representative selection, ranks and tie handling")
    print("exact upper tail including ties", primary, float(primary))
    print(len(all_choices), "choices", float(min(all_choices)), float(max(all_choices)),
          "at cutoff", sum(p <= Fraction(1, 60) for p in all_choices))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("input checks require assertions")
    replay(gulf(Path(sys.argv[1])))
