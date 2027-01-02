"""Compare fully automatic four-buoy windows with the frozen #5493 selection."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
from scipy.spatial import cKDTree
import soundfile as sf


def load_reference(root):
    root = root.resolve()
    pins = {
        "close_lead.py": "dfb970eb2e8e09e99a918e73cdcb0dfa8a535af5d5cd1f3a521a7e30e43325d5",
        "close-lead.sha256": "c7e6f84aa17241fe5dc0b166a73761785de3896f06bd480d595c6394db8c6f37",
        "receiver-sign/links.py": "b1c0d24d81d419f0a1872057e2484d9c263defc0725f3e02518229f79ac7153b",
        "receiver-sign/receiver_sign.py": "bca9d3c1a15e9ebc68b9bbe2c82b6d71e5c795cc13a140aa5ff9481823eb7692",
    }
    for name, expected in pins.items():
        if sha256((root / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest() != expected:
            raise ValueError(f"changed #5493 file {name}")
    sys.path.insert(0, str(root / "receiver-sign"))
    import receiver_sign
    return receiver_sign


def detect(wav, lead, hashes):
    if wav.name != lead.WAV:
        raise ValueError("unexpected clip")
    lead.verify(wav, hashes)
    channels = []
    with sf.SoundFile(wav) as f:
        if (f.samplerate, f.channels, len(f)) != (lead.RATE, 4, 27090629):
            raise ValueError("unexpected WAV header")
        for k in (1, 2, 3, 0):
            f.seek(0)
            channels.append(lead.detect(f.read(270 * lead.RATE, dtype="float32")[:, k])[1])
    if list(map(len, channels)) != [6333, 6275, 6364, 6424]:
        raise ValueError("unexpected broadband peaks")
    return channels


def histories(table, lead):
    """Index #87's walk over sorted B ticks to make 80 reruns affordable."""
    points = [p for row in table.values() for p in row if max(p.x, p.y) <= 280 * lead.MS]
    if not points:
        return {}, set()
    # Chebyshev radius 140000 ticks = 1.4 s in B time and 400 ticks in either delay.
    coords = np.array(points, dtype=np.int64)
    ticks = coords[:, 0]
    radius = 1400 * lead.MS
    coords[:, 1:] *= radius // lead.TOL
    i, j = cKDTree(coords).query_pairs(radius, p=np.inf, output_type="ndarray").T
    earlier = ticks[i] < ticks[j]
    i, j = i[earlier], j[earlier]
    parent = np.full(len(points), -1, dtype=int)
    np.maximum.at(parent, j, i)
    # A tie at the latest qualifying B tick stops the walk. Never skip it.
    nearest = ticks[i] == ticks[parent[j]]
    parent[np.bincount(j[nearest], minlength=len(points)) != 1] = -1

    chain = np.arange(len(points))[:, None]
    for _ in range(3):
        prev = parent[chain[:, 0]]
        chain = np.column_stack((prev, chain))[prev >= 0]
    gaps = np.sort(np.diff(ticks[chain], axis=1), axis=1)
    lo, mid, hi = gaps.T
    ok = ((lo >= 400 * lead.MS) & (hi <= 1300 * lead.MS)
          & (20 * np.maximum(mid - lo, hi - mid) <= 3 * mid))
    valid = chain[ok]
    counts = Counter(ticks[valid[:, -1]].tolist())
    paths = {points[row[-1]].t: [points[k] for k in row]
             for row in valid if counts[points[row[-1]].t] == 1}
    return paths, {t for t, count in counts.items() if count > 1}


def finish(paths, a, links):
    four = [e for row in paths.values() if (e := links.confirmed(row, a)) is not None]
    inside = [e for e in four if 0 <= links.block(e) < 9]
    unique = links.unique_endpoints(inside)
    return four, inside, unique, links.supported(unique)


def digest(events):
    return sha256(json.dumps(events, separators=(",", ":")).encode()).hexdigest()


def automatic(channels, links):
    def build(data):
        return histories(links.lead.triples(data[:3], links.BOUNDS), links.lead)

    paths, ambiguous = build(channels)
    stages = finish(paths, channels[3], links)
    events = stages[-1]
    blocks = len(set(map(links.block, events)))
    print("BCDA", *map(len, channels))
    print("ambiguous unique confirmed in_range distinct_ends kept blocks")
    print(len(ambiguous), len(paths), *map(len, stages), blocks)
    print("automatic_sha256", digest(events), flush=True)
    direct, counts = links.candidates(channels, set(channels[0]))
    if direct != events or counts != (len(ambiguous), len(paths), len(stages[0]),
                                      len(stages[1]), *map(len, stages[1:]), blocks):
        raise ValueError("indexed search disagrees with #5493")

    print("direct_replay identical")
    print("shift_s", *links.SHIFTS)
    controls = []
    for family in ("C", "D", "A", "CDA"):
        row = []
        for seconds in links.SHIFTS:
            shifted = links.shifted(channels, family, seconds)
            moved = paths if family == "A" else build(shifted)[0]
            row.append(len(finish(moved, shifted[3], links)[-1]))
        controls.append(row)
        print(family, *row, "mean", sum(row) / len(row), "max", max(row), flush=True)
    gate = links.enough(len(events), blocks, controls)
    print("link_screen", gate, flush=True)
    return paths, ambiguous, stages, gate


