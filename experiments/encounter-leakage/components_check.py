"""Alternate reconstruction with rational times, sliding windows and graph traversal."""

from collections import defaultdict
from csv import DictReader
from datetime import date
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import archive


def records(folder, name):
    path = (Path(folder) / archive.FILES[name][0] if name in archive.FILES
            else archive.ROOT / archive.LOCAL[name][0])
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(DictReader(stream))


def components(graph):
    labels = {}
    for key in sorted(graph):
        if key in labels:
            continue
        todo = [key]
        while todo:
            u = todo.pop()
            if u not in labels:
                labels[u] = key
                todo.extend(graph[u])
    return labels


def reconstruct(folder, ms=100):
    by_view = {}
    for r in records(folder, "register"):
        present = r["views"].split()
        if all(any(v.startswith(s + ":") for v in present) for s in ("S01", "S19A")):
            by_view.update({v: r["date"] for v in present})
    ordered = sorted(set(by_view.values()))
    days = {}
    while ordered:
        d = ordered.pop()
        block = d
        while ordered and (date.fromisoformat(d) - date.fromisoformat(ordered[-1])).days <= 3:
            d = ordered.pop()
        days[block] = d
        for day in set(by_view.values()):
            if d <= day <= block:
                days[day] = d

    starts, recs, graph = defaultdict(list), defaultdict(list), {}
    eligible = {}
    for name in ("S01", "S19A"):
        for i, row in enumerate(records(folder, name), 2):
            tag = row["REC"][:6] if name == "S01" else row["Tag"]
            day = by_view.get(name + ":" + tag[2:])
            if not day:
                continue
            key = name, i
            graph[key] = set()
            t = F(row["TsTo"])
            if tag == "sw133a" and name == "S01":
                t -= F(74463, 10)
            starts[tag].append((t, key))
            recs[name, tag, row["REC"]].append(key)
            if int(row["nClicks"]) < 5:
                continue
            try:
                prefix = tuple(F(row["ICI" + str(k)]) for k in (1, 2, 3, 4))
            except ValueError:
                continue
            if min(prefix) >= F(3, 200):
                gaps = tuple(round(v * 10**6) for v in prefix)
                eligible[key] = day, days[day], gaps, int(row["nClicks"]) == 5, tag, row["REC"]

    bound = F(ms, 1000)
    for values in starts.values():
        values.sort()
        left = 0
        for right, (t, key) in enumerate(values):
            while t - values[left][0] > bound:
                left += 1
            for _, prior in values[left:right]:
                if prior[0] != key[0]:
                    graph[key].add(prior)
                    graph[prior].add(key)
    for r in records(folder, "pairs"):
        if r["table"] not in ("dialogues", "S19A"):
            continue
        name = "S01" if r["table"] == "dialogues" else "S19A"
        i, j = (name, int(r["line"])), (name, int(r["other_line"]))
        if i in graph:
            graph[i].add(j)
            graph[j].add(i)
    events = components(graph)
    for group in recs.values():
        for u, v in zip(group, group[1:]):
            graph[u].add(v)
            graph[v].add(u)
    return eligible, events, components(graph)


def check(folder):
    from graph import Groups
    from folds import Panel

    rows = archive.inventory(folder)
    for ms in (5, 100, 500):
        alt, events, scenes = reconstruct(folder, ms)
        groups = Groups(rows, archive.D(ms) / 1000)
        assert events == groups.event and scenes == groups.scene
        assert alt == {r.key: (r.day, r.block, r.prefix, r.ends, r.tag, r.rec)
                       for r in groups.rows if r.prefix}
        panel = Panel(groups)
        q = defaultdict(list)
        for key in alt:
            if key[0] == "S19A":
                q[events[key]].append(key)
        assert sorted(min(v) for v in q.values()) == [r.key for r in panel.queries]
        print(ms, "ms eligible", len(alt), "components", len(set(events.values())),
              "scenes", len(set(scenes.values())), "query lines", len(q))


if __name__ == "__main__":
    check(sys.argv[1])
