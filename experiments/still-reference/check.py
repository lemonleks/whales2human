"""Rebuild candidate sets by scalar windows. Challenge one reference at a time."""
from collections import Counter, defaultdict
from math import floor, ceil
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reference as ref


def scalar(tr, intervals, pairs):
    blocked, following = set(), set()
    for a, b in intervals:
        blocked.update(range(ceil(a), floor(b+30)+1))
        following.update(range(ceil(a-30), ceil(b)))
    grid = []
    for u in range(ceil(tr.on+120), ceil(tr.off-30)):
        if u in blocked or not tr.covered(u-120, u+30) or tr.history(u) != "still":
            continue
        z = tr.at(u)
        grid.append((u, z, z-tr.at(u-30), tr.z[(u-120)*10:u*10+1].min() < 10))
    for pair in pairs:
        for line, t, depth, trend, residual, _ in pair:
            by = {mode: {} for mode in ref.MODES}
            if tr.covered(t-120, t+30):
                i = floor(t*10)
                early = tr.z[floor((t-120)*10):i+1].min() < 10
                for u, z, d, phase in grid:
                    if u >= t-60 or abs(z-depth) > 20 or abs(d-trend) > 1:
                        continue
                    cost = abs(z-depth)/20+abs(d-trend)
                    by["no-phase"][u] = cost
                    if early != phase:
                        continue
                    by["primary"][u] = by["latest"][u] = cost
                    if u not in following:
                        by["later-clear"][u] = cost
                    if tr.covered(u, t) and tr.z[10*u:i+1].min() >= 10:
                        by["same-dive"][u] = cost
            yield line, by


def measure(tr, t):
    return (tr.at(t+30)-tr.at(t))-(tr.at(t)-tr.at(t-30))


def main(root):
    assert list(ref.split(-2)) == [2, 0] and list(ref.split(0)) == [0, 0]
    records, singles, complete = [], Counter(), Counter()
    for tag, tr, intervals, pairs in ref.records(root):
        expected = dict(ref.match(tr, intervals, pairs))
        controls = dict(scalar(tr, intervals, pairs))
        for line, by in controls.items():
            for mode, options in by.items():
                best = None
                if options:
                    best = max(options) if mode == "latest" else min(options, key=lambda u: (options[u], -u))
                    singles[mode] += 1
                assert expected[line][mode] == (len(options), best)
        for pair in pairs:
            for mode in ref.MODES:
                if all(controls[x[0]][mode] for x in pair):
                    complete[mode] += 1
            if not all(controls[x[0]]["primary"] for x in pair):
                continue
            for role, (line, t, _, _, _, _) in enumerate(pair):
                chosen = expected[line]["primary"][1]
                records.append((tag, role, line, measure(tr, t), chosen, controls[line]["primary"], tr))
    for mode in ref.MODES:
        print(mode, "singles, pairs", singles[mode], complete[mode])
    sizes = Counter(row[0] for row in records)
    tags = Counter(tag[:-1] for tag in sizes)
    assert len(tags) == 3
    weights = {t: 2/(n*len(tags)*tags[t[:-1]]) for t, n in sizes.items()}
    refs = defaultdict(set)
    for tag, _, _, _, u, _, _ in records:
        refs[tag].add(u)

    def score(replace=None, alt=None):
        raw = delta = up = 0.
        for tag, role, line, r, u, _, tr in records:
            base = measure(tr, alt if line == replace else u)
            w = weights[tag]
            raw += w*r*(1-2*role)
            delta += w*(r-base)*(1-2*role)
            if role:
                up += w*(min(base, 0)-min(r, 0))
        return raw, delta, up

    raw, diff, rise = score()
    print("original raw, adjusted, wearer upward", ref.fmt([raw, diff, rise]))
    assert diff < 0 and rise > 0
    for gap in (0, 60):
        changes = []
        for tag, role, line, _, u, options, tr in records:
            for v, cost in options.items():
                if v == u or any(abs(v-k) < gap for k in refs[tag]):
                    continue
                _, d, a = score(line, v)
                changes.append((cost-options[u], line, u, v, d, a))
        print("gap", gap, "changes", len(changes))
        for label, i, direction in (("adjusted", 4, 1), ("upward", 5, -1)):
            values = [x[i] for x in changes]
            flips = [x for x in changes if direction*x[i] > 0]
            print(label, "range", ref.fmt([min(values), max(values)]), "flips", len(flips))
            if flips:
                extra, line, u, v, d, a = min(flips)
                print("least", label, f"{extra:.9f}", line, u, v, ref.fmt([d, a]))
                if gap == 0:
                    info, = [r for r in records if r[2] == line]
                    for when in (u, v):
                        print("detail", line, when, ref.fmt([info[5][when], measure(info[-1], when)]))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
