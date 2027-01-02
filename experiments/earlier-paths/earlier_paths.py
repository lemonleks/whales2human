"""Check earlier travel times once per distinct quartet of BCDA ticks."""

import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys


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
    # Each event has four receiver rows. A column is one arrival quartet.
    earlier = [tuple(zip(*e, strict=True))[:3] for e in kept]
    classify_once((q for row in earlier for q in row), cases, classify)
    return (earlier, cases, old, {j for j, i in enumerate(ids) if i in shared},
            parent.greedy(kept), [(e[0][-1] // 100000 - 5) // 29 for e in kept])


def no_prior_peak(quartets, prior):
    used = {peak for row in prior for peak in enumerate(row)}
    return {row for row in quartets if used.isdisjoint(enumerate(row))}


def windows(rows, cases, prior):
    passed = excluded = novel = 0
    for row in rows:
        passed += all(cases[q].witness for q in row)
        excluded += any(cases[q].excluded for q in row)
        novel += any(q not in prior and cases[q].excluded for q in row)
    return passed, excluded, len(rows) - passed - excluded, novel


def by_position(rows, cases, prior):
    for k, column in enumerate(zip(*rows, strict=True)):
        values = [cases[q] for q in column]
        w, x, u = count(values)
        pair = sum(c.pair for c in values)
        sole = first = 0
        for row in rows:
            if cases[row[k]].excluded:
                sole += sum(cases[q].excluded for q in row) == 1
                first += not any(cases[q].excluded for q in row[:k])
        new = [q for q in column if q not in prior]
        yield (k + 1, w, pair, x - pair, x, u, sole, first, len(new),
               sum(cases[q].excluded for q in new), len(set(new)),
               sum(cases[q].excluded for q in set(new)))


def decision(rows, checks):
    if not rows:
        return "no test"
    if not any(c.excluded for c in rows):
        return "failed" if all(c.witness for c in rows) else "unresolved"
    if all(any(c.excluded for c in subset) for subset in checks):
        return "new exclusion, robust to checks"
    return "new exclusion, sensitive to checks"


def report(rows, cases, prior, shared, disjoint, blocks):
    indices = set(range(len(rows)))
    slots = Counter(q for row in rows for q in row)
    new = slots.keys() - prior
    fresh = no_prior_peak(new, prior)
    print("prior_final_quartets", len(prior))
    print("position witness pair joint_only excluded unresolved sole first new_slots new_X distinct_new distinct_new_X")
    for line in by_position(rows, cases, prior):
        print(*line)

    print("group windows all_witness any_X unresolved any_new_X")
    for name, group in (("all", indices), ("shared", shared), ("added", indices - shared),
                        ("disjoint", disjoint)):
        panel = [rows[i] for i in sorted(group)]
        print(name, len(panel), *windows(panel, cases, prior))

    print("new nominal_root_count:quartets", sorted(Counter(cases[q].roots for q in new).items()))
    for name, group in (("shared", shared), ("added", indices - shared)):
        complete = [i for i in sorted(group) if fresh.issuperset(rows[i])]
        print(name, "all_three_without_old_peaks", len(complete))
        if complete:
            i = complete[0]
            print(name, "first_example_one_based_in_42", i + 1, "witness_X_unresolved",
                  *count([cases[q] for q in rows[i]]))
    print("reuse slots distinct repeats distinct_witness distinct_X distinct_unresolved X_slots")
    for name, keys in (("all", set(slots)), ("old", slots.keys() & prior),
                       ("new", new), ("partial", new - fresh), ("no_old_peak", fresh)):
        n = sum(slots[q] for q in keys)
        print(name, n, len(keys), n - len(keys), *count([cases[q] for q in keys]),
              sum(slots[q] for q in keys if cases[q].excluded))
    for name, keys in (("old", slots.keys() & prior), ("new", new)):
        for status, subset in (("all", keys), ("excluded", [q for q in keys if cases[q].excluded])):
            print(name, status, "uses:number", sorted(Counter(slots[q] for q in subset).items()))
        repeated = [q for q in keys if len({blocks[i] for i, row in enumerate(rows) if q in row}) > 1]
        print(name, "cross_block distinct excluded", len(repeated), sum(cases[q].excluded for q in repeated))

    def check(name, group, allowed):
        distinct = {q for i in group for q in rows[i] if q in allowed}
        values = [cases[q] for q in distinct]
        print(name, len(group), sum(bool(set(rows[i]) & allowed) for i in group),
              len(values), *count(values))
        return values

    print("check windows covered distinct_new witness excluded unresolved")
    main = check("all", indices, new)
    checks = [check("no_old_peak", indices, fresh), check("disjoint", disjoint, new)]
    for k in sorted(set(blocks)):
        checks.append(check(f"omit_{5 + 29 * k}", {i for i in indices if blocks[i] != k}, new))
    print("incremental_check", decision(main, checks))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="S87M WAV and CSVs")
    parser.add_argument("experiments", type=Path, help="pinned experiments from #5519 and its parents")
    parser.add_argument("track", type=Path, help="S09 tracks from #5498")
    report(*lock(parser.parse_args()))
