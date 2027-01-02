"""Exact shift ranges for disjoint camera windows, with and without each clip."""
from fractions import Fraction as F
from itertools import pairwise
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from overlap import events, select, source


def profile(times, clips):
    regions = [source.windows(t, clips, source.AFTER) for t in times]
    cuts = sorted({F(-60), F(0), F(60)} |
                  {F(x) for r in regions for ab in r for x in ab})
    by_count = [[], []]
    lengths = [F(0), F(0)]
    first_max, witness = -1, []
    for i, x in enumerate(cuts):
        steps = [(x, 0)]
        if i+1 < len(cuts):
            y = cuts[i+1]
            steps.append(((x+y)/2, y-x))
        for shift, span in steps:
            active = [t+shift for t, r in zip(times, regions)
                      if any(a <= shift <= b for a,b in r)]
            chosen = select(active)
            for k, n in enumerate((len(active), len(chosen))):
                by_count[k].append(n)
                if n >= 15:
                    lengths[k] += span
            # At either boundary of a gap all cues from its interior still fit.
            if len(chosen) > first_max:
                assert not span
                first_max, witness = len(chosen), chosen
    return [(min(v), max(v), lengths[i]) for i,v in enumerate(by_count)], witness


def schedule(data, clips):
    times = [t for seq in data.values() for t in seq]
    common, _ = profile(times, clips)
    # This is an upper bound even if different files share camera seconds.
    parts = [profile(seq, clips)[1] for seq in data.values()]
    joined = [v for a in parts for v in a]
    witness = select(joined)
    assert all(any(a+source.D <= t <= b-source.AFTER for a,b in clips) for t in witness)
    assert common[1][1] <= len(joined)
    return common, len(witness), len(joined)


def cases(folder):
    data, clocks = events(folder)
    yield "key", data, clocks[0]
    yield "display", data, clocks[1]
    for i in range(len(clocks[0])):
        yield "omit-"+str(i+1), data, clocks[0][:i]+clocks[0][i+1:]


if __name__ == "__main__":
    print("clock raw_min max seconds_ge15 disjoint_min max seconds_ge15 file_witness file_upper")
    for label, grouped, film in cases(Path(sys.argv[1])):
        v, low, high = schedule(grouped, film)
        print(label, *(f"{lo} {hi} {float(span):.6f}" for lo,hi,span in v), low, high)
