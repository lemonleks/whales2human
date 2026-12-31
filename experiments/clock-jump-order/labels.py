"""T-5119. Rational replay for the one-label test on a known ray."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import ceil, floor

RATE = 9766
E = F(1, 256)
X = (0, 25, 75, 100)
T = tuple(-F(RATE*x, 1500) for x in X)
BASE = tuple(F(n, 960) for n in (480, 486, 498, 504))
GRIDS = (
    ("primary", 1250, 24, F(1, 1024), [F(i, 16) for i in range(-8, 8)],
     2, (F(1, 2), F(3, 2)), (1, 2, 16, 192, 512)),
    ("sensitivity", 2375, 40, F(1, 2048), [F(2*i+1, 32) for i in range(-8, 8)],
     3, (F(1, 4), F(5, 4)), (1, 3, 32, 160, 768)),
)


def reports(bits):
    yield bits
    for j in range(5):
        yield bits[:j] + (1-bits[j],) + bits[j+1:]


def observe(s, H, r, u, d, cut, a):
    times = T + (d,)
    z = tuple(int(cut is not None and t >= cut) for t in times)
    readings = [s + t + b*(H + t/RATE) + a*(bit-z[0])
                for t, b, bit in zip(times, (0, r, -r, r, u), z)]
    m = tuple(floor(y + F(1, 2)) for y in readings[:4])
    assert m[0] == 0
    return m, readings[4], z


@lru_cache(None)
def hypothesis(m, H, rho, J, bits):
    # Return two open decision thresholds and the unpadded phase interval.
    # H is in seconds. T is in samples, so use the travel time in seconds.
    drift = [F(ceil(960*rho*(H-t/RATE)), 960) if t else 0 for t in T]
    assert drift == [F(ceil(960*rho*(H+F(x, 1500))), 960) if x else 0 for x in X]
    w = [base+extra+J*abs(b-bits[0]) for base, extra, b in zip(BASE, drift, bits[:4])]
    L = max(k-t-half for k, t, half in zip(m, T, w))
    U = min(k-t+half for k, t, half in zip(m, T, w))
    if L >= U:
        return None
    h = E + rho*(H + E/F(78125, 8)) + J*abs(bits[-1]-bits[0])
    return L-h, U+h, L, U


@lru_cache(None)
def candidates(m, H, rho, J, reported, rule, error_bound=1):
    if len(m) != 4 or None in m or None in (rho, H, J):
        return ()
    if rule != 4 and (reported is None or len(reported) != 5 or None in reported):
        return ()
    if rule == 5 and error_bound != 1:
        return ()
    if rule == 5:
        alternatives = reports(reported)
    elif rule in (2, 4):
        # The four nonreference comparisons are all padded in rule 4.
        alternatives = [(0, 1, 1, 1, int(rule == 4))]
    else:
        alternatives = [reported]
    return tuple(h for z in alternatives if (h := hypothesis(m, H, rho, J, z)))


def decide(options, v, veto=False):
    if veto or not options or v is None:
        return 0
    if all(v < h[0] for h in options):
        return -1
    if all(v > h[1] for h in options):
        return 1
    return 0


def controls():
    rho, cut = F(1, 1024), 2*E
    a = -F(3, 2)*(1+rho/RATE)
    assert abs(a) < 2
    m, v, z = observe(F(0), 24, rho, rho, -F(3, 4), cut, a)
    n, w, other = observe(F(0), 24, rho, rho, F(3, 4), cut, a)
    assert (m, v) == (n, w) and z == (0,)*5 and other == (0, 0, 0, 0, 1)
    votes = [decide(candidates(m, 24, rho, 2, z, i), v) for i in range(1, 6)]
    assert votes[3:] == [0, 0]
    print("Constructed pair", m, v, "decisions", votes)
    window = hypothesis((0, -163, -489, -652), 24, rho, 0, z)
    assert window[2:] == (-F(1, 2), -F(123, 320))
    assert observe(-F(1, 2), 24, rho, rho, cut, cut, a)[2][-1] == 1
    assert observe(F(0), 24, rho, rho, -cut, -cut, a)[2][-1] == 1
    opts = candidates(m, 24, rho, 2, z, 5)
    assert not decide(opts, min(c[0] for c in opts))
    assert not decide(opts, max(c[1] for c in opts))
    assert not decide(opts, None) and not decide((), F(2))
    for bad in ((0, None, *m[2:]), (0, 0, 0, 0)):
        assert not candidates(bad, 24, rho, 2, z, 5)
    assert not candidates(m, 24, rho, None, z, 5)
    assert not candidates(m, 24, rho, 2, z, 5, None)
    assert not candidates(m, 24, rho, 2, None, 5)


def run(grid, R, H, rho, phases, edge, amplitudes, sizes):
    assert T == tuple(F(RATE*(abs(R-x)-R), 1500) for x in X)
    signs = (-1, 1)
    cuts = (-F(RATE, 30), -edge*E, edge*E)
    schedules = [(None, F(0))] + [(c, a*sign) for c, a, sign in product(cuts, amplitudes, signs)]
    gaps = [F(0)] + [sign*size*E for size, sign in product(sizes, signs)]
    counts = defaultdict(Counter)
    examples = {}
    for s, r, u, (cut, a), d in product(phases, (-rho, rho), (-rho, rho), schedules, gaps):
        m, v, truth = observe(s, H, r, u, d, cut, a)
        cross = int(truth[0] != truth[-1])
        for bad, reported in enumerate(reports(truth)):
            answers = []
            for rule in range(1, 6):
                opts = candidates(m, H, rho, abs(a), reported, rule)
                y = decide(opts, v, rule <= 2 and reported[0] != reported[-1])
                answers.append(y)
                lost = not any(L <= s < U for _, _, L, U in opts)
                wrong = bool(y and y*d <= 0)
                protected = bool(y and abs(d) <= E)
                if rule >= 4 or not bad or not a:
                    assert not (lost or wrong or protected)
                for key in ((bad, cross), ("all", "all"), ("no_ref", "all") if bad != 1 else (1, "all")):
                    c = counts[rule, *key]
                    c.update(N=1, D=int(y != 0), refused=int(y == 0), errors=int(wrong),
                             protected=int(protected), phase_lost=int(lost), empty=int(not opts))
                    if wrong:
                        c["worst"] = max(c["worst"], int(abs(d)/E))
                if wrong and (rule not in examples or abs(d) > abs(examples[rule][0])):
                    examples[rule] = d, cut, a, s, r, u, bad, m, v, reported, y
            assert not answers[3] or answers[4] == answers[3]
            if len(set(reported)) == 1:
                assert answers[3] == answers[4]
    fields = "N D refused errors protected phase_lost empty worst".split()
    for (rule, bad, cross), c in sorted(counts.items(), key=lambda item: str(item[0])):
        assert c["N"] == c["D"] + c["refused"]
        if isinstance(cross, int):
            print("ROW", grid, rule, bad, cross, *(c[f] for f in fields))
        else:
            if bad == "all":
                assert c["N"] == len(phases)*4*len(schedules)*len(gaps)*6 and c["D"]
            print("SUMMARY", grid, rule, bad, *(c[f] for f in fields),
                  f"{c['errors']}/{c['N']}", f"{c['errors']}/{c['D']}" if c["D"] else "NA")
    for rule, example in examples.items():
        print("Wrong sign or tie", grid, rule, "d cut a s r u flip marks v report call", *example)


if __name__ == "__main__":
    controls()
    print("ROW grid rule flip crossing N D refused errors protected phase_lost empty worst_in_256ths")
    for design in GRIDS:
        run(*design)
