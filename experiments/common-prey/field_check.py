"""Recount the two field contrasts from three pinned XDR files (Python 3.11+).

Only inspect primitive columns. The 2019 factor and event offsets follow
T-3375, experiments/buzz-key/recount.py. Run with the input directory.
"""
import gzip
import hashlib
import math
import statistics
import struct
import sys
from collections import Counter, defaultdict
from fractions import Fraction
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


def sample(folder, with_starts=False):
    good = defaultdict(dict)
    for tag, stamp, depth in minutes(folder):
        if tag in TAGS:
            t = round(stamp * 1000)
            if t in good[tag] or not math.isfinite(depth):
                raise ValueError("Missing depth or duplicate timestamp")
            good[tag][t] = depth
    phase = {}
    for tag in TAGS:
        phase[tag], = {t % MINUTE for t in good[tag]}

    # Assign all buzz starts to B's grid by integer remainders.
    marks = defaultdict(set)
    for tag, t in events(folder):
        if tag in TAGS:
            for p in set(phase.values()):
                marks[tag, p].add(t - (t - p) % MINUTE)
    pairs = {}
    for i, group in enumerate(BLOCKS):
        for a, b in permutations(group, 2):
            rows = []
            for t in good[b]:
                if t - MINUTE not in good[b] or t + MINUTE not in good[b]:
                    continue
                u = t - (t - phase[a]) % MINUTE
                if u not in good[a] or (u < t and u + MINUTE not in good[a]):
                    continue
                near = int(abs(good[a][u] - good[b][t]) <= 100)
                own = marks[b, phase[b]]
                row = (int(t - MINUTE in own), int(t in own), near,
                       int(t in marks[a, phase[b]]), int(t + MINUTE in own))
                rows.append((t, *row) if with_starts else row)
            pairs[i, a, b] = rows
    return pairs


def check(pairs, depth):
    # Tabulate each held direction by observed patterns. Sum errors as fractions.
    counts = {k: Counter((u, v, z if depth else 0, x, y) for u, v, z, x, y in rows)
              for k, rows in pairs.items()}
    print("depth", depth, "n", sum(c.total() for c in counts.values()),
          "positive", sum(sum(k[-1]*n for k, n in c.items()) for c in counts.values()))
    print("first_tag rows targets cues fallbacks depth_close unsplit split gain")
    scores = []
    for i, group in enumerate(BLOCKS):
        train = Counter()
        for (j, _, _), c in counts.items():
            if i != j:
                train.update(c)
        rows = pos = cues = fallback = near = 0
        directions = []
        for a, b in permutations(group, 2):
            c = counts[i, a, b]
            loss0 = loss1 = 0
            for (u, v, z, x, y), n in c.items():
                table = [[train[u, v, z, k, h] for h in (0, 1)] for k in (0, 1)]
                p = Fraction(sum(row[1] for row in table) + 1, sum(map(sum, table)) + 2)
                if min(map(sum, table)) < 5:
                    q = p
                    fallback += n
                else:
                    q = Fraction(table[x][1] + 1, sum(table[x]) + 2)
                loss0 += n * (y - p)**2
                loss1 += n * (y - q)**2
                rows += n
                pos += n*y
                cues += n*x
                near += n*z
            directions.append((loss0 / c.total(), loss1 / c.total()))
        base, split = map(statistics.mean, zip(*directions))
        print(group[0], rows, pos, cues, fallback, near,
              *(f"{float(v):.12f}" for v in (base, split, base - split)))
        scores.append((base, split))
    base, split = map(statistics.mean, zip(*scores))
    print("TOTAL", *(f"{float(v):.15f}" for v in (base, split, base - split)))


if __name__ == "__main__":
    data = sample(Path(sys.argv[1]))
    for use_depth in (False, True):
        check(data, use_depth)
