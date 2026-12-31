"""T-4910. One quota-preserving allocation applied to both full repairs.

Only --search needs NumPy. The default verifies the supplied witness by
rational arithmetic independently of the floating-point proposal order.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from random import Random
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"caller-repairs")]
import repair
from swapcheck import audit

S = repair.sample
UNIT = 10**9


def cycles(rows, labels):
    """Canonical disjoint cycles, 1-based in screened order. No names."""
    old = [r.name for r in rows]
    take = list(range(len(rows)))
    for group in S.groups(rows, True):
        supply = defaultdict(list)
        for i in reversed(group):
            if old[i] != labels[i]:
                supply[old[i]].append(i)
        for i in group:
            if old[i] != labels[i]:
                take[i] = supply[labels[i]].pop()
    seen = set()
    out = []
    for i in range(len(rows)):
        if take[i] == i or i in seen:
            continue
        loop = []
        j = i
        while j not in seen:
            seen.add(j)
            loop.append(j+1)
            j = take[j]
        assert j == i
        out.append(" ".join(map(str, loop)))
    return "\n".join(out)


def assign(rows, text):
    old = [r.name for r in rows]
    names = old.copy()
    used = set()
    for line in text.splitlines():
        seq = [int(s)-1 for s in line.split()]
        assert len(seq) >= 2
        assert all(0 <= i < len(rows) for i in seq)
        assert len(set(seq)) == len(seq) and used.isdisjoint(seq)
        used.update(seq)
        assert len({(rows[i].day, rows[i].kind) for i in seq}) == 1
        for i, j in zip(seq, seq[1:]+seq[:1]):
            names[i] = old[j]
    S.valid(rows, names, True)
    assert text.strip() == cycles(rows, names)
    return names


def score(rows, names):
    # check() compares pair differences with direct refits and centered sums.
    S.valid(rows, names, True)
    gain, _ = repair.check(rows, names)
    counts = Counter(rows[i].day for i in gain)
    daily = {day: mean(x for i, x in gain.items() if rows[i].day == day) for day in counts}
    return mean(daily.values()), counts, set(gain), daily


def verify(rows, text):
    names = assign(rows, text)
    old = [r.name for r in rows]
    before, counts, target, first = score(rows, old)
    after, again, selected, last = score(rows, names)
    assert counts == again and (len(rows), len(target), len(counts)) == (1318, 466, 10)
    assert 71019697 <= before*UNIT < 71019698
    groups = S.groups(rows, True)
    mobile = [g for g in groups if len({old[i] for i in g}) > 1]
    mixed = [g for g in mobile if len({i in target for i in g}) > 1]
    eligible = set().union(*map(set, mixed))
    assert (target ^ selected) <= eligible
    assert (len(groups), len(mobile), sum(map(len, mobile))) == (88, 18, 508)
    assert F() < after < before
    print("groups, mobile, mobile rows", len(groups), len(mobile), sum(map(len, mobile)))
    print("mixed groups, their rows, listed targets", len(mixed), len(eligible), len(target & eligible))
    switched = old.copy()
    losses = 0
    for g in mixed:
        yes = [i for i in g if i in target]
        no = [i for i in g if i not in target]
        losses += min(len(yes), len(no))
        for i, j in zip(yes, no):
            switched[i], switched[j] = switched[j], switched[i]
    S.valid(rows, switched, True)
    assert len(score(rows, switched)[2] & target) == len(target)-losses
    print("maximum simultaneous losses, minimum retained", losses, len(target)-losses)
    print("changed names, lost targets, added targets, retained", sum(a != b for a, b in zip(old, names)),
          len(target-selected), len(selected-target), len(selected & target))
    print("date rank, scored, listed and reassigned gains in billionths rounded down")
    for rank, day in enumerate(sorted({r.day for r in rows}), 1):
        if day in counts:
            print(rank, counts[day], first[day]*UNIT//1, last[day]*UNIT//1)
    print("listed, reassigned, fraction retained",
          *(f"{float(v):.12f}" for v in (before, after, after/before)))
    print("upper bound in billionths rounded up", -((-after*UNIT)//1))
    return before, after


def propose(rows):
    """One listed and 31 random starts. Preserve date and type at every step."""
    import search
    evaluate, keys, encode = search.objective(rows)
    old = [r.name for r in rows]
    mobile = [g for g in S.groups(rows, True) if len({old[i] for i in g}) > 1]
    edges = [p for g in mobile for p in combinations(g, 2)]
    rng = Random(4910)
    print("start, passes, tried, accepted, last pass accepted, final gain", flush=True)
    record = None
    for start in range(32):
        labels = old.copy()
        if start:
            for group in mobile:
                src = group.copy()
                rng.shuffle(src)
                for i, j in zip(group, src):
                    labels[i] = old[j]
        ids = encode(labels)
        best = evaluate(ids)
        tried = accepted = 0
        for step in range(1, 11):
            moved = 0
            rng.shuffle(edges)
            for i, j in edges:
                if ids[i] == ids[j]:
                    continue
                ids[i], ids[j] = ids[j], ids[i]
                value = evaluate(ids)
                tried += 1
                if value < best-1e-12:
                    moved += 1
                    best = value
                else:
                    ids[i], ids[j] = ids[j], ids[i]
            accepted += moved
            if moved == 0:
                break
        candidate = [keys[i] for i in ids]
        exact, *_ = score(rows, candidate)
        assert abs(float(exact)-best) < 1e-11
        print(start, step, tried, accepted, moved, f"{float(exact):.12f}", flush=True)
        if record is None or exact < record[0]:
            record = exact, start, cycles(rows, candidate)
    print("best start", record[1])
    return record[2]


def main(a, b, optimize):
    repair.pinned(Path(repair.cp.__file__),
                  "035eefd4eb9d22699957376f16b18397bf36d0d5a08e6cc4f4ae45c5d610122b", True)
    data = [repair.pinned(Path(s), p) for s, p in zip((a, b), repair.PINS[2:4])]
    links = [repair.links(t) for t in data]
    assert links[0] == links[1] and len(links[0]) == 462
    panels = [repair.panel(t, k) for t, k in zip(data, links)]
    assert panels[0] == panels[1]
    if optimize:
        text = propose(panels[0])
        print("cycles")
        print(text)
        print("end cycles")
    else:
        text = (HERE/"cycles.txt").read_text(encoding="ascii")
    results = []
    for label, rows in zip(("clicks and splits", "same with S01 times"), panels):
        print(label)
        results.append(verify(rows, text))
    assert results[0] == results[1]
    if not optimize:
        assert 12208059 < results[0][1]*UNIT < 12208060
    # Identical analysis tuples imply identical neighborhoods for a common witness.
    audit(panels[0], assign(panels[0], text), results[0][1])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    if len(sys.argv) not in (3, 4) or (len(sys.argv) == 4 and sys.argv[3] != "--search"):
        raise SystemExit("Expected split.csv s01.csv [--search]")
    main(*sys.argv[1:3], len(sys.argv) == 4)
