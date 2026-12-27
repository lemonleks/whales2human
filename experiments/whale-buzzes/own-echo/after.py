"""Looks at the outcome of echo.py that have no vote (plan.md, "Looks fixed before any number was seen"): python3 after.py [try.csv]. From the tables alone"""

import csv
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent


def table(path):
    with open(path) as f:
        return list(csv.DictReader(f))


readers = {r["buzz"]: r for r in table(HERE.parent / "buzzes.csv")}
stands = {r["buzz"] for r in table(HERE.parent / "ear-of-a-model" / "moments.csv") if r["kind"] == "row" and r["stands"]}
date = lambda buzz: (readers[buzz]["place"], buzz.split("_")[1][:8])  # the place and the day on which the recording begins, both recorders of Blake Escarpment together
set_up = {date(r["buzz"]) for r in table(HERE / "try.csv")}
rows = [r | dict(date=date(r["buzz"]), own=r["own"] == "yes", highest=r["highest"] == "yes") for r in table(HERE / (sys.argv[1] if len(sys.argv) > 1 else "echoes.csv")) if not r["why"]]
moments = {r["buzz"]: r for r in rows if r["kind"] != "row"}
rng = np.random.default_rng(1)


def spread(some, others, what="own"):
    """The share of the first less that of the second, with 95% from draws of whole dates, and without any one date"""
    dates = sorted({r["date"] for r in some + others})
    at = {d: k for k, d in enumerate(dates)}
    count = lambda k, f: np.bincount([at[r["date"]] for r in k], [f(r) for r in k], len(dates))
    a, n, b, m = count(some, lambda r: r[what]), count(some, lambda r: 1), count(others, lambda r: r[what]), count(others, lambda r: 1)
    less = lambda w: (w @ a) / np.maximum(w @ n, 1e-9) - (w @ b) / np.maximum(w @ m, 1e-9)
    drawn = less(rng.multinomial(len(dates), np.full(len(dates), 1 / len(dates)), 4000))
    alone = less(1 - np.eye(len(dates))) if len(dates) > 1 else np.zeros(1)
    return (f"{int(a.sum())} of {len(some)} ({a.sum() / max(len(some), 1):.0%}) against {int(b.sum())} of {len(others)} ({b.sum() / max(len(others), 1):.0%}), {less(np.ones(len(dates))):+.0%} "
            f"({np.percentile(drawn, 2.5):+.0%} to {np.percentile(drawn, 97.5):+.0%}), {len(dates)} dates, without any one date {alone.min():+.0%} to {alone.max():+.0%}")


for place, inside in (("Blake Escarpment", True), ("The other places", False)):
    flagged = [r for r in rows if r["kind"] == "row" and r["what"] == "flagged" and (r["date"][0] == "Blake Escarpment") == inside]
    for name, k in (("no even row", [r for r in flagged if not r["even"]]), ("an even row", [r for r in flagged if r["even"]])):
        if not k:
            continue
        print(f"{place}, flagged, {name}, against usual clicks on the same tracks")
        beside = lambda some: [moments[r["buzz"]] for r in some if r["buzz"] in moments]
        fresh = [r for r in k if r["date"] not in set_up and r["buzz"] in stands]
        for look, some, what in (("all, by the day of the recording", k, "own"), ("one row for each sound, no date of the set-up", fresh, "own"),
                                 ("only pairs in which both could be tested", [r for r in k if r["buzz"] in moments], "own"), ("the highest of all delays", k, "highest")):
            if some and beside(some):
                print(f"   {look}: {spread(some, beside(some), what)}")
