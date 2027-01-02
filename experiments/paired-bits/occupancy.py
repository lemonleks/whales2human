"""Count left/right control contacts with the 51 original cue windows."""

from collections import Counter, defaultdict
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import disjoint as d


def audit(table, folder):
    deployments = {
        r["tag"]: r for r in d.read(d.EXP / "behaviour-labels/deployments.csv", d.DEPLOY)
    }
    faults = d.read(d.EXP / "pressure-faults/faults.csv", d.FAULTS)
    pairs = list(d.original.candidates(table))
    assert len(pairs) == 51
    dates = defaultdict(list)
    by_tag = {}
    for pair in pairs:
        date = pair[0].day
        for mark in pair:
            assert date == mark.day == by_tag.setdefault(d.tag(mark), date)
            assert d.usable(mark, deployments, faults)
            assert d.original.states(mark, folder) is not None
        dates[date].append(pair)
    return dict(sorted(dates.items()))


def inventory(pairs, distance):
    cues = [d.samples(p, 0, d.BLOCKS) for p in pairs]
    forbidden = set.union(*cues)
    contacts = Counter()
    usable = {}
    for i, p in enumerate(pairs):
        left = d.samples(p, -distance, d.BLOCKS)
        right = d.samples(p, distance, d.BLOCKS)
        triplet = left | cues[i] | right
        assert len(triplet) == 360
        sides = (bool(left & forbidden), bool(right & forbidden))
        contacts[sides] += 1
        if not any(sides):
            usable[i] = triplet
    return contacts, usable


def chronological(usable):
    used = set()
    kept = []
    for i, points in usable.items():
        if used.isdisjoint(points):
            used.update(points)
            kept.append(i)
    return kept


if __name__ == "__main__":
    dates = audit(*map(Path, sys.argv[1:]))
    print("day candidates left-only right-only both neither kept")
    for day, pairs in dates.items():
        counts, feasible = inventory(pairs, 120)
        keep = chronological(feasible)
        print(day, len(pairs), counts[1, 0], counts[0, 1], counts[1, 1], counts[0, 0], len(keep))
        assert keep == d.screen(pairs, set(range(len(pairs))), True)
