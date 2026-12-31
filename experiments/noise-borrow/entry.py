"""Compare two weights at 0.50 by prior RMS eligibility. See entry-plan.md."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from borrow import NEW, OLD, ar1, fmt, verdict
from common import BLOCK, FIXED, GATE, eligible, paired, select
from direction import H, normalize
from turn import gain


FIRST, BLOCKS = 47679552, 256


def groups(gap, cosine):
    # Require both angles so the only difference in eligibility is the RMS gap.
    pass50 = eligible(gap[:, 1], cosine[:, 1])
    use = pass50 & (cosine[:, 0] < .5)
    return pass50.sum(), use, gap[use, 0] < GATE


def block(first, size=BLOCK, batch=1024):
    old, new, axis, slot = (np.random.default_rng([seed, first, 25])
                            for seed in (5135, 5143, 5214, 5238))
    counts = np.zeros(3, dtype=np.int64)
    parts = []
    for start in range(first, first+size, batch):
        n = min(batch, first+size-start)
        x = ar1(old.standard_normal((n, 4*OLD, 3)), H)
        d = normalize(axis.standard_normal((n, 3)))
        sign = 1-2*slot.integers(2, size=n, dtype=np.int64)
        angles, data = select(x, sign, d)
        counts[0] += angles[1]
        if data is None:
            continue
        # The selector returns the union, which contains every qualifier at 0.50.
        idx, gap, c, _, refs = data
        pass50, use, entrant = groups(gap, c)
        counts[1:] += (pass50, len(entrant))
        if not len(entrant):
            continue
        idx = idx[use]
        y = ar1(new.standard_normal((len(idx), NEW, 3)), H, x[idx, -1])
        # paired checks the shared zero estimate. Score only zero and fixed at 0.50.
        values = paired(y, [ref[use] for ref in refs])[:, [0, 2]]
        parts.append((start+idx, sign[idx], d[idx], gap[use], c[use], entrant, values))
    return counts, parts


def simulate():
    starts = range(FIRST, FIRST+BLOCK*BLOCKS, BLOCK)
    with ProcessPoolExecutor(max_workers=4) as pool:
        counts, batches = zip(*pool.map(block, starts))
    parts = [part for batch in batches for part in batch]
    if not parts:
        raise ValueError("no eligible histories")
    return sum(counts), *(np.concatenate(col) for col in zip(*parts))


def contrasts(new, common):
    return np.stack((new, common, new-common), axis=-1)


def analyze(entrant, loss, draws=24000):
    if entrant.dtype != bool or loss.shape != (len(entrant), 2):
        raise ValueError("need a group flag and two paired losses per ID")
    point = np.empty(2)
    samples = np.empty((2, draws))
    omitted = np.empty((2, len(loss)))
    for j, mask in enumerate((entrant, ~entrant)):
        pair = loss[mask]
        n = len(pair)
        if n < 2:
            raise ValueError("need at least two histories per group")
        total = pair.sum(0)
        point[j] = gain(total/n)
        omitted[j, mask] = gain((total-pair)/(n-1))
        omitted[j, ~mask] = point[j]
        rng = np.random.default_rng([5135, FIRST, 90+j])
        for i in range(draws):
            count = np.bincount(rng.integers(n, size=n, dtype=np.int64), minlength=n)
            samples[j, i] = gain(count @ pair / n)
    return contrasts(*point), contrasts(*samples), contrasts(*omitted)


def decision(bounds):
    # A larger benefit for entrants does not require harm for common histories.
    return verdict(bounds[:, [0, 2]].T)


def summarize(counts, ids, gap, entrant, values):
    loss = (values-H)**2
    point, samples, omitted = analyze(entrant, loss)
    bounds = np.quantile(samples, [1/120, 119/120], axis=0)
    print("IDs", FIRST, FIRST+BLOCK*BLOCKS-1, "h", H, "gate", GATE, "fixed", FIXED)
    print("Angle50_pass50_passBothAngles", *counts)
    print("Excluded_by_angle45_total_excluded", counts[1]-counts[2], BLOCK*BLOCKS-len(ids))
    for name, mask in (("Entrants", entrant), ("Common", ~entrant)):
        pair = loss[mask]
        diff = pair[:, 1]-pair[:, 0]
        print(name, len(pair), "RMSE_zero_fixed", fmt(*np.sqrt(pair.mean(0))))
        print("Gap50_quartiles", fmt(*np.quantile(gap[mask, 1], [.25, .5, .75])))
        print("Zero_wins_ties_losses", (diff > 0).sum(), (diff == 0).sum(), (diff < 0).sum())
        for label, change in (("Best_ID_gain", diff), ("Worst_ID_cost", -diff)):
            if change.max() > 0:
                print(label, ids[mask][change.argmax()], fmt(change.max()))
            else:
                print(label, "absent")
    print("Effect estimate low high omit_min omit_max influential_ID")
    for j, label in enumerate(("Entrant_D", "Common_D", "Entrant_minus_common")):
        left = omitted[:, j]
        print(label, fmt(point[j], *bounds[:, j], left.min(), left.max()),
              ids[np.argmax(abs(left-point[j]))])
    print("Larger_benefit_for_entrants", decision(bounds))


def write_records(path, ids, sign, d, gap, c, entrant, values):
    with path.open("x", encoding="utf-8", newline="\n") as f:
        print("ID sign dx dy dz g45 g50 c45 c50 entrant zero fixed50", file=f)
        for i, key in enumerate(ids):
            row = (*d[i], *gap[i], *c[i])
            print(key, sign[i], *(f"{v:.12f}" for v in row), int(entrant[i]),
                  *(f"{v:.12f}" for v in values[i]), file=f)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--records", type=Path, help="save eligible pairs to a new file")
    args = parser.parse_args()
    if args.records and (args.records.exists() or not args.records.parent.is_dir()):
        parser.error("--records needs a new path in an existing directory")
    counts, ids, sign, d, gap, c, entrant, values = simulate()
    summarize(counts, ids, gap, entrant, values)
    if args.records:
        write_records(args.records, ids, sign, d, gap, c, entrant, values)
