"""Direct reconstruction of shared-patch forecasts without environmental covariate."""

from collections import defaultdict
from pathlib import Path
import numpy as np


def repeat(r):
    rng = np.random.default_rng([193, r])
    h, _, ua, ub, x, y = [rng.random((48, 120)) for i in range(6)]
    for i in range(48):
        h[i, 0] = int(h[i, 0] < 0.5)
        for t in range(1, 120):
            h[i, t] = h[i, t - 1] if h[i, t] >= 0.1 else 1 - h[i, t - 1]
    p = 0.10 + 0.35 * h
    a = ua < p
    for name in ("full", "scatter60", "apart60", "joint60"):

        def excluded(u):
            if name == "full":
                return set()
            if name == "scatter60":
                return set(np.argpartition(u, 59)[:60])
            k = int(u[0] * 61)
            return set(range(k, k + 60))

        rows = []
        for i in range(48):
            ma = excluded(x[i])
            mb = ma if name == "joint60" else excluded(y[i])
            rows.append(
                [
                    t
                    for t in range(1, 118)
                    if t not in ma and not {t - 1, t, t + 1}.intersection(mb)
                ]
            )
        for strength in (0, 0.20):
            q = p.copy()
            q[:, 1:] += strength * (a[:, :-1] - p[:, :-1])
            b = ub < q
            groups = defaultdict(list)
            errors = []
            for i, ts in enumerate(rows):
                record = []
                for t in ts:
                    context = (b[i, t - 1], b[i, t])
                    event = int(b[i, t + 1])
                    if i < 32:
                        groups[context, a[i, t]].append(event)
                    else:
                        v, w = groups[context, False], groups[context, True]
                        if min(len(v), len(w)) < 5:
                            record.append(0.0)
                            continue
                        k = w if a[i, t] else v
                        basic = (1 + sum(v) + sum(w)) / (2 + len(v) + len(w))
                        extra = (1 + sum(k)) / (2 + len(k))
                        record.append((basic - event) ** 2 - (extra - event) ** 2)
                if record:
                    errors.append(sum(record) / len(record))
            yield (name, strength), sum(errors) / len(errors)


def main():
    simulations = defaultdict(list)
    for r in range(400):
        for key, value in repeat(r):
            simulations[key].append(value)
    lines = Path(__file__).with_name("scores.txt").read_text().splitlines()
    for (name, strength), gains in simulations.items():
        threshold = sorted(simulations[name, 0][:200])[189]
        n = sum(g > threshold for g in gains[200:])
        line = next(
            s
            for s in lines
            if s.startswith("shared " + name + " 0 ")
            and float(s.split()[3]) == strength
        )
        assert (
            int(line.split()[17]) == n
            and abs(float(line.split()[5]) - threshold) < 5.1e-9
        )
        print(name, strength, n)


if __name__ == "__main__":
    main()
