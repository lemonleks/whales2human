"""Independent integer replay of the hidden-fault grids, with no external inputs."""
from functools import cache
from itertools import combinations, product
from math import lcm

F = 9766
T = lcm(960, 60*2048, 256*2048*F, 256*2048*78125)
E = T//256
X = (0, 25, 75, 100)
ONE = (1, 2, 4, 8, 16)
REPORTS = (0, *ONE, *(a+b for a, b in combinations(ONE, 2)))
PICKS = ("direct", *(f"drop{i}" for i in range(4)), *(f"late{i}" for i in range(4)))


def observe(radius, age, s, r, u, a, cut, d, late=-1, delay=0):
    """Run absolute clocks. Subtract the direct reference even when its pick is late."""
    times = [(abs(radius-x)-radius)*F*T//1500 + delay*(i == late)
             for i, x in enumerate(X)] + [d]
    changed = int(cut is not None and cut <= 0)
    start = (s-changed*a) % T
    origin = start+age*F*T+changed*a-s
    assert origin % T == 0
    labels = sum(1 << i for i, p in enumerate(times) if cut is not None and p >= cut)
    readings = []
    for i, b in enumerate((0, r, -r, r, u)):
        elapsed = age*T + times[i]//F
        assert times[i] % F == 0 and elapsed*b % T == 0
        y = start + F*elapsed + elapsed*b//T + ((labels >> i) & 1)*a
        readings.append(y-origin)
    return tuple((v+T//2)//T for v in readings[:4]), readings[4], labels


@cache
def windows(m, bits, age, rho, jump):
    # bits=None means full margin. Each label vector is compared with its own bit 0.
    h = E+age*rho+8*rho//(256*78125)
    centers = [mk*T+x*F*T//1500 for mk, x in zip(m, X)]
    base = [(w + (-(-960*rho*(1500*age+x)//(1500*T)) if x else 0))*(T//960)
            for w, x in zip((480, 486, 498, 504), X)]
    valid = []
    hypotheses = (30,) if bits is None else (bits ^ mask for mask in (0, *ONE))
    for candidate in hypotheses:
        rel = candidate ^ (31 if candidate & 1 else 0)
        widths = [w + ((rel >> i) & 1)*jump for i, w in enumerate(base)]
        lo = max(c-w for c, w in zip(centers, widths))
        hi = min(c+w for c, w in zip(centers, widths))
        if lo < hi:
            valid.append((lo, hi, h + (jump if rel & 16 else 0)))
    if not valid:
        return (), 0, 0
    return tuple((l, u) for l, u, _ in valid), min(l-p for l, _, p in valid), max(u+p for _, u, p in valid)


def decide(m, v, labels, age, rho, jump, full, trusted=True, direct=True):
    if len(m) != 4 or None in m or v is None:
        return "missing", ()
    if not direct or None in (age, rho, jump) or min(age, rho, jump) < 0:
        return "invalid", ()
    if not full and (not trusted or labels is None or len(labels) != 5 or any(b not in (0, 1) for b in labels)):
        return "invalid", ()
    bits = None if full else sum(b << i for i, b in enumerate(labels))
    spans, lower, upper = windows(m, bits, age, rho, jump)
    if not spans:
        return "empty", ()
    return (-1 if v < lower else 1 if v > upper else "ambiguous"), spans


def score(row, result, s, gap):
    answer, spans = result
    row[0] += 1
    required = answer == "missing" or abs(gap) <= 1
    row[7] += answer != "missing" and not any(l <= s < u for l, u in spans)
    row[8] += required
    if isinstance(answer, int):
        row[1] += 1
        row[6] += abs(gap) <= 1
        row[9] += required
        if gap*answer <= 0:
            row[5] += 1
            row[10] = max(row[10], abs(gap))
    else:
        row[{"missing": 2, "empty": 3, "ambiguous": 4}[answer]] += 1


def run(grid, radius, age, den, offset, size, delay, gaps):
    phases = [(4*i+offset)*T//32 for i in range(-4, 4)]
    signed = [0] + [sign*t for t in gaps for sign in (-1, 1)]
    seen, witness = {}, None
    for arm in ("sync", "reset"):
        rho, jump = (0, 0) if arm == "sync" else (T//den, size*T//4)
        rates = (-rho, rho)
        schedules = [(0, 0, 0, None)] if not rho else list(product(
            rates, rates, (-jump, jump), (-F*T//30, -gaps[1]*E, gaps[1]*E)))
        rows = {k: [0]*11 for k in product(PICKS, REPORTS, ("T6", "full"))}
        for s, gap, (r, u, a, cut) in product(phases, signed, schedules):
            args = radius, age, s, r, u, a, cut, gap*E
            baseline = observe(*args)
            for idx, pick in enumerate(PICKS):
                m, v, actual = baseline if idx < 5 else observe(*args, idx-5, delay*T//4)
                missing = 1 <= idx <= 4
                # Search for a common report within two flips of either true vector.
                if not missing and gap:
                    key = (age, rho, jump, m, v)
                    for other, old_gap in seen.setdefault(key, {}).items():
                        if gap*old_gap < 0 and (actual ^ other).bit_count() <= 4:
                            common = next(actual ^ flip for flip in REPORTS if (actual ^ flip ^ other) in REPORTS)
                            witness = key, common, old_gap, gap
                    seen[key][actual] = gap
                for flip in REPORTS:
                    report = tuple(((actual ^ flip) >> i) & 1 for i in range(5))
                    marks = m
                    if missing:
                        marks = m[:idx-1]+(None,)+m[idx:]
                        report = report[:idx-1]+(None,)+report[idx:]
                    answers = []
                    for rule in ("T6", "full"):
                        result = decide(marks, v, report, age, rho, jump, rule == "full")
                        answers.append(result[0])
                        score(rows[pick, flip, rule], result, s, gap)
                    if missing:
                        assert answers == ["missing", "missing"]
                    if idx == 0 and flip.bit_count() <= 1 and isinstance(answers[1], int):
                        assert answers[0] == answers[1]
        for key, row in rows.items():
            assert row[0] == sum(row[1:5]) == 88*len(schedules)
            print("ROW", grid, arm, *key, *row)
        for n in (0, 1):
            scope = [rows["direct", flip, "T6"] for flip in REPORTS if flip.bit_count() == n]
            assert all(not any(row[5:8]) for row in scope)
            assert 10*sum(row[1] for row in scope) >= sum(row[0] for row in scope)
    return witness


def controls():
    # The complementary full-width vectors have distances adding to five.
    # One is always within two repairs. Its vote dominates every narrower vote.
    assert all(any(bits ^ flip in (1, 30) for flip in REPORTS) for bits in range(32))
    rate = T//1024
    a = -3*(T+rate//F)//2
    left, right = [observe(1250, 24, 0, rate, rate, a, 2*E, d) for d in (-3*T//4, 3*T//4)]
    m, v, bits = left
    assert bits == 0 and right == (m, v, 16)
    labels = (0,)*5
    for full in (False, True):
        def test(m=m, v=v, labels=labels, rho=rate, jump=2*T, **kw):
            return decide(m, v, labels, 24, rho, jump, full, **kw)[0]
        assert test() == "ambiguous" and test(v=None) == "missing"
        assert test(m=(0, 0, 0, 0)) == "empty"
        assert test(rho=None) == test(jump=-1) == test(direct=False) == "invalid"
        if not full:
            assert test(labels=(0, 1, 2, 0, 0)) == test(trusted=False) == "invalid"
        _, lo, hi = windows(m, None if full else 0, 24, rate, 2*T)
        assert test(v=lo) == test(v=hi) == "ambiguous"
        assert test(v=lo-1) == -1 and test(v=hi+1) == 1


if __name__ == "__main__":
    controls()
    pair = run("A", 1475, 32, 1024, 1, 6, 3, (1, 4, 64, 256, 1024))
    assert pair and pair[-2]*pair[-1] < 0
    assert observe(1475, 32, -3*T//32, 0, 0, 0, None, T//4, 1, 3*T//4) == (
        observe(1475, 32, 13*T//32, 0, 0, 0, None, -T//4))
    run("B", 2675, 48, 2048, 3, 5, 5, (1, 5, 96, 320, 896))
