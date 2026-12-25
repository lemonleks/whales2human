"""How far from a tag does the common-wait exclusion stop?"""

from math import ceil
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wearer  # noqa:E402
import audit  # noqa:E402


def limits(gaps, w, e, r):
    d = r / (1500 - w)
    return np.maximum(0, gaps.min(1) - e - 2 * d), gaps.max(1) + e + d


def independent(gaps, edges, w, e, r):
    def ends(pair):
        a, b = pair[-2:]
        return max(0, min(a, b) - e - 2 * r / (1500 - w)), max(a, b) + e + r / (
            1500 - w
        )

    intervals = [ends(pair) for pair in gaps]
    common = any(all(u <= q <= v for u, v in intervals) for _, q in intervals)
    by_time = [(*ends(row), *row[:2]) for row in edges]
    best = 0
    for _, q, _, _ in by_time:
        active = [(a, b) for lo, hi, a, b in by_time if lo <= q <= hi]
        if len(active) > best:
            best = max(best, audit.exhaustive(active))
    return common, best


def run(folder):
    assigned, free = wearer.extract(folder)
    fixed = assigned[:, 3:]
    primary, alternatives = audit.combinations(folder)
    other = np.concatenate(primary)
    edges = alternatives[0] + alternatives[1]
    assert len(fixed) == len(other) == 96 and len(free) == len(edges) == 104
    assert np.max(np.abs(fixed - other)) < 1e-9
    a, b = fixed.min(1).max(), fixed.max(1).min()
    print("L U in ms", f"{1000 * a:.6f}", f"{1000 * b:.6f}")
    for w, e in [(5, 0.002), (15, 0.004)]:
        transition = max(0, (a - b - 2 * e) * (1500 - w) / 3)
        start = ceil(transition)
        lo, hi = limits(fixed, w, e, transition)
        assert abs(lo.max() - hi.min()) < 1e-10 and lo.max() > 0
        print(
            "speed lag_error boundary_m q_ms",
            w,
            e,
            f"{transition:.6f}",
            f"{1000 * lo.max():.6f}",
        )

        def count(r):
            return wearer.maximum(free, *limits(free[:, 3:], w, e, r))[0]

        change = next(r for r in range(40, start + 1) if count(r) >= 96)
        print("first integer radius allowing 96 rematched", change)
        print("m lower_ms upper_ms common_all96 rematched")
        for r in sorted({40, change - 1, change, start - 1, start, 70, 75}):
            x, y = limits(fixed, w, e, r)
            low, high = x.max(), y.min()
            n = count(r)
            assert (bool(low <= high), n) == independent(other, edges, w, e, r)
            assert (r >= start) == (low <= high)
            print(r, f"{1000 * low:.6f}", f"{1000 * high:.6f}", int(low <= high), n)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
