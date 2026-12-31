"""One map for the entire date. Positions are ticks, offsets are 20,000ths of a tick."""
from collections import Counter
from itertools import pairwise, product

from verify import MS, U

D = 20_000  # At 50 ppm a change in position of one tick permits one offset unit.
WIDTH = 200 * MS * D


def envelope(strips, x, votes=None):
    lower = [lo - abs(x - y) for y, lo, hi in strips]
    upper = [hi + abs(x - y) for y, lo, hi in strips]
    left, right = max(lower), min(upper)
    if left > right:
        raise ValueError("Inconsistent train constraints")
    if votes is not None:
        for values, extreme in [(lower, left), (upper, right)]:
            votes.update(i for i, v in enumerate(values) if v == extreme)
    return left, right


def independent(early, late, conflict):
    """Match disjoint conflicts, then exhibit as many misses as this allows."""
    edges = {i: [j for j in late if conflict(i, j)] for i in early}
    mate = {}  # late -> early

    def augment(i, visited):
        for j in edges[i]:
            if j not in visited:
                visited.add(j)
                if j not in mate or augment(mate[j], visited):
                    mate[j] = i
                    return True
        return False

    for i in early:
        augment(i, set())
    # From unmatched early nodes alternate out along conflicts and back along matches.
    left = set(early) - set(mate.values())
    right = set()
    queue = sorted(left)
    for i in queue:
        for j in edges[i]:
            right.add(j)
            if mate[j] not in left:
                left.add(mate[j])
                queue.append(mate[j])
    kept = set(late) - right
    assert len(set(mate.values())) == len(mate)
    assert all(conflict(i, j) for j, i in mate.items())
    assert not any(conflict(i, j) for i in left for j in kept)
    assert len(left) + len(kept) == len(early) + len(late) - len(mate)
    return left, kept, mate


def solve(strips, targets, width=WIDTH):
    """targets = (B time, A-B offset). A hit includes both endpoints."""
    bounds = [envelope(strips, x) for x, d in targets]
    early = [i for i, (_, d) in enumerate(targets) if bounds[i][0] < d - width]
    late = [i for i, (_, d) in enumerate(targets) if bounds[i][1] > d + width]

    def slack(i, j):
        x, a = targets[i]
        y, b = targets[j]
        return a - width + abs(x - y) - (b + width)

    left, right, mate = independent(early, late, lambda i, j: slack(i, j) <= 0)
    # Raise the lower envelope at all retained late queries. Choose a common
    # strictly positive increment below every relevant slack. Double units
    # to represent half the minimum exactly.
    gaps = [bounds[j][1] - targets[j][1] - width for j in right]
    gaps.extend(slack(i, j) for i in left for j in right)
    step = min(gaps, default=1)
    assert step > 0

    def witness(x, lower):
        return max([2*lower] + [2*(targets[j][1] + width - abs(x - targets[j][0])) + step
                                for j in right])

    knots = []
    for x, lo, hi in strips:
        v = witness(x, envelope(strips, x)[0])
        assert 2*lo <= v <= 2*hi
        knots.append((x, v))
    hit = []
    for i, (x, d) in enumerate(targets):
        v = witness(x, bounds[i][0])
        knots.append((x, v))
        assert (v < 2*(d-width)) == (i in left)
        assert (v > 2*(d+width)) == (i in right)
        if abs(v - 2*d) <= 2*width:
            hit.append(i)
    assert all(abs(v-w) <= 2*(y-x) for (x, v), (y, w) in pairwise(sorted(knots)))
    assert len(hit) == len(targets) - len(early) - len(late) + len(mate)
    return len(hit), (len(early), len(late), mate, left, right, hit, step)


