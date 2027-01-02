"""Replay the three forecasts with conversation cuts and training omissions."""

from bisect import bisect_left
from collections import defaultdict
from pathlib import Path
import math
import random
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import borders
import run


def relocated(rows, dialogues):
    """Replicate the #5549 review's --elsewhere draws for S19A only."""
    at = borders.positions(rows)
    real = {j for j in range(1, len(at))
            if rows[at[j]]["Bout"] != rows[at[j-1]]["Bout"]}
    loc = {i: j for j, i in enumerate(at)}
    starts = sorted((float(r["TsTo"]), int(float(r["Bout"])), i)
                    for i, r in enumerate(rows) if r["Tag"] == "sw061b")
    by_file = defaultdict(list)
    for r in sorted(dialogues, key=lambda x: float(x["TsTo"])):
        name = r["REC"]
        if not name.startswith("sw061b"):
            continue
        t = float(r["TsTo"])
        k = bisect_left(starts, (t,))
        _, bout, i = min((abs(t-s), b, n) for s, b, n in starts[max(k-1, 0):k+1])
        by_file[name].append((bout, i))

    fixed, pools = set(), {}
    for name, points in by_file.items():
        changes = sum(a[0] != b[0] for a, b in zip(points, points[1:]))
        if not changes:
            continue
        idx = [loc[i] for b, i in points]
        if idx[0] in real:
            fixed.add(idx[0])
        pools[name] = sorted(set(idx[1:]) - real - {idx[0]}), changes
    assert len(fixed) == 2 and sum(n for free, n in pools.values()) == 34
    for seed in range(1, 21):
        moved = set(fixed)
        for name, (free, n) in pools.items():
            moved.update(random.Random(f"{seed} {name}").sample(free, n))
        assert len(moved) == 36 and moved & real == fixed
        yield seed, borders.divide(rows, moved)


def losses(cases):
    group = np.array([r["block"] for r in cases])
    assert len(set(group)) >= 3
    x = np.array([r["x"] for r in cases])
    y = np.array([r["y"] for r in cases])
    out = np.empty((len(cases), 3))
    for block in sorted(set(group)):
        test = group == block
        assert set(y[~test]) == {0, 1, 2}
        for j, cols in enumerate((list(range(8)), list(range(9)), [*range(8), 9])):
            a = x[:, cols]
            lp, grad, diff = run.fit(a[~test], y[~test], a[test])
            assert grad < 1e-6 and diff < 1e-5
            out[test, j] = -lp[np.arange(test.sum()), y[test]] / math.log(2)
    assert np.isfinite(out).all()
    return out


def average(cases, values):
    days = np.array([r["day"] for r in cases])
    return np.mean([values[days == d].mean(0) for d in sorted(set(days))], axis=0)


def fmt(v):
    return " ".join(f"{z:.8f}" for z in v)


def wins(v):
    return v[1] < min(v[0], v[2])


def report(name, cases, reciprocal, detail=False, refit=False):
    values = losses(cases)
    score = average(cases, values)
    passed = wins(score)
    drops = []
    for omit in sorted({r["block"] for r in cases}):
        keep = np.array([r["block"] != omit for r in cases])
        left = [r for r in cases if r["block"] != omit]
        held = average(left, values[keep])
        passed &= wins(held)
        drops.append(held)
        if detail:
            print("omit", name, omit, len(left), fmt(held), end="")
            if refit:
                print(" refit", fmt(average(left, losses(left))), end="")
            print()
    verdict = "ABSTAIN" if not reciprocal else "PASS" if passed else "FAIL"
    print("summary", name, len(cases), fmt(score), f"{score[0]-score[1]:+.8f}",
          sum(v[1] < v[0] for v in drops), sum(map(wins, drops)), len(drops),
          reciprocal, verdict, flush=True)


def main(data, pairs, register, repaired, s01):
    raw, links, meta = run.inputs(data, pairs, register)
    fixed = run.read(repaired, borders.REPAIRED)
    assert len(fixed) == len(raw) + 27
    dialogues = run.read(s01, "7ca90b5387aea6ec1517f5a66400399093f5df69b09badcba3ba084ace845ac3")
    split = borders.divide(raw)
    borders.verify_split(split)
    print("summary panel n baseline true earlier gain beat-base beat-both omissions reciprocal verdict")
    print("omit panel block n held-only B T E [refit B T E]")
    for name, rows, guard, pick in [
        ("published", raw, ".205", 0), ("split", split, ".205", 0),
        ("last", split, ".205", -1), ("guard", split, ".605", 0),
        ("repaired", fixed, ".205", 0), ("both", borders.divide(fixed), ".205", 0),
    ]:
        cases, reciprocal, _ = borders.sample(rows, links, meta, guard, pick)
        report(name, cases, reciprocal, True, name in ("published", "split"))
    for seed, rows in relocated(raw, dialogues):
        cases, reciprocal, _ = borders.sample(rows, links, meta)
        report(seed, cases, reciprocal)


if __name__ == "__main__":
    main(*sys.argv[1:])
