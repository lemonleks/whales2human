"""Repeat the paired read-method contrast and separate its two components."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np
from scipy.stats import t

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "late-reads"))
import methods
from methods import previous, terms

FIRST, SIZE = 576, 128
# Label, expected sign, two-sided interval level. Test the components only after B.
TESTS = (("B", -1, .95), ("C", -1, .975), ("T", 1, .975))


def contrasts(scores):
    tables, delta = methods.contrasts(scores)
    for table in (*tables.values(), delta):
        for key in ("P0", "Q0"):
            table[key] = (table["E "+key] + table["L "+key])/2
    results = {"B": delta.pop("B"), "C": delta.pop("P0"), "T": delta.pop("Q0")}
    np.testing.assert_allclose(results["B"], results["C"]-results["T"], rtol=1e-12, atol=1e-12)
    # Recompute from the original cells before any averages across records.
    zero, read_e, pulse_e, _, read_l, pulse_l, _ = (scores[:, 0]-scores[:, 1]).swapaxes(0, 1)
    direct = [((read_e-pulse_e)+(read_l-pulse_l))/2, zero-(pulse_e+pulse_l)/2,
              zero-(read_e+read_l)/2]
    np.testing.assert_allclose(list(results.values()), direct, rtol=1e-12, atol=1e-12)
    return tables, delta, results


def streams(values):
    listed, unrelated = values.T
    return np.column_stack((listed, unrelated, listed-unrelated))


def intervals(x, level):
    """Record is the penultimate axis, stream is last. Return mean, lower, upper."""
    n = x.shape[-2]
    mean = x.mean(axis=-2)
    half = t.ppf((1+level)/2, n-1)*x.std(axis=-2, ddof=1)/np.sqrt(n)
    return np.stack([mean, mean-half, mean+half], axis=-1)


def omissions(x, level):
    omitted = np.stack([np.delete(x, i, axis=0) for i in range(len(x))])
    return intervals(omitted, level)


def replay(records):
    scores, counts, _, votes, ties, *_ = zip(*records, strict=True)
    totals = np.sum(counts, axis=0)
    np.testing.assert_array_equal(totals, [686, 4675, 638])
    if len(counts) != 32 or not methods.controls(np.stack(votes), np.stack(ties)):
        raise ValueError("#5090 replay incomplete or failed controls")
    tables, _, results = contrasts(np.stack(scores))
    values = [row[k] for row in tables.values() for k in ("E D", "L D", "M")]
    observed = np.stack([streams(v).mean(axis=0)[[0, 2]] for v in values+list(results.values())]).T
    expected = [[-.0577611, -.0585447, -.0581529, -.0347571, -.0481579, -.0414575,
                 -.0166954, -.0112214, .0054741],
                [-.0585634, -.0552562, -.0569098, -.0398632, -.0353128, -.0375880,
                 -.0193218, -.0108855, .0084363]]
    np.testing.assert_allclose(observed, expected, rtol=0, atol=1e-7)
    net = omissions(streams(results["B"]), .95)[:, 2]
    zero = np.sum((net[:, 1] <= 0) & (net[:, 2] >= 0))
    np.testing.assert_equal(zero, 16)
    print("#5090 replay R W pairs", *totals)
    print("Linear D(E) D(L) M nearest D(E) D(L) M B C T listed", terms.fmt(observed[0]))
    print("Linear D(E) D(L) M nearest D(E) D(L) M B C T net", terms.fmt(observed[1]))
    print("Replay net B intervals containing zero", zero, "of", len(net), flush=True)


def passes(bounds, sign):
    """Both listed and net intervals must clear zero on the specified side."""
    selected = bounds[..., [0, 2], :]
    return (selected[..., 1] > 0 if sign == 1 else selected[..., 2] < 0).all(axis=-1)


def verdict(bounds, sign, gate=True):
    if not gate:
        return "descriptive only"
    if passes(bounds, sign):
        return "supported"
    if passes(bounds, -sign):
        return "contradicted"
    return "unresolved"


def test_contrast(key, values, sign, level, gate):
    x = streams(values)
    full = intervals(x, level)
    omit = omissions(x, level)
    decision = verdict(full, sign, gate)
    n = int(passes(omit, sign).sum())
    print(key, "level", level, "decision", decision)
    print(key, "omissions on predicted side for listed and net", n, "of", len(x))
    if decision == "supported":
        print(key, "stable to single omissions", n == len(x))
    for i, label in enumerate(("listed", "unrelated", "net")):
        means, lower, upper = omit[:, i].T
        worst = lower.argmin() if sign == 1 else upper.argmax()
        print(key, label, terms.fmt(full[i]), *terms.signs(x[:, i]),
              terms.fmt([means.min(), means.max()]))
        print(key, label, "omitted intervals containing zero", np.sum((lower <= 0) & (upper >= 0)),
              "least favorable omission", FIRST+worst, terms.fmt(omit[worst, i]))
    return decision


def output(records):
    scores, counts, gaps, votes, ties, hits, precision, kept = zip(*records, strict=True)
    if len(counts) != SIZE:
        raise ValueError("incomplete batch")
    r, w, n = np.sum(counts, axis=0)
    print("Runs", FIRST, "through", FIRST+SIZE-1)
    print("R W pairs unmatched R W", r, w, n, r-n, w-n)
    print("Pairs per record min max", min(map(len, gaps)), max(map(len, gaps)))
    print("Runs without pairs", sum(len(x) == 0 for x in gaps))
    if all(len(x) for x in gaps):
        print("Mean and max absolute gap mismatch ms",
              terms.fmt([1000*np.mean([x.mean() for x in gaps]), 1000*max(x.max() for x in gaps)]))
    print("Max grid errors listed unrelated reversed in samples",
          *(f"{x:.4g}" for x in np.max(precision, axis=0)))
    for name, row in zip(("0", "E", "L"), np.sum(hits, axis=0), strict=True):
        print("Plant", name, "touching a three-sample gap R W", *row)
    for name, row in zip(("E", "L"), np.sum(kept, axis=0), strict=True):
        print("Nearest index unchanged", name, "all R W", *row)
    valid = methods.controls(np.stack(votes), np.stack(ties)) and all(len(x) for x in gaps)
    tables, delta, results = contrasts(np.stack(scores))
    print("Run R W pairs, net D(E) D(L) for linear then nearest, B C T each listed unrelated net")
    d = [streams(row[k])[:, 2] for row in tables.values() for k in ("E D", "L D")]
    details = np.column_stack([*d, *(streams(x) for x in results.values())])
    for i, count in enumerate(counts):
        print(FIRST+i, *count, terms.fmt(details[i]))
    print("Mean lower upper, signs + 0 -, range of leave-one-out means")
    print("Descriptive intervals at 95%")
    for method, table in (*tables.items(), ("linear-nearest", delta)):
        for key, values in table.items():
            previous.summarize(method+" "+key, values)
    if not valid:
        print("Inconclusive due to missing pairs or failed controls")
        return
    for name, table in tables.items():
        _, order = previous.decision(table["E D"], table["L D"], valid)
        print(name, order)
    gate = True
    for key, sign, level in TESTS:
        decision = test_contrast(key, results[key], sign, level, gate)
        if key == "B":
            gate = decision == "supported"


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=6) as pool:
        replay(pool.map(methods.record, range(methods.FIRST, FIRST)))
        output(pool.map(methods.record, range(FIRST, FIRST+SIZE)))
