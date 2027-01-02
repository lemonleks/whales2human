"""Recount the blocked forecasts and identification limits from pinned XDR columns."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import xdr


def display(*values):
    return " ".join(f"{float(v):.12f}" for v in values)


def select(pairs, first=0, last=0):
    """Choose one unordered pair per block using the order in the plan."""
    chosen = {}
    seen = set()
    for i, tags in enumerate(xdr.BLOCKS):
        a, b = list(combinations(tags, 2))[{0: first, 5: last}.get(i, 0)]
        for source, target in [(a, b), (b, a)]:
            k = i, source, target
            chosen[k] = pairs[k]
            for r in chosen[k]:
                assert (target, r.utc) not in seen
                seen.add((target, r.utc))
    return chosen


def forecast(name, panel, threshold=10, year=False, detail=False):
    """Pool training rows. Score observed patterns with exact probabilities."""
    cells = {key: Counter((r.cell, r.x, r.late, int(r.change <= -threshold))
                          for r in rows) for key, rows in panel.items()}
    blocks = defaultdict(list)
    totals = Counter()
    for (i, a, b), test in cells.items():
        if not test:
            raise ValueError(f"Empty direction {a} to {b}")
        size, hits = Counter(), Counter()
        for (j, c, _), other in cells.items():
            same_fold = a[2:4] == c[2:4] if year else i == j
            if same_fold:
                continue
            for (s, x, late, y), n in other.items():
                for model, bit in enumerate((0, x, late)):
                    size[s, model, bit] += n
                    hits[s, model, bit] += n*y
        loss, counts = [0, 0, 0], Counter()
        for (s, x, late, y), n in test.items():
            counts.update(rows=n, X=n*x, L=n*late, Y=n*y)
            for model, bit in enumerate((0, x, late)):
                key = s, model, bit
                if model and size[key] < 5:
                    counts[model] += n
                    key = s, 0, 0
                prob = F(1 + hits[key], 2 + size[key])
                loss[model] += n * (prob - y)**2
        totals.update(counts)
        blocks[i].append(([v / test.total() for v in loss], counts))

    def report(label, counts, losses):
        u, v, w = losses
        print(label, *(counts[k] for k in ("rows", "X", "L", "Y", 1, 2)),
              display(u, v, w, u-v, u-w, w-v))

    scores = []
    for i, directions in blocks.items():
        assert len(directions) == 2
        (left, n), (right, m) = directions
        losses = [(a+b)/2 for a, b in zip(left, right, strict=True)]
        scores.append(losses)
        if detail:
            report("block-" + str(i), n + m, losses)
    full = [mean(values) for values in zip(*scores)]
    report(name, totals, full)
    wins = sum(u > v for u, v, w in scores)
    print(" X-positive-blocks", wins, "of", len(scores))
    u, v, w = full
    return u > v and w > v, wins


def deletion(panel, prefix):
    passed = True
    for omit in sorted({k[0] for k in panel}):
        reduced = {k: rows for k, rows in panel.items() if k[0] != omit}
        passed &= forecast(prefix + str(omit), reduced)[0]
    return passed


def causal(panel):
    """Keep weights fixed within direction, including for supported observations."""
    weights = Counter()
    supported = []
    n_cells = n_rows = 0
    for direction, rows in panel.items():
        w = F(1, len(panel)*len(rows))
        cells = defaultdict(Counter)
        for r in rows:
            y = int(r.change <= -10)
            weights[r.x, r.late, y] += w
            cells[r.pre][r.x, y] += 1
        n_cells += len(cells)
        for table in cells.values():
            a, b = table[0, 1], table[1, 1]
            n, m = a + table[0, 0], b + table[1, 0]
            if n and m:
                supported.append((w, a, b, n, m))
                n_rows += n+m
    assert sum(weights.values()) == 1
    # In the lower world all unobserved untreated responses are one and
    # treated responses zero. Reverse the missing responses in the upper world.
    worlds = []
    for high in (0, 1):
        observed = Counter()
        effect = 0
        for (x, late, y), p in weights.items():
            y0, y1 = (1-high, y) if x else (y, high)
            observed[x, late, (y0, y1)[x]] += p
            effect += p * (y1-y0)
        assert observed == weights
        worlds.append(effect)
    assert worlds[1] - worlds[0] == 1
    print("full lower upper", display(*worlds))
    mass = sum(w*(n+m) for w, a, b, n, m in supported)
    print("support cells", len(supported), "of", n_cells, "rows", n_rows,
          "retained excluded", display(mass, 1-mass))

    def band(delta):
        lo = hi = 0
        for w, a, b, n, m in supported:
            p0, p1 = F(a, n), F(b, m)
            # n untreated rows need a Y(1) mean and m treated rows a Y(0) mean.
            lo += w*(b-a + n*max(0, p1-delta) - m*min(1, p0+delta))
            hi += w*(b-a + n*min(1, p1+delta) - m*max(0, p0-delta))
        return lo / mass, hi / mass

    bands = [band(F(k, 100)) for k in range(101)]
    assert bands[0][0] == bands[0][1] and bands[-1][1] - bands[-1][0] == 1
    assert all(c <= a <= b <= d for (a, b), (c, d) in zip(bands, bands[1:]))
    first = next(k for k, (a, b) in enumerate(bands) if a <= 0 <= b)
    print("first delta with zero", f"{first/100:.2f}")
    for k in sorted({0, 5, 10, 100, first, max(0, first-1)}):
        print("delta", f"{k/100:.2f}", display(*bands[k]))


def main(folder):
    pairs = xdr.sample(folder)
    xdr.inventory(pairs)
    panel = select(pairs)
    print("name rows X L Y fallback-X fallback-L base X-loss L-loss X-gain L-gain X-minus-L")
    positive, wins = forecast("main", panel, detail=True)
    robust = deletion(panel, "omit-")
    print("decision", "PASS" if positive and wins >= 5 and robust else "FAIL")
    for first, last in product(range(3), repeat=2):
        if first or last:
            forecast(f"choice-{first}-{last}", select(pairs, first, last))
    for threshold in (5, 20):
        forecast(f"threshold-{threshold}", panel, threshold)
    forecast("hold-year", panel, year=True)
    for k in range(4):
        forecast(f"phase-{k}", {key: [r for r in rows if r.utc // xdr.MINUTE % 4 == k]
                                 for key, rows in panel.items()})
    repaired = {"sw19_244a", "sw19_255b"}
    clean = {k: rows for k, rows in panel.items() if not repaired.intersection(k[1:])}
    assert len(clean) == 10
    forecast("no-repairs", clean)
    deletion(clean, "no-repairs-omit-")
    print("written")
    causal(panel)
    print("prior")
    causal(select(xdr.sample(folder, prior_only=True)))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
