"""Leave each catalogue out of the corrected T-5076 summary."""
import hashlib
import json
from collections import defaultdict
from math import atanh, isclose, tanh
from pathlib import Path
from statistics import mean


def pool(rows):
    def weighted(weights):
        return sum(w * row["z"] for w, row in zip(weights, rows)) / sum(weights)

    variances = [row["var_z_boot"] for row in rows]
    weights = [1 / max(v, 1e-12) for v in variances]
    center = weighted(weights)
    q = sum(w * (row["z"] - center)**2 for w, row in zip(weights, rows))
    c = sum(weights) - sum(w*w for w in weights) / sum(weights)
    tau2 = max(0, (q - len(rows) + 1) / c)
    return tanh(weighted([1 / max(v + tau2, 1e-12) for v in variances]))


def score(data, mode):
    groups = defaultdict(dict)
    for name, cohort in data["cohorts_12"].items():
        groups[name.split("_")[0]][name] = cohort[mode]
    full = pool([row for group in groups.values() for row in group.values()])
    assert isclose(full, data["meta_12"][mode + "_re"]["r_re"], rel_tol=0, abs_tol=1e-12)
    print(mode, "full", round(full, 6), "rows",
          sum(row["n_kept"] for g in groups.values() for row in g.values()))
    losses, misses = [], []
    for key, test in groups.items():
        train = [g.values() for label, g in groups.items() if label != key]
        rows = [row for group in train for row in group]
        predictions = (pool(rows), tanh(mean(row["z"] for row in rows)),
                       tanh(mean(mean(row["z"] for row in g) for g in train)))
        # Rebuild the catalogue prediction from r and per-cohort weights.
        check = sum(atanh(row["r"]) / (3 * len(g)) for g in train for row in g)
        assert abs(tanh(check) - predictions[2]) < 1e-12
        errors = []
        for pred in predictions:
            errors.append(mean(abs(pred - row["r"]) for row in test.values()))
        losses.append(errors)
        misses.extend([[(abs(pred - row["r"]), name) for pred in predictions]
                       for name, row in test.items()])
        print(key, len(test), *(f"{v:.5f}" for v in (*predictions, *errors)))
    gains = [a - b for a, _, b in losses]
    drops = [mean(gains[:i] + gains[i+1:]) for i in range(len(gains))]
    print("means", *(round(mean(col), 6) for col in zip(*losses)))
    print("wins", sum(x > 0 for x in gains), "drop range", min(drops), max(drops))
    print("largest misses", *(max(col) for col in zip(*misses)))


source = Path(__file__).resolve().parents[1] / "first-gap-duration-predictability/results.json"
raw = source.read_bytes()
if hashlib.sha256(raw).hexdigest() != "dba4fae72061fe86d134c2f56e64eb99ab13c255f45d149c8455c51782d97012":
    raise ValueError("Unexpected T-5076 results")
for mode in ("primary", "uncond"):
    score(json.loads(raw)["corrected_t3340"], mode)
