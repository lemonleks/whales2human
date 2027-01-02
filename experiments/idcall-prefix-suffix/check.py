"""Independent S19 recount with pair votes, component unions and rank sums."""
import csv
from collections import defaultdict
from datetime import date
from fractions import Fraction as F
from hashlib import sha256
from itertools import groupby
from pathlib import Path
from random import Random
from statistics import mean
from sys import argv


def intake(path):
    assert sha256(path.read_bytes()).hexdigest() == (
        "9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4"
    ), "S19 checksum mismatch"
    graph = []
    cells = defaultdict(list)
    unique = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        names = next(reader)
        columns = {name: names.index(name) for name in
                   ("recloc", "date", "grpvar", "year", "nclicks", "ICI1", "ICI2", "ICI3", "ICI4")}
        for values in reader:
            r = {name: values[index].strip() for name, index in columns.items()}
            group = r["grpvar"]
            if r["recloc"] != "CAR" or not group.isdecimal() or int(group) == 0:
                continue
            try:
                m, d, y = map(int, r["date"].split("/"))
                day = date(y, m, d)
                if len(r["date"].rsplit("/", 1)[-1]) != 4 or y > 1995 or y != int(r["year"]):
                    continue
            except ValueError:
                continue
            members = {day, group}
            joined = [i for i, part in enumerate(graph) if members & part]
            for i in reversed(joined):
                members |= graph.pop(i)
            graph.append(members)
            if r["nclicks"] != "5":
                continue
            try:
                g = tuple(F(r["ICI" + str(i)]) for i in range(1, 5))
            except (ValueError, ZeroDivisionError):
                continue
            if min(g) <= F(15, 1000):
                continue
            if any(max(abs(a - b) for a, b in zip(g, old)) < F(2, 1000) for old in unique[day]):
                continue
            unique[day].append(g)
            cells[day, group].append((g[0] + g[1], 5*g[3] > 7*g[2]))
    selected = {cell: rows for cell, rows in sorted(cells.items())
                if len(rows) >= 20 and 3 <= sum(flag for _, flag in rows) <= len(rows) - 3}
    blocks = {}
    for part in graph:
        days = {identity for identity in part if isinstance(identity, date)}
        for day in days:
            blocks[day] = min(days)
    return selected, blocks


def pairwise(rows):
    positives = [span for span, flag in rows if flag]
    negatives = [span for span, flag in rows if not flag]
    total = sum((p > n) + (p >= n) for p in positives for n in negatives)
    return F(total, 2 * len(positives) * len(negatives))


def evaluate(cells, blocks):
    by_block = defaultdict(list)
    for cell, auc in cells.items():
        by_block[blocks[cell[0]]].append(auc)
    values = {block: mean(aucs) for block, aucs in by_block.items()}
    scores = {}
    for block, value in values.items():
        others = [auc for other, auc in values.items() if other != block]
        if others:
            average = mean(others)
            scores[block] = value if average > F(1, 2) else 1 - value if average < F(1, 2) else F(1, 2)
    return scores


def doubled_ranks(rows):
    ranks = [None] * len(rows)
    start = 1
    for _, tied in groupby(sorted(range(len(rows)), key=lambda i: rows[i][0]),
                           key=lambda i: rows[i][0]):
        positions = list(tied)
        end = start + len(positions) - 1
        for i in positions:
            ranks[i] = start + end
        start = end + 1
    return ranks


def recount(path):
    cells, blocks = intake(path)
    calls = [row for rows in cells.values() for row in rows]
    per_cell = {key: pairwise(rows) for key, rows in cells.items()}
    scores = evaluate(per_cell, blocks)
    positives = sum(flag for _, flag in calls)
    n_days = len({day for day, _ in cells})
    print(f"Calls {len(calls)}, stretched {positives}, strata {len(cells)}, dates {n_days}")
    pairs = sum(sum(flag for _, flag in rows) * sum(not flag for _, flag in rows)
                for rows in cells.values())
    if n_days < 6 or len(scores) < 5:
        components = len({blocks[day] for day, _ in cells})
        pooled = f"{float(pairwise(calls)):.6f}" if calls else "unavailable"
        print(f"Coverage gap. Components {components}, pairs {pairs}, pooled increasing {pooled}")
        return
    observed = mean(scores.values())
    pooled = pairwise(calls)
    omissions = [mean(evaluate({key: auc for key, auc in per_cell.items()
                                if blocks[key[0]] != omit}, blocks).values()) for omit in scores]
    margins = [(key, [flag for _, flag in rows], doubled_ranks(rows))
               for key, rows in cells.items()]
    rng = Random(176297)
    extremes = 0
    for _ in range(999):
        shuffle = {}
        for key, labels, ranks in margins:
            order = list(range(len(labels)))
            rng.shuffle(order)
            count = sum(labels)
            numerator = sum(rank for index, rank in zip(order, ranks) if labels[index])
            shuffle[key] = F(numerator - count * (count + 1), 2 * count * (len(labels) - count))
        extremes += mean(evaluate(shuffle, blocks).values()) >= observed
    print(f"Components {len(scores)}, pairs {pairs}, held {float(observed):.6f}, "
          f"pooled increasing {float(pooled):.6f}, tail {(1 + extremes)/1000:.3f}")
    print(f"Omission range {float(min(omissions)):.6f} to {float(max(omissions)):.6f}")
    for block, score in sorted(scores.items()):
        print(f"{block} {float(score):.6f}")


if __name__ == "__main__":
    recount(Path(argv[1]))