def first_loss(event, paths, ambiguous, stages):
    last = event[0][-1]
    if last in ambiguous:
        return "ambiguous_BCD"
    if last not in paths:
        return "no_BCD"
    if tuple(zip(*(p.times() for p in paths[last]))) != event[:3]:
        return "changed_BCD"
    for stage, label in zip(stages, ("A", "range", "collision", "singleton"), strict=True):
        if event not in stage:
            return label
    raise ValueError("window survived")


def displaced(event, table, times, lead):
    """Trace the first change when walking the original triples backwards."""
    seq = [lead.Pulse(b, c - b, d - b) for b, c, d in zip(*event[:3], strict=True)]
    for k in (3, 2, 1):
        prior = lead.first(table, times, seq[k], True)
        if prior != [seq[k - 1]]:
            if not prior or prior[0].t <= seq[k - 1].t:
                raise ValueError("original predecessor missing from automatic search")
            return prior[0].t
    return None


def passes(common, original, automatic):
    return common > 0 and 5 * common >= 4 * original and 2 * common >= automatic


def compare(channels, ref, root, paths, ambiguous, stages, gate):
    links = ref.links
    marked, singles = links.references(root, channels[0])
    original, counts = links.candidates([marked, *channels[1:]], singles)
    disjoint = ref.disjoint(original)
    if ((len(marked), len(singles), len(disjoint)) != (467, 463, 39)
            or counts != (11, 121, 112, 102, 102, 100, 99, 7)
            or digest(original) != "081b451efa0e0242e73c9ef32893668dca85a8f54dbb1626947135bb6eb78256"):
        raise ValueError("changed reference")
    print("reference_sha256", digest(original))
    print("marked unique_B", len(marked), len(singles))
    print("reference_stages", *counts)
    old, auto = set(original), set(stages[-1])
    common, lost, added = old & auto, old - auto, auto - old
    print("old automatic matched lost added")
    print(len(old), len(auto), len(common), len(lost), len(added))
    print("changed_at_same_last_B", len({e[0][-1] for e in lost} & {e[0][-1] for e in added}))
    failures = Counter(first_loss(e, paths, ambiguous, stages) for e in lost)
    print("first_loss", sorted(failures.items()))
    peaks = set(marked)
    table = links.lead.triples(channels[:3], links.BOUNDS)
    times = list(table)
    blockers = [displaced(e, table, times, links.lead) for e in lost]
    moved = [t for t in blockers if t is not None]
    if peaks.intersection(moved):
        raise ValueError("a marked B peak cannot be a new predecessor")
    print("lost_with_newer_predecessor distinct_blocking_B", len(moved), len(set(moved)))
    extra = Counter(len(peaks.intersection(e[0])) for e in added)
    print("added_with_0_to_4_marked_B", *(extra[k] for k in range(5)))
    print("added_marked_last_B", sum(e[0][-1] in peaks for e in added))
    for name, rows in (("lost", lost), ("added", added)):
        for e in sorted(rows, key=lambda e: e[0][-1])[:3]:
            detail = first_loss(e, paths, ambiguous, stages) if name == "lost" else "new"
            print(name, "block", links.block(e), "B_mark_mask",
                  "".join(str(int(t in peaks)) for t in e[0]), detail)

    kept = len(auto.intersection(disjoint))
    print("disjoint recovered total", kept, len(disjoint))
    print("block_index old automatic matched omit_recovered_pct omit_shared_pct")
    stable = True
    for k in range(9):
        a, b, c = (sum(links.block(e) == k for e in rows) for rows in (old, auto, common))
        n, m, hits = len(old) - a, len(auto) - b, len(common) - c
        stable &= passes(hits, n, m)
        print(k, a, b, c, round(100 * hits / n, 3), round(100 * hits / m, 3) if m else "NA")
    print("identical", old == auto)
    print("full_fractions", passes(len(common), len(old), len(auto)))
    print("all_omissions", stable)
    print("disjoint_screen", kept * 5 >= 4 * len(disjoint))
    print("practical_substitute", gate and stable and kept * 5 >= 4 * len(disjoint)
          and passes(len(common), len(old), len(auto)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wav", type=Path)
    parser.add_argument("reference", type=Path, help="experiments directory from #5493")
    parser.add_argument("--annotations", type=Path, help="directory with both S87M CSVs")
    args = parser.parse_args()
    ref = load_reference(args.reference)
    lead = ref.links.lead
    hashes = {name: h for h, name in (line.split(maxsplit=1) for line in
              (args.reference / "close-lead.sha256").read_text().splitlines() if line.strip())}
    channels = detect(args.wav, lead, hashes)
    result = automatic(channels, ref.links)
    if args.annotations is not None:
        for name in lead.TASKS:
            lead.verify(args.annotations / name, hashes)
        compare(channels, ref, args.annotations, *result)


if __name__ == "__main__":
    main()
