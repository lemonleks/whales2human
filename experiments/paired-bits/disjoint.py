"""Reproduce the existing result and test disjoint controls at the sample level."""

import csv
import hashlib
import math
import sys
from contextlib import redirect_stdout
from collections import Counter
from decimal import Decimal as D
from io import StringIO
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
sys.path.insert(0, str(EXP))
import paired_bits as original  # noqa: E402
import check_bits  # noqa: E402
import recount_quiet as independent  # noqa: E402

DEPLOY = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
FAULTS = "2d242b05a197c5f1ded51ba5e954e2a51449c26ae0b501f3f56786501e67a9f2"
SHIFTS = (-120, 0, 120)
BLOCKS = [(-40, 0), (20, 40)]
POST = [(-20, 0), (20, 40)]


def read(path, sha):
    if hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != sha:
        raise ValueError(path)
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def tag(m):
    return "sw" + m.day[2:4] + "_" + m.tag[2:]


def onset(m):
    return math.ceil(10 * m.onset)


def usable(m, deploy, faults):
    t = onset(m)
    row = deploy[tag(m)]
    if not (
        (D(row["on_whale_s"]) + 30) * 10 <= t - 160
        and (D(row["off_whale_s"]) - 30) * 10 >= t + 160
    ):
        return False
    return not any(
        f["tag"] == tag(m)
        and (D(f["start_s"]) - 1) * 10 < t + 160
        and (D(f["end_s"]) + 1) * 10 >= t - 160
        for f in faults
    )


def samples(pair, shift, periods):
    return {
        (tag(m), onset(m) + shift + j)
        for m in pair
        for lo, hi in periods
        for j in range(lo, hi)
    }


def overlaps(p, s, q, t, blocks):
    # Independent interval comparison, not based on set intersection.
    return any(
        tag(a) == tag(b)
        and max(onset(a) + s + i, onset(b) + t + j)
        < min(onset(a) + s + k, onset(b) + t + end)
        for a in p
        for b in q
        for i, k in blocks
        for j, end in blocks
    )


def screen(pairs, valid, restrict, periods=BLOCKS):
    need = 6 * sum(b - a for a, b in periods)
    all_cues = set().union(*(samples(p, 0, periods) for p in pairs))
    used = set()
    keep = []
    drop = Counter()
    for i, p in enumerate(pairs):
        if i not in valid:
            drop["sensor"] += 1
            continue
        removed = set().union(*(samples(p, s, periods) for s in (-120, 120)))
        triplet = removed | samples(p, 0, periods)
        if restrict:
            assert bool(removed & all_cues) == any(
                overlaps(p, s, q, 0, periods) for q in pairs for s in (-120, 120)
            )
            if removed & all_cues:
                drop["cue"] += 1
                continue
            assert bool(triplet & used) == any(
                overlaps(p, s, pairs[j], t, periods)
                for j in keep
                for s in SHIFTS
                for t in SHIFTS
            )
            if triplet & used:
                drop["other"] += 1
                continue
            assert len(triplet) == need
        keep.append(i)
        used.update(triplet)
    if restrict:
        assert len(used) == len(keep) * need
    print(
        "drop sensor/cue/other",
        *(drop[k] for k in ("sensor", "cue", "other")),
        "kept",
        len(keep),
    )
    return keep


def block(d, grouped):
    return "adjacent" if grouped and d in ("2015-03-31", "2015-04-01") else d


