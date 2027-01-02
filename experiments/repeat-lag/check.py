"""Independent nominal recount from the two frozen rosters and pressure."""
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha1, sha256
from itertools import product
from math import floor
from pathlib import Path
from statistics import mean
import sys

from scipy.io import loadmat

E = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(E), str(E/"deep-coda-gap-attribution")]
import paired_swing as swing
import settings


def roster(path, blob):
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    assert sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest() == blob
    return [line.split() for line in raw.decode().splitlines() if line.startswith("case ")]


def previous(marks):
    """Count degrees before role exclusions. Only five-click rows can compete."""
    out = {}
    for left, right, lag in swing.PAIRS[1:4]:
        xs, ys = ([m for m in marks[t[3:]] if len(m.gaps) == 4 and min(m.gaps) > 0]
                  for t in (left, right))
        edges, disputed = [], set()
        for x, y in product(xs, ys):
            if max(abs(u-v) for u, v in zip(x.gaps, y.gaps)) > .002000000001:
                continue
            if x.role == y.role == "A":
                disputed.update([x.line, y.line])
            if abs(y.start-x.start-lag) <= .5 and abs(y.end-x.end-lag) <= .5:
                edges.append((x, y))
        degree = Counter(z.line for pair in edges for z in pair)
        for roles in ("AB", "BA"):
            pairs = [sorted((x, y), key=lambda m: m.role) for x, y in edges
                     if x.role+y.role == roles and x.line not in disputed and y.line not in disputed
                     and degree[x.line] == degree[y.line] == 1]
            for a, b in pairs:
                candidates = [(u.end, u.line, v.line) for u, v in pairs
                              if 0 <= a.start-u.end <= 60 and v.end <= b.start]
                if candidates:
                    out[a.line, b.line] = max(candidates)[1:]
    return out


def med(z, t):
    return sorted(z[t-4:t+1])[2]


def speed(z, t):
    return (med(z, t)-med(z, t-50))/5


def losses(c, r, i, j):
    old = speed(r, j)
    delta = old-speed(r, j-50)
    own = old+delta/4
    mixed = old+(delta+speed(c, i)-speed(c, i-50))/8
    y = speed(r, j+50)
    return abs(y-own), abs(y-mixed)


def flags(sequence):
    # Each entry is (current line, predecessor line, shortening flag).
    for n, (_, before, current) in enumerate(sequence):
        valid = n > 0 and sequence[n-1][0] == before
        follows = n+1 < len(sequence) and sequence[n+1][1] == sequence[n][0]
        cyclic = sequence[n-1][2]
        yield valid, valid and follows, (0, current, cyclic, valid and cyclic,
                                         follows and sequence[n+1][2])


def summarize(rows):
    groups = defaultdict(list)
    for burst, costs in rows:
        groups[burst].append(costs)
    return [mean(mean(c[k] for c in g) for g in groups.values())
            for k in range(len(rows[0][1]))]


def fmt(values):
    return " ".join(f"{v:.9f}" for v in values)


