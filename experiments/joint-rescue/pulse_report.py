"""Count paired trials from private synthetic score arrays, no waveform input."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pulse_recount as audit

CELLS = [p + a + str(k) for p in "NV" for a in "FD" for k in range(4)]
RULES = "BHR"
N = {"dev": 1000, "check": 2000}


def freeze(root):
    cal = audit.read_scores(root / "cal.npz", (2, 2, 2000, 4, 4))
    cuts = np.sort(cal, axis=2)[:, :, -6].max((0, 1, 2))
    assert cuts.tolist() == audit.calibrate(cal)
    votes = cal > cuts
    union = votes[..., :1] | votes[..., 1:]
    assert votes.sum(2).max() <= 5 and union.sum(2).max() <= 10
    print("cal sha256", sha256(cal.tobytes()).hexdigest())
    print("cuts E U P J", *cuts)
    print("cal cell E U P J B H R per 2000")
    for cell, counts in zip(CELLS, np.concatenate([votes, union], -1).sum(2).reshape(16, 7)):
        print(cell, *counts)
    assert cal[..., 1].max() <= 18
    print("cal U at ceiling", totals(cal[..., 1] == 18), "of 32000")
    print("pooled B H R per 32000", *union.sum((0, 1, 2, 3)))
    path = root / "frozen.npy"
    if not path.exists():
        with path.open("xb") as f:
            np.save(f, cuts, allow_pickle=False)
    np.testing.assert_array_equal(cuts, np.load(path, allow_pickle=False))
    return cuts


def totals(a):
    return int(a.sum())


def pair(a, b):
    return [totals(a & ~b), totals(b & ~a)]


def groups(a):
    # Arrays are panel, arm, index, offset.
    return a[:, :, ::2], a[:, :, 1::2]


def cells(a):
    return a.sum(2).reshape(16)


def grouped_ci(channels):
    # Paired whole-index draws, stratified by panel and parity.
    rng = np.random.default_rng(909)
    n = channels[0].shape[2]
    grouped = np.stack([a.sum((1, 3)) for a in channels], axis=-1)
    draws = np.zeros((2000, len(channels)), dtype=np.int64)
    for p in range(2):
        for parity in range(2):
            rows = grouped[p, parity::2]
            for i in range(0, 2000, 50):
                pick = rng.integers(len(rows), size=(50, n//2))
                draws[i:i+50] += rows[pick].sum(1)
    return draws.T


def interval(label, value):
    assert np.isfinite(value).all()
    print(label, *np.percentile(value, [2.5, 97.5]))


def equal_cost(scores, cuts, j, k):
    def attainable(m):
        bg = scores[:, :, :, 0]
        values = bg[..., m][(bg[..., 0] <= cuts[0]) & (bg[..., m] > cuts[m])]
        n = len(values) + totals(bg[..., 0] > cuts[0])
        x, freq = np.unique(values, return_counts=True)
        return dict(zip(np.r_[n, n-freq.cumsum()].tolist(), np.r_[cuts[m], x].tolist()))

    left, right = attainable(j), attainable(k)
    cost = max(left.keys() & right.keys())
    hits = []
    for m, cutoff in [(j, left[cost]), (k, right[cost])]:
        z = (scores[..., 0] > cuts[0]) | (scores[..., m] > cutoff)
        assert totals(z[:, :, :, 0]) == cost
        hits.append(z[:, :, ::2, 1])
    print("matched thresholds", RULES[j-1], left[cost], RULES[k-1], right[cost])
    return [cost, *map(totals, hits), *pair(*hits)]


def report(root, split, cuts, baseline):
    n = N[split]
    path = root / (split + ".npz")
    scores = audit.read_scores(path, (2, 2, n, 2, 4, 4))
    with np.load(path, allow_pickle=False) as data:
        silent, exclude, alt = data["silent"], data["exclude"], data["alt"]
    assert silent.shape == (2, 500, 4, 4) and exclude.shape == (2, 500)
    assert np.isfinite(silent).all() and alt.shape == (2, 2, n)
    assert np.array_equal(alt[:, 0], alt[:, 1])
    np.testing.assert_array_equal(alt[:, 0, :500], exclude)
    print(split, "sha256", sha256(scores.tobytes()).hexdigest())
    print("silent sha256", sha256(silent.tobytes()).hexdigest())
    print("primary replacement N V per panel", *alt[:, 0].sum(1), "of", n)
    print("silent exclusions N V", *exclude.sum(1), "of 500")
    print("coverage", 32*n, "of", 32*n, "refusals 0")
    print("denominators per cell weak strong bg weak-bg", n//2, n//2, n, n//2)
    print("E second both OR in each of weak | strong | bg | weak-bg")
    assert scores[..., 1].max() <= 18
    tied = scores[..., 1] == 18
    print("U at ceiling weak strong bg", *[totals(x) for x in (*groups(tied[:, :, :, 1]), tied[:, :, :, 0])])
    results = dict(cuts=cuts.tolist(), totals={}, paired={}, equal={})
    decisions = {}
    gates = {}
    for j, rule in enumerate("B" if baseline else RULES, 1):
        first, second = scores[..., 0] > cuts[0], scores[..., j] > cuts[j]
        counts = []
        for v in (first, second, first & second, first | second):
            bg, target = v[:, :, :, 0], v[:, :, :, 1]
            parts = (*groups(target), bg, groups(bg)[0])
            counts.append(np.stack(list(map(cells, parts)), axis=1))
        table = np.stack(counts, axis=-1)
        assert np.array_equal(table[..., 0]+table[..., 1]-table[..., 2], table[..., 3])
        for cell, line in zip(CELLS, table):
            print(rule, cell, *line.ravel())
        print(rule, "all", *table.sum(0).ravel())
        decisions[rule] = parts
        results["totals"][rule] = list(map(totals, parts))
        print(rule, "weak misses", 8*n-totals(parts[0]), "of", 8*n)
        print(rule, "worst weak hits", min(cells(parts[0])), "cells",
              *np.array(CELLS)[cells(parts[0]) == min(cells(parts[0]))])
        safe = []
        for p, tag in enumerate("NV"):
            b = silent[p, ~exclude[p]]
            fired = ((b[..., 0] > cuts[0]) | (b[..., j] > cuts[j])).sum(0)
            assert len(b)
            print(rule, "Silent", tag, *fired, "of", len(b))
            safe.append(100*max(fired) <= len(b))
        gates[rule] = bool(100*totals(bg) <= 16*n and 100*max(cells(bg)) <= n
                           and 100*max(cells(parts[3])) <= n//2 and all(safe))
        print(rule, "alarm gates", gates[rule])
    # Retain both parities even when the outcome is defined for just one.
    def channels(rule):
        _, _, bg, _ = decisions[rule]
        target = (scores[..., 0] > cuts[0]) | (scores[..., RULES.index(rule)+1] > cuts[RULES.index(rule)+1])
        target = target[:, :, :, 1]
        even = (np.arange(n) % 2 == 0)[None, None, :, None]
        return [target & even, target & ~even, bg]

    draws = grouped_ci(channels("B") if baseline else channels("B")+channels("H")+channels("R"))
    for j, rule in enumerate("B" if baseline else RULES):
        for m, (part, size) in enumerate(zip(("weak", "strong", "alarms"), (8*n, 8*n, 16*n))):
            interval(rule+" "+part+" %", draws[3*j+m]*100/size)
    if baseline:
        # Recount B alone by membership, with no candidate decisions.
        alt_rows = {(p, a, i, y, k) for (p, a, i, y, k), row in
                    np.ndenumerate(scores[..., 0]) if row > cuts[0] or scores[p, a, i, y, k, 1] > cuts[1]}
        check = [sum(y and i % 2 == parity for p, a, i, y, k in alt_rows) for parity in [0, 1]]
        check.extend([sum(not y for p, a, i, y, k in alt_rows),
                      sum(not y and not i % 2 for p, a, i, y, k in alt_rows)])
        assert check == results["totals"]["B"]
        print("baseline recount agrees", *check)
        return
    b, h, r = (decisions[key] for key in RULES)
    print("added removed in weak | strong | bg | weak-bg relative to B")
    for rule in "HR":
        delta = np.stack([np.stack((cells(x & ~y), cells(y & ~x)), -1)
                          for x, y in zip(decisions[rule], b)], axis=1)
        for cell, line in zip(CELLS, delta):
            print(rule, cell, *line.ravel())
        print(rule, "all", *delta.sum(0).ravel())
        results["paired"][rule] = delta.sum(0).ravel()[:6].tolist()
    for other in "BR":
        results["equal"][other] = equal_cost(scores, cuts, 2, RULES.index(other)+1)
    assert results == audit.recount(cuts.tolist(), scores)
    print("independent recount agrees", json.dumps(results))
    for j, rule in [(0, "B"), (6, "R")]:
        interval("H-"+rule+" weak hits", draws[3]-draws[j])
        interval("H-"+rule+" strong hits", draws[4]-draws[j+1])
        interval("H-"+rule+" alarms", draws[5]-draws[j+2])
    denom = 8*n-totals(b[0])
    diff = totals(h[0])-totals(b[0])
    print("weak miss reduction", diff, "of", denom)
    gain = False
    if denom and max(draws[0]) < 8*n:
        boot = 100*(draws[3]-draws[0])/(8*n-draws[0])
        interval("weak miss reduction %", boot)
        gain = 100*diff >= 30*denom and np.percentile(boot, 2.5) > 0
    nonloss = all(np.all(cells(h[i]) >= cells(b[i])) for i in [0, 1])
    live = min(cells(h[0])) > 0
    matched = results["equal"]["B"]
    sign = totals(h[0]) > totals(r[0]) and matched[1] > matched[2]
    print("gain nonloss nonzero attribution", bool(gain), nonloss, bool(live), sign)
    print("all required gates", bool(gain and nonloss and live and sign and gates["B"] and gates["H"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("stage", choices=("cal", "dev", "check"))
    parser.add_argument("--baseline", action="store_true")
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    audit.examples()
    cuts = freeze(args.directory)
    if args.stage != "cal":
        report(args.directory, args.stage, cuts, args.baseline)


if __name__ == "__main__":
    main()
