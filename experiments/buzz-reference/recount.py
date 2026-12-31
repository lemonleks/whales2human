"""Independent check of P03 and P04 by exact ranging and time perturbations."""
import csv
from pathlib import Path

import numpy as np


def locate(r, delay):
    # Relative to the reference, x = a + b * distance to reference.
    delta = r[1:] - r[0]
    a = np.linalg.solve(delta, (np.sum(delta**2, axis=1) - delay**2) / 2)
    b = np.linalg.solve(delta, -delay)
    roots = np.roots([b @ b - 1, 2 * a @ b, a @ a])
    points = [r[0] + a + b * d.real for d in roots if np.isreal(d) and d > 0]
    point, = [p for p in points if 10 <= p[2] <= 450]
    return point


with (Path(__file__).resolve().parents[1] / "s09-buzz-rejected-pairs.tsv").open() as f:
    for row in csv.DictReader(f, delimiter="\t"):
        if row["pair_id"] not in ("P03", "P04"):
            continue
        for ref in "abcd":
            order = ref + "abcd".replace(ref, "")
            r = np.array([row[f"b_buoy_{i}_xyz"].split(",") for i in order], float)
            t = np.array([row[f"b_t_{i}"] for i in order], float)
            c = float(row["c_med"])
            delay = c * (t[1:] - t[0])
            assert abs(locate(r, delay)[2] - float(row["b_z"])) < .1
            shifts = np.array([(locate(r, delay+h) - locate(r, delay-h)) / .002
                               for h in np.eye(3) * c * 1e-6])
            xy = np.linalg.norm(shifts[:, :2])
            z = np.linalg.norm(shifts[:, 2])
            assert (xy <= 50 and z <= 60) == (ref != "a")
            print(row["pair_id"], ref, round(xy, 2), round(z, 2))
