"""Two separate decisions fixed before scoring. MIT."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from groups import differences, estimate
from detector import READERS


def outcomes(records, sample):
    null = records["null", "mean"]
    repaired = records["null", "median"]
    positive = records["positive", "median"]
    scale = lambda flags: int(differences(flags).sum())
    n = null.truth.size//2
    assert n == positive.truth.size//2
    # Compare integer counts to avoid rounding decisions on a boundary.
    quiet = all(100*int(arm.sum()) <= n
                for world in ("empty", "reverse") for name in READERS
                for arm in records[world, name].hit.transpose(2, 0, 1))
    artifact = {
        "paired_planting": np.array_equal(null.truth[:, :, 0], null.truth[:, :, 1]),
        "detected_gap": 100*scale(null.hit) >= 15*n,
        "positive_lower": estimate(null.hit, sample).lower > 0,
        "exact_gap": 10*scale(null.exact) >= n,
        "no_echo_gap": 10*scale(records["direct", "mean"].hit) >= n,
        "constant_threshold": scale(records["null", "fixed"].hit) == 0,
        "beyond_history": scale(records["late", "mean"].hit) == 0,
        "false_alarms": quiet,
    }
    recall = positive.exact.sum(axis=(0, 1))
    plants = positive.truth.sum(axis=(0, 1))
    repair = {
        "null_residual": 100*abs(scale(repaired.hit)) <= 3*n,
        "planted_error": 20*abs(scale(positive.hit)-scale(positive.truth)) <= n,
        "positive_lower": estimate(positive.hit, sample).lower > 0,
        "exact_recall": np.all((plants > 0) & (10*recall >= 9*plants)),
        "false_alarms": quiet,
    }
    return {"artifact": artifact, "repair": repair}
