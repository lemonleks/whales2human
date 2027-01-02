"""T-3652. Necessary timing conditions, in integer microseconds."""
from collections import defaultdict
from functools import cache
from itertools import combinations, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "slow-depth-controls"))
import audit
from check import exact

# Table II, Oliveira et al. (2013): total, bouts, min/max in tenths.
LIMITS = {"199a": (33, 5, 61, 206), "199b": (36, 6, 66, 200)}


def search(tag, ranked, error, relevant):
    total, bouts, small, large = LIMITS[tag]
    low = (2*small-1)*49990
    high = (2*large+1)*50010
    n = len(ranked)

    @cache
    def capacity(i, earliest):
        # Earliest possible next choice dominates for the lower bound alone.
        count = 0
        for t, _ in ranked[i:]:
            if t+error >= earliest:
                count += 1
                earliest = max(t-error, earliest)+low
        return count

    @cache
    def visit(i, left, right, need, missing, breaks):
        if not need:
            return frozenset([0])
        if capacity(i, left+low) < need:
            return frozenset()
        masks = set()
        for j in range(i, n-need+1):
            t, rank = ranked[j]
            bit = 1 << rank if rank in relevant else 0
            lo, hi = t-error, t+error
            if hi < left+low:
                continue
            if breaks:
                suffix = visit(j+1, max(lo, left+low), hi, need-1, missing, breaks-1)
                masks.update(bit | m for m in suffix)
            if i == 0:
                continue
            for k in range(1, missing+2):
                a, b = max(lo, left+k*low), min(hi, right+k*high)
                if a > hi:
                    break
                if a <= b:
                    suffix = visit(j+1, a, b, need-1, missing-k+1, breaks)
                    masks.update(bit | m for m in suffix)
        return frozenset(masks)

    # The first point uses one of the bout slots and has no predecessor.
    first = ranked[0][0]-error-low
    upper = min(total, capacity(0, first+low))
    result = {}
    for count in range(upper, 0, -1):
        masks = visit(0, first, first, count, total-count, bouts)
        if masks:
            result[count] = masks
            if len(result) == 2:
                break
    visit.cache_clear()
    capacity.cache_clear()
    return upper, result


def patterns(tag, times, error, ranks):
    ranked = [(t, i) for i, t in enumerate(times, 1)]
    upper, result = search(tag, ranked, error, ranks)
    assert (upper, result) == search(tag, [(-t, i) for t, i in reversed(ranked)], error, ranks)
    print(tag, "listed", len(times), "minimum only", upper, "ranks", ranks)
    for count, masks in result.items():
        flags = sorted("".join(str(int(bool(m & (1 << r)))) for r in ranks) for m in masks)
        print("selected", count, "patterns", *flags)
    return result


def compare(graph, label, selections):
    panels = ["all", "drop-mark", "only-153", "199a", "199b", "199c"]
    for panel in panels:
        gains = defaultdict(list)
        for ma, mb in selections:
            allowed = {"199a": ma, "199b": mb, "199c": -1}
            part = {k: v for k, v in graph.items() if allowed[k[0]] & (1 << k[2])
                    and k[1] != panel
                    and not (panel == "drop-mark" and k[0] == "199b" and k[2] == 7)
                    and not (panel == "only-153" and k[1] == "199c" and k[3] == 153)}
            n, lo, hi = exact(part)
            assert (n, lo) == audit.solve(part, -1)[:2] and hi == audit.solve(part, 1)[1]
            gains[n].extend([lo, hi])
        print(label, panel, [(n, min(v), max(v)) for n, v in sorted(gains.items())])


def challenge(graph, label, selections):
    ranks = sorted({k[2] for k in graph if k[0] == "199c"})
    assert ranks == [8, 9, 83]
    first = None
    for loss in range(4):
        ranges = defaultdict(list)
        for dropped in combinations(ranks, loss):
            for ma, mb in sorted(selections):
                allowed = {"199a": ma, "199b": mb, "199c": -1}
                part = {k: v for k, v in graph.items() if allowed[k[0]] & (1 << k[2])
                        and not (k[0] == "199c" and k[2] in dropped)}
                n, lo, hi = exact(part)
                assert (n, lo) == audit.solve(part, -1)[:2] and hi == audit.solve(part, 1)[1]
                ranges[n].extend([lo, hi])
                if n and lo <= 0 and first is None:
                    first = loss
                    witness = sorted({(k[0], k[2]) for k in graph if k not in part})
                    print("witness", label, "omit", witness, "bounds", n, lo, hi)
        if loss == 3:
            print("no-199c", label, [(n, min(v), max(v)) for n, v in sorted(ranges.items())])
    print("minimum-deletions", label, first)


def main(path):
    data, depths = audit.read(path)
    group = audit.GROUPS[0]
    raw = audit.graph(data, depths, group)
    graph = {k: v for k, v in dict(audit.panels(group, raw))["both"].items() if v}
    print("movement cases", len(raw), len(graph), "all credited", exact(graph))
    names, t, _, _, labels, _ = audit.audit_columns(path)
    for error in (100000, 1000000):
        print("error us", error)
        choices = []
        for tag in LIMITS:
            times = sorted(round(u*1e6) for u in t[(names == ("sw05_"+tag).encode()) & (labels == b"SC")])
            ranks = sorted({k[2] for k in graph if k[0] == tag})
            choices.append(patterns(tag, times, error, ranks))
        for a, b in product(*[d.items() for d in choices]):
            selections = list(product(a[1], b[1]))
            compare(graph, (a[0], b[0]), selections)
            challenge(graph, (a[0], b[0]), selections)
    print("reversed timing and assignment checks passed")


if __name__ == "__main__":
    main(sys.argv[1])
