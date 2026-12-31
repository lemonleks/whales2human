"""Recompute T-1444 precision decisions at fixed positions."""
import csv
import hashlib
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parent.parent
FILES = {
    "candidates": "599534af35fa7531310e1cf401f6b631c07d4a674eaee52bef06c2ab7b4d0d2f",
    "rejected-pairs": "b552a84d4d0314b7a7814df02e61a6a35e6009012dfb55e07b9c1618a3cd8d7d",
}


def load(name):
    path = ROOT / f"s09-buzz-{name}.tsv"
    if hashlib.sha256(path.read_bytes()).hexdigest() != FILES[name]:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def gradients(row, prefix, c):
    # Adapted from @meowfield's s09_buzz_approach.py, solve_tdoa.
    receivers = np.array([row[f"{prefix}buoy_{i}_xyz"].split(",")
                          for i in "abcd"], float)
    times = np.array([row[f"{prefix}t_{i}"] for i in "abcd"], float)
    center = receivers.mean(axis=0)
    x, y, _ = center
    bounds = ([x-4000, y-4000, 2], [x+4000, y+4000, 500])

    def residual(p):
        d = np.linalg.norm(p - receivers, axis=1)
        return d[1:] - d[0] - c * (times[1:] - times[0])

    starts = [(0, 0), (550, 550), (-550, 550), (550, -550), (-550, -550)]
    fits = [least_squares(residual, center + [dx, dy, 150], bounds=bounds,
                          ftol=1e-11, xtol=1e-11, gtol=1e-11)
            for dx, dy in starts]
    best = min(fits, key=lambda s: s.cost)
    if not best.success:
        raise ValueError(best.message)
    u = best.x - receivers
    return u / np.linalg.norm(u, axis=1)[:, None]


def passes(xy, z):
    return xy <= 50 and z <= 60


def precision(matrix):
    return np.array([np.linalg.norm(matrix[:2]), np.linalg.norm(matrix[2])])


def compare(u, c):
    # Fit a common range offset with four independent receiver errors.
    full = np.linalg.pinv(np.column_stack([u, np.ones(4)]))[:3]
    common = precision(full) * c * .001 / np.sqrt(2)
    independent = []
    for i in range(4):
        differences = np.delete(np.eye(4) - np.eye(4)[i], i, axis=0)
        inverse = np.linalg.inv(differences @ u) * c * .001
        independent.append(precision(inverse))
        shared = precision(inverse @ differences) / np.sqrt(2)
        np.testing.assert_allclose(shared, common, rtol=1e-6, atol=0)
    return np.array(independent), common


def main():
    synthetic = np.vstack([np.eye(3), [0, 0, -1]])
    for c, mixed in [(1500, False), (33000, True)]:
        values, _ = compare(synthetic, c)
        assert (len({passes(*v) for v in values}) > 1) == mixed

    callers, pairs = map(load, FILES)
    scores = {}
    print("date id ABCD shared | horizontal A-D | vertical A-D | shared H Z (m)")
    for row in callers + pairs:
        key = row.get("pair_id", row["buzz_id"])
        prefix = "b_" if "pair_id" in row else ""
        c = float(row["c_med"])
        try:
            values, common = compare(gradients(row, prefix, c), c)
            decisions = "".join(str(int(passes(*v))) for v in values)
            original = passes(float(row[prefix+"sig_xy"]), float(row[prefix+"sig_z"]))
            if int(decisions[0]) != original:
                raise ValueError("A replay mismatch")
        except (ValueError, np.linalg.LinAlgError) as error:
            print(row["date"], key, "abstain", error)
            continue
        scores[key] = decisions
        print(row["date"], key, decisions, int(passes(*common)),
              *(" ".join(f"{n:.2f}" for n in group)
                for group in (*values.T, common)), sep=" | ")
    for row in pairs:
        a, b = row["buzz_id"], row["pair_id"]
        if a in scores and b in scores:
            both = "".join(str(int(x == y == "1")) for x, y in zip(scores[a], scores[b]))
            print(row["date"], a, b, both)


if __name__ == "__main__":
    main()
