"""Independent decimal reconstruction and exact conflict search. Standard library only."""
import ast
import csv
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import sys

INPUT = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
TAGS = "106a 106b 114a 114b 119a 119b 061b 078a 078b 078c 085a 090a 090b".split()
END = {"119b":31580, "119a":33440, "090a":36851, "090b":32455, "078c":16346, "078a":35570}
MS2 = D(".002")


def read(path, shorten=False):
    assert sha256(path.read_bytes()).hexdigest() == INPUT
    rec, time, self_mark = {}, {}, set()
    with path.open(encoding="utf-8-sig") as file:
        fields = next(csv.reader([next(file)]))
        for i, line in enumerate(file, 2):
            k = line.split(",", 1)[0].strip('"')[2:6]
            if k not in TAGS:
                continue
            row = dict(zip(fields, next(csv.reader([line])), strict=True))
            rec[i] = k
            if row["Whale"] == "1":
                self_mark.add(i)
            time[i] = [D(row["TsTo"])]
            count = 5 if shorten and i == 3514 else int(row["nClicks"])
            for p in range(1, count):
                time[i].append(time[i][-1] + D(row["ICI"+str(p)]))
    return rec, time, self_mark


def pairs(rec, time):
    delta = {}
    starts = defaultdict(list)
    for i, t in time.items():
        gaps = [b-a for a, b in zip(t[:4], t[1:5])]
        if len(gaps) == 4 and min(gaps) > 0:
            delta[i] = gaps
            starts[rec[i]].append(i)
    links = []
    for left, right in combinations(TAGS, 2):
        if left[:3] != right[:3]:
            continue
        offsets = Counter()
        match = {}
        for i in starts[left]:
            for j in starts[right]:
                if max(abs(x-y) for x, y in zip(delta[i], delta[j])) < MS2:
                    match[i, j] = round(time[j][0]-time[i][0])
                    offsets[match[i, j]] += 1
        winners = [k for k in offsets if offsets[k] == max(offsets.values()) and offsets[k] >= 5]
        if len(winners) == 1:
            links += [ij for ij in match if match[ij] == winners[0]]
    assert len(links) == 273 and len({k for ij in links for k in ij}) == 546
    veto = {i for ij in links for i in ij if any(
        abs(x-y) < MS2 for j in time if i != j and rec[i] == rec[j]
        for x in time[i][:5] for y in time[j])}
    return links, veto


def options(mode, data, links, veto):
    rec, time, wearer = data
    fast = {i for ij in links for i in ij if time[i][4]-time[i][0] < D(".500")}
    choices = []
    for i, j in links:
        if (i in fast) != (j in fast) or (mode not in ("marks", "outer") and {i, j}&veto):
            continue
        count = len({i, j}&wearer)
        if count != 1 and mode in ("fixed", "both", "neither") and count != {"both":2, "neither":0}.get(mode):
            continue
        for a, b in ((i, j), (j, i)):
            if count == 1 and mode not in ("free", "outer") and a not in wearer:
                continue
            if min(time[a][0], time[b][0]) < D("15.4"):
                continue
            if time[a][4] < END[rec[a]] and time[b][4]+35 < END[rec[b]]:
                choices.append((a, b))
    return choices, fast


def close(time, i, j):
    if (time[j][0], j) < (time[i][0], i):
        i, j = j, i
    return time[j][4] <= time[i][4]+35


def make_graph(data, choices, fast):
    rec, time, _ = data
    edges = []
    for (a, b), (c, d) in combinations(choices, 2):
        if rec[a] != rec[c] or rec[b] != rec[d] or (a in fast) == (c in fast):
            continue
        if abs(time[d][4]-time[b][4]) <= 900 and not close(time, b, d):
            edges.append((a, b, c, d) if a in fast else (c, d, a, b))
    return sorted(edges)


