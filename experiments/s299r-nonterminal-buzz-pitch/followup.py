"""Replay the reviewer's post hoc lower-gap sensitivity."""
import json
import runpy
import sys
from dataclasses import astuple
from decimal import Decimal
from pathlib import Path

LOWER_GAP = Decimal("-0.00000001")


def replay(path):
    primary = runpy.run_path(str(Path(__file__).with_name("score.py")))

    class TolerantTrain(primary["Train"]):
        def leads_to(self, next_train):
            return (self.next_label == next_train.label
                    and LOWER_GAP <= next_train.start - self.end <= 60)

    groups, cuts = primary["read"](path)
    result = {}
    for tag, rows in groups.items():
        trains = [TolerantTrain(*astuple(row)) if row is not None else None for row in rows]
        result[tag] = list(primary["opportunities"](trains, cuts[tag]))
    return primary["evaluate"](result, resumed=True, slow=False)


def rational_opportunities(times, exposures):
    """Index each retained train by its original position before forming triples."""
    cutoff = min(exposures) if exposures else None
    timeline = {}
    for pos, start in enumerate(sorted(times)):
        if len(times[start]) != 1:
            continue
        label, next_label, exposure, dur, depth, end_depth, first, avg, speed, clicks = (
            next(iter(times[start]))
        )
        if (exposure != "BP" or dur is None or dur <= 0
                or (cutoff is not None and start + dur >= cutoff)
                or depth is None or end_depth is None or min(depth, end_depth) < 200):
            continue
        timeline[pos] = dict(
            time=start, end=start + dur, dur=dur, label=label, nxt=next_label, depth=depth,
            opening=first, speed=speed, delta=None if None in (first, avg) else avg - first,
            rc=label == "RC" and clicks is not None and 5 <= clicks <= dur * 5,
        )

    def contiguous(left, right):
        gap = right["time"] - left["end"]
        return left["nxt"] == right["label"] and -1 <= gap * 100_000_000 and gap <= 60

    result = []
    for pos, b in timeline.items():
        a, c = timeline.get(pos - 1), timeline.get(pos + 1)
        if (a and c and a["rc"] and c["rc"] and (b["rc"] or b["label"] == "BUZZ")
                and None not in (a["delta"], a["speed"], b["delta"])
                and contiguous(a, b) and contiguous(b, c) and c["end"] - b["end"] >= 30):
            result.append((a, b, c))
    return result


def recount(path):
    verifier = runpy.run_path(str(Path(__file__).with_name("check.py")))
    timelines, exposures = verifier["load"](path)
    rows = {tag: rational_opportunities(times, exposures[tag])
            for tag, times in timelines.items()}
    return verifier["measure"](rows, resumed=True, slow=False)


if __name__ == "__main__":
    path = Path(sys.argv[1])
    result = replay(path)
    independent = recount(path)
    if result != independent:
        raise ValueError(f"Recount differs on {[k for k in result if result[k] != independent[k]]}")
    print(json.dumps(result, indent=2, sort_keys=True))
    print("Independent PASS: tolerant gaps, matching graph, and block estimates agree.")
