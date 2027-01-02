"""How many other placements of nine flags on 114 could also win?"""
from itertools import combinations
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


def main(*paths):
    groups, edges, data = score.inputs(*paths)
    rows = groups["114"]
    flags, valid, first, weights, gain, j = score.panel(rows, edges["114"], data, True)
    weighted = gain*weights
    active = flags[:, 3]
    assert valid.sum() == 18 and active.sum() == 9
    effects = weighted[:, valid]
    actual = effects @ active[valid].astype(float)
    assert abs(actual.min()-.000271392) < 1e-9
    assert abs(actual[j]-.003200705) < 1e-9
    design = np.zeros((48620, 18), dtype=np.int8)
    for i, mask in enumerate(combinations(range(18), 9)):
        design[i, list(mask)] = 1
    assert i+1 == len(design)
    # Identical vectors have the same contribution to the minimum.
    candidates = np.unique(effects, axis=0)
    extreme = np.concatenate([(block @ candidates.T).min(axis=1)
                              for block in np.array_split(design, 100)])
    nominal = design @ effects[j]
    bursts = first[j].cumsum()[valid]
    same = np.ones(len(design), bool)
    for burst in set(bursts):
        part = bursts == burst
        same &= design[:, part].sum(axis=1) == active[valid][part].sum()
    print("actual nominal worst", score.fmt([actual[j], actual.min()]))
    print("masks n win_all nominal_at_least worst_at_least both_at_least")
    for name, select in [("all", np.ones_like(same)), ("burst", same)]:
        nominal_ok = nominal[select] >= actual[j]-1e-12
        worst_ok = extreme[select] >= actual.min()-1e-12
        print(name, select.sum(), (extreme[select] > 1e-12).sum(),
              nominal_ok.sum(), worst_ok.sum(), (nominal_ok & worst_ok).sum())
    # Omit whole groups at each clock, keeping triggers and burst boundaries fixed.
    worst = []
    for k, starts in enumerate(first):
        ids = starts.cumsum()
        for b in set(ids):
            keep = ids != b
            value = (weighted[k, keep] @ active[keep])/weights[k, keep].sum()
            worst.append((value, tuple(r.key[0] for r, remove in zip(rows, ~keep) if remove)))
    low, lines = min(worst)
    print("minimum after one omission", f"{low:.9f}", *lines)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
