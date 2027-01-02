"""Independent recount with rational coordinates and connected components."""

from collections import Counter, defaultdict
import csv
from datetime import datetime
from fractions import Fraction as Q
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
NEAR_TIME = Q(3, 10)
NEAR_LAG = Q(3, 50)


def read(suffix):
    path = f"experiments/hawaii-codas{suffix}.csv"
    data = subprocess.check_output(["git", "show", f"{BASE}:{path}"]).decode("utf-8")
    return list(csv.DictReader(StringIO(data, newline="")))


def components(graph):
    pending = set(graph)
    while pending:
        block = set()
        frontier = {min(pending)}
        while frontier:
            block.update(frontier)
            frontier = {neighbor for node in frontier for neighbor in graph[node]} - block
        pending.difference_update(block)
        yield block


def paired_labels(judges):
    graph = {(side, i): set() for side, arm in enumerate(judges) for i in arm}
    for i, (t1, h1, _) in judges[0].items():
        for j, (t2, h2, _) in judges[1].items():
            if abs(t1 - t2) < NEAR_TIME and abs(h1 - h2) < NEAR_LAG:
                graph[0, i].add((1, j))
                graph[1, j].add((0, i))
    for block in components(graph):
        if len(block) == 2:
            yield tuple(i for _, i in sorted(block))


def edges_for(marks, picks, ratio):
    time_matches, source_matches = set(), set()
    for ordinal, start, lag in picks:
        if max(abs(start - point[0]) for point in marks) < NEAR_TIME:
            time_matches.add(ordinal)
            if max(abs(lag / ratio - point[1]) for point in marks) < NEAR_LAG:
                source_matches.add(ordinal)
    return time_matches, source_matches


def match_status(count, picked, size, rows):
    if count is None:
        return "count disagreement"
    if size > 2:
        return "ambiguous assignment"
    if not picked:
        return "no directional match"
    row = rows[next(iter(picked))]
    gate = Q(row["likely"]) >= Q(1, 2) and "endfire" not in row["flags"].split()
    count_ok = int(row["clicks"]) == count
    return {
        (True, True): "kept", (True, False): "count only",
        (False, True): "gate only", (False, False): "both",
    }[gate, count_ok]


def exercise_controls():
    arms = ({1: (Q(2), Q(1), 4)}, {2: (Q(2), Q(1), 4)})
    assert list(paired_labels(arms)) == [(1, 2)]
    marks = [arms[0][1], arms[1][2]]
    assert edges_for(marks, [(1, Q(2), Q(2))], Q(2)) == ({1}, {1})
    assert edges_for(marks, [(1, Q(2), Q(3))], Q(2)) == ({1}, set())
    assert edges_for(marks, [(1, Q(23, 10), Q(2))], Q(2)) == (set(), set())
    assert edges_for(marks, [(1, Q(2), Q(-2))], Q(-2)) == ({1}, {1})
    rows = {1: {"clicks": "4", "likely": ".50", "flags": ""}}
    assert match_status(4, {1}, 2, rows) == "kept"
    assert match_status(5, {1}, 2, rows) == "count only"
    assert match_status(4, {1}, 3, rows) == "ambiguous assignment"


def mark_intervals(noaa):
    result = defaultdict(list)
    for row in sorted(noaa, key=lambda r: r["start_utc"]):
        if row["species"] != "Sperm whale":
            continue
        date = row["encounter"]
        midnight = datetime.fromisoformat(date[:10])
        a, b = (Q((datetime.fromisoformat(row[k]) - midnight).total_seconds())
                for k in ("start_utc", "end_utc"))
        chain = result[date]
        if chain and a <= chain[-1][1]:
            chain[-1] = (chain[-1][0], max(b, chain[-1][1]))
        else:
            chain.append((a, b))
    return result


