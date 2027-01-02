"""Inspect a single point of the synthetic grid. No field interpretation."""

import argparse
from fractions import Fraction as F
from math import sqrt
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from angles import envelope, fixed
from degree import decision
from inventory import L, OLD
from ranges import extent


def query(k, j, n, metres=None, stress=False):
    w = 36 if stress else 30
    if not -652 <= n <= 652 or any(
        not low <= mark <= high
        for a, mark in ((1, k), (3, j))
        for low, high in [OLD["bounds"](n, w, a)]
    ):
        return "outside the marginal grid"
    mark = (0, k, j, n)
    span = extent(mark, w)
    if span is None:
        return "no common direct ray"
    if metres is None:
        arc = envelope(mark, w, span)
    else:
        squared = (metres * L / 100)**2
        if squared < span.near or span.far is not None and squared > span.far:
            return "no common direct ray at that range"
        arc = fixed(mark, w, squared)
    near = sqrt(span.near)*100/L
    far = "unbounded" if span.far is None else f"{sqrt(span.far)*100/L:.6f}"
    a, b = arc.degrees()
    classification = "strict somewhere" if span.strict else "boundary only"
    side = {1: "negative axis", -1: "positive axis", 0: "abstain"}[arc.side()]
    return (
        f"{classification}, all compatible ranges m {near:.6f} to {far}\n"
        f"closed angular envelope deg {a:.8f} to {b:.8f}\n"
        f"within one degree {decision(arc)}, side {side}"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("marks", nargs=3, type=int, metavar="lag")
    parser.add_argument("--metres", type=F, help="known range to the first receiver")
    parser.add_argument("--stress", action="store_true", help="0.6 instead of 0.5 sample")
    args = parser.parse_args()
    if args.metres is not None and args.metres < 1000:
        parser.error("range outside model, use at least 1000 m")
    print(query(*args.marks, args.metres, args.stress))