def score(data, start, grouped):
    bydate = {}
    for d in sorted({z[0] for z in data}):
        train = [
            (cue, seq[start], seq[start + 1])
            for day, _, _, cue, seq in data
            if block(day, grouped) != block(d, grouped)
        ]
        test = [
            (cue, seq[start], seq[start + 1])
            for day, _, _, cue, seq in data
            if day == d
        ]

        def loss(entry, extra):
            c, x, y = entry
            targets = [v for cue, u, v in train if u == x and (not extra or c == cue)]
            return math.log2((len(targets) + 2) / (targets.count(y) + 0.5))

        def avg(extra, flag):
            return mean(loss(z, extra) for z in test if z[0] == flag)

        base = mean(avg(False, c) for c in (False, True))
        aug = mean(avg(True, c) for c in (False, True))
        # Verify against a second implementation using complete training counts.
        for extended, expected in [(False, base), (True, aug)]:
            counts = Counter((c if extended else None, x, y) for c, x, y in train)
            totals = Counter((c if extended else None, x) for c, x, _ in train)
            total = 0
            for c, x, y in test:
                key = (c if extended else None, x)
                total += (2 if c else 1) * math.log2(
                    (2 * totals[key] + 4) / (2 * counts[key + (y,)] + 1)
                )
            assert abs(3 * total / (4 * len(test)) - expected) < 1e-12
        bydate[d] = (len(test) // 3, base, aug, base - aug)
    gain = mean(v[-1] for v in bydate.values())
    if not grouped:
        assert abs(original.evaluate(data, start)[3] - gain) < 1e-12
    return bydate, gain


def main(table, folder):
    deploy = {
        r["tag"]: r for r in read(EXP / "behaviour-labels/deployments.csv", DEPLOY)
    }
    faults = read(EXP / "pressure-faults/faults.csv", FAULTS)
    pairs = list(original.candidates(table))
    data = list(original.rows(table, folder))
    assert len(data) == 3 * len(pairs) == 153
    with redirect_stdout(StringIO()):
        alternative = independent.select(table)
        seq = list(check_bits.records(EXP / "recount_quiet.py", table, folder))
    assert [(a.line, b.line, a.onset, b.onset) for a, b in pairs] == [
        (i, j, t, u) for _, _, _, t, u, i, j in alternative
    ]
    assert len(seq) == len(data)
    for (_, _, _, cue, states), (_, flag, *bits) in zip(data, seq):
        assert cue == flag and states == tuple(int(2 * a + b) for a, b in bits)
    print("independent selection and state matches", len(pairs), len(data))
    days = sorted({p[0].day for p in pairs})
    for periods in (POST, BLOCKS):
        print(
            "post only" if periods == POST else "combined",
            "references any-tag both-tags",
        )
        for day in days:
            same = [p for p in pairs if p[0].day == day]
            count = Counter()
            for p in same:
                for s in (-120, 120):
                    hits = [
                        len(
                            {
                                a
                                for a, _ in samples(p, s, periods)
                                & samples(q, 0, periods)
                            }
                        )
                        for q in same
                    ]
                    count[max(hits)] += 1
            print(day, 2 * len(same), count[1] + count[2], count[2])
    all_ids = set(range(len(pairs)))
    valid = {
        i for i, p in enumerate(pairs) if all(usable(m, deploy, faults) for m in p)
    }
    for label, valid_ids, restrict in [
        ("original", all_ids, False),
        ("sensor", valid, False),
        ("disjoint", all_ids, True),
        ("both", valid, True),
    ]:
        print(label)
        keep = screen(pairs, valid_ids, restrict)
        subset = [z for i in keep for z in data[3 * i : 3 * i + 3]]
        for grouped in (False, True):
            n = len({block(z[0], grouped) for z in subset})
            if n < 2:
                print("inconclusive", n)
                continue
            post, gain = score(subset, 1, grouped)
            pre, placebo = score(subset, 0, grouped)
            print(
                "joined" if grouped else "by date",
                "blocks",
                n,
                "date n base aug gain placebo",
            )
            for day, (size, base, aug, diff) in post.items():
                print(day, size, *(f"{v:.8f}" for v in (base, aug, diff, pre[day][-1])))
            print(
                "equal date gain/placebo",
                f"{gain:.8f}",
                f"{placebo:.8f}",
                "descriptive only" if n < 3 else "supported",
            )
    print("post hoc checks")
    flagged = {
        int(r["line"])
        for r in read(
            EXP / "s19a-rows/rows.csv",
            "cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494",
        )
    }
    print(
        "pairs touching listed count faults",
        sum(any(m.line in flagged for m in p) for p in pairs),
    )
    print("post blocks only")
    keep = screen(pairs, valid, True, POST)
    reduced = [z for i in keep for z in data[3 * i : 3 * i + 3]]
    for grouped in (False, True):
        n = len({block(z[0], grouped) for z in reduced})
        print("joined" if grouped else "by date", "blocks", n)
        if n > 1:
            per, gain = score(reduced, 1, grouped)
            print(
                "post-only gain",
                f"{gain:.8f}",
                "descriptive only" if n < 3 else "supported",
            )
            for day, (size, base, aug, diff) in per.items():
                print(day, size, *(f"{v:.8f}" for v in (base, aug, diff)))
    print("all sample checks and loss checks passed")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
