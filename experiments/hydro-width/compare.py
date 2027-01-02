"""Compare two passbands and isolate each cutoff on the same paired minutes."""

import argparse
from fractions import Fraction
import hashlib
import importlib.util
import math
from pathlib import Path

import numpy as np

PINS = {
    "score.py": "ac761abbc4862f30e44da33ad64d77be1507b1f07219a3efe7defbce9a61cba8",
    "inputs.sha256": "84f1a22adc864d71a16f04665e02b3e3acbf6953e5ba36c92643477cf5eec57e",
    "results.txt": "fa301cf9601a06029ca6b0cdef5276e158ca62fd7f2fc2825aa71a0efcf5bbd1",
}
NAMES = "6-12 3-20 3-12 6-20 raw"


def reference(folder):
    """Use the reviewed #5476 revision without copying it into this branch."""
    for name, digest in PINS.items():
        data = (folder / name).read_bytes().replace(b"\r\n", b"\n")
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"changed #5476 file: {name}")
    spec = importlib.util.spec_from_file_location("hydro_peaks", folder / "score.py")
    base = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(base)
    prior = {}
    for line in (folder / "results.txt").read_text().splitlines():
        if line.startswith("2024"):
            stamp, *values = line.split()
            prior[stamp] = list(map(int, values))
    return base, prior


def pick(base, block, offset):
    narrow, raw = base.picks(block, offset)
    x = block - block.mean()
    start = 3 * base.F + offset * 48
    choices = [narrow]
    for band in ((3000, 20000), (3000, 12000), (6000, 20000)):
        y = base.filtered(x, band)
        choices.append(base.select(y[start:start + base.N], base.K, 9600, 480))
    return np.array([*choices, raw])


def edges(rates):
    narrow, wide, low, high, _ = rates
    return narrow - low, high - wide, low - wide, narrow - high


def direction(deltas):
    if min(deltas) > 0:
        return "positive"
    if max(deltas) < 0:
        return "negative"
    return "mixed or tied"


def weighted(groups, omit=None):
    # Shape per minute is three timing controls by five peak lists.
    total = np.zeros((3, 5), dtype=object)
    for group in groups:
        kept = [counts for stamp, counts in group.items() if stamp != omit]
        total += sum(kept).astype(object) * Fraction(1, len(groups) * len(kept))
    return total


def summarize(base, minutes, prior):
    deployments = sorted({row[0] for row in minutes.values()})
    panels = [[s for s in sorted(minutes) if minutes[s][0] == d] for d in deployments]
    den = math.lcm(*(len(group) for group in panels))
    curves = np.zeros((2, base.N), dtype=np.int32)
    groups = []
    print("stamp fixed_ms local_ms | fixed | local | other minute")
    for stamps in panels:
        counts = {}
        for stamp, other in zip(stamps, stamps[1:] + stamps[:1]):
            device, local, a, b = minutes[stamp]
            fixed = base.FIXED[device]
            row = np.array([base.matches(a, b), base.matches(a, b - (local - fixed) * 48),
                            base.matches(a, minutes[other][3])])
            if [fixed, local, *row[:, [0, 4]].ravel()] != prior[stamp]:
                raise ValueError(f"did not reproduce #5476 at {stamp}")
            counts[stamp] = row
            print(stamp, fixed, local, *row.ravel())
            for i in range(2):
                c = base.rotations(a[i], b[i])
                if c[0] != row[0, i] or c.sum() != base.K**2 * (2 * base.TOL + 1):
                    raise ValueError("rotation invariant failed")
                curves[i] += c * (den // len(stamps))
        groups.append(counts)

    tails = [int(np.count_nonzero(c >= c[0])) for c in (curves[0], curves[0] - curves[1])]
    rates = weighted(groups) / base.K
    omissions = []
    for stamp in sorted(minutes):
        fixed = weighted(groups, omit=stamp)[0]
        omissions.append((fixed[0] - fixed[1]) / base.K)

    hits = sum(row[0] for group in groups for row in group.values())
    print("hits", *hits, "unmatched per device", *(base.K * len(minutes) - hits))
    for name, rate in zip(("fixed", "local", "other"), rates):
        print(name, *(f"{100 * v:.4f}" for v in rate), f"gain {100 * (rate[0] - rate[1]):+.4f}")
    print("omit one", *(f"{100 * v:+.4f}" for v in (min(omissions), max(omissions))))
    print("offsets >= narrow, gain", *tails, "of", base.N)
    contrasts = np.array([edges(r) for r in rates[:2]])
    for name, row in zip(("fixed edges", "local edges"), contrasts):
        print(name, *(f"{100 * v:+.4f}" for v in row))
    return base.decision(*rates[:, :2], omissions, tails), contrasts


def run(root, folder):
    base, prior = reference(folder)
    pairs, primary = base.inputs(root)
    print("Column order for each clock -", NAMES, "(rates in %, differences in pp)")
    print("Edges - raise low at 12, at 20, lower high at 3, at 6")
    outcomes, controls = [], []
    for panel, selected in (("primary", primary), ("reused", pairs.keys() - primary)):
        for date in ("20240512", "20240613"):
            minutes = {}
            for stamp in sorted(selected):
                if stamp.startswith(date):
                    device, first, second = pairs[stamp]
                    ac, a = base.read(first, base.F)
                    bc, b = base.read(second, 4 * base.F)
                    minutes[stamp] = (device, base.local_clock(ac, bc), pick(base, a, 0),
                                      pick(base, b, base.FIXED[device]))
            print(panel, date, len(minutes), "paired minutes")
            outcome, contrast = summarize(base, minutes, prior)
            if panel == "primary":
                print("date", outcome)
                outcomes.append(outcome)
                controls.append(contrast)
    data = np.vstack(controls)
    print("Raise low", direction(data[:, :2].ravel()))
    print("Lower high", direction(data[:, 2:].ravel()))
    print("Narrow prediction", min(outcomes, key=("failed", "unresolved", "supported here").index))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="directory with the 54 WAVs")
    parser.add_argument("reference", type=Path, help="pinned #5476 experiments/hydro-peaks directory")
    args = parser.parse_args()
    run(args.root, args.reference)
