"""Recount with triple enumeration and check what removing the clock admits."""
from bisect import bisect_left, bisect_right
from collections import Counter
from decimal import Decimal as D
from itertools import combinations, product
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
import score


def required(source, marks, w):
    # Smallest radius covering all three differences with centre in [-w,w].
    offsets = [v-u for u, v in zip(source, marks)]
    lo, hi = min(offsets), max(offsets)
    return max((hi-lo)/2, hi-w, -w-lo)


def local(x, stream, t, width, limit):
    lo = bisect_left(stream, t-width-limit)
    hi = bisect_right(stream, t+x[-1]+width+limit)
    y = [s-t for s in stream[lo:hi]]
    best = D("Infinity")
    for a, b, c in combinations(y, 3):
        if c-a <= x[-1]+2*limit:
            best = min(best, min(required(src, (a, b, c), width)
                                 for src in combinations(x, 3)))
    return y, best


def anywhere(stream, span):
    # Two consecutive gaps of an arbitrary subsequence, not necessarily adjacent.
    pairs = set()
    for i, start in enumerate(stream):
        stop = bisect_right(stream, start+span)
        for b, c in combinations(stream[i+1:stop], 2):
            pairs.add((b-start, c-b))
    return sorted(pairs)


def free(x, pairs, tol):
    for a, b, c in combinations(x, 3):
        u, v = b-a, c-b
        i = bisect_left(pairs, (u-2*tol,))
        while i < len(pairs) and pairs[i][0] <= u+2*tol:
            p, q = pairs[i]
            # All three pairwise differences of offsets must fit 2*tol.
            if abs(q-v) <= 2*tol and abs(p+q-u-v) <= 2*tol:
                return True
            i += 1
    return False


def synthetic():
    x = (0, 20, 50)
    for marks, ok in [([4, 24, 56], True), ([4, 24, 57], False),
                      ([7, 27, 57], True), ([8, 28, 58], False),
                      ([-7, 0, 13, 43], True), ([0, 50], False)]:
        assert score.search(x, marks, 6, 1) == ok
        assert any(required(x, z, 6) <= 1 for z in combinations(marks, 3)) == ok
    assert score.search([0, 10, 20, 50], [0, 20, 50], 0, 0)
    assert not score.search([0, 1, 2], [1, 8, 9], 0, 1)


def main(csv, clicks):
    synthetic()
    cases, streams = score.inputs(csv, clicks)
    expected = {r[1]: r[5:] for r in (line.split() for line in
                (here/"result.txt").read_text().splitlines()) if r[0] == "case"}
    closest, own = [], Counter()
    for num, bout, _, _, x, t in cases:
        a = bout[0]
        b, u = ("b", t-2751) if a == "a" else ("a", t+2751)
        channels = [(b, u+s, 6) for s in (0, -60, 60)] + [(a, t, 6), (a, t, 1)]
        for j, (tag, start, width) in enumerate(channels):
            if tag == a:
                own[width] += bisect_left(streams[a], t-width) < bisect_right(streams[a], t+x[-1]+width)
            for k, tol in enumerate(score.TOLS):
                y, best = local(x, streams[tag], start, width, tol)
                room = any(c-a0 <= x[-1]+2*tol for a0, _, c in combinations(y, 3))
                assert int(expected[num][j][k]) == int(room)+int(best <= tol)
        _, best = local(x, streams[b], u, 6, D(".1"))
        if best <= D(".1"):
            closest.append((best, num))
    print("checked", len(cases)*5*3, "credited single marks 1s 6s", own[1], own[6])
    radius, line = min(closest)
    print("first local fit", line, "ms", radius*1000)
    for num, bout, _, _, x, t in cases:
        b, u = ("b", t-2751) if bout[0] == "a" else ("a", t+2751)
        assert score.evaluate(x, streams[b], u, 6, radius-D("1e-12")) != 2
        if num == line:
            assert score.evaluate(x, streams[b], u, 6, radius) == 2
    span = max(c[4][-1] for c in cases) + D(".040")
    pool = {tag: anywhere(stream, span) for tag, stream in streams.items()}
    for tag, side in product("ab", ("own", "other")):
        subset = [c[4] for c in cases if (c[1][0] == tag) == (side == "own")]
        print("anywhere on", tag, side, len(subset),
              *(sum(free(x, pool[tag], tol) for x in subset) for tol in score.TOLS))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
