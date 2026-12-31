"""Which focal neighbour matches the intervening count? Python 3.10+."""
import argparse
import runpy
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import pairwise
from pathlib import Path

parent = runpy.run_path(str(Path(__file__).with_name("audit.py")))
Trial = parent["Trial"]


def select(root):
    calls, linked = parent["read"](root)
    disputed = parent["disputes"](calls)
    groups = defaultdict(list)
    for c in calls:
        groups[c.tag, c.section].append(c)
    losses = Counter()
    strict, unique = [], []
    for group in groups.values():
        own = sorted((c for c in group if c.focal), key=lambda c: (c.start, c.row))
        other = [c for c in group if not c.focal]
        losses["first"] += bool(own)
        for p, q in pairwise(own):
            if not 0 < q.start - p.end <= 30:
                losses["gap"] += 1
                continue
            between = [a for a in other if p.end < a.end < q.start]
            if not between:
                losses["no cue"] += 1
                continue
            a = max(between, key=lambda c: (c.end, c.row))
            t = Trial(p, a, q)
            reason = parent["exclusion"](t, linked, disputed)
            losses[reason] += 1
            if reason == "keep":
                strict.append(t)
                if sum(c.start < q.start and c.end > p.end for c in other) == 1:
                    unique.append(t)
    disagreements, stats = parent["reconstruct"](calls, False)
    assert (stats["gaps"], stats["cues"], len(disagreements)) == (991, 406, 156)
    assert [t for t in strict if t.p.label != t.a.label] == [
        t for t in disagreements if parent["exclusion"](t, linked, disputed) == "keep"]
    print(len(calls), "marks", dict(losses), "multiple", len(strict) - len(unique))
    return unique, strict


def section(rows, cases):
    rows.sort(key=lambda t: (t.q.start, t.q.row))
    cues = [t.a.label for t in rows]
    joins = [(i, i+1) for i in range(len(rows)-1) if rows[i].q == rows[i+1].p]
    out = Counter(n=len(rows), joins=len(joins), chains=len(rows)-len(joins))
    for t in rows:
        p, a, q = t.p.label, t.a.label, t.q.label
        out["repeat"] += p == q
        out["before"] += p == a
        out["after"] += q == a
        out["both"] += p == a == q
        if cases:
            print(t.day, t.q.tag, t.p.row, t.a.row, t.q.row, p == a, q == a, p == q)
    for i, j in joins:
        q = rows[i].q.label
        out["change"] += cues[i] != cues[j]
        out["earlier"] += cues[i] == q != cues[j]
        out["later"] += cues[j] == q != cues[i]

    # Recount at each focal row, including endpoints with only one neighbour.
    incoming = {t.q: t.a.label for t in rows}
    outgoing = {t.p: t.a.label for t in rows}
    freq = Counter(cues)
    for b in incoming.keys() | outgoing.keys():
        delta = (incoming.get(b) == b.label) - (outgoing.get(b) == b.label)
        out["I" if b in incoming and b in outgoing else "ends"] += delta
        out["expected"] += Fraction(freq[b.label] * ((b in incoming) - (b in outgoing)), len(rows))
    out["D"] = out["after"] - out["before"]
    assert out["D"] == out["I"] + out["ends"]
    assert out["I"] == out["earlier"] - out["later"]

    margins, interior = [], []
    for k in range(len(rows)):
        shifted = cues[k:] + cues[:k]
        pre = [a == t.p.label for a, t in zip(shifted, rows)]
        post = [a == t.q.label for a, t in zip(shifted, rows)]
        margins.append(sum(post) - sum(pre))
        interior.append(sum(post[i] - pre[j] for i, j in joins))
    assert margins[0] == out["D"] and interior[0] == out["I"]
    assert Fraction(sum(margins), len(rows)) == out["expected"] and sum(interior) == 0
    for key, scores in (("D", margins), ("I", interior)):
        out[key+"min"], out[key+"max"] = min(scores), max(scores)
    return out


def report(rows, cases):
    groups = defaultdict(list)
    for t in rows:
        groups[t.q.tag, t.q.section].append(t)
    days = {day: Counter() for day in parent["DATES"]}
    for group in groups.values():
        days[group[0].day].update(section(group, cases))
    keys = ("n repeat before after both D expected Dmin Dmax chains ends "
            "joins change earlier later I Imin Imax").split()
    print(len(groups), "sections", *keys)
    for day, counts in days.items():
        print(day, *(counts[k] for k in keys))
    for drop in [None, *days]:
        total = Counter()
        for day, counts in days.items():
            if day != drop:
                total.update(counts)
        print("all" if drop is None else "omit "+drop, *(total[k] for k in keys))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--cases", action="store_true", help="date tag P A Q P=A Q=A P=Q")
    args = parser.parse_args()
    for name, sample in zip(("primary", "strict"), select(args.root)):
        print(name)
        report(sample, args.cases)
