"""W01 after matching prior slowdown. Only published derived tables are read."""
import csv
import hashlib
import random
from collections import defaultdict, namedtuple
from itertools import chain
from pathlib import Path
from statistics import median, fmean

SOURCE = Path(__file__).resolve().parents[1] / "own-clicks"
HASHES = """2262ffea53743e91d2f2679f44dc907d6ad8bf7095e7abbd5f4cba57bd43746d  others-1.csv
68fa6fe6783bfa88357105e28e980c95870a367abb2fe6f11377883d5dec932c  others-2.csv
654859bff15a8cf3c4622107bad9c207dffb24933f2cf4726109ae37920c437f  calls-1.csv
ceac13ac1b221f405fb294b2e1cc7bb3d8a3615b033c3ca696729177c8da8bd5  calls-2.csv
31b591a46ee07880b7e423528eb33d1f1c2edfa4c41d7b18326b92ca9c0b8d12  made-gulf.csv
0e0b6cbc7d48aa08e610acd1c2914ed71cd3af5c6b79df365b1729a6dc25973a  made-pacific.csv"""
Row = namedtuple("Row", "id gaps pace cell clock block")
Pair = namedtuple("Pair", "k wide short prior")


def read(name):
    f = SOURCE / name
    assert hashlib.sha256(f.read_bytes()).hexdigest() + "  " + name in HASHES.splitlines()
    with f.open(newline="") as stream:
        return list(csv.DictReader(stream))


def prepare(i, text, cell=None, clock=None, block=0):
    gaps = tuple(round(float(x)*10) for x in text.split())
    if len(gaps) < 8 or min(gaps[:8]) < 150 or max(gaps[:2]) > 2300:
        return None
    start = (1 + int(gaps[1] > gaps[0])) if max(gaps[:2]) >= 1000 else 0
    pace = median(gaps[start:start+6])
    if 300 <= pace <= 600:
        return Row(i, gaps, pace, cell, clock, block)


def field(data, sea):
    # Join whole days and whole encounters before any eligibility screen.
    raw = [(i, r) for i, r in enumerate(data, 1) if r["sea"] == sea]
    parent = {i: i for i, _ in raw}
    seen = {}

    def root(i):
        while parent[i] != i:
            i = parent[i]
        return i

    for i, r in raw:
        for key in (("day", r["utc"][:10]), ("encounter", r["encounter"])):
            x, y = root(i), root(seen.setdefault(key, i))
            parent[max(x, y)] = min(x, y)
    rows, deployments = [], defaultdict(set)
    for i, r in raw:
        day = r["utc"][:10]
        dep = r["deployment"]
        assert not ("_s9" in dep and day >= "2020-04-02")
        deployments[root(i)].add(dep)
        h, m, s = map(int, r["utc"][11:].split(":"))
        row = prepare(i, r["gaps_ms"], (dep, r["encounter"], day), 3600*h+60*m+s, root(i))
        if row:
            rows.append(row)
    print(sea, "input", len(raw), "opening exclusions", len(raw)-len(rows),
          "encounters", len({r["encounter"] for _, r in raw}),
          "dates", len({r["utc"][:10] for _, r in raw}), "linked groups", len(deployments))
    return rows, deployments


def prior(r, k):
    # At click k the new interval has zero-based index k-2.
    j = k-2
    return r.pace, sum(r.gaps[:j]), r.gaps[j-1], median(r.gaps[j-4:j-1])


def match(rows, full=True, reverse=False):
    stages = defaultdict(lambda: ([], []))
    for r in rows:
        for j in range(7, len(r.gaps)):
            trigger = r.gaps[j] >= 1000
            if j >= 10:
                stages[j+2, r.cell][int(trigger)].append(r)
            if trigger:
                break
    pairs, used = [], set()
    sign = -1 if reverse else 1
    opportunities = 0
    for (k, cell), (peers, triggers) in sorted(stages.items()):
        opportunities += sum(a.id not in used for a in triggers)
        if not peers or not triggers:
            continue
        x = {r.id: prior(r, k) for r in peers + triggers if r.id not in used}
        edges = []
        for a in triggers:
            if a.id in used:
                continue
            for b in peers:
                if b.id in used or (cell is not None and abs(a.clock-b.clock) < 2):
                    continue
                delta = tuple(u-v for u, v in zip(x[a.id], x[b.id]))
                p, t, last, recent = map(abs, delta)
                if p > 100 or t > 1000 or (full and max(last, recent) > 100):
                    continue
                distance = t + 4*(p + (last+recent if full else 0))
                edges.append((distance, sign*a.id, sign*b.id, Pair(k, a, b, delta)))
        for _, _, _, pair in sorted(edges):
            if pair.wide.id not in used and pair.short.id not in used:
                pairs.append(pair)
                used.update((pair.wide.id, pair.short.id))
    assert len(used) == 2*len(pairs)
    return pairs, opportunities


