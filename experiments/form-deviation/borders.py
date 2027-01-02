"""Audit the scope of local histories. See influence-plan.md and the #5549 review."""

import csv
from collections import Counter
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run

REC = "sw061b00"
SPLIT = "bdb9c98585dcbd345f917fd35d611be41be2ffa9273705bfb5fbcbd204de12be"
REPAIRED = "8351d107d0d365ebe27d778b8a428c37c540effe7d870628b4e52e71407d9de4"


def positions(rows):
    return sorted(
        (i for i, r in enumerate(rows) if r["REC"] == REC),
        key=lambda i: float(rows[i]["TsTo"]),
    )


def divide(rows, cuts=None):
    """Use the first second as in the reviewer script. Keep CSV lines fixed."""
    at = positions(rows)
    boundary = [j for j in range(1, len(at))
                if rows[at[j]]["Bout"] != rows[at[j-1]]["Bout"]]
    assert len(set(rows[i]["Bout"] for i in at)) == len(boundary) + 1 == 37
    if cuts is None:
        cuts = boundary
    assert len(set(cuts)) == 36 and min(cuts) > 0 and max(cuts) < len(at)
    copy = list(rows)
    seen = Counter()
    for j, i in enumerate(at):
        if j == 0 or j in cuts:
            second = int(float(rows[i]["TsTo"]))
            name = f"{REC}-{second:05d}"
            if seen[second]:
                name += chr(ord("a") + seen[second])
            seen[second] += 1
        copy[i] = dict(rows[i], REC=name)
    assert len(set(copy[i]["REC"] for i in at)) == 37
    return copy


def verify_split(rows):
    stream = StringIO(newline="")
    writer = csv.DictWriter(stream, list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    assert sha256(stream.getvalue().encode()).hexdigest() == SPLIT


def sample(rows, links, meta, guard=".205", pick=0):
    with redirect_stdout(StringIO()):
        dataset = run.assemble(rows, links, meta)
        cases, reciprocal = run.panel(dataset, run.D(guard), pick)
    return cases, reciprocal, dataset


def crossing(rows, cases, dataset):
    _, grants, potential, labels, *_ = dataset
    seen = Counter()
    gap = run.D(".205")
    for case in cases:
        target = case["line"]
        stream, start, b = grants[target]
        if stream[1] != REC:
            continue
        bout = rows[target-2]["Bout"]
        ready = [u for u in potential[stream] if u[0]+gap < start and labels[u[2]]]
        own = [u for u in ready if u[3] == b][-10:]
        cue = next(u for u in reversed(ready) if u[3] != b)
        old = [u for u in ready if u[3] == cue[3] and u[0]+gap < cue[1]][-10:]
        assert len(old) >= 3 and len(own) >= 3 and case["roles"] == (cue[3], b)

        def outside(seq):
            return any(rows[u[2]-2]["Bout"] != bout for u in seq)

        a_cross, b_cross = outside(old), outside(own)
        seen.update(dict(cases=1, A=a_cross, B=b_cross, both=a_cross and b_cross,
                         either=a_cross or b_cross, cue=outside([cue])))
    print("history", REC, dict(seen))


def compare(before, after):
    a, b = ({r["line"]: r for r in panel} for panel in (before, after))
    common = a.keys() & b.keys()
    print("original split shared lost added", len(a), len(b), len(common),
          len(a.keys()-common), len(b.keys()-common))
    for k in ("forms", "roles", "x", "y"):
        print("changed on shared", k, sum(a[i][k] != b[i][k] for i in common))


if __name__ == "__main__":
    raw, links, meta = run.inputs(*sys.argv[1:])
    reset = divide(raw)
    verify_split(reset)
    print("rows split", len(positions(raw)), "conversations 37")
    cases, _, dataset = sample(raw, links, meta)
    crossing(raw, cases, dataset)
    split, _, _ = sample(reset, links, meta)
    compare(cases, split)
