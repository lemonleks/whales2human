"""Audit restrictions on cue indices, without modifying any historical scorer."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
import importlib
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from reply_power import TESTS

PAPERS = (263, 254, 262, 260, 265, 258, 259, 255, 267, 256,
          268, 257, 274, 261, 251, 252, 269, 264, 253, 250)
S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
SPLIT = "b7013c22dbb8baaf3d834ede29ca33bfa72933671dab76d5a277df52e5b1a1d2"


def groups(rows, keys):
    result = defaultdict(list)
    for i, c in enumerate(rows):
        result[tuple(c[k] for k in keys)].append(i)
    return list(result.values())


def legal(word):
    """All rotations in the intersection with within-stratum permutations."""
    return [s for s in range(len(word)) if word == word[-s:] + word[:-s]]


def inspect(rows, views, project):
    """project(view, order) must act pointwise after reordering caller values.

    Keep the same ordering across training and test data in every fold.
    Return flags on individual cases, exact mass of unchanged inputs,
    and the legal index rotations. No outcome values are needed.
    """
    def keys(v):
        return [(c["row"], c["tag"], c["rec"], c["role"], c["k"]) for c in v]

    views = tuple(views)
    if not views or not rows or any(keys(rows) != keys(v) for v in views):
        raise ValueError("empty or changing roster across folds")
    seq = groups(rows, ("rec", "role"))
    order = np.arange(len(rows))
    original = np.array([project(v, order) for v in views])
    if original.shape != (len(views), len(rows)) or not np.isfinite(original).all():
        raise ValueError("nonfinite cue")
    cross_s, cross_r, movable = np.zeros((3, len(rows)), bool)
    for ix in groups(rows, ("tag", "k")):
        cross_s[ix] = len({(rows[i]["rec"], rows[i]["role"]) for i in ix}) > 1
    options, mass = [], Fraction(1)
    for ix in seq:
        if len({rows[i]["tag"] for i in ix}) != 1:
            raise ValueError("a recording crosses dates")
        word = [rows[i]["k"] for i in ix]
        cross_r[ix] = len(set(word)) > 1
        shifts = legal(word)
        options.append((ix, shifts))
        same = 1
        for s in shifts[1:]:
            order[ix] = np.roll(ix, s)
            new = np.array([project(v, order) for v in views])
            if new.shape != original.shape or not np.isfinite(new).all():
                raise ValueError("invalid projection")
            changed = (new[:, ix] != original[:, ix]).any(axis=0)
            movable[ix] |= changed
            same += int(not changed.any())
        order[ix] = ix
        mass *= Fraction(same, len(shifts))
    return cross_s, cross_r, movable, mass, options


def sampler(rows, options, cyclic):
    cells = groups(rows, ("rec", "role", "k"))

    def draw(cases, rng):
        order = np.arange(len(cases))
        if cyclic:
            for ix, shifts in options:
                order[ix] = np.roll(ix, shifts[rng.integers(len(shifts))])
        else:
            for ix in cells:
                order[ix] = rng.permutation(ix)
        return order
    return draw


def load(m, path, split):
    expected = SPLIT if split else S01
    if m.SHA != S01 or sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError("wrong source or scorer")
    # Give the original reader a separately pinned derivative only for this call.
    m.SHA = expected
    try:
        return m.read(path)
    finally:
        m.SHA = S01


def details(m, rows, fs, gain, options, recs, freq):
    print("  exclusions and matches", m.__name__)
    for t, (_, _, te, base) in fs.items():
        counts = Counter()
        m.collect(recs, [t], freq, counts)
        print(" ", t, len(te), dict(counts))
    for name, draw in zip("SRIC", [m.shuffle, m.rotate, sampler(rows, options, True),
                                    sampler(rows, options, False)]):
        p, null = m.null_p(fs, rows, gain, draw)
        print(" ", name, ">= gain", int((null >= gain).sum()), "p", round(p, 6),
              "median", round(float(np.median(null)), 8))
    if m.__name__ == "tempo_following":
        m.SHARED_BASE = True
        try:
            cs = m.collect(recs, m.DEV, freq, Counter())
            res = m.lodo(m.folds(m.views_of(recs, freq, cs)))
            print("  recent tempo", len(cs), round(m.mean_gain(res), 8))
        finally:
            m.SHARED_BASE = False


def audit(n, name, path, split, full):
    m = importlib.import_module(name)
    recs = load(m, path, split)
    freq = m.frequencies(recs)
    for phase, tags in [("dev", m.DEV), ("later", m.LATER)]:
        rows = m.collect(recs, tags, freq, Counter())
        views = m.views_of(recs, freq, rows) if phase == "dev" else {"later": rows}
        unique = list({id(v): v for v in views.values()}.values())
        s, r, can, mass, opts = inspect(rows, unique, m.cue_values)
        dates = Counter(c["tag"] for c, ok in zip(rows, can) if ok)
        mx = max(int(can[ix].sum()) for ix, _ in opts)
        gain = "-"
        if phase == "dev":
            fs = m.folds(views)
            res = m.lodo(fs)
            gain = m.mean_gain(res)
        print(n, phase, len(rows), s.sum(), r.sum(), can.sum(), len(dates), mx,
              f"{float(mass):.4g}", int(mass > Fraction(1, 420)),
              "-" if phase == "later" else f"{gain:+.8f}")
        if n == 257:
            def raw(v, order):
                return np.array([c["f"] for c in v])[order]
            print("  movable before JOIN", inspect(rows, unique, raw)[2].sum())
        if n in (264, 269):
            print("  by date, eligible/movable/max movable from one REC-role")
            for t in tags:
                ix = [i for i, c in enumerate(rows) if c["tag"] == t]
                top = max((can[g].sum() for g, _ in opts if rows[g[0]]["tag"] == t), default=0)
                if phase == "later":
                    print(" ", t, len(ix), dates[t], top)
                    continue
                rest = [c for c in rows if c["tag"] != t]
                sub = m.folds({d: rest for d in tags if d != t})
                b, a, *_ = res[t]
                print(" ", t, len(ix), dates[t], top, f"loss {b:.8f} {a:.8f}",
                      f"omit+refit {m.mean_gain(m.lodo(sub)):+.8f}")
            if phase == "dev" and full:
                details(m, rows, fs, gain, opts, recs, freq)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--split", action="store_true", help="use the #2623 derivative")
    parser.add_argument("--full", action="store_true", help="add the four 1000-draw tails")
    args = parser.parse_args()
    print("PR set cases S-cross R-cross I-mobile dates largest tie-mass blocked gain")
    for number, module in sorted(zip(PAPERS, TESTS, strict=True)):
        audit(number, module, args.csv, args.split, args.full)
