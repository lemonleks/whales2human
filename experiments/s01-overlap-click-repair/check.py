"""Recount the geometry and repeat cells without importing the scorer."""
import csv
import hashlib
import json
import subprocess
import sys
from collections import defaultdict
from decimal import Decimal, DecimalException
from fractions import Fraction
from pathlib import Path
from statistics import mean

INPUT = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
TAGS = ("114b", "119b", "061b", "078a", "085a", "090b")
MS = 10**6


def distances(focal, offsets, start):
    moved = [start + x for x in offsets]
    matrix = [[abs(x - y) for y in moved] for x in focal]
    if sum(d <= 2 * MS for row in matrix for d in row) >= 2:
        return ()
    return tuple(min(row) for x, row in zip(focal, matrix) if start <= x <= moved[-1])


def is_high(real, simulated, width):
    values = [sum(width - min(width, d) for d in trial) for trial in [real, *simulated]]
    return 2 * sum(x < values[0] for x in values[1:]) > sum(x != values[0] for x in values[1:])


def near(gaps1, gaps2, rule):
    return len(gaps1) == len(gaps2) and all(rule(x, y) for x, y in zip(gaps1, gaps2))


def bands(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != INPUT:
        raise ValueError("Unexpected dialogue input")
    data, unusable, alternate = defaultdict(list), set(), defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        columns = {field: i for i, field in enumerate(next(reader))}
        for line, row in enumerate(reader, 2):
            field = lambda key: row[columns[key]]
            rec, role = field("REC"), field("Whale").strip()
            tag = rec[2:6]
            if tag[:3] not in {t[:3] for t in TAGS}:
                continue
            try:
                t = int(Decimal(field("TsTo")).scaleb(9))
            except (ValueError, DecimalException, OverflowError):
                unusable.add(rec)
                continue
            offsets, gaps = [0], []
            try:
                for i in range(1, int(field("nClicks"))):
                    gap = int(Decimal(field(f"ICI{i}")).scaleb(9))
                    if gap <= 0:
                        raise ValueError("unordered clicks")
                    offsets.append(offsets[-1] + gap)
                    gaps.append(gap)
            except (ValueError, DecimalException, KeyError, OverflowError):
                offsets, gaps = [0], []
            if role == "1" and len(gaps) >= 3:
                alternate[tag[:3], len(gaps)].append((tag, gaps))
            data[rec].append((t, line, role, offsets, gaps))

    for rec, rows in sorted(data.items()):
        tag = rec[2:6]
        if rec in unusable or tag not in TAGS:
            continue
        rows.sort()
        focal = [i for i, row in enumerate(rows) if row[2] == "1"]
        used = set()
        for p_ix, b_ix, n_ix in zip(focal, focal[1:], focal[2:]):
            p, b, n = (rows[i] for i in (p_ix, b_ix, n_ix))
            start, span = b[0], b[3][-1]
            if p[0] + p[3][-1] >= start or start + span >= n[0]:
                continue
            if b[0] - p[0] > 8000 * MS or n[0] - b[0] > 8000 * MS:
                continue
            touching = [
                i for i, (t, _, _, offsets, gaps) in enumerate(rows)
                if i != b_ix and t <= start + span and (not gaps or t + offsets[-1] >= start)
            ]
            if len(touching) != 1:
                continue
            a_ix = touching[0]
            a = rows[a_ix]
            if not a[2] or a[2] == "1" or not start < a[0] < start + span or a[0] + a[3][-1] >= n[0]:
                continue
            if any(not row[2] for row in rows if p[0] <= row[0] <= n[0]):
                continue
            quartet = (p, b, a, n)
            if any(sum(row[0] == mark[0] for row in rows) != 1 for mark in quartet):
                continue
            if any(len(mark[4]) < 3 or min(mark[4]) < 15 * MS for mark in quartet):
                continue
            if any(alt != tag and near(mark[4], gaps, lambda x, y: abs(x-y) < 2 * MS)
                   for mark in (p, b, n) for alt, gaps in alternate[tag[:3], len(mark[4])]):
                continue
            if near(b[4], a[4], lambda x, y: abs(x-y) <= 2 * MS):
                continue

            observed = a[0] - start
            real = distances(b[3], a[3], observed)
            decile = observed * 10 // span
            simulated = [
                distances(b[3], a[3], span * position // 100)
                for position in range(max(1, decile * 10), min(100, decile * 10 + 10))
            ]
            simulated = [trial for trial in simulated if len(trial) == len(real)]
            if len(real) < 2 or len(simulated) < 3:
                continue
            forward, backward = (
                near(b[4], mark[4], lambda x, y: Fraction(max(x, y), min(x, y)) <= Fraction(23, 20))
                for mark in (n, p)
            )
            marks = {p_ix, b_ix, a_ix, n_ix}
            disjoint = used.isdisjoint(marks)
            if disjoint:
                used |= marks
            yield tag, is_high(real, simulated, 20 * MS), is_high(real, simulated, 10 * MS), forward, backward, disjoint


def replay(path):
    totals = {mode: {tag: [[0, 0, 0], [0, 0, 0]] for tag in TAGS}
              for mode in ("primary", "disjoint", "ten_ms")}
    for tag, high, high_ten, forward, prior, disjoint in bands(path):
        for mode, selected, included in (("primary", high, True), ("ten_ms", high_ten, True),
                                         ("disjoint", high, disjoint)):
            if included:
                cell = totals[mode][tag][selected]
                cell[0] += 1
                cell[1] += int(forward)
                cell[2] += int(prior)
    result = json.loads(subprocess.check_output(
        [sys.executable, "-I", str(Path(__file__).with_name("score.py")), str(path)], text=True
    ))
    for mode, counts in totals.items():
        assert result["modes"][mode]["counts_low_high"] == counts, (mode, counts)
        minimum = 1 if mode == "disjoint" else 5
        supported = [(low, high) for low, high in counts.values() if min(low[0], high[0]) >= minimum]
        deltas = [Fraction(hf-hb, hn) - Fraction(lf-lb, ln)
                  for (ln, lf, lb), (hn, hf, hb) in supported]
        assert result["modes"][mode]["dates"] == len(deltas), mode
        assert result["modes"][mode]["net"] == (float(mean(deltas)) if deltas else None), mode
    print("Independent date cells and contrasts agree.")


if __name__ == "__main__":
    replay(Path(sys.argv[1]))
