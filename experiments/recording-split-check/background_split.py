"""T-5127. Synthetic provenance audit, Python 3.11+, no input files."""
from collections import Counter, defaultdict
from itertools import combinations, permutations, product

KEYS = frozenset(range(4))
SPLITS = tuple(map(frozenset, combinations(sorted(KEYS), 2)))
MAPS = tuple(permutations(sorted(KEYS)))
WIDTH = (438, 4)
LABELS = ("conflict", "uncertain", "apart")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def bounds(ka, kb, links, *, pool):
    """Count original draws in both parts. A link goes from an A key to a B key."""
    require(ka <= KEYS and kb <= KEYS, "unknown calibration key")
    left = {i for i, _ in links}
    right = {j for _, j in links}
    require(left <= KEYS and right <= KEYS, "unknown alias")
    require(len(links) == len(left) == len(right), "links must be one-to-one")
    crossed = sum((i in ka) != (j in kb) for i, j in links)
    if pool == "separate":
        require(not links, "contradictory provenance")
        return 0, 0
    if pool == "unknown":
        # No certified common roster. Known crossings are still evidence.
        return crossed, None
    require(pool == "bijective", "unsupported relationship")
    n = len(KEYS - left)
    a, b = len(ka - left), len(kb - right)
    return crossed + abs(a - b), crossed + min(a + b, 2*n - a - b)


def decision(interval):
    low, high = interval
    return "conflict" if low else "apart" if high == 0 else "uncertain"


def views(ka, kb, repeat=1):
    """Unique view keys, no scores. Retain refusals, including the first view."""
    for family, calibration in enumerate((ka, kb)):
        for i in sorted(KEYS):
            for v in range(WIDTH[family] * repeat):
                yield family, i, v, "K" if i in calibration else "T", v == 0


def audit(rows, edges, repeat=1):
    """Link original backgrounds and discarded cache nodes before counting views."""
    parent = {}

    def root(x):
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for u, v in edges:
        parent[root(u)] = root(v)
    by_part = {"K": Counter(), "T": Counter()}
    seen, uses = set(), defaultdict(set)
    for f, i, v, part, refused in rows:
        require(f in (0, 1) and i in KEYS and 0 <= v < WIDTH[f]*repeat, "view key")
        require((f, i, v) not in seen, "duplicate view")
        seen.add((f, i, v))
        uses[f, i].add(part)
        # No filtering on detector output, including refused views.
        by_part[part][root((f, i))] += 1
    require(len(seen) == len(KEYS)*sum(WIDTH)*repeat, "incomplete coverage")
    require(all(len(s) == 1 for s in uses.values()), "split inside family")
    k, t = by_part["K"], by_part["T"]
    shared = k.keys() & t.keys()
    return len(shared), len(t.keys() - k.keys()), sum(t[x] for x in shared), sum(t.values())


def oracle(ka, kb, mapping):
    """Direct tally by original A draw, with B labels assigned at construction."""
    shared = unseen = affected = total = 0
    for i, j in enumerate(mapping):
        test_a, test_b = i not in ka, j not in kb
        count = WIDTH[0]*test_a + WIDTH[1]*test_b
        total += count
        if test_a != test_b:
            shared += 1
            affected += count
        elif test_a:
            unseen += 1
    return shared, unseen, affected, total


def exposed(p, mask):
    return tuple((i, j) for i, j in enumerate(p) if mask & (1 << i))


def possibilities(partial):
    return [p for p in MAPS if all(p[i] == j for i, j in partial)]


def enumerate_grid():
    complete, masked, unique = Counter(), Counter(), Counter()
    seen = set()
    for ka, kb in product(SPLITS, repeat=2):
        rows = list(views(ka, kb))
        for p in MAPS:
            edges = [((0, i), (1, j)) for i, j in enumerate(p)]
            outcome = audit(rows, edges)
            require(outcome == oracle(ka, kb, p), "view and original counts differ")
            complete[outcome] += 1
            for mask in range(16):
                partial = exposed(p, mask)
                interval = bounds(ka, kb, partial, pool="bijective")
                label = decision(interval)
                masked[label] += 1
                require(interval[0] <= outcome[0] <= interval[1], "truth excluded")
                key = (ka, kb, partial)
                if key in seen:
                    continue
                seen.add(key)
                counts = [oracle(ka, kb, q)[0] for q in possibilities(partial)]
                require(interval == (min(counts), max(counts)), "bound mismatch")
                unique[label] += 1
    print("shared | T-only | T windows on shared draws | T windows | designs")
    for outcome, n in sorted(complete.items()):
        print(*outcome, n)
    print("partial maps | conflict uncertain apart total")
    for name, result in (("masked", masked), ("distinct", unique)):
        print(name, *(result[k] for k in LABELS), result.total())
    require(complete.total() == len(SPLITS)**2 * len(MAPS), "incomplete grid")
    require(masked.total() == 16*complete.total(), "missing mask")


def controls():
    k = frozenset((0, 1))
    rows = list(views(k, k))
    print("control | shared T-only affected T-total")
    for p, expected in (((0, 1, 2, 3), 0), ((0, 2, 1, 3), 2), ((2, 3, 0, 1), 4)):
        # Only endpoints produce views. The excluded copy still connects them.
        edges = []
        for i, j in enumerate(p):
            proxy = ("discarded", i)
            edges.extend([((0, i), proxy), (proxy, (1, j))])
        result = audit(rows, edges)
        require(result == oracle(k, k, p) and result[0] == expected, "cache chain")
        require(audit(reversed(rows), reversed(edges)) == result, "order dependence")
        twice = audit(views(k, k, 2), edges, 2)
        require(twice == result[:2] + tuple(2*x for x in result[2:]), "view replication")
        print("".join(map(str, p)), *result)
    separate = audit(rows, [])
    require(separate[:3] == (0, 4, 0), "numeric key collision")
    print("separate", *separate)
    # Lost cache history leaves only within-part matches 0->0 and 3->3.
    partial = ((0, 0), (3, 3))
    require(bounds(k, k, partial, pool="bijective") == (0, 2), "missing bridge")
    require(decision(bounds(k, k, [], pool="unknown")) == "uncertain", "unknown pool")
    require(decision(bounds(k, k, [(1, 2)], pool="unknown")) == "conflict", "witness")
    require(decision(bounds(k, k, [], pool="separate")) == "apart", "disjoint pools")
    for trial in (lambda: bounds(k, k, [(1, 2), (3, 2)], pool="bijective"),
                  lambda: bounds(k, k, [(1, 4)], pool="bijective"),
                  lambda: bounds(k, k, [(0, 0)], pool="separate"),
                  lambda: audit(rows[1:], []), lambda: audit(rows + rows[:1], [])):
        try:
            trial()
        except ValueError:
            continue
        raise AssertionError("invalid input accepted")
    print("discarded bridges retained, unresolved [0,2], five invalid inputs rejected")


def scale_check():
    a = Counter(i for i in range(500) for v in range(WIDTH[0]))
    b = Counter((panel, i) for panel in "NV" for arm in range(WIDTH[1])
                for i in range(80000, 84000))
    require((a.total(), b.total()) == (219000, 32000), "published view count")
    print("A evaluation keys/views", len(a), a.total())
    print("B calibration panel-index keys/views", len(b), b.total())


if __name__ == "__main__":
    scale_check()
    controls()
    enumerate_grid()
    print("All checks agree")