def transfer(pairs, calls, origin, details):
    """Use the same roster for the individual tests, joint tests and sensitivity."""
    strips = [(x, (t-x)*D-WIDTH, (t-x)*D+WIDTH) for x, t in pairs]
    targets = [(x, (t-x)*D) for x, t in calls]
    start, stop = pairs[0][0], pairs[-1][0]
    gap = max(y-x for (x, _), (y, _) in pairwise(pairs))
    print("  anchors / span s / widest gap s", len(pairs), seconds(stop-start), seconds(gap))
    assert all(lo <= origin*D <= hi for x, lo, hi in strips)
    assert all(abs(d - origin*D) <= WIDTH for x, d in targets)
    votes = Counter()
    counts = Counter()
    distances = {}
    slacks = []
    for i, (x, d) in enumerate(targets):
        low, high = envelope(strips, x, votes)
        slacks.append((d-WIDTH-low, high-d-WIDTH))
        near = min(abs(x-y) for y, t in pairs)
        group = "inside" if start <= x <= stop else "outside"
        distances.setdefault(group, []).append(near)
        results = []
        for shift in (0, -1840, 1840):
            delta = d + shift*MS*D
            if delta-WIDTH <= low and high <= delta+WIDTH:
                status = "every"
            elif high < delta-WIDTH or low > delta+WIDTH:
                status = "none"
            else:
                status = "some"
            counts[group, shift, status] += 1
            results.append(status)
        if details:
            print("  query", i+1, group, seconds(near), *results)
    print("  before / after", sum(x < start for x, _ in targets), sum(x > stop for x, _ in targets))
    print("  smallest early / late slack ms", *(f"{min(col)/(MS*D):.6f}" for col in zip(*slacks)))
    for group in ("inside", "outside"):
        ds = distances.get(group, [])
        bounds = [seconds(x) for x in (min(ds), max(ds))] if ds else ["-", "-"]
        print(" ", group, len(ds), "nearest s range", *bounds)
        for shift in (0, -1840, 1840):
            print("    shift ms", shift, "every/some/none",
                  *(counts[group, shift, k] for k in ("every", "some", "none")))
    # Short independent obstruction: two different queries whose only possible
    # misses require a larger offset change than their separation permits.
    for i, (x, d) in enumerate(targets):
        for j, (y, e) in enumerate(targets[:i]):
            need = d-e + 2*WIDTH
            if slacks[i][0] <= 0 and slacks[j][1] <= 0 and need >= abs(x-y):
                print("  forced hit among", j+1, i+1, "need more than / allowed ms",
                      f"{need/(MS*D):.6f}", f"{abs(x-y)/(MS*D):.6f}")
    n, cert = solve(strips, targets)
    early, late, mate, left, right, hit, step = cert
    print("  early / late options, disjoint conflicts", early, late, len(mate))
    print("  early / late misses, min / max hits, majority", len(left), len(right),
          n, len(targets), 2*n > len(targets))
    print("  witness hit ranks", *(i+1 for i in hit))
    if details:
        print("  conflicts (early, late)", sorted((i+1, j+1) for j, i in mate.items()))
        print("  early misses", sorted(i+1 for i in left))
        print("  late misses", sorted(i+1 for i in right), "doubled increment", step)
    rank = sorted(votes, key=lambda i: (-votes[i], pairs[i]))[:2]
    assert len(rank) == 2
    print("  top anchors (rank, votes)", [(i+1, votes[i]) for i in rank])
    margin = (2*D+1)*MS
    assert all(lo+margin <= origin*D <= hi-margin for x, lo, hi in strips)
    for k in (1, 2):
        chosen = rank[:k]

        def minimum(change=0, moves=()):
            altered = strips.copy()
            for j, i in enumerate(chosen):
                x, lo, hi = strips[i]
                dx, dt = moves[2*j:2*j+2] if moves else (0, 0)
                delta = D*(dt-dx)
                altered[i] = (x+dx, lo+delta-change, hi+delta+change)
            return solve(altered, targets)[0]

        a, b = minimum(margin), minimum(-margin)
        assert a <= n <= b
        print("  disturbed", k, "relaxed / tightened minima", a, b)
        if a != b:
            corners = Counter(minimum(moves=m) for m in product((-MS, MS), repeat=2*k))
            assert a <= min(corners) <= max(corners) <= b
            print("    endpoint minima and frequencies", sorted(corners.items()))
            # Additional checks after the corner results. See drift.md.
            if k == 1 and min(map(min, slacks)) > MS:
                print("    either the early or late envelope still misses all")
            if k == 2:
                for us in (600, 800):
                    r = us*MS//1000
                    print("    opposite shifts us", us, "minimum", minimum(moves=(-r, r, r, -r)))


def seconds(ticks):
    return f"{ticks/U:.6f}"