def prepare():
    windows = sorted(read("-windows"), key=lambda w: (w["encounter"], Q(w["start"]), w["window"]))
    retained = {}
    for w in windows:
        date, start = w["encounter"], Q(w["start"])
        if date == "2017-10-28" and start >= 77164:
            continue
        if any(other["encounter"] == date and start < Q(other["start"]) + 10
               for other in retained.values()):
            continue
        retained[w["window"]] = w
    labels = []
    for tag in ("-judge-windows-1", "-judge-windows-2"):
        marks = defaultdict(dict)
        for i, row in enumerate(read(tag), 1):
            if row["time"] != "none":
                marks[row["window"]][i] = Q(row["time"]), Q(row["height"]), int(row["clicks"])
        labels.append(marks)
    rows = {i: r for i, r in enumerate(read(""), 1)}
    ratios = {r["encounter"]: Q(r["ratio"]) for r in read("-encounters")}
    return retained, labels, rows, ratios


def recount(windows, labels, rows, ratios, noaa=None):
    graph, decisions = {}, {}
    for name, window in windows.items():
        date, offset = window["encounter"], Q(window["start"])
        arms = [judge[name] for judge in labels]
        for i, j in paired_labels(arms):
            key = name, i, j
            local = [arms[0][i], arms[1][j]]
            count = local[0][2] if local[0][2] == local[1][2] else None
            decisions[key] = ("invalid mark", set(), set())
            if not all(0 <= t < 10 and n >= 4 for t, _, n in local):
                continue
            absolute = [(t + offset, h) for t, h, _ in local]
            low, high = offset - NEAR_TIME, offset + 10
            if noaa is not None:
                interval = next((bounds for bounds in noaa[date]
                                 if all(bounds[0] <= t < bounds[1] for t, _ in absolute)), None)
                decisions[key] = ("outside NOAA scope", set(), set())
                if interval is None:
                    continue
                low, high = max(low, interval[0]), min(high, interval[1])
            candidates = [
                (ordinal, Q(r["start"]), Q(r["delay_ms"]))
                for ordinal, r in rows.items()
                if r["encounter"] == date and r["kind"] == "coda"
                and low <= Q(r["start"]) < high and offset < Q(r["end"])
                and Q(r["start"]) < Q(r["end"]) and int(r["clicks"]) > 0
            ]
            temporal, directional = edges_for(absolute, candidates, ratios[date])
            event = ("event", key)
            graph[event] = {("row", ordinal) for ordinal in directional}
            for node in graph[event]:
                graph.setdefault(node, set()).add(event)
            decisions[key] = (count, temporal, directional)
    for block in components(graph):
        for kind, value in block:
            if kind == "event":
                count, temporal, directional = decisions[value]
                decisions[value] = (match_status(count, directional, len(block), rows),
                                    temporal, directional)
    return decisions


def check(records, computed):
    want = {
        (r["window"], *(mark["ordinal"] for mark in r["marks"])):
        (r["status"], {row["row"] for row in r["time_only"]}, {row["row"] for row in r["candidates"]})
        for r in records
    }
    assert len(records) == len(want)
    assert computed == want, {k: (want.get(k), computed.get(k))
                              for k in want.keys() | computed.keys() if want.get(k) != computed.get(k)}
    return Counter(status for status, _, _ in computed.values())


def main():
    exercise_controls()
    windows, labels, rows, ratios = prepare()
    intervals = mark_intervals(read("-noaa-times"))
    expected = recount(windows, labels, rows, ratios, intervals)
    expected_unscoped = recount(windows, labels, rows, ratios)
    with TemporaryDirectory() as temp:
        out = Path(temp) / "cases.json"
        scorer = Path(__file__).with_name("score.py")
        subprocess.check_output([sys.executable, "-I", "-B", str(scorer), "--cases", str(out)])
        cases = json.loads(out.read_text(encoding="utf-8"))
    counts = check(cases["primary"], expected)
    check(cases["without_noaa_scope"], expected_unscoped)
    print(f"Independent recount: {len(expected)} primary event decisions and "
          f"{len(expected_unscoped)} unscoped decisions match")
    print(f"Independent counts: {dict(sorted(counts.items()))}")
    print("Synthetic agreement, wrong count, shared row, time-only and cutoff controls: PASS")


if __name__ == "__main__":
    main()
