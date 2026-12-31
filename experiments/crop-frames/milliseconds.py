"""Exploratory crop arithmetic on 218 WhAM excerpts. Standard library only."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import ceil, floor, inf, nextafter
from pathlib import Path
from struct import pack, unpack
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from align import RATE, load, locate, nominal, rotations, start_frame


def begin(t):
    """Candidate grid coordinate from Tsto seconds, for sw061b 120 kHz only."""
    return floor(((float(t) - 0.5) * 1000) * 120)


def end(t, duration):
    return floor((((float(t) + float(duration)) + 0.5) * 1000) * 120)


def f32(x):
    return unpack("<f", pack("<f", float(x)))[0]


def candidates(exact, binary):
    """Yield (label, integer offset, real-valued part to quantize)."""
    for scale in (1, 1000, 10000, 1000000):
        for source, y in (("decimal", float(exact*scale)), ("float", binary*scale)):
            label = f"{scale} {source}"
            yield label+" multiply", 0, y*(RATE/scale)
            yield label+" divide", 0, y/(scale/RATE)
            yield label+" seconds", 0, y/scale*RATE
            yield label+" sample", 0, y*RATE/scale
    for block in (1, 60, 600, 3600, 86400):
        for source, x in (("decimal", exact), ("binary", binary), ("float32", exact)):
            whole = floor(x/block)*block
            rem = (f32 if source == "float32" else float)(x-whole)*RATE
            label = f"block {block} {source}"
            yield label+" sum", 0, whole*RATE + rem
            yield label+" split", whole*RATE, rem
    yield "float32 seconds double", 0, f32(binary)*RATE
    yield "float32 seconds single", 0, f32(f32(binary)*RATE)
    yield "float32 frames single", 0, f32(binary*RATE)


def paths(row):
    t, d = map(F, (row["TsTo"], row["Duration"]))
    ft, fd = float(row["TsTo"]), float(row["Duration"])
    starts = candidates(t-F(1, 2), ft-0.5)
    stops = candidates(t+d+F(1, 2), (ft+fd)+0.5)
    for (m, i, x), (n, j, y) in zip(starts, stops, strict=True):
        assert m == n
        for q in floor, ceil, round:
            yield m+" "+q.__name__, (i+q(x), j+q(y))


def score(obs, adj):
    return sum(adj[b]-adj[a] == x for (a, b), x in obs.items())


def search(rows, lengths, obs):
    tables = {k: dict(paths(r)) for k, r in rows.items()}
    ref = {k: nominal(r) for k, r in rows.items()}
    variants = set()
    signatures = set()
    counts = Counter()
    winners = {}
    for name in next(iter(tables.values())):
        starts = {k: tab[name][0] for k, tab in tables.items()}
        corr = {k: starts[k]-ref[k] for k in rows}
        rel = tuple(corr[j]-corr[i] for i, j in obs)
        ok = score(obs, corr)
        for extra in (0, -1, 1):
            sizes = tuple(tab[name][1]+extra-starts[k] for k, tab in tables.items())
            hits = sum(n == lengths[k] for k, n in zip(rows, sizes, strict=True))
            variants.add((tuple(starts.values()), sizes))
            signatures.add((rel, sizes))
            counts[ok, hits] += 1
            if ok == len(obs) and hits == len(rows):
                winners[name, extra] = corr
    print("Trials, distinct starts+lengths, distinct relative offsets+lengths, score pairs",
          sum(counts.values()), len(variants), len(signatures), len(counts))
    print("Perfect relative, perfect length, both",
          sum(v for (a, b), v in counts.items() if a == len(obs)),
          sum(v for (a, b), v in counts.items() if b == len(rows)), counts[len(obs), len(rows)])
    print("Best remaining counts", max(k for k in counts if k[0] < len(obs)),
          max(k[::-1] for k in counts if k[1] < len(rows))[::-1])
    covered = {k for pair in obs for k in pair}
    sign = {k: start_frame(r, lengths[k])-ref[k] for k, r in rows.items()}
    for label, c in winners.items():
        print("Match, extra frames", label, "corrections", sorted(Counter(c.values()).items()))
        print("Differences from length rule, mapped and covered",
              sum(c[k] != sign[k] for k in c), sum(c[k] != sign[k] for k in covered))
        print("Opposite sign, mean rotation, common shift +1",
              score(obs, {k: -v for k, v in c.items()}),
              round(float(rotations(rows, obs, c)), 4),
              score(obs, {k: v+1 for k, v in c.items()}))
    print("Distinct starts among matches", len({tuple(c.values()) for c in winners.values()}))
    assert sum(counts.values()) == 585
    assert all(begin(r["TsTo"]) == ref[k] + winners["1000 float multiply floor", 0][k]
               and end(r["TsTo"], r["Duration"]) - begin(r["TsTo"]) == lengths[k]
               for k, r in rows.items())


def sensitivity(rows, lengths, obs):
    tests = ("unchanged", "t down", "t up", "d down", "d up", "direct", "padding last")
    print("Change, affected starts, relative hits, length hits")
    for mode in tests:
        adj = {}
        changed = sizes = 0
        for k, r in rows.items():
            t, d = float(r["TsTo"]), float(r["Duration"])
            if mode.startswith("t "):
                t = nextafter(t, -inf if mode == "t down" else inf)
            if mode.startswith("d "):
                d = nextafter(d, -inf if mode == "d down" else inf)
            if mode == "direct":
                a, b = floor((t-0.5)*RATE), floor((t+d+0.5)*RATE)
            elif mode == "padding last":
                a, b = floor((t*1000-500)*120), floor(((t+d)*1000+500)*120)
            else:
                a, b = begin(t), end(t, d)
            adj[k] = a-nominal(r)
            changed += a != begin(r["TsTo"])
            sizes += b-a == lengths[k]
        print(mode, changed, score(obs, adj), sizes)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 4 or sys.float_info.mant_dig != 53:
        raise SystemExit("Use binary64 Python with -IB milliseconds.py S19A.csv S07 manifest")
    rows, pcm = load(*map(Path, sys.argv[1:]))
    lengths = {k: len(x)//4 for k, x in pcm.items()}
    obs = locate(rows, pcm)
    search(rows, lengths, obs)
    sensitivity(rows, lengths, obs)
