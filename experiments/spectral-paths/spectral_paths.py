"""Compare final arrival times for extra and shared spectral histories."""

import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from statistics import mean
import sys


def load(root):
    root = root.resolve()
    pins = {
        "spectral-b/spectral_b.py": "9ed01588622c4d0e1c813f685e7ea6e7024a38fc026e05a0ebd7755f6e8c5a02",
        "automatic-windows/automatic_windows.py": "b95d49b5a0911d941f9b25bb8d96fe3f15293a932bea97b947e5e16a11b4cb0e",
        "top-arrivals/top_arrivals.py": "b03f0a2f2788875e7bd9a59665c6addb83cdc7358386e8d9764e7543f43f7f38",
        "top-arrivals/top_tracks.py": "dd786d2724aaa44b50f282109ac4b3730cf1554392c72c74a75fa3de1222b09c",
        "s09-tdoa-branches/score.py": "256ea74223e0207dc082dbf0fe1e37b4ee0dc0f255ce57236b2ac12bcd7a2f27",
    }
    for name, digest in pins.items():
        if sha256((root / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest() != digest:
            raise ValueError(f"changed upstream file {name}")
    sys.path[:0] = [str(root / "spectral-b"), str(root / "top-arrivals")]
    import spectral_b
    import top_arrivals
    return spectral_b, top_arrivals


def lock(directory, root, spectral, geo):
    audit, ref = spectral.load(root)
    original, _ = geo.locked(directory, root)
    broad, filtered = spectral.reset(directory / ref.links.lead.WAV, ref.links.lead)
    old = spectral.restrict("reference", original, list(map(set, broad)), ref.links)
    selected, gate, trace = spectral.lock("spectral", filtered, audit, ref.links)
    events = trace[2][-1]
    disjoint = greedy(events)
    if (not gate or len(old) != 84 or len(selected & old) != 34 or len(selected - old) != 20
            or audit.digest(events) != "00dab7e767d8795be3b833ebce6c51b73cf25e27db3471252c0f6400b28cfe9b"):
        raise ValueError("changed #5517 selection")
    return original, events, disjoint, {i for i, e in enumerate(events) if e in old}


def end(event):
    return tuple(ts[-1] for ts in event)


def reuse(original, events):
    quartets = set(map(end, original))
    prior = {peak for row in quartets for peak in enumerate(row)}
    overlap = [tuple(peak in prior for peak in enumerate(end(e))) for e in events]
    return overlap, sum(end(e) in quartets for e in events)


def greedy(events):
    used, kept = set(), set()
    for i in sorted(range(len(events)), key=lambda j: events[j][0][-1]):
        keys = {(k, t) for k, times in enumerate(events[i]) for t in times}
        if used.isdisjoint(keys):
            kept.add(i)
            used.update(keys)
    return kept


def incompatible(cases):
    return (Fraction(sum(c.excluded for c in cases), len(cases)),
            1 - Fraction(sum(c.witness for c in cases), len(cases)))


def average(intervals):
    return tuple(map(mean, zip(*intervals, strict=True))) if intervals else None


def difference(extra, shared):
    return extra[0] - shared[1], extra[1] - shared[0]


def percentage(interval):
    return "NA NA" if interval is None else " ".join(f"{float(x * 100):.4f}" for x in interval)


def contrast(indices, matched, actual):
    if not indices - matched or not indices & matched:
        return None
    return difference(incompatible([actual[i] for i in indices - matched]),
                      incompatible([actual[i] for i in indices & matched]))


def mixed(indices, matched, blocks, actual):
    rows = {}
    for k in sorted(set(blocks)):
        members = {i for i in indices if blocks[i] == k}
        delta = contrast(members, matched, actual)
        if delta is not None:
            rows[k] = delta
    return rows


def decision(primary, pooled, checks):
    if len(primary) < 3:
        return "unresolved"
    if average(list(primary.values()))[1] <= 0:
        return "failed"
    if any(len(rows) < 2 for rows in checks):
        return "unresolved"
    estimates = [pooled] + [average(list(rows.values())) for rows in [primary, *checks]]
    return "supported here" if all(row[0] > 0 for row in estimates) else "unresolved"


def compare(events, original, disjoint, matched, blocks, cases, geo):
    ids = set(range(len(events)))
    extra = ids - matched
    actual = [cases[i, i] for i in range(len(events))]
    print("set n roots_0 roots_1 roots_2 solver_skip witness pair joint_only excluded unresolved")
    for name, group in (("added", extra), ("shared", matched)):
        rows = [actual[i] for i in group]
        geo.describe(name, rows)
        donors = [[cases[i, j] for j in ids if i != j and blocks[i] == blocks[j]] for i in sorted(group)]
        geo.describe(name + "_swaps", [case for row in donors for case in row])
        print(name, "incompatible_pct linked then donor_weighted",
              percentage(incompatible(rows)), percentage(average([incompatible(row) for row in donors])))

    overlap, same = reuse(original, [events[i] for i in sorted(extra)])
    print("added previously_seen_B_C_D_A", *(sum(row) for row in zip(*overlap)))
    counts = Counter(map(sum, overlap))
    print("added reuse_0_to_4", *(counts[k] for k in range(5)), "same_quartet", same)
    fresh = {i for i, flags in zip(sorted(extra), overlap, strict=True) if not any(flags)}

    pooled = contrast(ids, matched, actual)
    print("pooled_difference_pp", percentage(pooled))
    primary = mixed(ids, matched, blocks, actual)
    print("block_start added_n excluded unknown shared_n excluded unknown difference_pp")
    for k in sorted(set(blocks)):
        counts = []
        for group in (extra, matched):
            rows = [actual[i] for i in group if blocks[i] == k]
            counts.extend([len(rows), sum(c.excluded for c in rows),
                           sum(not c.excluded and not c.witness for c in rows)])
        print(5 + 29 * k, *counts, percentage(primary.get(k)))

    def show(label, indices):
        rows = mixed(indices, matched, blocks, actual)
        used = {i for i in indices if blocks[i] in rows}
        print(label, len(indices - matched), len(indices & matched), len(rows),
              len(used - matched), len(used & matched), percentage(average(list(rows.values()))))
        return rows

    print("set added shared mixed_blocks used_added used_shared difference_pp")
    show("all", ids)
    checks = [show(f"omit_{5 + 29 * k}", {i for i in ids if blocks[i] != k}) for k in primary]
    checks.append(show("fresh_added", fresh | matched))
    checks.append(show("disjoint", disjoint))
    print("more_incompatible_among_additions", decision(primary, pooled, checks))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="S87M WAV and two CSVs")
    parser.add_argument("experiments", type=Path, help="pinned experiments from the four parent PRs")
    parser.add_argument("track", type=Path, help="S09 tracks from #5498")
    args = parser.parse_args()
    spectral, geo = load(args.experiments)
    original, events, disjoint, matched = lock(args.directory, args.experiments, spectral, geo)
    tracks = geo.top_tracks.read(args.track)
    baseline = [geo.classify(tracks, end(e)) for e in original]
    if (sum(c.witness for c in baseline), sum(c.excluded for c in baseline)) != (89, 9):
        raise ValueError("changed #5498 outcomes")
    print("original 89 witnesses 9 exclusions 1 unresolved")
    blocks, _, cases = geo.panel(tracks, events)
    previous = {end(e): row for e, row in zip(original, baseline, strict=True)}
    for i, e in enumerate(events):
        if end(e) in previous and cases[i, i] != previous[end(e)]:
            raise ValueError("same arrival quartet classified differently")
    compare(events, original, disjoint, matched, blocks, cases, geo)


if __name__ == "__main__":
    main()
