"""Read the three archives without R or third-party packages.

Primitive column offsets from T-5551 (field_check.py, eugeneasib/whales2human
76ab5669c6d1b111f4d9af3c18a5caccc57ca170), following T-3375. Reconstruct
both exposure windows and response eligibility independently.
"""
import gzip
import hashlib
import math
import struct
import sys
from collections import defaultdict, namedtuple
from itertools import permutations
from pathlib import Path

MINUTE = 60_000
BLOCKS = [
    ("sw05_199a", "sw05_199b", "sw05_199c"),
    ("sw17_182a", "sw17_182b"),
    ("sw17_186a", "sw17_186b"),
    ("sw19_241a", "sw19_241b"),
    ("sw19_244a", "sw19_245a"),
    ("sw19_254a", "sw19_255b", "sw19_255c"),
    ("sw19_259a", "sw19_259b"),
]
TAGS = {t for group in BLOCKS for t in group}


def read(path, digest, start, size):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError(f"Unexpected digest for {path.name}")
    with gzip.open(path) as f:
        f.seek(start)
        return f.read(size)


def strings(data, offset, n):
    for _ in range(n):
        kind, length = struct.unpack_from(">Ii", data, offset)
        if kind % 256 != 9 or not -1 <= length <= 255:
            raise ValueError("Unexpected string")
        offset += 8
        yield data[offset:offset + max(0, length)].decode("ascii")
        offset += max(0, length)


def minutes(folder):
    old = read(folder / "Manuscript_mtab_etab.Rd",
               "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
               0, 2753550)
    # S148M Tag_ID, Start_UTC, nBUZZ, depth_first, Session.
    for tag, stamp, count, depth, session in zip(
            strings(old, 218226, 26165), struct.unpack_from(">26165d", old, 8822),
            struct.unpack_from(">26165d", old, 1919007),
            struct.unpack_from(">26165d", old, 872367), strings(old, 2337663, 26165),
            strict=True):
        if session == "Baseline" and math.isfinite(count):
            yield tag, stamp, depth
    new = read(folder / "Supplementary_data.Rdata",
               "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
               0, 2622396)
    # S160W ind, datetime, BUZZ_pres, depth_first, fitBool_baseline.
    tags = list(strings(new, 212724, 17))
    for code, stamp, flag, depth, baseline in zip(
            struct.unpack_from(">17710i", new, 141854),
            struct.unpack_from(">17710d", new, 64),
            struct.unpack_from(">17710d", new, 779807),
            struct.unpack_from(">17710d", new, 1275856),
            struct.unpack_from(">17710i", new, 2551523), strict=True):
        if baseline == 1 and math.isfinite(flag):
            yield tags[code - 1], stamp, depth


def events(folder):
    # S2648R event table, ind factor, GMTtime and label.
    off = 527381899
    data = read(folder / "experiment_clean.RData",
                "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9",
                off, 534988669 - off)
    pos = data.index(struct.pack(">II", 16, 44), 16 + 4*53567, 527596981 - off)
    tags = list(strings(data, pos + 8, 44))
    for code, stamp, label in zip(
            struct.unpack_from(">53567i", data, 16),
            struct.unpack_from(">53567d", data, 528025533 - off),
            strings(data, 528882697 - off, 53567), strict=True):
        if label == "BUZZ" and math.isfinite(stamp):
            yield tags[code - 1], round(stamp * 1000)



Minute = namedtuple("Minute", "utc cell pre x late change")


def covered(good, phase, t):
    """Does the entire [t,t+M) lie in available native minutes?"""
    u = t - (t - phase) % MINUTE
    return u in good and (u == t or u + MINUTE in good)


def state(level, previous, buzz):
    return ((level >= 100) + (level >= 500),
            -1 if level - previous <= -10 else int(level - previous >= 10),
            int(buzz))


def sample(folder, prior_only=False):
    good = defaultdict(dict)
    for tag, stamp, depth in minutes(folder):
        if tag in TAGS and math.isfinite(depth):
            tick = round(stamp * 1000)
            if tick in good[tag]:
                raise ValueError("Duplicate native minute")
            good[tag][tick] = depth
    phase = {}
    for tag in TAGS:
        phase[tag], = {t % MINUTE for t in good[tag]}

    # Bin each BUZZ start directly on each possible B grid.
    flags = defaultdict(set)
    for tag, tick in events(folder):
        if tag in TAGS:
            for p in set(phase.values()):
                flags[tag, p].add(tick - (tick - p) % MINUTE)

    pairs = {}
    for i, group in enumerate(BLOCKS):
        for a, b in permutations(group, 2):
            rows = []
            z, partner, own = good[b], flags[a, phase[b]], flags[b, phase[b]]
            for t in sorted(z):
                first, prev, future = t - 2*MINUTE, t - MINUTE, t + MINUTE
                if first not in z or prev not in z or future not in z:
                    continue
                if not all(covered(good[a], phase[a], u) for u in (prev, future)):
                    continue
                cell = state(z[t], z[prev], prev in own)
                pre = state(z[prev], z[first], first in own or (not prior_only and prev in own))
                rows.append(Minute(t, cell, pre, int(prev in partner),
                                   int(future in partner), z[future] - z[t]))
            pairs[i, a, b] = rows
    return pairs


def inventory(pairs):
    print("group source target rows X L Y5 Y10 Y20")
    for (group, a, b), rows in pairs.items():
        print(group, a, b, len(rows), sum(r.x for r in rows), sum(r.late for r in rows),
              *(sum(r.change <= -d for r in rows) for d in (5, 10, 20)))


if __name__ == "__main__":
    inventory(sample(Path(sys.argv[1])))
