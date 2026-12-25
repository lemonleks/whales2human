"""Which rows of the Dominica coda tables are one coda that two tags recorded? The list is coda-pairs.csv, the page coda-pairs.md.

  In a program:      sys.path.insert(0, "tools"); import coda_pairs
                     coda_pairs.other("S19A")     {line: lines of the same coda on other tags, ...}, both ways. The header of the file is line 1
                     coda_pairs.second("S19A")    lines to leave out so that every coda counts once. The first row of a coda stays, or the first in which no click is entered twice
  Any old program:   python3 tools/coda_pairs.py alike S19A.csv OUT.csv     writes a table to test it with. In the pairs that the usual rule misses the row to leave
                     out gets the clicks of the one that stays, so that "same number of clicks, every gap within 2 ms" finds them. Also for the two tables of S01
  The list again:    python3 tools/coda_pairs.py find S19A.csv DIALOGUES.csv DOMINICA.csv > tools/coda-pairs.csv

The tables: S19A is dswp-2014-2016-retagged-maor-2025.csv, S01 has sperm-whale-dialogues.csv ("dialogues") and DominicaCodas.csv ("DominicaCodas").
Python 3.11 or later, standard library only."""

import collections
import csv
import hashlib
import io
import itertools
import pathlib
import statistics
import sys

LIST = pathlib.Path(__file__).resolve().with_name("coda-pairs.csv")
FILES = {
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856": "S19A",
    "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2": "dialogues",
    "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45": "DominicaCodas",
}
CLOCKS = {("sw078a", "sw078b"): -1224.22}  # s. Too few codas alike to find it. @lazarevtill, #429
CLICK = 0.005  # s. The shifts of all clicks that count as shared lie in a window of this width
WIDE = 0.2  # s. How far that window may lie from the clock of the two tags: the way to one whale is longer, up to 300 m
SHARE = 0.6  # of the clicks of the shorter row
TWICE = 0.015  # s. Two marks closer than this are one click entered twice
COPIED = "nClicks", "Duration", "guy_coda_type", "decision_tree_coda_type", "CodaType"  # by `alike`, beside the gaps


def read(text):
    """Rows of a table with their click times. DominicaCodas has no times, there every coda starts at 0"""
    for line, r in enumerate(csv.DictReader(io.StringIO(text)), 2):
        n = int(float(r["nClicks"]))
        gaps = [g for g in (float(r.get(f"ICI{k}") or 0) for k in range(1, min(n, 41))) if g > 0]
        yield {
            "line": line,
            "tag": r.get("Tag") or r.get("REC", "")[:6],
            "clicks": list(itertools.accumulate(gaps, initial=float(r.get("TsTo") or 0))),
            "n": n,
            "gaps": gaps,
            "row": r,
        }


def usual(a, b):
    """The rule of most programs here"""
    return a["n"] == b["n"] and len(a["gaps"]) == len(b["gaps"]) > 0 and all(abs(x - y) <= 0.002 for x, y in zip(a["gaps"], b["gaps"]))


def click_twice(a, b):
    """The line of the row in which one click is entered twice, if only one of the two rows has that. A gap can also be exactly 0"""
    bad = [r["line"] for r in (a, b) if len(r["gaps"]) < min(r["n"], 41) - 1 or min(r["gaps"], default=1) < TWICE]
    return bad[0] if len(bad) == 1 else ""


def clock(first, second):
    """Seconds to add to the time of the first tag to get that of the second. From codas that look alike, at least four: click counts within one, the first four gaps within 4 ms.
    A line in time if one clock runs up to 20 millionths faster, else the middle"""
    alike = [
        (a["clicks"][0], b["clicks"][0] - a["clicks"][0])
        for a in first
        for b in second
        if abs(a["n"] - b["n"]) <= 1 and a["gaps"] and b["gaps"] and all(abs(x - y) <= 0.004 for x, y in zip(a["gaps"][:4], b["gaps"][:4]))
    ]
    near = max(([q for q in alike if abs(q[1] - d) < 0.4] for _, d in alike), key=len, default=[])
    if len(near) < 4:
        return None
    for _ in range(5):
        slope, middle = statistics.linear_regression(*zip(*near)) if len({t for t, _ in near}) > 1 else (1, 0)
        if abs(slope) > 2e-5:
            slope, middle = 0, statistics.median(d for _, d in near)
        near = [q for q in near if abs(q[1] - middle - slope * q[0]) < 0.1] or near
    return lambda t: middle + slope * t


def shared(a, b, offset):
    """At the shift with most clicks together: that shift, and which clicks of either row they are"""
    lags = sorted((y - x - offset, i, j) for i, x in enumerate(a["clicks"]) for j, y in enumerate(b["clicks"]) if abs(y - x - offset) <= WIDE)
    best, end = (0, 0.0, frozenset(), frozenset()), 0
    for k, (lag, *_) in enumerate(lags):
        while end < len(lags) and lags[end][0] <= lag + CLICK:
            end += 1
        one, two = (frozenset(q[m] for q in lags[k:end]) for m in (1, 2))
        if min(len(one), len(two)) > best[0]:
            best = min(len(one), len(two)), statistics.median(q[0] for q in lags[k:end]), one, two
    return best


