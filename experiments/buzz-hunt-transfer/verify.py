"""Solve for hunt means using only complement equations, without overall means."""
from pathlib import Path
import numpy as np

root = Path(__file__).resolve().parents[1]
for folder in ("buzz-distance", "buzz-hunt-control"):
    print(folder)
    means = {}
    for line in (root / folder / "output.txt").read_text().splitlines():
        if line.startswith("sw") and " -> " in line:
            a, _, b = line.split()[:3]
            key = a, b.rstrip(":")
        if line.startswith("  B hunt:"):
            rows = [token.split(":") for token in line.split() if token[0].isdigit()]
            n, omit = np.array(rows, float).T[1:]
            matrix = np.tile(n, (len(n), 1))
            np.fill_diagonal(matrix, 0)
            means[key] = n, np.linalg.solve(matrix, matrix.sum(axis=1)*omit)
    assert len(means) == 8
    estimates = {}
    for day in ("sw03", "sw18"):
        estimates[day] = np.mean([np.average(h, weights=n) for (a, b), (n, h)
                                  in means.items() if a.startswith(day) and b.endswith("a")])
    for (a, b), (n, h) in means.items():
        x = estimates["sw18" if a.startswith("sw03") else "sw03"]
        # For positive x, savings rise linearly from -x to x on [0,x].
        gain = 2*np.clip(h, 0, x)-x
        print(a, b, f"{gain.mean():+.5f} {np.average(gain, weights=n):+.5f}")