def main(root, extra, paired, camera):
    probe = list(flags([(10, 8, 1), (12, 11, 1), (13, 12, 0), (14, 13, 1)]))
    assert probe[0][2][2:4] == probe[1][2][2:4] == (1, 0)
    assert probe[2] == (True, True, (0, 0, 1, 1, 1))
    assert not probe[3][1]
    mismatch = list(flags([((1, 2), (0, 0), 1), ((3, 4), (1, 9), 0)]))
    assert not mismatch[1][0]
    data = swing.markers(root/"S19A")
    by_line = {z.line: (tag, z) for tag, rows in data.items() for z in rows}
    predecessors = previous(data)
    z, events = {}, defaultdict(list)
    for x, y, _ in swing.PAIRS[1:4]:
        for tag in (x, y):
            path = swing.checked(root/"S06", f"S06/sw{tag}prh10.mat")
            z[tag[3:]] = loadmat(path, variable_names=["p"])["p"].ravel().astype(float)
    source = roster(paired, "8a790882e700405fb09f3c331e6edf60b87513e5")
    assert len(source) == len(predecessors) == 102
    for row in source:
        a, b = map(int, row[1:3])
        c, u = by_line[a]
        r, v = by_line[b]
        i, j = floor(10*u.end), floor(10*(v.end+1))
        events[r].append(((j, b), j, (a, b), predecessors[a, b], row, losses(z[c], z[r], i, j)))
    offsets = {}
    for _, x, y, lag, _ in settings.PAIRS[1:]:
        for tag, other, delta in [(x, y, -lag), (y, x, lag)]:
            path = extra/(tag+"prh10.mat")
            assert sha256(path.read_bytes()).hexdigest() == settings.DIGESTS[tag]
            z[tag[5:]] = loadmat(path, variable_names=["p"])["p"].ravel().astype(float)
            offsets[tag[5:]] = other[5:], Decimal(delta)
    source = roster(camera, "11c635e62d295635fa3b9968e067ca3074976236")
    assert len(source) == 83

    def span(line):
        return sum(Decimal(str(g)) for g in by_line[line][1].gaps)

    for row in source:
        prior, a = map(int, row[2:4])
        c, u = by_line[a]
        r, delta = offsets[c]
        end = Decimal(str(u.start))+span(a)
        tick = 10*(end+delta+1)
        i, j = floor(10*end), floor(tick)
        events[r].append(((tick, a), j, (a,), (prior,), row, losses(z[c], z[r], i, j)))

    expected = (Path(__file__).with_name("result.txt")).read_text().splitlines()
    cases = {int(line.split()[2]): line for line in expected if line.startswith("case ")}
    assert len(cases) == 185

    def compare(*fields):
        line = " ".join(map(str, fields))
        assert line in expected, line
        print(line)

    compare("day n bursts valid triggers own current cyclic previous restricted_current")
    days = defaultdict(list)
    for tag, seq in sorted(events.items()):
        seq.sort(key=lambda x: x[0])
        assert len(set(x[0] for x in seq)) == len(seq)
        cues = [(a, prior, int(row[4])) for _, _, a, prior, row, _ in seq]
        last = -100
        for idx, (valid, inside, masks) in enumerate(flags(cues)):
            _, tick, a, prior, row, error = seq[idx]
            assert masks[1] == (span(prior[0])-span(a[0]) > Decimal(".004"))
            if tick-last >= 50:
                burst = tag, a
            last = tick
            own, current, cyclic, lag, future = [error[int(f)] for f in masks]
            costs = [own, current, cyclic, lag, current if valid else own]
            assert all(abs(float(t)-x) <= 5.1e-10 for t, x in zip(row[-2:], costs[:2]))
            later = False
            if inside:
                key, _, next_a, *_ = seq[idx+1]
                end = 10*by_line[next_a[1]][1].end if len(a) == 2 else key[0]-10
                later = end > tick
            label = "wrap" if idx == 0 else "chain" if valid else "jump"
            caller = by_line[a[0]][0] if len(a) == 2 else row[1]
            bits = " ".join(str(int(v)) for v in masks[1:4])
            assert cases.pop(a[0]) == f"case {caller} {a[0]} {label} {bits} {fmt(costs[:4])}"
            days[tag[:3]].append((burst, costs, label, inside, later, masks, future))
    assert not cases
    daily, parts = {}, defaultdict(list)
    for day, group in sorted(days.items()):
        rows = [(b, costs) for b, costs, *_ in group]
        first = {}
        for b, costs in rows:
            first.setdefault(b, costs)
        daily[day] = summarize(rows)
        compare(day, len(group), len(first), sum(t[2] == "chain" for t in group),
                sum(t[5][3] for t in group), fmt(daily[day]))
        compare("first", day, fmt(summarize(list(first.items()))))
        for label in ["chain", "jump", "wrap"]:
            effects = [(b, [(c[k]-c[1]) if kind == label else 0 for k in (2, 3)])
                       for b, c, kind, *_ in group]
            compare(label, day, sum(t[2] == label for t in group), fmt(summarize(effects)))
        for name, index in [("interior", 3), ("later", 4)]:
            subset = [t for t in group if t[index]]
            if not subset:
                compare(name, day, "empty")
                continue
            values = summarize([(t[0], [t[1][3], t[6], t[1][0]]) for t in subset])
            parts[name].append(values)
            compare(name, day, len(subset), sum(t[5][3] != t[5][4] for t in subset), fmt(values))
    for name, subset in parts.items():
        compare(name, "mean previous next own", fmt(map(mean, zip(*subset))))
    for omit in ["none", *daily]:
        keep = [v for d, v in daily.items() if d not in ("114", omit)]
        compare("outside114 omit", omit, fmt(map(mean, zip(*keep))))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
