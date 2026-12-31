"""Independent count allocation for the artificial census in joint-plan.md.

With --json, each row covers k <= 50 through k <= 100, then k = 50.
Each entry gives RD min/max and consistency-only effect min/max as fractions.
"""

import json
import sys
from fractions import Fraction as F
from itertools import product


if not __debug__:
    raise RuntimeError("Run without -O")

LIMIT = 8
MARGIN = F(1, 20)


def allocations(p, q, unread):
    """Map (true plus count, reported dives on each side) to least order cost."""
    counts = {}
    # Move some of the original +1, +0, -1, -0 cells to the opposite order.
    ranges = [range(min(LIMIT, size) + 1) for size in (p, 40 - p, q, 40 - q)]
    for x, y, z, w in product(*ranges):
        cost = x + y + z + w
        if cost > LIMIT:
            continue
        # Assign unread dives and non-dives to + independently, at no cost.
        for i, j in product(range(unread + 1), range(21 - unread)):
            n = 40 - x - y + z + w + i + j
            a = p - x + z + i
            b = q - z + x + unread - i
            key = n, a, b
            counts[key] = min(cost, counts.get(key, LIMIT + 1))
    return counts


def lower(n, a, b, edits):
    """Remove dives on + or add them on -. The smaller arm pays more per edit."""
    m = 100 - n
    edits = min(edits, a + m - b)
    removed = min(a, edits) if n <= m else max(0, edits - (m - b))
    a -= removed
    b += edits - removed
    # Each such edit also lowers the consistency endpoint by exactly 1/100.
    return F(a, n) - F(b, m), F(a - n - b, 100)


def envelope(records):
    lo, hi, left, right = zip(*records)
    return min(lo), max(hi), min(left), max(right)


def context(counts, mode, budget):
    by_n = {}
    for (n, a, b), cost in counts.items():
        if cost > budget or (mode == "dive" and cost):
            continue
        # The origin no longer matters. Even a moved order may have a bad dive.
        edits = 0 if mode == "order" else budget - cost
        lo, left = lower(n, a, b, edits)
        neg_hi, neg_right = lower(100 - n, b, a, edits)
        by_n.setdefault(n, []).append((lo, -neg_hi, left, -neg_right))
    return {n: envelope(values) for n, values in by_n.items()}


def combine(low, high, budget, loose):
    """Fix k and the budget split before averaging the two independent extrema."""
    splits = [(budget, budget)] if loose else [(i, budget - i) for i in range(budget + 1)]
    by_k = {}
    for i, j in splits:
        for k, l_bounds in low[i].items():
            if 100 - k in high[j]:
                h_bounds = high[j][100 - k]
                avg = tuple((x + y) / 2 for x, y in zip(l_bounds, h_bounds))
                assert avg[2] <= 0 <= avg[3]
                by_k.setdefault(k, []).append(avg)
    return {k: envelope(values) for k, values in by_k.items()}


def calculate():
    out = {}
    for unread, half in ((2, 1), (18, 9)):
        # A zero-cost pair of tables with identical risks proves feasibility.
        assert allocations(11, 11, unread)[50, 11 + half, 11 + half] == 0
    for mode in ("both", "order", "dive", "loose"):
        out[mode] = []
        grids = []
        for p, q in ((14, 8), (8, 14)):
            for unread in (2, 18):
                counts = allocations(p, q, unread)
                grids.append([context(counts, mode, b) for b in range(LIMIT + 1)])
        for budget in range(LIMIT + 1):
            direct = combine(*grids[:2], budget, mode == "loose")
            mirror = combine(*grids[2:], budget, mode == "loose")
            # Reflection at every k also checks k <= c against k >= 100 - c.
            assert mirror == {100 - k: (-hi, -lo, -r, -l)
                              for k, (lo, hi, l, r) in direct.items()}
            if budget == 0:
                assert direct[50][:2] == (F(8, 100), F(16, 100))
                assert direct[52][0] == F(29, 624)
            row = [envelope(v for k, v in direct.items() if k <= c)
                   for c in range(50, 101)]
            out[mode].append(row + [direct[50]])
    return out


def main():
    results = calculate()
    if sys.argv[1:] == ["--json"]:
        print(json.dumps(results, default=str, sort_keys=True, separators=(",", ":")))
        return
    print("B   largest safe c    pooled lower RD    fixed k=50 lower RD")
    for b, row in enumerate(results["both"]):
        safe = [c for c, bounds in enumerate(row[:-1], 50) if bounds[0] > MARGIN]
        print(f"{b}   {str(max(safe, default='none')):>14}    "
              f"{str(row[-2][0]):>15}    {str(row[-1][0]):>19}")
    print("Checked all four error rules, sign reflection and zero controls.")


if __name__ == "__main__":
    main()
