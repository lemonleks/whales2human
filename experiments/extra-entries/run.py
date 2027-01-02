"""One recorder per linked scene. Exact limits for both directional scores."""

from collections import Counter, defaultdict
from csv import DictReader
from decimal import Decimal as D
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import prod
from pathlib import Path
import sys


def checked(path, digest, normalize=False):
    data = Path(path).read_bytes()
    if normalize:
        data = data.replace(b"\r\n", b"\n")
    if sha256(data).hexdigest() != digest:
        raise ValueError(path)
    return data


def source(data, mask, pairs, split=None):
    raw = checked(
        data, "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
    )
    flags = checked(
        mask, "8e37ba3e6ee9938286cc255be0a5fd07067fd8aa4b0393c8978e9968c1655f1d"
    )
    links = checked(
        pairs, "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b", True
    )
    # Verify a fixed grammar and read literal bytes only. No deserialization.
    assert flags[:5] == bytes.fromhex("80035d7100") and len(flags) == 7694
    bits = []
    offset = 5
    for n in (1000, 1000, 1000, 840):
        chunk = flags[offset : offset + 2 * n + 2]
        assert chunk[0] == 40 and chunk[-1] == 101 and chunk[1:-1:2] == b"K" * n
        bits.extend(chunk[2:-1:2])
        offset += len(chunk)
    assert flags[offset:] == b"." and set(bits) == {0, 1}
    recording = split(raw) if split else {}
    calls = defaultdict(list)
    for line, (r, flag) in enumerate(
        zip(DictReader(raw.decode().splitlines()), bits, strict=True), 2
    ):
        t = D(r["TsTo"])
        assert t.is_finite() and r["REC"]
        role = int(r["Whale"]) if r["Whale"].isdigit() else 0
        n = int(r["nClicks"])
        gaps = []
        if line not in (52, 129) and 3 <= n <= 29:
            gaps = [D(r[f"ICI{k}"]) for k in range(1, n)]
            if not all(x.is_finite() and x >= D(".015") for x in gaps):
                gaps = []
        calls[recording.get(line, r["REC"])].append((t, line, role, flag, tuple(gaps)))
    blocks = []
    for rec, rows in sorted(calls.items()):
        last = None
        for row in sorted(rows):
            if last is None or row[0] - last >= 12:
                blocks.append((rec[:6], []))
            blocks[-1][1].append(row)
            last = row[0]
    lookup = {r[1]: k for k, (_, rows) in enumerate(blocks) for r in rows}
    groups = [{k} for k in range(len(blocks))]
    count = 0
    for r in DictReader(links.decode().splitlines()):
        if r["table"] != "dialogues":
            continue
        count += 1
        a, b = lookup[int(r["line"])], lookup[int(r["other_line"])]
        assert blocks[a][0] == r["tag"] and blocks[b][0] == r["other_tag"]
        joined = groups[a] | groups[b]
        for k in joined:
            groups[k] = joined
    scenes = []
    for i, group in enumerate(groups):
        if i != min(group):
            continue
        options = defaultdict(list)
        for k in sorted(group):
            tag, rows = blocks[k]
            options[tag].append(rows)
        days = {s[2:5] for s in options}
        assert len(days) == 1
        scenes.append((days.pop(), dict(options)))
    print(
        "listed",
        len(bits),
        "flags",
        sum(bits),
        "links",
        count,
        "REC",
        len(calls),
        "blocks",
        len(blocks),
        "scenes by versions",
        sorted(Counter(len(o) for d, o in scenes).items()),
        "panels",
        prod(len(o) for d, o in scenes),
    )
    return scenes


def entry(rows, lo, hi):
    active = []
    for t, line, role, flag, gaps in rows:
        if lo < t < hi:
            active = [(s, r) for s, r in active if s > t - 2]
            prev = {r for s, r in active}
            if len(prev) == 1 and role not in prev:
                return 1
            active.append((t, role))
    return 0


def eligible(tag, rows, guard, coverage, counts):
    for s, line, role, flag, gaps in rows:
        counts["all"] += 1
        if not gaps:
            counts["shape"] += 1
            continue
        e = s + sum(gaps)
        lo, hi = s - coverage - 5, e + coverage + 5
        if not (rows[0][0] <= lo and hi <= rows[-1][0]):
            counts["edge"] += 1
            continue
        skip = {"sw078c": 16346, "sw091a": 6432}.get(tag)
        if skip is not None and lo <= skip <= hi:
            counts["skip"] += 1
            continue
        span = [(t, r) for t, idx, r, bit, g in rows if lo <= t <= hi]
        if len(set(t for t, r in span)) < len(span) or any(r <= 0 for t, r in span):
            counts["tie/role"] += 1
            continue
        before = entry(rows, s - guard - 5, s - guard)
        after = entry(rows, e + guard, e + guard + 5)
        counts["flags" if flag else "controls"] += 1
        yield line, flag, tuple(map(F, gaps)), after - before


