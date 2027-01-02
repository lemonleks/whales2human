"""Test a common point and speed in the 42 histories from #5523."""

import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geometry import DELTA, EPS, solve


def load(root):
    path = root.resolve() / "spectral-paths" / "spectral_paths.py"
    if sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != (
            "e1060f2f77e97c8481d2fbcfb14302c6ba2f161d4913893e88a025d2b7b72854"):
        raise ValueError("changed #5519 scorer")
    sys.path.insert(0, str(path.parent))
    import spectral_paths
    return spectral_paths


def count(rows):
    w = sum(c.witness for c in rows)
    x = sum(c.excluded for c in rows)
    return w, x, len(rows) - w - x


def classify_once(quartets, cases, classify):
    for q in quartets:
        if q not in cases:
            cases[q] = classify(q)


def lock(args):
    parent = load(args.experiments)
    spectral, geo = parent.load(args.experiments)
    original, events, _, shared = parent.lock(args.directory, args.experiments, spectral, geo)
    tracks = geo.top_tracks.read(args.track)

    def classify(q):
        return geo.classify(tracks, q)

    cases = {}
    original_ends = list(map(parent.end, original))
    ends = list(map(parent.end, events))
    classify_once(original_ends + ends, cases, classify)
    old = set(cases)
    if (count([cases[q] for q in original_ends]) != (89, 9, 1)
            or count([cases[q] for i, q in enumerate(ends) if i in shared]) != (30, 4, 0)
            or count([cases[q] for i, q in enumerate(ends) if i not in shared]) != (12, 4, 4)):
        raise ValueError("changed endpoint classification")

    ids = [i for i, q in enumerate(ends) if cases[q].witness]
    kept = [events[i] for i in ids]
    rows = [tuple(zip(*e, strict=True)) for e in kept]
    earlier = {q for row in rows for q in row[:3]}
    classify_once(earlier, cases, classify)
    disjoint = parent.greedy(kept)
    if (len(earlier) != 75 or len(earlier - old) != 39 or len(disjoint) != 19
            or not all(cases[q].witness for q in earlier)):
        raise ValueError("separate fits differ from #5523")
    panel = []
    for i, row in zip(ids, rows, strict=True):
        ticks = np.array(row)
        points = np.array([geo.sample(tracks, q) for q in row])
        times = (ticks - ticks[:, :1]) / 100000
        block = 5 + 29 * ((row[-1][0] // 100000 - 5) // 29)
        panel.append((row, "shared" if i in shared else "added", block, points, times))
    return panel, disjoint


def decision(status, checks):
    if "X" not in status:
        return "unresolved" if "U" in status else "failed"
    return "robust here" if all("X" in check for check in checks) else "sensitive"


def slack(case, points, times):
    # Display the smallest remaining allowance across the 16 arrivals.
    # Choose one emission per row to minimize its largest absolute residual.
    r = np.linalg.norm(points - case.point, axis=2)
    origins = case.speed * times - r
    midpoint = (origins.max(axis=1) + origins.min(axis=1)) / 2
    emission = np.minimum(midpoint, case.speed * times.min(axis=1))
    return 2 + case.speed * DELTA - np.abs(origins - emission[:, None]).max()


def report(panel, disjoint):
    status = []
    print("window group block disjoint status method slack_m")
    for i, (_, label, block, points, times) in enumerate(panel):
        case = solve(points, times)
        status.append(case.status)
        margin = "NA"
        if case.status == "F":
            left = slack(case, points, times)
            if not left >= EPS:
                raise ValueError("failed direct residual check")
            margin = f"{left:.6f}"
        print(i + 1, label, block, int(i in disjoint), case.status, case.method, margin)

    def show(name, ids):
        values = [status[i] for i in ids]
        n, f, x, u = len(values), values.count("F"), values.count("X"), values.count("U")
        print(name, n, f, x, u, x, x + u)
        return values

    print("group separate_F common_F X U min_loss max_loss")
    ids = range(len(panel))
    show("all", ids)
    for label in ("shared", "added"):
        show(label, [i for i in ids if panel[i][1] == label])
    checks = [show("disjoint", sorted(disjoint))]
    for block in sorted({r[2] for r in panel}):
        show(block, [i for i in ids if panel[i][2] == block])
        checks.append(show(f"omit_{block}", [i for i in ids if panel[i][2] != block]))
    for name, group in (("all", ids), ("excluded", [i for i in ids if status[i] == "X"])):
        freq = Counter(q for i in group for q in panel[i][0])
        print(name, "quartet_slots distinct reused", sum(freq.values()), len(freq),
              sum(n > 1 for n in freq.values()))
    print("common_point_exclusion", decision(status, checks))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="S87M WAV and CSVs")
    parser.add_argument("experiments", type=Path, help="pinned #5519 and its parents")
    parser.add_argument("track", type=Path, help="S09 tracks from #5498")
    report(*lock(parser.parse_args()))