def indicators(r, k):
    n = len(r.gaps)+1-k
    assert n >= 0
    return int(1 <= n <= 2), int(n == 0), int(n <= 2)


def table(pairs):
    x = [indicators(p.wide, p.k) for p in pairs]
    y = [indicators(p.short, p.k) for p in pairs]
    return tuple((sum(a), sum(b), sum(i > j for i, j in zip(a, b)),
                  sum(i < j for i, j in zip(a, b))) for a, b in zip(zip(*x), zip(*y)))


def effects(pairs):
    return tuple((a-b)/len(pairs) for a, b, _, _ in table(pairs))


def digest(pairs):
    keys = sorted((p.k, p.wide.id, p.short.id) for p in pairs)
    return hashlib.sha256("".join(f"{k},{i},{j}\n" for k, i, j in keys).encode()).hexdigest()


def group(pairs):
    groups = defaultdict(list)
    for pair in pairs:
        assert pair.wide.block == pair.short.block
        groups[pair.wide.block].append(pair)
    return dict(sorted(groups.items()))


def interval(means):
    rng = random.Random(3250)
    n = len(means)
    draws = [rng.randrange(n) for _ in range(10000*n)]
    out = []
    for column in zip(*means):
        trial = sorted(fmean(column[i] for i in draws[j:j+n]) for j in range(0, len(draws), n))
        out.append((trial[249], trial[9749]))
    return out


def describe(pairs, count, deployments):
    groups = group(pairs)
    print("triggers at risk", count, "pairs", len(pairs), "groups", len(groups),
          "digest", digest(pairs))
    if not groups:
        return None
    print("largest group share %.6f" % (max(map(len, groups.values())) / len(pairs)))
    print("prior differences ms: pace elapsed previous recent",
          *("%.6f" % (fmean(d)/10) for d in zip(*(p.prior for p in pairs))))
    means = [effects(g) for g in groups.values()]
    bounds = interval(means)
    print("metric wide peer wins losses pooled group_mean low high group_deletion_min max")
    summary = []
    for j, (name, counts, pooled, ci) in enumerate(zip(
            ("advance", "zero", "either"), table(pairs), effects(pairs), bounds)):
        values = [m[j] for m in means]
        deletions = [fmean(values[:i]+values[i+1:]) for i in range(len(values))] if len(values)>1 else []
        print(name, *counts, *("%.10f" % v for v in (pooled, fmean(values), *ci)),
              "%.9f %.9f" % (min(deletions), max(deletions)) if deletions else "undefined")
        summary.append((fmean(values), *ci, bool(deletions) and min(deletions)>0))
    drops = []
    for dep in sorted(set.union(*(deployments[b] for b in groups))):
        left = [m[0] for b, m in zip(groups, means) if dep not in deployments[b]]
        drops.append(bool(left) and fmean(left)>0)
        print("omit deployment", dep, "%.9f" % fmean(left) if left else "undefined")
    print("group rank, pairs, wide 0/1-2/3+, peer 0/1-2/3+, advance wins/losses")
    for i, g in enumerate(groups.values(), 1):
        advance, zero, either = table(g)
        print(i, len(g), *(v for j in (0, 1) for v in
                          (zero[j], advance[j], len(g)-either[j])), *advance[2:])
    return summary, all(drops)


def shuffled(sea):
    data = read("made-"+sea+".csv")
    ok = True
    for field in ("gaps_true_ms", "gaps_ms"):
        rows = []
        for i, r in enumerate(data, 1):
            if r["order"] != "lot":
                continue
            if field == "gaps_ms" and (r["found"] != "1" or float(r["level"]) < 22):
                continue
            row = prepare(i, r[field])
            if row:
                rows.append(row)
        pairs, n = match(rows)
        print("shuffled", field, "eligible", len(rows), "triggers", n, "pairs", len(pairs),
              digest(pairs))
        print("advance zero either (wide peer wins losses)", table(pairs),
              "differences", *("%.9f" % x for x in effects(pairs)))
        ok &= len(pairs) >= 30 and effects(pairs)[0] < .1
    return ok


def fixture():
    def row(i, gap, left, previous=60):
        return prepare(i, " ".join(map(str, [40]*9+[previous, gap]+[60]*left)))
    a, b, c = row(1, 120, 1), row(2, 60, 3), row(3, 120, 2)
    assert effects(match([a, row(2, 60, 1)])[0]) == (0, 0, 0)
    assert effects(match([a, b])[0]) == (1, 0, 1)
    assert effects(match([row(1, 120, 0), b])[0]) == (0, 1, 1)
    assert len(match([a, b, c])[0]) == 1
    assert not match([a, row(2, 60, 3, 71)])[0]
    print("synthetic contrast checks passed")