def independent_max(edges, data):
    """Each vertex is a whole comparison. Color compatible vertices differently."""
    rec, time, _ = data
    used, listener = defaultdict(int), defaultdict(int)
    for k, e in enumerate(edges):
        for i in e:
            used[i] |= 1<<k
        for i in (e[1], e[3]):
            listener[i] |= 1<<k
    # Both orientations of a link share the original source row IDs.
    # Only listener endpoints on the same tag also impose a temporal veto.
    conflict = used.copy()
    for b, d in combinations(listener, 2):
        if rec[b] == rec[d] and close(time, b, d):
            conflict[b] |= listener[d]
            conflict[d] |= listener[b]
    full = (1<<len(edges))-1
    adjacent = [full ^ (conflict[b]|conflict[d]|used[a]|used[c]) for a, b, c, d in edges]
    assert all(not (neighbors >> k & 1) for k, neighbors in enumerate(adjacent))
    best = []

    def visit(remaining, chosen):
        nonlocal best
        if len(chosen) > len(best):
            best = chosen
        available = remaining
        color, order = 0, []
        # Each color is a set of mutually incompatible comparisons.
        # Searching backwards bounds the remaining prefix by its last color.
        while remaining:
            color += 1
            pool = remaining
            while pool:
                bit = pool & -pool
                k = bit.bit_length()-1
                remaining ^= bit
                pool &= remaining & ~adjacent[k]
                order.append((k, color))
        for k, upper in reversed(order):
            if len(chosen)+upper <= len(best):
                break
            visit(available & adjacent[k], chosen+[k])
            available ^= 1<<k

    visit(full, [])
    return [edges[i] for i in best]


def signature(values):
    out = sha256()
    for value in sorted(values):
        out.update(("%s\n" % ",".join(str(x) for x in value)).encode("ascii"))
    return out.hexdigest()


DAYS = ("106", "114", "119", "061", "078", "085", "090")


def validate(witness, edges, data):
    """Check actual solutions without relying on search adjacency."""
    rec, time, wearer = data
    used, arrivals, uncertain = set(), defaultdict(list), set()
    for e in witness:
        assert e in edges and len(set(e)) == 4 and used.isdisjoint(e)
        used.update(e)
        for i, j in (e[:2], e[2:]):
            arrivals[rec[j]].append((time[j][0], j, time[j][4]))
            if (i in wearer) == (j in wearer):
                uncertain.add(tuple(sorted((i, j))))
    for group in arrivals.values():
        times = [t for _, _, t in sorted(group)]
        assert all(y-x > 35 for x, y in zip(times, times[1:]))
    return uncertain


def maxima(edges, data):
    by_day = defaultdict(list)
    for edge in edges:
        by_day[data[0][edge[0]][:3]].append(edge)
    assert set(by_day) <= set(DAYS)
    counts = []
    for day in DAYS:
        found = independent_max(by_day[day], data)
        validate(found, by_day[day], data)
        counts.append(len(found))
    return counts


def challenge(data, by_panel):
    """Post hoc implications conditional on #14's published outcome."""
    rec, time, _ = data
    march = {mode: [e for e in edges if rec[e[0]][:3] == "078"]
             for mode, edges in by_panel.items()}
    for mode in ("primary", "marks", "free", "outer"):
        fast = sorted({e[:2] for e in march[mode]})
        print("19 March", mode, "possibilities", len(march[mode]), "fast", fast)
    for mode in ("primary", "marks"):
        assert {e[:2] for e in march[mode]} == {(1350, 1501)}
        assert {rec[e[0]][:3] for e in by_panel[mode]} == {"119", "078", "090"}
    for mode in ("free", "outer"):
        assert {e[:2] for e in march[mode]} == {(1350, 1501), (1501, 1350)}
    assert all(len(set(e) & data[2]) == 1 for e in march["primary"])
    assert rec[1350] == "078a" and rec[1501] == "078c"
    april_fast = {e[:2] for e in by_panel["primary"] if rec[e[0]][:3] == "119"}
    assert april_fast and all(set(pair) <= data[2] for pair in april_fast)
    print("29 April distinct fast links in comparisons, all double credits",
          len({tuple(sorted(x)) for x in april_fast}))
    controls = sorted({e[2:] for e in march["primary"]})
    assert controls == [(1368, 1503), (1396, 1509)]
    for a, b in controls:
        assert a not in data[2] and b not in data[2]
        print("slower", (a, b), "fifth mark difference (s)", time[b][4]-time[1501][4])
    for omit in ((1350, 1501), *controls, controls[0]+controls[1]):
        left = [e for e in march["primary"] if set(omit).isdisjoint(e)]
        print("19 March omit", omit, "remaining alternatives", len(left))
        assert len(left) == int(omit in controls)
    root = Path(__file__).resolve().parents[2]
    report = (root/"theories/current/paired-descent.md").read_text(encoding="utf-8")
    plan = (root/"experiments/paired-descent-plan.md").read_text(encoding="utf-8")
    assert "rows **1350/1501**, was a false alarm" in report
    assert "| 2015-03-19 · 078a/c | 11 | 0/1 | 0/3 | 0/1 |" in report
    assert "a positive difference on every date" in " ".join(plan.split())
    fast_hit = 0  # Conditional on the original role, timing and published false alarm.
    print("19 March possible differences", [fast_hit-s for s in (0, 1)])
    assert max(fast_hit-s for s in (0, 1)) <= 0


