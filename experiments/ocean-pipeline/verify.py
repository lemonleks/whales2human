"""Reconstruct waveforms, compare all times, and recount the published summaries. MIT."""
import argparse
from collections import Counter
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reference
from scenes import generate
from render import render
from detector import read

CASES = ("null", "positive", "empty", "late", "direct", "reverse")
READERS = ("mean", "median", "fixed")


def check(split):
    count, start = (24, 721000) if split == "dev" else (80, 722000)
    ledger = {}
    code = {}
    matched = 0
    scales = []
    for seed in range(start, start+count):
        g = generate(seed)
        spec = reference.source(seed)
        scales.append(spec[0])
        for case in CASES:
            flags = {}
            for high, arm in enumerate(("soft", "loud")):
                x, truth, onset = reference.waveform(spec, case, high)
                np.testing.assert_array_equal(x, render(g, case, arm))
                np.testing.assert_array_equal(g.truth(case, arm), truth)
                flags.setdefault("truth", []).append(truth)
                late = case == "late"
                obs = read(x, 3200, 3968) if late else read(x, 2176, 2944)
                for name, pos in zip(READERS, reference.detect(x, late), strict=True):
                    np.testing.assert_array_equal(pos, obs[name])
                    matched += len(pos)
                    exact = truth & (pos == onset)
                    flags.setdefault(name, []).append(pos >= 0)
                    flags.setdefault(name+"_exact", []).append(exact)
                    tally = ledger.setdefault((case, name, arm), np.zeros(6, dtype=int))
                    for planted, hit, t in zip(truth, pos, onset):
                        tally[0] += planted
                        if hit == -1:
                            category = 4 if planted else 5
                        elif planted and hit == t:
                            category = 1
                        elif planted and case != "direct" and hit == t+spec[2]:
                            category = 2
                        else:
                            category = 3
                        tally[category] += 1
            for key, (soft, loud) in flags.items():
                code.setdefault((case, key), []).append(2*soft.astype(int)+loud)
    lines = (HERE / (split+".txt")).read_text().splitlines()
    table = {tuple(x[:2]): x[2:] for x in map(str.split, lines[2:44])}
    assert set(table) == set(code)
    # Bootstrap by group multiplicities, with deletion means computed directly.
    rng = np.random.default_rng(721999)
    weights = np.array([np.bincount(rng.integers(count, size=count), minlength=count)
                        for _ in range(4000)])
    deltas = {}
    for key, rows in code.items():
        a = np.array(rows)
        freq = Counter(a.ravel())
        points = (a == 2).sum(1) - (a == 1).sum(1)
        deltas[key] = points
        total = count*24
        low, high = np.quantile(weights @ points / total, [.025, .975])
        leave = [np.delete(points, i).mean()/24 for i in range(count)]
        dominant = max(range(count), key=lambda i: abs(points.sum()-count*points[i]))
        assert table[key][:4] == [str(freq[j]) for j in (3, 2, 1, 0)]
        np.testing.assert_allclose(np.array(table[key][4:9], float),
                                   [points.sum()/total, low, high, min(leave), max(leave)],
                                   rtol=0, atol=5.1e-8)
        assert int(table[key][-1]) == start+dominant
    for line in lines[45:81]:
        case, name, arm, *vals = line.split()
        assert list(map(int, vals)) == ledger.pop((case, name, arm)).tolist()
    assert not ledger
    for i, line in enumerate(lines[82:82+count]):
        assert list(map(int, line.split())) == [
            start+i, scales[i], *(deltas[w, m][i] for w in CASES for m in READERS)
        ]
    print(split, count, "groups", matched, "reader positions",
          len(code), "paired summaries and 36 event rows agree")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=("dev", "check"))
    args = parser.parse_args()
    for part in ([args.split] if args.split else ["dev", "check"]):
        check(part)
