"""Recount T-4206 edges and exact shuffle means without importing the scorer."""
import csv
import hashlib
import io
import json
import math
import subprocess
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import fmean

PIN = "34c5f5b107269ce2d2b4ea72fefae4b7247a8393"


def table(blob, sha):
    assert hashlib.sha256(blob).hexdigest() == sha
    yield from csv.DictReader(io.StringIO(blob.decode("utf-8-sig"), newline=""))


def pinned(name, sha):
    return table(subprocess.run(["git", "show", f"{PIN}:{name}"],
                                check=True, capture_output=True).stdout, sha)


def make_date(label):
    day, month, year = label.split("-")
    return f"{year}-{dict([('מרץ', '03'), ('מאי', '05')]).get(month, month).zfill(2)}-{day.zfill(2)}"


def is_wearer(row):
    return Decimal(row["Focal"] or "0") == Decimal(1) and Decimal(row["Whale"] or "0") == Decimal(1)


def five(row):
    return row["guy_coda_type"] == "5R1" and Decimal(row["nClicks"] or 0) == 5


def pair_expectation(shapes):
    ordered = sorted(shapes)
    n = len(ordered)
    return math.fsum((2 * index + 1 - n) * value for index, value in enumerate(ordered)) / math.comb(n, 2)


def chronology(path):
    obs = dict(enumerate(table(path.read_bytes(), "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"), 2))
    copies = pinned("tools/coda-pairs.csv", "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
    shared = pinned("tools/shared-clicks.csv", "6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2")
    bad = pinned("experiments/s19a-rows/rows.csv", "cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494")
    groups = []
    faults = {int(row["line"]) for row in bad}
    marks = {int(row[col]) for row in shared if row["table"] == "S19A"
             for col in ("line", "other_line")}
    for row in copies:
        if row["table"] == "S19A":
            a, b = (int(row[col]) for col in ("line", "other_line"))
            if is_wearer(obs[a]) and is_wearer(obs[b]):
                faults.update((a, b))
            component = {a, b}
            overlapping = [g for g in groups if g & component]
            for existing in overlapping:
                groups.remove(existing)
                component |= existing
            groups.append(component)

    for component in groups:
        by_tag = defaultdict(list)
        for line in component:
            by_tag[obs[line]["Tag"]].append(line)
        for lines in by_tag.values():
            if len(lines) > 1:
                faults.update(lines)
    wearers = {line: row for line, row in obs.items() if is_wearer(row)}
    picks = defaultdict(lambda: defaultdict(int))
    for row in wearers.values():
        tag = row["Tag"]
        if tag and tag != "sw133b" and five(row):
            picks[make_date(row["Date"])][tag] += 1
    selected = {day: sorted(tags, key=lambda t: (-tags[t], t))[0] for day, tags in picks.items()}
    recs = defaultdict(dict)
    for line, row in wearers.items():
        day = make_date(row["Date"])
        tag, rec, bout = (row[k] for k in ("Tag", "REC", "Bout"))
        if tag == selected.get(day) and rec.strip() and bout.strip():
            recs[day, tag, rec, bout][line] = Decimal(row["TsTo"])
    return obs, recs, faults, marks


def recount(obs, recs, faults):
    daily = defaultdict(dict)
    for scope, ledger in recs.items():
        earliest = min(ledger.values())
        starts = sorted((time, line) for line, time in ledger.items())
        time_lines = defaultdict(list)
        for start, line in starts:
            time_lines[start].append(line)
        clean = defaultdict(dict)
        def block(time):
            return (time - earliest) // 60
        for line, time in ledger.items():
            row = obs[line]
            if line in faults or not five(row):
                continue
            intervals = [Decimal(row[f"ICI{i}"] or "NaN") for i in range(1, 41)]
            if any(not gap.is_finite() or gap < Decimal("0.015") for gap in intervals[:4]):
                continue
            if any(gap.is_finite() and gap > 0 for gap in intervals[4:]):
                continue
            end = time + sum(intervals[:4])
            if scope[1] == "sw106a" and end >= 30625:
                continue
            shape = math.log(float(intervals[3])) - math.log(float(intervals[0]))
            clean[block(time)][line] = (shape, end)
        for pos in range(1, len(starts)):
            a_time, a = starts[pos - 1]
            b_time, b = starts[pos]
            group = clean[block(a_time)]
            if len(group) < 3 or a not in group or b not in group:
                continue
            if len(time_lines[a_time]) != 1 or len(time_lines[b_time]) != 1:
                continue
            if b_time - a_time > 30 or group[a][1] >= b_time:
                continue
            d = abs(group[a][0] - group[b][0])
            rival = pair_expectation([value for value, _ in group.values()])
            daily[scope[0]][a, b] = (*scope[1:], int(block(a_time)), len(group), d, rival)
    return daily


def verify(data, published):
    dates = sorted(date for date, edges in data.items() if len(edges) >= 2)
    assert published["dates"] == dates
    assert published["edge_count"] == sum(len(data[date]) for date in dates)
    encountered = set()
    for date, tag, rec, bout, block, a, b, n, observed, rival, weight, improvement in published["cases"]:
        edge = (a, b)
        assert edge not in encountered
        encountered.add(edge)
        t, r, h, k, count, obs, null = data[date][edge]
        assert (t, r, h, k, count) == (tag, rec, bout, block, n), edge
        assert abs(observed - obs) < 1e-12 and abs(rival - null) < 1e-12, edge
        edge_weight = 1 / (len(dates) * len(data[date])) if date in dates else 0
        assert abs(weight - edge_weight) < 1e-12 and abs(improvement - (null - obs)) < 1e-12
    assert encountered == {edge for edges in data.values() for edge in edges}
    if dates:
        means = [
            fmean(fmean(value[col] for value in data[date].values()) for date in dates)
            for col in (-2, -1)
        ]
        assert abs(published["actual"] - means[0]) < 1e-12
        assert abs(published["rival"] - means[1]) < 1e-12
        assert abs(published["gain"] - (means[1] - means[0])) < 1e-12
    return len(dates), len(encountered)


def main():
    path = Path(sys.argv[1])
    obs, recs, faults, shared = chronology(path)
    # Obtain the scorer's cases for comparison, never as inputs to the recount.
    replay = json.loads(subprocess.run(
        [sys.executable, "-I", "-B", str(Path(__file__).with_name("score.py")),
         str(path), "--audit", "-"], check=True, capture_output=True,
        encoding="utf-8").stdout)
    for label, banned in (("primary", faults | shared), ("restored", faults)):
        dates, cases = verify(recount(obs, recs, banned), replay[label])
        print(f"CHECK_PASS {label} dates={dates} cases={cases} edge_null_and_weight_agree")


if __name__ == "__main__":
    main()