def read_second(data):
    other = read("others-1.csv") + read("others-2.csv")
    lookup = {(r["file"], r["start"]): r["second_gaps_ms"] for r in other}
    assert len(lookup) == len(other) == len(data)
    result = {}
    for i, r in enumerate(data, 1):
        text = lookup[r["file"], r["start"]]
        assert text.split()[:8] == r["gaps_ms"].split()[:8]
        result[i] = tuple(round(float(x)*10) for x in text.split()[8:])
    return result


def remaining(row, k, second, strict):
    # Times in twentieths of a millisecond relative to shared click nine.
    t = 2*sum(row.gaps[8:k-1])
    v = second[row.id]
    possible, elapsed = [], 0
    for j, gap in enumerate(v, 1):
        elapsed += 2*gap
        delta, rounding = abs(elapsed-t), k-9+j
        if delta <= 32+rounding:
            possible.append((len(v)-j, delta+rounding <= 32))
    if len(possible) == 1 and (not strict or possible[0][1]):
        return possible[0][0]
    return None


def other_reader(pairs, second):
    for strict in (True, False):
        totals = [[0]*4, [0]*4]
        bounds = []
        for g in group(pairs).values():
            score = [0]*4
            for pair in g:
                for side, r in enumerate((pair.wide, pair.short)):
                    n = remaining(r, pair.k, second, strict)
                    bucket = 3 if n is None else 0 if n == 0 else 1 if n <= 2 else 2
                    totals[side][bucket] += 1
                    for j, ok in enumerate((bucket == 1, bucket < 2)):
                        if n is None:
                            score[2*j + 1-side] += 1-2*side
                        elif ok:
                            score[2*j] += 1-2*side
                            score[2*j+1] += 1-2*side
            bounds.append([v/len(g) for v in score])
        print("reader two", "definite" if strict else "possible",
              "0/1-2/3+/unresolved", *totals)
        print("advance limits, conventional limits",
              *("%.10f" % fmean(v) for v in zip(*bounds)))


def continuation(pairs, rows, sea):
    # Exposed review diagnostic. Membership requires future information.
    if sea == "gulf":
        restricted = [r for r in rows if min(r.gaps) >= 150]
        alt, _ = match(restricted)
        print("all-gap floor (inadmissible)", len(restricted), "same full pairs", digest(alt) == digest(pairs))
    print("continuing sides", sum(len(p.wide.gaps) >= p.k for p in pairs),
          sum(len(p.short.gaps) >= p.k for p in pairs))
    both = [p for p in pairs if len(p.wide.gaps) >= p.k and len(p.short.gaps) >= p.k]
    groups = list(group(both).values())
    means = [(effects(g)[0],) for g in groups]
    largest = max(groups, key=len)
    rest = [p for g in groups if g is not largest for p in g]
    print("both continue", len(both), "groups", len(groups), "hits and discordances", *table(both)[0])
    print("conditional mean and interval", "%.10f %.10f %.10f" % (
        fmean(m[0] for m in means), *interval(means)[0]))
    print("remove", len(largest), "remaining hits and discordances", *table(rest)[0])


def run():
    fixture()
    data = list(chain(read("calls-1.csv"), read("calls-2.csv")))
    assert len({(r["file"], r["start"]) for r in data}) == len(data)
    second = read_second(data)
    for sea in ("gulf", "pacific"):
        rows, dep = field(data, sea)
        full, n = match(rows)
        simple, m = match(rows, full=False)
        reverse, _ = match(rows, reverse=True)
        print("full")
        result = describe(full, n, dep)
        print("count and pace")
        describe(simple, m, dep)
        rev = group(reverse)
        reverse_mean = fmean(effects(g)[0] for g in rev.values()) if rev else 0.
        print("reversed ties", len(reverse), digest(reverse), "advance %.10f" % reverse_mean)
        control = shuffled(sea)
        other_reader(full, second)
        continuation(full, rows, sea)
        if sea != "gulf":
            print("diagnostic only")
        elif len(full) < 30 or len(group(full)) < 8:
            print("inconclusive support")
        else:
            (advance, _, either), stable = result
            print("conventional excess stable", either[1] > 0 and either[3])
            if advance[2] < .10:
                print("against +0.10")
            elif (advance[0] >= .10 and advance[1] > 0 and advance[3] and stable
                  and reverse_mean > 0 and control):
                print("supports advance")
            else:
                print("inconclusive")


if __name__ == "__main__":
    run()
