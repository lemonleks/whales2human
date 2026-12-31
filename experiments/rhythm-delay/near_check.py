"""Independent scalar audit of the nearest-click experiment. Supply one NPZ file."""
import csv
from itertools import combinations
import sys

import numpy as np


HEADER = (
    "ms,lag,family,drop,order,pulse1,pulse2,pulse3,pulse4,pulse5,"
    "solo,before,after,cleared,added,kept,neither,"
    "pairs_solo,pairs_before,pairs_after,lost,gained,after_vs_solo_lost,"
    "after_vs_solo_gained,only_plus,only_minus,wrong,refused"
).split(",")


def relations(times):
    gaps = [b - a for a, b in zip(times, times[1:])]
    return tuple((a > b) - (a < b) for a, b in combinations(gaps, 2))


def pair(labels, stamps, reference, first):
    """0 neither, 1 forward only, 2 reverse only, 3 both, 4 any error."""
    state = 0
    for form in (first, first + 1):
        answer = labels[2 + form]
        if answer == -1:
            continue
        if answer != form or relations(stamps[form]) != reference[form]:
            return 4
        state += 1 if form == first else 2
    return state


def recount(label, time, truth):
    n = len(label)
    assert n and label.shape == (n, 3, 2, 7, 30)
    assert time.shape == label.shape + (5,) and truth.shape == (n, 3, 8, 5)
    assert np.isin(label, [-2, -1, 0, 1, 2, 3]).all()
    assert (label[:, :, :, :2] >= -1).all()
    assert (label[..., :6] >= -1).all() and (label[..., 26:] >= -1).all()
    for d, ms in enumerate((198, 200, 202)):
        target = truth[:, d, :4].tolist()
        for j, lag in enumerate((4, 8)):
            answers = label[:, d, j].tolist()
            stamps = time[:, d, j, :, 2:6].tolist()
            for first, family in ((0, "W2"), (2, "P5")):
                # Each selection gets both complete forms on the very same mixture.
                states = []
                for labs, times, true in zip(answers, stamps, target):
                    ref = [relations(t) for t in true]
                    states.append([pair(x, y, ref, first) for x, y in zip(labs, times)])
                for k in range(5):
                    for direction, order in enumerate(("+", "-")):
                        form = first + direction
                        row = 6 + 5 * form + k
                        chosen = [0] * 5
                        solo = before = after = cleared = added = kept = neither = 0
                        solo_pairs = before_pairs = lost = gained = solo_lost = solo_gained = 0
                        outcomes = [0] * 5
                        for labs, true, state in zip(answers, target, states):
                            centers = [true[form][0] + 16 * (lag + t)
                                       for t in (0, 41, 93, 140, 200)]
                            vacant = true[form][k]
                            # The second tuple element breaks ties toward the earlier pulse.
                            _, nearest = min((abs(vacant - t), p) for p, t in enumerate(centers))
                            chosen[nearest] += 1
                            cut = 2 + nearest
                            assert [c for c in range(2, 7) if labs[c][row] != -2] == [cut]
                            old, new = labs[1][row] >= 0, labs[cut][row] >= 0
                            solo += labs[0][row] >= 0
                            before += old
                            after += new
                            cleared += old and not new
                            added += new and not old
                            kept += old and new
                            neither += not old and not new
                            a, b, c = state[0] == 3, state[1] == 3, state[cut] == 3
                            solo_pairs += a
                            before_pairs += b
                            outcomes[state[cut]] += 1
                            lost += b and not c
                            gained += c and not b
                            solo_lost += a and not c
                            solo_gained += c and not a
                        refused, plus, minus, both, wrong = outcomes
                        assert sum(chosen) == sum(outcomes) == cleared + added + kept + neither == n
                        assert before == cleared + kept and after == added + kept
                        assert both == before_pairs - lost + gained == solo_pairs - solo_lost + solo_gained
                        yield (ms, lag, family, k + 1, order, *chosen,
                               solo, before, after, cleared, added, kept, neither,
                               solo_pairs, before_pairs, both, lost, gained, solo_lost, solo_gained,
                               plus, minus, wrong, refused)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("Run python -B near_check.py near-test.npz with assertions enabled")
    with np.load(sys.argv[1], allow_pickle=False) as data:
        rows = list(recount(data["label"], data["time"], data["truth"]))
    assert len(rows) == 120 and all(len(r) == len(HEADER) for r in rows)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(HEADER)
    writer.writerows(rows)
