"""Recount disagreement and decoy eligibility without the model code."""

from collections import Counter, defaultdict
from csv import DictReader
from fractions import Fraction
import sys


def read(path):
    with open(path) as f:
        return list(DictReader(f))


def recount(rows_in, links):
    data = {i: r for i, r in enumerate(rows_in, 2)}
    graph = defaultdict(set)
    for e in links:
        if e["table"] == "S19A":
            i, j = int(e["line"]), int(e["other_line"])
            graph[i].add(j)
            graph[j].add(i)
    picked = set()
    visited = set()
    for k in data:
        if k in visited:
            continue
        picked.add(k)
        stack = [k]
        while stack:
            i = stack.pop()
            if i not in visited:
                visited.add(i)
                stack.extend(graph[i])
    assert len(picked) == 3477
    starts = {i: Fraction(r["TsTo"]) for i, r in data.items()}
    duplicates = Counter((r["REC"], starts[i]) for i, r in data.items())
    records = defaultdict(list)
    trains = defaultdict(list)
    for i, r in data.items():
        t = starts[i]
        if duplicates[r["REC"], t] > 1 or (r["Tag"] == "sw078c" and t >= 16346):
            continue
        block = r["REC"], r["Tag"] == "sw091a" and t >= 6432
        records[block].append(i)
        form = r["decision_tree_coda_type"].strip()
        n = int(r["nClicks"])
        if form.lower() in ("nan", "") or not 2 <= n <= 41:
            continue
        gaps = [Fraction(r[f"ICI{k}"]) for k in range(1, n)]
        end = t + sum(gaps)
        if min(gaps) < Fraction(15, 1000):
            continue
        if (
            r["Tag"] == "sw091a"
            and t < 6432 <= end
            or r["Tag"] == "sw078c"
            and end >= 16346
        ):
            continue
        trains[block].append((end, t, i, r["Whale"], form))
    counts = Counter()
    outcomes = {}
    guard = Fraction(205, 1000)
    for block, lines in records.items():
        rows = sorted(trains[block], reverse=True)
        for i in picked.intersection(lines):
            b = data[i]["Whale"]
            before = starts[i] - guard
            ready = [r for r in rows if r[0] < before]
            self = [r[-1] for r in ready if r[3] == b][:10]
            if len(self) < 3:
                continue
            cue = next((r for r in ready if r[3] != b), None)
            if not cue or starts[i] - cue[0] > 10:
                continue
            choice = max(self, key=self.count)
            if cue[-1] == choice:
                continue

            def prior(at):
                return [r for r in rows if r[3] == cue[3] and r[0] < at - guard]

            old = prior(cue[1])
            if len(old) < 3:
                continue
            counts["all"] += 1
            if not any(cue[0] - r[0] <= 60 and len(prior(r[1])) >= 3 for r in old):
                continue
            actual = data[i]["decision_tree_coda_type"].strip()
            mark = "B" if actual == choice else "A" if actual == cue[4] else "other"
            counts[mark] += 1
            outcomes[i] = (choice, cue[-1], mark)
    return counts, outcomes


if __name__ == "__main__":
    counts, _ = recount(read(sys.argv[1]), read(sys.argv[2]))
    assert counts == {"all": 717, "B": 405, "A": 83, "other": 140}
    print(dict(counts))
