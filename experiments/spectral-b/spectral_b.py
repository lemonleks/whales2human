"""Test #87's spectral selection on B alone outside the calibration minute."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import random
from statistics import median
import sys

import soundfile as sf

START, STOP = 60, 270
BLOCKS = range(2, 9)


def load(root):
    path = root.resolve() / "automatic-windows" / "automatic_windows.py"
    digest = sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if digest != "b95d49b5a0911d941f9b25bb8d96fe3f15293a932bea97b947e5e16a11b4cb0e":
        raise ValueError("changed #5516 scorer")
    sys.path.insert(0, str(path.parent))
    import automatic_windows
    return automatic_windows, automatic_windows.load_reference(root)


def reset(wav, lead):
    hz = lead.RATE
    broad = []
    with sf.SoundFile(wav) as f:
        if (f.samplerate, f.channels, len(f)) != (hz, 4, 27090629):
            raise ValueError("unexpected WAV header")
        for k in (1, 2, 3, 0):
            f.seek(START * hz)
            good, peaks = lead.detect(f.read((STOP - START) * hz, dtype="float32")[:, k])
            broad.append([t + START * hz for t in peaks])
            if k == 1:
                spectral = [t + START * hz for t in good]
    return broad, [spectral, *broad[1:]]


def shift(channels, family, seconds, hz):
    def rotate(t):
        return (t + (seconds - START) * hz) % ((STOP - START) * hz) + START * hz

    return [sorted(map(rotate, ch)) if key in family else ch
            for key, ch in zip("BCDA", channels, strict=True)]


def draws(broad, spectral, hz):
    groups = defaultdict(list)
    for t in broad:
        groups[t // hz].append(t)
    size = Counter(t // hz for t in spectral)
    rng = random.Random(5516)
    for _ in range(100):
        yield sorted(t for s in range(START, STOP) for t in rng.sample(groups[s], size[s]))


def search(data, audit, links):
    table = links.lead.triples(data[:3], links.BOUNDS)
    paths, ambiguous = audit.histories(table, links.lead)
    # Exclude early endpoints before checking for collisions on the other receivers.
    paths = {t: row for t, row in paths.items() if t >= 63 * links.HZ}
    stages = audit.finish(paths, data[3], links)
    return paths, ambiguous, stages


def lock(name, data, audit, links):
    paths, ambiguous, stages = search(data, audit, links)
    events = stages[-1]
    groups = len(set(map(links.block, events)))
    print(name, "BCDA", *map(len, data), "windows", len(events), "blocks", groups)
    print(name, "sha256", audit.digest(events), flush=True)
    controls = []
    for family in ("C", "D", "A", "CDA"):
        row = []
        for seconds in links.SHIFTS:
            moved = shift(data, family, seconds, links.HZ)
            if family == "A":
                result = audit.finish(paths, moved[3], links)
            else:
                result = search(moved, audit, links)[2]
            row.append(len(result[-1]))
        controls.append(row)
        print(name, family, *row, "mean", sum(row) / len(row), "max", max(row), flush=True)
    gate = links.enough(len(events), groups, controls)
    print(name, "link_screen", gate)
    return set(events), gate, (paths, ambiguous, stages)


def restrict(name, events, pools, links):
    inside = [e for e in events if links.block(e) in BLOCKS]
    present = [e for e in inside if all(pool.issuperset(ts)
               for pool, ts in zip(pools, e, strict=True))]
    kept = links.supported(present)
    print(name, "original in_blocks present supported", len(events), len(inside), len(present), len(kept))
    return set(kept)


def reference(root, broad, audit, ref):
    links = ref.links
    full = links.broadband(root)
    full[0], singles = links.references(root, full[0])
    old, counts = links.candidates(full, singles)
    subset = ref.disjoint(old)
    if (counts != (11, 121, 112, 102, 102, 100, 99, 7) or len(subset) != 39
            or audit.digest(old) != "081b451efa0e0242e73c9ef32893668dca85a8f54dbb1626947135bb6eb78256"):
        raise ValueError("changed #5493 reference")
    pools = list(map(set, broad))
    return (restrict("reference", old, pools, links),
            restrict("disjoint", subset, pools, links))


def evaluate(name, result, old, subset, audit, links):
    events, gate, trace = result
    hits = len(events & old)
    kept = len(events & subset)
    print(name, "matches missing additions disjoint_hits", hits, len(old - events), len(events - old), kept)
    print(name, "first_loss", sorted(Counter(
        audit.first_loss(e, *trace) for e in old - events
    ).items()))
    ok = audit.passes(hits, len(old), len(events))
    print("omit_block original automatic matches")
    for k in BLOCKS:
        a, b = ({e for e in group if links.block(e) != k} for group in (old, events))
        print(k, len(a), len(b), len(a & b))
        ok &= audit.passes(len(a & b), len(a), len(b))
    print(name, "substitute", gate and ok and bool(subset) and 5 * kept >= 4 * len(subset))


def mechanism(broad, spectral, old, base, cut, audit, links):
    screened, _, trace = cut
    lead = links.lead
    required = {t for e in old for t in e[0]}
    good = set(spectral[0])
    viable = {e for e in old if good.issuperset(e[0])}
    print("required_B distinct kept", len(required), len(required & good))
    print("windows_with_0_to_4_required_B", *(sum(len(good.intersection(e[0])) == n
                                                for e in old) for n in range(5)))
    print("all_four_B", len(viable), "recovered", len(screened & old))
    print("both gained lost neither", len(old & base & screened), len(old & screened - base),
          len(old & base - screened), len(old - base - screened))

    lost = (old & base) - screened
    print("lost_matches", sorted(Counter(
        audit.first_loss(e, *trace) if e in viable else "missing_B" for e in lost
    ).items()))

    table = lead.triples(broad[:3], links.BOUNDS)
    times = list(table)
    blocked = {e: t for e in old - base if (t := audit.displaced(e, table, times, lead)) is not None}
    unique = set(blocked.values())
    print("first_blockers distinct removed", len(unique), len(unique - good))
    print("interrupted removed_first lost_required", len(blocked),
          sum(t not in good for t in blocked.values()), len(blocked.keys() - viable))
    slim = {t: table[t] for t in spectral[0]}
    times = list(slim)
    outcomes = Counter()
    residual = Counter()
    restored = {}
    for e, first in blocked.items():
        if e not in viable:
            continue
        blocker = audit.displaced(e, slim, times, lead)
        if blocker is not None:
            outcomes["same" if blocker == first else "other"] += 1
        elif e in screened:
            outcomes["match"] += 1
            if first not in restored:
                data = [sorted([*spectral[0], first]), *spectral[1:]]
                restored[first] = set(search(data, audit, links)[2][-1])
            outcomes["broken_by_reinsertion"] += int(e not in restored[first])
        else:
            outcomes["clear_but_missing"] += 1
            residual[audit.first_loss(e, *trace)] += 1
    print("interrupted_with_all_B same other clear_but_missing match broken_by_reinsertion")
    print(*(outcomes[k] for k in ("same", "other", "clear_but_missing", "match", "broken_by_reinsertion")))
    print("clear_but_missing", sorted(residual.items()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="S87M WAV and CSVs")
    parser.add_argument("reference", type=Path, help="experiments from #5493 and #5516")
    parser.add_argument("--automatic-only", action="store_true")
    args = parser.parse_args()
    audit, ref = load(args.reference)
    links = ref.links
    wav = args.directory / links.lead.WAV
    hashes = {name: h for h, name in (line.split(maxsplit=1) for line in
              (args.reference / "close-lead.sha256").read_text().splitlines() if line.strip())}
    links.lead.verify(wav, hashes)
    broad, spectral = reset(wav, links.lead)
    print("shift_s", *links.SHIFTS)
    base = lock("broad", broad, audit, links)
    cut = lock("spectral", spectral, audit, links)
    controls = [search([b, *broad[1:]], audit, links)[2][-1]
                for b in draws(broad[0], spectral[0], links.HZ)]
    print("thinned_sha256", audit.digest(controls), flush=True)
    if args.automatic_only:
        return

    old, subset = reference(args.directory, broad, audit, ref)
    evaluate("broad", base, old, subset, audit, links)
    evaluate("spectral", cut, old, subset, audit, links)
    scores = [len(old.intersection(row)) for row in controls]
    sizes = list(map(len, controls))
    hits = len(old & cut[0])
    wins = sum(hits > x for x in scores)
    print("thinned_windows min median max", min(sizes), median(sizes), max(sizes))
    print("thinned_hits min median max", min(scores), median(scores), max(scores))
    print("strict_wins", wins, "improved", hits > len(old & base[0]) and wins >= 95)
    mechanism(broad, spectral, old, base[0], cut, audit, links)


if __name__ == "__main__":
    main()
