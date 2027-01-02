"""Lock candidate histories using only the broadband detector from #87."""

from bisect import bisect_left, bisect_right
from collections import Counter
import csv
from pathlib import Path
import sys

import soundfile as sf

EXPERIMENTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXPERIMENTS))
import close_lead as lead

HZ = lead.RATE
BOUNDS = [ms * lead.MS for ms in lead.LIMITS[0]]
SHIFTS = [s for s in range(-10, 11) if s]


def broadband(root):
    hashes = {name: digest for digest, name in
              (line.split(maxsplit=1) for line in (EXPERIMENTS / "close-lead.sha256")
               .read_text().splitlines() if line.strip())}
    for name in (lead.WAV, *lead.TASKS):
        lead.verify(root / name, hashes)
    channels = []
    with sf.SoundFile(root / lead.WAV) as f:
        if (f.samplerate, f.channels, len(f)) != (HZ, 4, 27090629):
            raise ValueError("unexpected Norway audio")
        for c in (1, 2, 3, 0):
            f.seek(0)
            # #834 uses the second output, before #87's spectral cut.
            channels.append(lead.detect(f.read(270 * HZ, dtype="float32")[:, c])[1])
    return channels


def references(root, peaks):
    with (root / lead.TASKS[0]).open(encoding="utf-8-sig", newline="") as src:
        boxes = [(round(float(r["onset"]) * HZ), round(float(r["offset"]) * HZ))
                 for r in csv.DictReader(src) if r["species"] == "sperm whale"]
    hits = [peaks[bisect_left(peaks, a - 200):bisect_right(peaks, b + 200)]
            for a, b in boxes]
    counts = Counter(t for row in hits for t in row)
    singles = {row[0] for row in hits if len(row) == 1 and counts[row[0]] == 1}
    if (len(boxes), len(counts), sum(len(x) > 1 for x in hits)) != (527, 467, 2):
        raise ValueError("changed #834 marked peaks")
    return sorted(counts), singles


def block(event):
    return (event[0][-1] // HZ - 5) // 29


def supported(events):
    counts = Counter(map(block, events))
    return [e for e in events if counts[block(e)] >= 2]


def unique_endpoints(events):
    used = Counter((k, times[-1]) for e in events for k, times in enumerate(e))
    return [e for e in events if all(used[k, ts[-1]] == 1 for k, ts in enumerate(e))]


def confirmed(seq, a):
    shift = lead.fourth(seq, a, BOUNDS[3])
    if shift is None:
        return None
    times = tuple(lead.window(a, p.t + shift, lead.TOL)[0] for p in seq)
    if any(abs(t - p.t) > BOUNDS[3] for t, p in zip(times, seq)):
        return None
    return (*zip(*(p.times() for p in seq)), times)


def candidates(channels, singles):
    counts = Counter()
    paths = lead.histories(lead.triples(channels[:3], BOUNDS), 4, counts)
    four = [e for seq in paths.values() if (e := confirmed(seq, channels[3])) is not None]
    inside = [e for e in four if 0 <= block(e) < 9]
    clear = [e for e in inside if e[0][-1] in singles]
    unique = unique_endpoints(clear)
    events = supported(unique)
    return events, (counts["ambiguous4"], len(paths), len(four), len(inside),
                    len(clear), len(unique), len(events), len(set(map(block, events))))


def shifted(channels, family, seconds):
    return [sorted((t + seconds * HZ) % (270 * HZ) for t in times) if key in family else times
            for key, times in zip("BCDA", channels, strict=True)]


def enough(n, groups, controls):
    return (n >= 20 and groups >= 3 and
            all(n > max(row) and n * len(row) >= 5 * sum(row) for row in controls))


def lock(root):
    channels = broadband(root)
    print("broadband BCDA", *map(len, channels))
    channels[0], singles = references(root, channels[0])
    print("marked B peaks, unambiguous", len(channels[0]), len(singles))
    events, counts = candidates(channels, singles)
    if counts[:2] != (11, 121):
        raise ValueError("changed #834 histories")
    print("ambiguous histories, unique, A confirmed, in range, clear B, distinct ends, kept, blocks")
    print(*counts)
    print("shifts_s", *SHIFTS)
    controls = []
    for family in ("C", "D", "A", "CDA"):
        row = [len(candidates(shifted(channels, family, s), singles)[0]) for s in SHIFTS]
        controls.append(row)
        print(family, *row, "mean", sum(row) / len(row), "max", max(row))
    if not enough(len(events), counts[-1], controls):
        print("Linkage unresolved. Peak order not scored.")
        return []
    print("Link screen passed")
    return events