def main(path, certificate):
    base = read(path)
    original, veto = pairs(*base[:2])
    lines = certificate.read_text(encoding="utf-8").splitlines()
    assert lines[:2] == ["link digest "+signature(original), "dates "+" ".join(DAYS)]
    by_panel = {}
    for mode in ("fixed", "both", "neither", "primary", "free", "marks", "outer", "five"):
        data, rows, blocked = base, original, veto
        if mode == "five":
            data = read(path, True)
            rows, blocked = pairs(*data[:2])
            assert set(rows) == set(original) and blocked == veto
        choices, fast = options(mode, data, rows, blocked)
        edges = make_graph(data, choices, fast)
        by_panel[mode] = edges
        counts = maxima(edges, data)
        total, dates = sum(counts), sum(n > 0 for n in counts)
        nlinks = len({frozenset(pair) for pair in choices})
        line = f"{mode} links {nlinks} directions {len(choices)} edges {len(edges)} by date"
        row = lines.index(f"{line} {' '.join(map(str, counts))} total {total} dates {dates}")
        assert lines[row+1] == f"hashes {signature(choices)} {signature(edges)}"
        print(mode, "by date", *counts, "total", total, "dates", dates)
        if mode in ("fixed", "primary"):
            cursor = row+3
            witness = []
            for d, n in zip(DAYS, counts):
                if not n:
                    continue
                tag, day, example = lines[cursor].split(" ", 2)
                group = ast.literal_eval(example)
                assert tag == "witness" and day == d and len(group) == n
                assert all(data[0][e[0]][:3] == d for e in group)
                assert lines[cursor+1] == f"without {d} {total-n} pairs on {dates-1} dates"
                cursor += 2
                witness.extend(group)
            validate(witness, edges, data)
        if mode == "fixed":
            fixed = total
        if mode == "primary":
            header, raw = lines[cursor].split(" ten-pair witness ")
            target = ast.literal_eval(raw)
            disputed = validate(target, edges, data)
            assert len(target) == 10 and len({data[0][e[0]][:3] for e in target}) == 3
            # At most 'fixed' pairs can contain only original single credits.
            assert len(disputed) == 10-fixed and header == f"minimum disputed links {10-fixed}"
            print("minimum", len(disputed), "disputed links for ten on three dates")
            for k, pair in enumerate(sorted(disputed), 1):
                rest = [e for e in edges if set(pair).isdisjoint(e)]
                n = maxima(rest, data)
                matches, days = sum(n), sum(i > 0 for i in n)
                assert lines[cursor+k] == f"omit {pair} pairs {matches} dates {days}"
                assert matches >= 10 and days == 3
            print("individual deletions verified", len(disputed))
    challenge(base, by_panel)
    print("All catalogue, graph, maximum and witness checks passed.")


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) not in (2, 3):
        raise SystemExit("Use python3 -IB role_check.py S01.csv [role-results.txt]")
    default = Path(__file__).with_name("role-results.txt")
    main(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else default)