def close(x, y):
    if len(x) != len(y):
        return False
    sx, sy = sum(x), sum(y)
    return all(abs(a * sy - b * sx) * 20 <= sx * sy for a, b in zip(x, y))


def evaluate(scenes, guard, both=False, common=False):
    counts = Counter()
    out = []
    examples = {}
    for day, options in scenes:
        scene = []
        for tag, blocks in options.items():
            n, m = 0, 0
            raw = delta = F(0)
            for block in blocks:
                events = list(
                    eligible(tag, block, guard, D(".205") if common else guard, counts)
                )
                for line, flag, gaps, score in events:
                    if not flag:
                        continue
                    n += 1
                    raw += score
                    controls = [
                        z
                        for _, f, g, z in events
                        if not f and close(gaps[:-1], g[:-1] if both else g)
                    ]
                    if controls:
                        value = score - F(sum(controls), len(controls))
                        m += 1
                        counts["matched"] += 1
                        counts["uses"] += len(controls)
                        delta += value
                        examples.setdefault(
                            (value > 0) - (value < 0), (line, len(controls), str(value))
                        )
                    else:
                        counts["unmatched"] += 1
            scene.append(((n, raw), (m, delta)))
        out.append((day, scene))
    print("g", guard, "drop both", both, "common coverage", common)
    print("before choosing one recorder per scene", dict(sorted(counts.items())))
    print(
        "matched examples sign (line, reference count, contrast)",
        dict(sorted(examples.items())),
    )
    return out


def limits(sets):
    bounds = {0: (F(0), F(0))}
    empty = 1
    for options in sets:
        nxt = {}
        empty *= sum(n == 0 for n, z in options)
        for n, z in options:
            for k, (lo, hi) in bounds.items():
                a, b = nxt.get(n + k, (lo + z, hi + z))
                nxt[n + k] = min(a, lo + z), max(b, hi + z)
        bounds = nxt
    return bounds, empty


def verify(sets):
    bounds, empty = limits(sets)
    totals = defaultdict(list)
    for choices in product(*sets):
        totals[sum(n for n, z in choices)].append(sum((z for n, z in choices), F(0)))
    assert bounds == {k: (min(v), max(v)) for k, v in totals.items()}
    assert empty == len(totals.get(0, []))


def summarize(out, label, details=False):
    ok = True
    for j in (0, 1):
        sets = [[pair[j] for pair in options] for day, options in out]
        bounds, empty = limits(sets)
        if details:
            variable = [s for s in sets if len(s) > 1]
            for i in range(0, len(variable), 6):
                verify(variable[i : i + 6])
            unique = [list(set(s)) for s in sets]
            if prod(map(len, unique)) <= 100000:
                verify(unique)
            print(
                "all denominators",
                j,
                " ".join(f"{n}:{lo},{hi}" for n, (lo, hi) in sorted(bounds.items())),
            )
        nonempty = [n for n in bounds if n]
        if not nonempty:
            print(label, j, "undefined empty", empty)
            ok = False
            continue
        lo = min(bounds[n][0] / n for n in nonempty)
        hi = max(bounds[n][1] / n for n in nonempty)
        print(
            label,
            j,
            "n",
            min(nonempty),
            max(nonempty),
            "empty",
            empty,
            "limits",
            lo,
            hi,
            f"{float(lo):+.6f}",
            f"{float(hi):+.6f}",
        )
        ok &= lo > 0 and not empty
    return ok


def group(d):
    return "090+091" if d in ("090", "091") else d


if __name__ == "__main__":
    scenes = source(*sys.argv[1:])
    ok = True
    for guard in (D(0), D(".205")):
        out = evaluate(scenes, guard)
        ok &= summarize(out, "all", True)
        for day in sorted({d for d, v in out}):
            summarize([(d, v) for d, v in out if d == day], "day " + day)
        for skip in sorted({group(d) for d, v in out}):
            ok &= summarize(
                [(d, v) for d, v in out if group(d) != skip], "omit " + skip
            )
    print("robust positive across both guards and omissions", bool(ok))
    for guard in (D(0), D(".205")):
        summarize(evaluate(scenes, guard, both=True), "drop both")
    summarize(evaluate(scenes, D(0), common=True), "intersection g=0")
