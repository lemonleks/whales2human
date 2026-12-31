"""Can rounding the two crop boundaries account for the relative shifts?"""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import floor, ceil
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from align import RATE, load, locate, nominal, rotations


def half_up(x):
    i = floor(x)
    return i + int(x - i >= F(1, 2))


ROUND = {"floor": floor, "ceil": ceil, "even": round, "half-up": half_up}


def boundaries(row, model, phase, quantize):
    convert = F if model == "decimal" else float
    t = convert(row["TsTo"])
    d = convert(row["Duration"])
    if model == "local":
        t -= int(row["REC"].split("_")[-1])
    h = convert("0.5")
    start = quantize((t - h)*RATE + phase)
    stop = quantize(((t + d) + h)*RATE + phase)
    n = quantize((d + 1)*RATE)
    return start, stop - start, n


def hits(obs, adj):
    return sum(adj[b] - adj[a] == x for (a, b), x in obs.items())


def edge_scores(clips, lengths, obs):
    print("seconds, frame phase, rounding, relative hits, length by difference, length direct")
    for method, phase, name in product(["decimal", "absolute", "local"],
                                        [F(-1, 2), F(0), F(1, 2)], ROUND):
        delta = phase if method == "decimal" else float(phase)
        pts = {i: boundaries(r, method, delta, ROUND[name]) for i, r in clips.items()}
        adj = {i: a - nominal(clips[i]) for i, (a, _, _) in pts.items()}
        via_edges = sum(b == lengths[i] for i, (_, b, _) in pts.items())
        direct = sum(n == lengths[i] for i, (_, _, n) in pts.items())
        print(method, phase, name, hits(obs, adj), via_edges, direct)


def end_scores(clips, lengths, obs):
    print("duration, end rule, adjustment frequencies, hits, opposite, mean shifted")
    for precision in ("original", "seven-decimal"):
        lag = {i: F(r["Duration"]) for i, r in clips.items()}
        if precision == "seven-decimal":
            lag = {i: round(d, 7) for i, d in lag.items()}
        for method in ("floor", "ceil", "even", "sign"):
            adj = {}
            for i, d in lag.items():
                expected = (1 + d)*RATE
                diff = expected - lengths[i]
                if method == "sign":
                    adj[i] = -int(diff < 0)
                else:
                    adj[i] = ROUND[method](expected) - lengths[i]
            print(precision, method, sorted(Counter(adj.values()).items()), hits(obs, adj),
                  hits(obs, {i: -x for i, x in adj.items()}),
                  round(float(rotations(clips, obs, adj)), 4))


def perturb(clips, lengths, obs):
    eps = F(1, 20000000)
    def adjustments(e):
        return {i: -int((F(r["Duration"])+1+e)*RATE < lengths[i]) for i, r in clips.items()}
    lo, md, hi = map(adjustments, [-eps, 0, eps])
    at_risk = {i for i in clips if lo[i] != hi[i]}
    touched = sum(a in at_risk or b in at_risk for a, b in obs)
    print("variable decisions at +/-50 ns, affected edges", len(at_risk), touched)
    print("hits at -50 ns, original, +50 ns", *[hits(obs, c) for c in (lo, md, hi)])
    print("all starts translated by one frame", hits(obs, {i: 1+v for i, v in md.items()}))


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 4:
        raise SystemExit("python3 -IB edges.py S19A.csv S07 stereo-caller-label.sha256")
    clips, pcm = load(*map(Path, sys.argv[1:]))
    lengths = {k: len(v)//4 for k, v in pcm.items()}
    obs = locate(clips, pcm)
    edge_scores(clips, lengths, obs)
    end_scores(clips, lengths, obs)
    perturb(clips, lengths, obs)
