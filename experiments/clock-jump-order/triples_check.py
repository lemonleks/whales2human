"""T-5119. Integer replay of triples-plan.md by a coverage sweep."""
from functools import cache
from itertools import combinations, product
from math import lcm

F = 9766
T = lcm(960, 2048*1500, 2048*256*F, 2048*2500000)  # ticks per sample
E = T//256
X = (0, 25, 75, 100)
# positions, signed source coordinate, phase offset /64, age (s),
# reciprocal rate, jump /8, delay /8, positive gaps /256
GRIDS = {
    "A": (X, 1475, 2, 32, 1024, 12, 6, (1, 4, 64, 256, 1024)),
    "B": (X, 2675, 6, 48, 2048, 10, 10, (1, 5, 96, 320, 896)),
    "C": (X, 1825, 3, 20, 512, 6, 7, (1, 6, 80, 288, 1280)),
    "D": ((0, 20, 60, 100), -3125, 5, 36, 1024, 8, 11, (1, 7, 112, 352, 1152)),
}


def observe(x, source, age, s, gap, delay, affected, r=0, u=0, step=0, cut=0):
    # Run clocks from alignment and subtract the physical reference origin.
    start = s-step*(cut <= 0)
    times = [(abs(source-p)-abs(source))*F*T//1500 + delay*(i in affected)
             for i, p in enumerate(x)] + [gap*E]
    values = []
    for t, rate in zip(times, (0, r, -r, r, u)):
        elapsed = age*T + t//F
        assert t % F == 0 and elapsed*rate % T == 0
        y = start + (F*T+rate)*elapsed//T + step*(t >= cut)
        values.append(y-F*age*T)
    return tuple((v+T//2)//T for v in values[:4]), values[-1]


def sweep(cells, depth):
    # Coverage on [a,b) equals coverage at a, even at simultaneous starts and ends.
    edges = sorted({t for pair in cells for t in pair})
    return tuple((a, b) for a, b in zip(edges, edges[1:])
                 if sum(lo <= a < hi for lo, hi in cells) >= depth)


@cache
def regions(x, q, m, age, rho, jump, depth):
    cells = []
    for p, k in zip(x, m):
        center = k*T - q*p*F*T//1500
        width = T//2
        if p:
            spacing = (6*p+24)//25
            drift = -(-960*rho*(1500*age+p)//(1500*T))
            width += (spacing+drift)*(T//960) + jump
        cells.append((center-width, center+width))
    return sweep(cells, depth)


def infer(x, q, m, v, age, rho, jump, depth, trusted=True):
    if len(m) != 4 or None in m or v is None:
        return "missing", ()
    if not trusted or None in (age, rho, jump) or min(age, rho, jump) < 0:
        return "invalid", ()
    pieces = regions(x, q, m, age, rho, jump, depth)
    if not pieces:
        return "empty", ()
    h = E+jump+age*rho+rho//2500000
    return (-1 if v+h < pieces[0][0] else
            1 if v-h > pieces[-1][1] else "ambiguous"), pieces


def controls():
    cells = [(0, 6), (0, 6), (0, 2), (4, 6)]
    assert sweep(cells, 3) == ((0, 2), (4, 6))
    assert sweep(cells, 4) == ()
    m, v = observe(X, 1475, 32, -3*T//32, 64, 3*T//4, (1,))
    assert (m, v) == observe(X, 1475, 32, 13*T//32, -64, 0, ())
    assert m == (0, -162, -488, -651) and v == 5*T//32
    for depth in (3, 4):
        def test(m=m, v=v, age=32, rho=0, jump=0, trusted=True):
            return infer(X, -1, m, v, age, rho, jump, depth, trusted)[0]
        assert test() == ("ambiguous" if depth == 3 else -1)
        assert test(m=(None, *m[1:])) == test(v=None) == "missing"
        assert test(m=(0, 0, 0, 0)) == "empty"
        assert test(trusted=False) == "invalid"
        for field in ("age", "rho", "jump"):
            for bad in (None, -1):
                assert test(**{field: bad}) == "invalid"
        pieces = regions(X, -1, m, 32, 0, 0, depth)
        lo, hi = pieces[0][0]-E, pieces[-1][1]+E
        assert test(v=lo) == test(v=hi) == "ambiguous"
        assert test(v=lo-1) == -1 and test(v=hi+1) == 1


def score(row, result, s, g, baseline):
    y, pieces = result
    row[0] += 1
    row[7] += y != "missing" and not any(l <= s < h for l, h in pieces)
    if isinstance(y, int):
        row[1] += 1
        row[5] += g*y <= 0
        row[6] += abs(g) <= 1
        row[10] += baseline == "empty"
        if isinstance(baseline, int):
            assert y == baseline
    else:
        row[{"missing": 2, "empty": 3, "ambiguous": 4}[y]] += 1
        if isinstance(baseline, int):
            row[8 if baseline*g > 0 else 9] += 1


def replay(grid, x, source, offset, age, den, size, delay, positive):
    q = -1 if source > 0 else 1
    phases = [(8*i+offset)*T//64 for i in range(-4, 4)]
    gaps = [0]+[k*sign for k in positive for sign in (-1, 1)]
    cuts = (q*F*T//30, -positive[1]*E, positive[1]*E)
    inputs = [("direct", (), None)]
    inputs += [(f"drop{i}", (), i) for i in range(4)]
    inputs += [(f"late{i}", (i,), None) for i in range(4)]
    copies = 16 if grid in "AB" else 1
    if copies == 1:
        inputs += [(f"late{i}{j}", (i, j), None) for i, j in combinations(range(4), 2)]
    for arm in ("sync", "reset"):
        rho, jump = (0, 0) if arm == "sync" else (T//den, size*T//8)
        rates = (-rho, rho)
        clocks = [()] if arm == "sync" else list(product(rates, rates, (-jump, jump), cuts))
        for label, affected, drop in inputs:
            groups = {4: [], 3: []}
            for clock in clocks:
                rows = {4: [0]*11, 3: [0]*11}
                for s, g in product(phases, gaps):
                    m, v = observe(x, source, age, s, g, delay*T//8, affected, *clock)
                    if drop is not None:
                        m = m[:drop]+(None,)+m[drop+1:]
                    full = infer(x, q, m, v, age, rho, jump, 4)
                    t7 = infer(x, q, m, v, age, rho, jump, 3)
                    score(rows[4], full, s, g, full[0])
                    score(rows[3], t7, s, g, full[0])
                for depth in groups:
                    groups[depth].append(rows[depth])
            for depth, name in ((4, "full"), (3, "T7")):
                data = groups[depth]
                counts = [copies*sum(column) for column in zip(*data)]
                assert counts[0] == 88*copies*len(clocks) == sum(counts[1:5])
                worst = max((row[5], row[1]) for row in data) if copies == 1 else (0, 0)
                print("ROW", grid, arm, label, name, *counts, *worst)


if __name__ == "__main__":
    controls()
    for grid, params in GRIDS.items():
        replay(grid, *params)
