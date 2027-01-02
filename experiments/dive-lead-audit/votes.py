"""Keep a complete correct/incorrect path instead of comparing only endpoints."""
from dataclasses import dataclass
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from benchmark import target
import admission as window
from pressure import changes, tracks
import panel


@dataclass(frozen=True)
class PathVotes:
    anchor: panel.Anchor
    fast: bool
    away: bool
    speed: tuple
    direction: tuple


def paths(folder, anchors, offsets=(0,)):
    """Screen every offset first so all comparisons have common membership."""
    bounds = window.limits()
    accepted = {s: [] for s in offsets}
    rejected = {}
    for calls, p in tracks(folder, anchors):
        for c in calls:
            reasons = {s: window.screen(c, p, s, *bounds) for s in offsets}
            if any(reasons.values()):
                rejected[c.anchor.row] = {s: r for s, r in reasons.items() if r}
                continue
            for s in offsets:
                delta = changes(p, c.end + s, np.arange(61))
                accepted[s].append(PathVotes(
                    c.anchor, c.fast, target(p, c.fifth + s),
                    tuple(map(bool, delta >= 4.5)), tuple(map(bool, delta > 0))))
    assert all(len(v) + len(rejected) == len(anchors) for v in accepted.values())
    return accepted, rejected


def streak(path, outcome):
    return next((k - 1 for k, vote in enumerate(path) if vote != outcome), len(path) - 1)


def persistence(rows, rule='speed'):
    print(rule, 'extra seconds | endpoint hits | correct throughout | hidden failures')
    for k in (0, 5, 10, 15, 30, 60):
        hits = [r for r in rows if getattr(r, rule)[k] == r.away]
        hidden = [r.anchor.row for r in hits if streak(getattr(r, rule), r.away) < k]
        print(k, len(hits), len(hits) - len(hidden), sorted(hidden))


if __name__ == '__main__':
    data = Path(sys.argv[1])
    cohorts, excluded = paths(data, panel.inventory(data))
    print('excluded', excluded)
    persistence(cohorts[0])
