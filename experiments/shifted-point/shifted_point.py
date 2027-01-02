"""Check individual and common fits after the 80 fixed shifts of #5517."""

import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys
from typing import NamedTuple

import numpy as np

FAMILIES = ("C", "D", "A", "CDA")
SHIFTS = tuple(s for s in range(-10, 11) if s)
EXPECTED = (
    (2, 8, 4, 4, 4, 9, 2, 6, 4, 2, 2, 9, 2, 7, 7, 5, 8, 7, 8, 5),
    (2, 8, 10, 3, 6, 8, 0, 9, 9, 8, 4, 12, 10, 8, 17, 4, 19, 9, 13, 12),
    (0, 0, 3, 0, 3, 3, 0, 2, 2, 0, 0, 0, 0, 3, 2, 3, 0, 0, 0, 5),
    (0, 2, 2, 2, 0, 4, 0, 0, 2, 4, 0, 5, 5, 0, 3, 0, 0, 6, 0, 3),
)


def load(root):
    path = root.resolve() / "fixed-arrival"
    for name, pin in (
        ("fixed_arrival.py", "364d8caf8c0da6230b2113867fa25447c1304d40a27c5141799ab2fb18ca495f"),
        ("geometry.py", "400d935b0967235af03299bc45eb5b7c1fff85086183d36382521da7f2f54d6e"),
    ):
        if sha256((path / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest() != pin:
            raise ValueError("changed #5525 input")
    sys.path.insert(0, str(path))
    import fixed_arrival
    return fixed_arrival


def raw(event, family, shift):
    """Invert only to check original linkage and detect mark reuse."""
    rows = [tuple(event[0])]
    wrapped = False
    for channel, bound, row in zip("CDA", (20200, 13300, 11000), event[1:], strict=True):
        if channel not in family:
            rows.append(tuple(row))
            continue
        ticks = tuple(t - shift * 100000 for t in row)
        original = tuple(6000000 + (t - 6000000) % 21000000 for t in ticks)
        if any(abs(t - b) <= bound for t, b in zip(original, event[0], strict=True)):
            raise ValueError("original timing still within the B limit")
        wrapped |= ticks != original
        rows.append(original)
    return tuple(rows), wrapped


class Window(NamedTuple):
    family: str
    shift: int
    index: int
    original: tuple
    wrapped: bool
    block: int
    final: str
    separate: str
    joint: str
    method: str


def combine(labels):
    return "X" if "X" in labels else "U" if "U" in labels else "F"


def score(event, classify, common):
    pulses = tuple(zip(*event, strict=True))
    end = classify(pulses[-1])
    if end != "F":
        return end, "-", "-", "-"
    single = combine([classify(q) for q in pulses[:3]])
    if single != "F":
        return end, single, "-", "-"
    case = common(pulses)
    return end, single, case.status, case.method


def run(args):
    fixed = load(args.experiments)
    panel, disjoint = fixed.lock(args)
    if len(panel) != 42 or len(disjoint) != 19 or any(
            fixed.solve(p, u).status != "F" for _, _, _, p, u in panel):
        raise ValueError("changed unshifted result")
    trains = {tuple(q[0] for q in row) for row, *_ in panel}
    parent = fixed.load(args.experiments)
    spectral, geo = parent.load(args.experiments)
    audit, ref = spectral.load(args.experiments)
    tracks = geo.top_tracks.read(args.track)
    _, channels = spectral.reset(args.directory / ref.links.lead.WAV, ref.links.lead)
    pools = list(map(set, channels))
    cache = {}

    def classify(q):
        if q not in cache:
            case = geo.classify(tracks, q)
            cache[q] = "F" if case.witness else "X" if case.excluded else "U"
        return cache[q]

    def common(pulses):
        p = np.array([geo.sample(tracks, q) for q in pulses])
        t = np.array(pulses)
        return fixed.solve(p, (t - t[:, :1]) / 100000)

    rows = []
    for family, counts in zip(FAMILIES, EXPECTED, strict=True):
        for s, n in zip(SHIFTS, counts, strict=True):
            moved = spectral.shift(channels, family, s, ref.links.HZ)
            events = spectral.search(moved, audit, ref.links)[2][-1]
            if len(events) != n:
                raise ValueError(f"changed selection at {family} {s}")
            for i, event in enumerate(sorted(events, key=lambda e: e[0][-1]), 1):
                original, wrapped = raw(event, family, s)
                if not all(pool.issuperset(row) for pool, row in zip(pools, original, strict=True)):
                    raise ValueError("original peak missing")
                block = 5 + 29 * ref.links.block(event)
                rows.append(Window(family, s, i, original, wrapped, block,
                                   *score(event, classify, common)))
    return rows, trains


def marks(row):
    return {(k, t) for k, ch in enumerate(row.original) for t in ch}


def greedy(rows):
    used, kept = set(), []
    for row in sorted(rows, key=lambda w: (w.original[0][-1], FAMILIES.index(w.family), w.shift)):
        keys = marks(row)
        if used.isdisjoint(keys):
            kept.append(row)
            used.update(keys)
    return kept


def broad(rows):
    return len({w.block for w in rows}) >= 2 and len({w.shift > 0 for w in rows}) == 2


def decision(rows, checks):
    if any(w.joint == "F" for w in rows):
        robust = all(any(w.joint == "F" for w in group) for group in checks)
        return "robust bypass" if robust else "bypass, limited sensitivity"
    return "failed" if rows and all(w.joint == "X" for w in rows) else "unresolved"


def counts(values):
    freq = Counter(values)
    return tuple(freq[c] for c in "FXU")


def stages(name, rows):
    print(name, len(rows), *counts(w.final for w in rows),
          *counts(w.separate for w in rows), *counts(w.joint for w in rows))


def summary(name, rows):
    f, x, u = counts(w.joint for w in rows)
    print(name, len(rows), f, x, u, len({(w.family, w.shift) for w in rows}),
          len({w.shift > 0 for w in rows}), len({w.block for w in rows}),
          len({w.original[0] for w in rows}), len({m for w in rows for m in marks(w)}))


def report(rows, trains):
    print("run candidates final_F X U all_separate_F X U joint_F X U")
    # The pinned #5525 lock checks the reference counts before run() verifies
    # every unshifted common fit. The reference is outside the shifted pool.
    print("unshifted 54 42 8 4 42 0 0 42 0 0")
    stages("pool", rows)
    for family in FAMILIES:
        members = [w for w in rows if w.family == family]
        stages(family, members)
        for s in SHIFTS:
            stages(f"{family}{s:+}", [w for w in members if w.shift == s])

    eligible = [w for w in rows if w.separate == "F"]
    print("run candidate joint block wrap same_B method")
    for w in eligible:
        print(f"{w.family}{w.shift:+}", w.index, w.joint, w.block, int(w.wrapped),
              int(w.original[0] in trains), w.method)
    print("set qualified F X U runs signs blocks B_trains original_marks")
    summary("pool", eligible)
    families = [[w for w in eligible if w.family == k] for k in FAMILIES]
    for family, group in zip(FAMILIES, families, strict=True):
        summary(family, group)
        summary(family + "_disjoint", greedy(group))
    checks = {"disjoint": greedy(eligible),
              "no_wrap": [w for w in eligible if not w.wrapped],
              "same_B": [w for w in eligible if w.original[0] in trains]}
    for block in sorted({w.block for w in eligible}):
        checks[f"omit_{block}"] = [w for w in eligible if w.block != block]
    for name, group in checks.items():
        summary(name, group)
    print("broad_coverage", all(map(broad, families)))
    print("prediction", decision(eligible, checks.values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="S87M WAV and two CSVs")
    parser.add_argument("experiments", type=Path, help="pinned #5525 and its parents")
    parser.add_argument("track", type=Path, help="verified S09 tracks from #5498")
    report(*run(parser.parse_args()))
