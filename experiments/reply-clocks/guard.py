"""Paired comparison of abstention and penalty, with two exact checks."""
import sys
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import lcm
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
import score

CASES = (
    ("steady", 0, 0), ("common-half", 0, 2), ("common-all", 0, 4),
    ("follow-half", 2, 0), ("follow-quarter", 1, 0), ("mixed", 2, 1)
)


def integrate(f, c, uniform, penalty):
    # For continuous E the sign is constant between -200, -100, 0, 100, 200.
    # Integrate each equal-width interval at its midpoint.
    errors = [-150, -50, 50, 150] if uniform else [-200, 0, 0, 200]
    tally = Counter()
    types = ["f"]*f + ["c"]*c + ["s"]*(4-f-c)
    for kind, x, e, fifth in product(types, [-100, 100], errors, range(5)):
        y = e if kind == "s" else x+e
        if kind == "c" and fifth != 0:
            vote = -int(penalty)
        else:
            vote = (x*y > 0) - (x*y < 0)
        tally[vote] += 1
    return {i: F(tally[i], 160) for i in [1, -1, 0]}


def weights(f, c, uniform, penalty):
    # In 80 equiprobable units a quarter of the sample is 20.
    # A shift wins 3/4. The unmarked fraction of common shifts is 1/5.
    same = (4-f-c)*(10 if uniform else 5)
    wins = same + 15*f + 3*c
    losses = same + 5*f + c + (16*c if penalty else 0)
    return wins, losses, 80 - wins - losses


def main():
    level, sensitivity = [], []
    for uniform in (False, True):
        print("uniform" if uniform else "three-point")
        print("case rule win loss tie p8 empty8 p80 empty80")
        for label, f, c in CASES:
            for penalty in (False, True):
                tally = integrate(f, c, uniform, penalty)
                counts = weights(f, c, uniform, penalty)
                assert [tally[k] for k in (1, -1, 0)] == [F(x, 80) for x in counts]
                if not uniform and not penalty and f == 0 and c != 4:
                    prior = score.enumerate_worlds(F(c, 4))[1]["miss20"]
                    assert all(prior[i] == tally[i] for i in (1, -1, 0))
                # Cancelling common factors keeps the second polynomial small.
                den = lcm(*(v.denominator for v in tally.values()))
                scaled = [int(F(x*den, 80)) for x in counts]
                alt = list(check.tails(*scaled, 80))
                row = [label, "penalty" if penalty else "abstain"]
                row.extend(str(tally[k]) for k in (1, -1, 0))
                for n in (8, 80):
                    p, empty = score.rate(n, tally)
                    assert (p, empty) == alt[n]
                    row += [f"{float(p):.9g}", f"{float(empty):.5e}"]
                    if penalty and f == 0:
                        level.append(20*p <= 1)
                    if penalty and f == 2 and n == 80:
                        sensitivity.append(5*p >= 4)
                print(*row)
    print("All stated null cells at or below 5%", all(level))
    print("Every half-following cell at 80 reaches 80%", all(sensitivity))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    main()
