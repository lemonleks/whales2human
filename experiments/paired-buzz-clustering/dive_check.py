"""Recount with XDR rows, sets of times and forced bits. No path pruning."""

import csv
import sys
from itertools import combinations, pairwise
from pathlib import Path

import numpy as np

# isort: split
# check inserts experiments/ on sys.path, where another dive.py exists.
import dive

# isort: split
import check


def possible(end, k, age, lag_sum):
    return [
        frozenset(end - 60000 * t for t in (age, *earlier))
        for earlier in combinations(range(age + 1, 6), k - 1)
        if sum(earlier) + age == lag_sum
    ]


def values(options):
    return {sum(t + 60000 in marks for t in marks) for marks in options}


def propagate(pool):
    fixed = {}
    while True:
        n = len(fixed)
        for end, options in pool.items():
            span = {end - 60000 * j for j in range(6)}
            valid = [s for s in options if all((t in s) == fixed[t] for t in span if t in fixed)]
            assert valid
            pool[end] = valid
            for t in span:
                bits = {t in s for s in valid}
                if len(bits) == 1:
                    fixed[t] = bits.pop()
        if n == len(fixed):
            return


def test():
    # 100011 and 010101 have the same dose, age and sum of lags.
    options = possible(0, 3, 0, 6)
    assert values(options) == {0, 1}
    words = {tuple(int(-60000 * i in s) for i in reversed(range(6))) for s in options}
    assert {dive.cue(w) for w in dive.coherent({5: words})[5]} == {0, 1}
    # Extending the first sequence with zero gives 000110 in the second window.
    pool = {0: options, 60000: possible(60000, 2, 1, 3)}
    propagate(pool)
    assert values(pool[0]) == {1}
    assert dive.coherent({5: words, 6: {(0, 0, 0, 1, 1, 0)}})[5] == {(1, 0, 0, 0, 1, 1)}


def shifts(raw, tags):
    """Match seven-minute blocks by timestamp and recompute each whole selection."""
    tracks = []
    for tag in tags:
        i = np.flatnonzero(raw["tag"] == tag)
        ts = np.rint(raw["datetime"][i] * 1000).astype(int)
        assert np.all(np.diff(ts) == 60000)
        d = raw["depth_first"][i]
        f = raw["BUZZ_pres"][i]
        ok = (
            (raw["baseline"][i] == 1)
            & np.isfinite(d)
            & np.isfinite(raw["fluken"][i])
            & (raw["fluken"][i] >= 0)
        )
        for k in ("DW_2h", "UPAS_2h", "TS"):
            ok &= np.isin(raw[k][i], [0, 1])
        valid = np.flatnonzero(
            (np.convolve(ok.astype(int), np.ones(7), "valid") == 7)
            & (np.convolve(np.isin(f, [0, 1]), np.ones(6), "valid")[:-1] == 6)
            & (d[6:] >= 100)
        )
        tracks.append((ts, d, f, valid, ok))

    dives = moves = kept = n = 0
    for (ts, d, f, valid, ok), (other, _, of, ov, _) in [tracks, tracks[::-1]]:
        lead = other[ov + 6] - ts[valid + 5, None]
        a = valid[np.where((lead >= 120000) & (lead < 180000))[0]]
        reverse = ts[valid + 6, None] - other[ov + 5]
        i, j = np.where((reverse >= 120000) & (reverse < 180000))
        b = valid[i[np.isin(np.convolve(of, np.ones(6), "valid")[ov[j]], [2, 3, 4])]]

        def context(bits, a=a, b=b):
            w = np.lib.stride_tricks.sliding_window_view(bits, 6)
            aa = w[a]
            mask = np.isin(aa.sum(1), [2, 3, 4])
            h = aa[mask, ::-1]
            return mask, h.sum(1), w[b].sum(1), w[b, -1], (h[:, :5] * h[:, 1:]).sum(1)

        prev = context(f)
        n += sum(prev[0])
        surf = np.flatnonzero(d < 10)
        for left, right in pairwise(surf):
            block = slice(left, right + 1)
            if not (
                ok[block].all() and np.isin(f[block], [0, 1]).all() and f[left] == f[right] == 0
            ):
                continue
            inds = np.flatnonzero(f[left:right]) + left
            if len(inds) == 0:
                continue
            dives += 1
            patterns = set()
            for sign in (-1, 1):
                for anchor in range(left + 1, right):
                    x = sign * (inds - inds[0]) + anchor
                    if min(x) > left and max(x) < right:
                        patterns.add(tuple(sorted(x)))
            patterns.remove(tuple(inds))
            for move in patterns:
                moves += 1
                ff = f.copy()
                ff[inds] = 0
                ff[list(move)] = 1
                trial = context(ff)
                if all(np.array_equal(u, v) for u, v in zip(prev[:-1], trial[:-1])):
                    kept += 1
                    assert np.array_equal(prev[-1], trial[-1])
    print("dose-only shifts", n, dives, moves, kept)


def verify(data, ref):
    test()
    cases = check.recount(data, ref)
    raw = check.read_table(Path(data))
    with open(ref, newline="") as stream:
        for line in csv.DictReader(stream):
            if int(line["add_starts_per_row"]):
                raw["BUZZ_pres"][int(line["first_row"]) - 1 : int(line["last_row"])] = 1
    times = {row: round(t * 1000) for row, t in zip(raw["row"], raw["datetime"])}
    for p in range(4):
        train = [e.copy() for e in cases if e["pair"] != p]
        held = [e.copy() for e in cases if e["pair"] == p]
        single = remaining = 0
        for tag in sorted({e["a"] for e in held}):
            pool = {}
            for e in held:
                if e["a"] != tag:
                    continue
                end = times[e["arow"]]
                k, _, age, lag = e["x"][-8:-4]
                assert end not in pool
                assert 2 <= k <= 4 and 0 <= age < 6
                pool[end] = possible(end, int(k), int(age), round(k * lag))
                assert e["cue"] in values(pool[end])
                single += len(values(pool[end])) > 1
            propagate(pool)
            remaining += sum(len(values(v)) > 1 for v in pool.values())
        print(p, len(held), single, remaining)
        assert remaining == 0
        for e in train + held:
            e["own"] = e["own"][:-3]
            e["x"] = e["own"] + e["x"][-15:-3]
        shifts(raw, sorted({e["a"] for e in held}))
        for label in ("without flags", "dose only"):
            if label == "dose only":
                for e in train + held:
                    del e["x"][-4:-1]
            losses = []
            for model in ("own", "base", "full"):
                y, _ = check.altfit(train, held, model)
                err = (y - np.array([e["y"] for e in held])) ** 2
                losses.append(
                    np.mean(
                        [
                            err[[e["b"] == b for e in held]].mean()
                            for b in sorted({e["b"] for e in held})
                        ]
                    )
                )
            print(label, *(f"{v:.9f}" for v in losses))


if __name__ == "__main__":
    verify(*sys.argv[1:])
