"""T-2695. Can own-history eligibility remove selection via later records?"""
from collections import Counter
from fractions import Fraction as F
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
from math import prod
from pathlib import Path

# Use the frozen count diagnostic, movement and slot generator by path under -I.
spec = spec_from_file_location("fixed", Path(__file__).with_name("fixed.py"))
fixed = module_from_spec(spec)
spec.loader.exec_module(fixed)
HALF, T = fixed.HALF, fixed.T
bit = fixed.bit
ARMS = ("cue", "control", "reference", "reference-control")
CUE_SHARE = F(1, 4)


def state_prior(z, cue):
    # Generate the latent state first, then generate cue status given state.
    return bit(z, F(5, 12)) * bit(cue, F(2, 5) if z else F(1, 7))


def terminal(calls, cue):
    t = T[-1]
    outside = (t,) if cue else ()
    assert 120 <= t - 120 and t + 30 <= 990
    if any(t - 61 < s <= t for s in calls) or any(t - 31 < s < t for s in outside):
        return None
    starts = [s for s in calls if t - 120 <= s < t]
    up = [s for s in range(30, t, 120) if s >= t - 120]
    if not starts or not up:
        return None
    cov = (fixed.depth(t), (fixed.depth(t) - fixed.depth(t - 10)) / 10,
           t - max(up), t - max(starts), sum(s < t - 60 for s in starts))
    # All accepted records must match exactly, even across streams.
    assert cov == (31, (31 - fixed.depth(t - 10)) / 10, 90, 105, 1)

    def wait(events):
        return min((s - t for s in events if t < s <= t + 30), default=31)
    return wait(calls), wait(outside)


def arm(cue, p, rho):
    full, accepted, slots = Counter(), Counter(), Counter()
    mimic_gap = F(0)
    for bits in product((0, 1), repeat=8):
        h, o = bits[::2], bits[1::2]
        prefix = HALF**4 * prod(bit(h[i + 1], HALF + rho * (o[i] - HALF))
                                for i in range(3))
        w = prefix * bit(o[-1], p)
        full[bits] = w

        # Compare every record before any eligibility check, including failures.
        if p == (F(3, 4) if cue else HALF):
            mixture = sum(state_prior(z, cue) * prefix * bit(o[-1], 1 if z else F(1, 4))
                          for z in (0, 1))
            mimic_gap = max(mimic_gap, abs(mixture / bit(cue, CUE_SHARE) - w))

        slot = terminal(fixed.record(h, o), cue)
        assert (slot is not None) == bool(h[-1])
        if slot is not None:
            accepted[bits] += w
            slots[slot] += w

    a = sum(accepted.values())
    assert len(full) == 256 and len(accepted) == 128 and sum(full.values()) == 1
    assert a == HALF and mimic_gap == 0
    # First four independent attempts, integrating out every failed prefix.
    capped = Counter()
    for k in range(4):
        for hist, w in accepted.items():
            capped[hist] += (1 - a)**k * w
    mass = sum(capped.values())
    assert mass == 1 - (1 - a)**4
    assert all(capped[h] / mass == accepted[h] / a for h in full)
    cond = {s: w / a for s, w in slots.items()}
    assert cond == {(15, 31): p, (31, 31): 1 - p}
    return a, mass, cond, mimic_gap


def race(pair):
    (a, u), (b, v) = pair
    rival = min(u, v)
    stop = min(30, a, b, rival)
    return int(a == stop < rival), int(b == stop < rival), stop


def matched(laws, p):
    joint, rates, time = Counter(), Counter(), Counter()
    for slots in product(*laws):
        w = prod(law[s] for law, s in zip(laws, slots, strict=True))
        credits = []
        for j in (0, 2):
            a, b, duration = race(slots[j:j+2])
            credits.extend((a, b))
            rates[j] += w * a / duration
            rates[j+1] += w * b / duration
            time[j] += w * duration
        joint[tuple(credits)] += w

    analytical = {o: prod(bit(v, r) for v, r in zip(o, (p, HALF, HALF, HALF)))
                  for o in product((0, 1), repeat=4)}
    assert joint == analytical and len(joint) == 16
    a, b, c, d = (rates[i] for i in range(4))
    assert (a, b, c, d) == (p / 15, HALF / 15, HALF / 15, HALF / 15)
    assert (time[0], time[2]) == (15 + 15 * (1-p) * HALF, 15 + 15 * HALF**2)
    print("  pair seconds", time[0], time[2], "rates", a, b, c, d,
          "RR", a/b, "D", a-b, "S", c-d, "D-S", a-b-c+d)
    fixed.verify(joint, p, HALF)


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    for cue in (0, 1):
        total = sum(state_prior(z, cue) for z in (0, 1))
        assert total == bit(cue, CUE_SHARE)
        assert state_prior(1, cue) / total == F(1 + cue, 3)
    print("arms", *ARMS)
    print("record counts are expectations for uncapped sampling")
    for rho, p in product((F(0), HALF, -HALF), (HALF, F(3, 4))):
        print("rho", rho, "cue", p)
        arms = [arm(i == 0, p if i == 0 else HALF, rho) for i in range(4)]
        a, cap, laws, gaps = zip(*arms)
        cost_q, cost_s = 4 / prod(a), sum(1 / x for x in a)
        print("  quartet pass", prod(a), "stream pass per arm", a[0],
              "by four per arm", cap[0], "all by four", prod(cap))
        print("  records per set quartet", cost_q, "streams", cost_s)
        if p > HALF:
            print("  largest absolute mimic gap per arm, including failures", *gaps)
        matched(laws, p)
        print("  N records_quartet records_stream X_cut X-Y_cut support opposite zero_arm")
        passed = []
        for n in fixed.GRID:
            up, down, empty = fixed.probabilities(n, p, HALF)
            print(" ", n, n*cost_q, n*cost_s, fixed.cutoff(n), fixed.cutoff(2*n),
                  *map(fixed.display, (up, down, empty)))
            if p == HALF:
                assert up == down and max(up, down) <= F(1, 20)
            elif up >= F(4, 5):
                passed.append(n)
        if p > HALF:
            print("  first grid N reaching 80%", min(passed, default="none"))


if __name__ == "__main__":
    main()
