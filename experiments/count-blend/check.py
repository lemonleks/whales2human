"""Independent integer-tick replay and pairwise optimization of the primary fits."""
import runpy
from collections import defaultdict
from pathlib import Path

import numpy as np

# Reuse #5064's second implementation, including its file and score checks.
stream = runpy.run_path(str(Path(__file__).resolve().parents[1] / "unfinished-count/check.py"))
donors = stream["donors"]
days = sorted(donors)
events = defaultdict(list)
for (tag, _), records in stream["timeline"].items():
    events[tag[:3]].extend(stream["returns"](records))


def predictions(test, training):
    assert test not in training
    gaps = defaultdict(list)
    for d in training:
        for label, intervals in donors[d]:
            for k, value in enumerate(intervals + [31 * stream["U"]], 1):
                gaps[k].append((label, value))
    out = []
    for y, p, cue in events[test]:
        if cue is None:
            out.append([p]*6)
            continue
        k, wait = cue
        hit = float(y == stream["category"](k))

        def prob(position, age):
            answers = [label == y for label, length in gaps[position] if length >= age]
            return sum(answers)/len(answers) if answers else hit

        out.append([p, y == 5, prob(1, 0), hit, prob(k, 0), prob(k, wait)])
    return np.array(out)


def solve(blocks, size):
    # Move mass from the least useful active column to the best, bisecting
    # the derivative on the feasible segment. No SciPy optimizer.
    X = np.vstack(blocks)[:, :size]
    m = np.concatenate([np.full(len(b), 1/len(b)/len(blocks)) for b in blocks])
    w = np.zeros(size)
    w[0] = 1
    floor = .01*w
    for _ in range(10000):
        p = X @ w
        g = (m/p) @ X
        i = np.argmin(np.where(w > floor + 1e-14, g, np.inf))
        j = np.argmax(g)
        if g[j] - g[i] < 1e-10:
            return w, m @ np.log2(p), (max(g) - g @ w) / np.log(2)
        direction = X[:, j] - X[:, i]
        lo, hi = 0., w[i] - floor[i]
        for _ in range(50):
            mid = (lo + hi)/2
            if m @ (direction / (p + mid*direction)) > 0:
                lo = mid
            else:
                hi = mid
        w[i] -= hi
        w[j] += hi
    raise ArithmeticError("Pair transfers did not converge")


tests, gains = [], []
for hold in days:
    pool = set(days) - {hold}
    inner = [predictions(d, pool - {d}) for d in sorted(pool)]
    test = predictions(hold, pool)
    tests.append(test)
    simple = test[:, :3] @ solve(inner, 3)[0]
    full = test @ solve(inner, 6)[0]
    gains.append(np.log2(full/simple).mean())
    print(hold, len(test), f"{gains[-1]:+.8f}")
_, a, _ = solve(tests, 3)
_, b, gap = solve(tests, 6)
print(f"Mean {np.mean(gains):+.8f}, hindsight {b-a:.8f}, upper {b-a+gap:.8f}")
assert abs(np.mean(gains) + .00410257) < 1e-6
assert abs(b-a - .00316759) < 1e-7 and b-a+gap < .003169

# Post hoc. Check the largest section contribution by explicitly applying
# each cyclic shift. On this date only the count-alone column has extra weight.
training = set(days) - {"078"}
parts = [predictions(d, training - {d}) for d in sorted(training)]
weights = solve(parts, 6)[0]
assert max(abs(weights[[2, 3, 5]])) < 1e-9
marks = stream["timeline"]["078a", "sw078a001_3209"]
starts = sorted((t, i) for t, kind, i, _ in marks if kind == 0)
by_cell = defaultdict(list)
for (_, prev), (t, q) in zip(starts, starts[1:]):
    prior = [(s, k) for s, kind, j, k in marks if kind == 1 and j == prev and s < t]
    left, h = max(prior)
    others = [(s, j, k) for s, kind, j, k in marks if kind == 2 and left < s < t]
    if not others or t-left > 30*stream["U"]:
        continue
    u, a, k = max(others)
    history = [stream["category"](max(n for s, kind, j, n in marks
                                      if kind == 1 and j == i and s < t))
               for start, i in starts if t-60*stream["U"] <= start < t]
    y = stream["final"][q]
    own = ((history[-1] == y) + (history.count(y)+1)/(len(history)+6))/2
    by_cell[stream["category"](h), t-u <= u-left].append((q, y, own, k))

total = 0
for cell in by_cell.values():
    for i, (q, y, own, _) in enumerate(cell):
        logs = []
        for offset in range(len(cell)):
            k = cell[(i+offset) % len(cell)][3]
            labels = [c for d in training for c, gaps in donors[d] if len(gaps) >= k-1]
            prob = labels.count(y)/len(labels) if labels else stream["category"](k) == y
            logs.append(np.log2(weights[0]*own + weights[1]*(y == 5) + weights[4]*prob))
        delta = logs[0]-np.mean(logs)
        total += delta
        if q == 1392:
            print(f"1392 vs rotation {delta:.7f} in cell of {len(cell)}")
            assert abs(delta - .93444) < 1e-5
section = total/(len(events["078"])*len(days))
print(f"sw078a001_3209 contribution {section:.8f}")
assert abs(section - .00161037) < 1e-7
