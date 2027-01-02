"""Recreate all five forecasts with #5065's selector and a scaled QR solve."""
import csv
import gzip
import subprocess
import sys
import tempfile
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "depth-order"))
import score as parent  # #5065, not the program under test


def reconstruct(season, inventory, exclude):
    cases = parent.cases(season, inventory, exclude, strict=True)
    with gzip.open(HERE.parent / f"forecast/{season}.csv.gz", "rt") as f:
        rows = {(r["recording"], int(r["whale"]), int(r["minute"])): r
                for r in csv.DictReader(f)}
    by_pair = defaultdict(list)
    for c in cases:
        by_pair[c.file, c.A, c.B].append(c.minute)
    for c in cases:
        def step(i, m):
            now = Decimal(rows[c.file, i, m-1]["depth"])
            before = Decimal(rows[c.file, i, m-2]["depth"])
            return float(now-before)

        m = c.minute
        key = c.file, c.A, c.B
        times = sorted(by_pair[key])
        prev = times[times.index(m)-1]
        b = rows[c.file, c.B, m-1]
        d = step(c.B, m)
        r = float(b["rate"])
        z = float(b["depth"])
        x = [1, c.usual, z, z**2, d, abs(d), r, abs(r), c.a+c.usual,
             abs(c.b-c.a), float(b["range"]), float(rows[c.file, c.A, m-1]["range"]),
             abs(step(c.A, m)), abs(step(c.A, c.first)), abs(step(c.A, prev))]
        yield (*key, m), x, abs(c.y+c.usual-z), c.weight


def main():
    data = parent.inputs()
    assert Path(parent.__file__).resolve().parent.name == "depth-order"
    fit = list(reconstruct(parent.FIT, *data))
    test = list(reconstruct("2017-2018", *data)) + list(reconstruct("2019-2020", *data))
    assert (len(fit), len(test)) == (391, 1096)
    _, x, y, w = zip(*fit)
    keys, z, target, weight = zip(*test)
    root = np.sqrt(w)
    design = np.array(x)[:, :13]*root[:, None]
    scale = np.linalg.norm(design, axis=0)
    q, r = np.linalg.qr(design/scale)
    errors = []
    for n, last in [(8, 7), (12, 11), (13, 12), (13, 13), (13, 14)]:
        beta = np.linalg.solve(r[:n, :n], q[:, :n].T @ (root*y))/scale[:n]
        predictions = np.array(z)[:, [*range(n-1), last]] @ beta
        errors.append(target-np.maximum(predictions, 0))
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "errors.csv"
        subprocess.run([sys.executable, "-I", str(HERE / "score.py"), "--errors", str(path)],
                       check=True, stdout=subprocess.DEVNULL)
        with path.open() as f:
            reader = csv.reader(f)
            next(reader)
            actual = {(file, int(a), int(b), int(m)): list(map(float, rest))
                      for file, a, b, m, *rest in reader}
    assert len(actual) == len(keys) and set(keys) == set(actual)
    observed = np.array([actual[k] for k in keys])
    np.testing.assert_allclose(observed[:, 0], weight, rtol=0, atol=1e-12)
    np.testing.assert_allclose(observed[:, 1:], np.array(errors).T, rtol=0, atol=1e-6)
    print("Matched 1096 keys and weights, 5480 residuals to 1 micrometre.")
    print("QR RMSE", *(f"{v:.5f}" for v in np.sqrt(np.average(np.square(errors),
                                                             axis=1, weights=weight))))


if __name__ == "__main__":
    main()