def pairs(rows, wrong=0):
    """(first row, second row, clicks together, shift, part) for every coda that two tags of one day recorded. `part`: one of the rows holds another coda as well.
    With clocks set wrong by some seconds: how many pairs does chance make?"""
    tags = collections.defaultdict(list)
    for r in rows:
        tags[r["tag"]].append(r)
    for one, two in itertools.combinations(sorted(tags), 2):
        if one[:5] != two[:5]:
            continue
        known = CLOCKS.get((one, two))
        at = clock(tags[one], tags[two]) or (known and (lambda t, known=known: known))
        if not at:
            continue
        found = []
        for a, b in itertools.product(tags[one], tags[two]):
            offset = at(a["clicks"][0]) + wrong
            if abs(b["clicks"][0] - a["clicks"][0] - offset) < 3:
                many, shift, *which = shared(a, b, offset)
                if many >= max(3, SHARE * min(len(a["clicks"]), len(b["clicks"]))):
                    found.append((a, b, many, offset + shift, which))
        found.sort(key=lambda q: -q[2] / max(len(q[0]["clicks"]), len(q[1]["clicks"])))
        kept, parts = {}, []  # each row once, the best pair first
        for q in found:
            taken = [kept[r["line"]] for r in q[:2] if r["line"] in kept]
            if not taken:
                kept[q[0]["line"]] = kept[q[1]["line"]] = q
            elif len(taken) == 1:  # two codas in one row of the other tag: no click is shared by both
                side = 0 if taken[0][0] is q[0] else 1
                if not taken[0][4][side] & q[4][side]:
                    parts += [q, taken[0]]
        ends = {id(q) for q in parts}
        for q in sorted({id(q): q for q in [*kept.values(), *parts]}.values(), key=lambda q: (q[0]["line"], q[1]["line"])):
            yield *q[:4], id(q) in ends


def find(paths):
    texts = {FILES[hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()]: pathlib.Path(p).read_text("utf-8-sig") for p in paths}
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(
        ["table", "tag", "line", "other_tag", "other_line", "other_tag_later_s", "clicks", "other_clicks", "together", "part", "usual_rule", "click_twice"]
    )
    dominica = {r["row"]["codaNUM2018"]: r for r in read(texts["DominicaCodas"])}
    for table in "S19A", "dialogues", "DominicaCodas":
        for a, b, many, shift, part in pairs(read(texts["S19A" if table == "DominicaCodas" else table])):
            tags = a["tag"], b["tag"]
            if table == "DominicaCodas":  # it has no times, but the numbers of the codas
                a, b = (dominica.get(r["row"]["codaNUM2018"].split(".")[0]) for r in (a, b))
                many = ""
            if a and b:
                out.writerow(
                    [table, tags[0], a["line"], tags[1], b["line"], f"{shift:.3f}", a["n"], b["n"], many, int(part), int(usual(a, b)), click_twice(a, b)]
                )


def listed(table):
    with LIST.open(encoding="utf-8") as f:
        return [r | {k: int(r[k] or 0) for k in ("line", "other_line", "click_twice")} for r in csv.DictReader(f) if r["table"] == table]


def other(table):
    out = collections.defaultdict(set)
    for r in listed(table):
        out[r["line"]].add(r["other_line"])
        out[r["other_line"]].add(r["line"])
    return dict(out)


def behind(r):
    """The row of a pair to leave out"""
    return r["click_twice"] or max(r["line"], r["other_line"])


def second(table):
    return {behind(r) for r in listed(table)}


def alike(path, to):
    """In the missed pairs the number of clicks, the gaps, the length and the type of the row that stays go into the one to leave out. The times between pulses only where the number
    of clicks changes. Rows that hold two codas stay as they are"""
    data = pathlib.Path(path).read_bytes()
    table = FILES.get(hashlib.sha256(data).hexdigest()) or sys.exit(f"{path} is none of the published tables")
    lines = data.decode("utf-8").splitlines(keepends=True)
    head = next(csv.reader([lines[0].lstrip("\ufeff")]))
    missed = [(r["line"] + r["other_line"] - behind(r), behind(r)) for r in listed(table) if r["usual_rule"] == "0" and r["part"] == "0"]
    late = second(table)
    for stays, line in sorted(missed, key=lambda q: q[0] in late):  # of three rows of one coda first those beside the one that stays
        good, bad = (next(csv.reader([lines[n - 1]])) for n in (stays, line))
        n = [float(r[head.index("nClicks")]) for r in (good, bad)]
        for i, name in enumerate(head):
            if name in COPIED or name.startswith("ICI") or name.startswith("IPI") and n[0] != n[1]:
                bad[i] = good[i]
        text = io.StringIO()
        csv.writer(text, lineterminator=lines[line - 1][len(lines[line - 1].rstrip("\r\n")) :]).writerow(bad)
        lines[line - 1] = text.getvalue()
    pathlib.Path(to).write_bytes("".join(lines).encode("utf-8"))
    print(f"{to}: {table} with the same clicks in both rows of {len(missed)} pairs", file=sys.stderr)


if __name__ == "__main__":
    if sys.argv[1:2] == ["find"] and len(sys.argv) == 5:
        find(sys.argv[2:])
    elif sys.argv[1:2] == ["alike"] and len(sys.argv) == 4:
        alike(*sys.argv[2:])
    else:
        sys.exit(__doc__)
