"""Does rule A of ways.py stay silent in made-up tables where nothing reacts?

    python3 -I toy.py                 all six worlds, an hour or more on one core
    python3 -I toy.py kinds fading    some of them

No file is read. 100 made-up seasons for each world, 300 recordings a season, at a moment that does not depend on the
clicks of the listeners. Every season gets the whole of ways.py: its score, both sets of 500 rotations, the null
check and the verdict that counts. A rotation cannot vouch for itself, so the seasons are made anew each time.
An active step holds 6 clicks, a silent one none.

independent   three listeners, each active in a step with chance 0.25, steps independent. Three of four recordings
              last 533 s, the others 293 s
shared        two listeners, active in the same steps, with chance 0.25 a step
runs          three listeners that switch on and off (chance 0.12 a step) and click only while a shared state is on,
              which switches with chance 0.03 a step. Activity comes in runs and the listeners depend on each other
kinds         the world a review of version 2 built against it, in recordings of 533 s. Two listeners active in the
              same steps. Half of the recordings: a bout of 100 s, and 6 active steps in every 24. The others: a
              bout of 20 s, and 1 to 6 active steps in every 12. So the length of a bout goes with the kind of
              listener. The onset step is 37 to 41
fading        three listeners, steps independent, the chance of an active step falls evenly from 0.5 at the first
              step of a recording to 0.1 at its last. Lengths as in "independent"

Limits for these five, written before the first run: the mean of A over the seasons lies within 0.0075 of zero, a
quarter of its size limit, and each direction of A is called in at most 7 of the 100 seasons. A rule that calls a
direction in 2.5% of seasons passes 7 in fewer than one run in a hundred.

history       the world a review of version 3 built against it. No limit applies: it shows what "more change" cannot
              mean. Recordings of 533 s, two listeners that are active in turn, one in the even steps and one in the
              odd. In half of the recordings, picked at random, the first is active in every step after step 72 and the second in none;
              an earlier bout fills steps 10 to 16. In the other half this holds for steps 0 to 50, with turns after,
              and the earlier bout fills steps 10 to 40, so rule 4 of a beginning leaves these out. The bout that is
              scored begins at step 66, 68 or 70 in both halves. Nothing reacts to it; the listeners change at step
              72 whether it comes or not.

Printed for each world: the mean of A and of the null scores of a season; the seasons whose null check fails; the
verdicts before the null check; and the verdicts that count."""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ways as W

WORLDS = ("independent", "shared", "runs", "kinds", "fading", "history")
ON = 6


def season(seed, world):
    rng = random.Random(seed)
    R, S, B, L = {}, {}, {}, {}
    for k in range(300):
        name = f"TOY.2030{1 + k // 28:02d}{1 + k % 28:02d}T{k % 24:02d}0000Z.{k}"
        R[name], S[name] = (533 if world in ("kinds", "history") or k % 4 else 293), "toy"
        n = R[name] // 5 + 1
        if world == "kinds":
            i, long = rng.randrange(37, 42), rng.random() < 0.5
            B[name] = [(500 * i, 500 * (i + (20 if long else 4)), False)]
            m = rng.randrange(1, 7)
            unit = [ON] * 6 + [0] * 18 if long else [ON] * m + [0] * (12 - m)
            shift = rng.randrange(len(unit))
            state = [unit[(shift + j) % len(unit)] for j in range(n)]
            L[name] = [(0, list(state)), (900, list(state))]
            continue
        if world == "history":
            i, first = rng.choice((66, 68, 70)), rng.random() < 0.5
            B[name] = [(5000, 8000 if first else 20000, False), (500 * i, 500 * (i + 4), False)]
            steady = (lambda j: j > 72) if first else (lambda j: j <= 50)
            L[name] = [(0, [ON * (steady(j) or j % 2 == 0) for j in range(n)]), (900, [ON * (not steady(j) and j % 2 == 1) for j in range(n)])]
            continue
        begin = rng.randrange(6000, R[name] * 100 - 6000)
        B[name] = [(begin, min(begin + rng.randrange(1800, 9000), R[name] * 100), False)]
        if world == "independent":
            L[name] = [(600 * u, [ON * (rng.random() < 0.25) for _ in range(n)]) for u in range(3)]
        elif world == "fading":
            L[name] = [(600 * u, [ON * (rng.random() < 0.5 - 0.4 * j / (n - 1)) for j in range(n)]) for u in range(3)]
        elif world == "shared":
            state = [ON * (rng.random() < 0.25) for _ in range(n)]
            L[name] = [(0, list(state)), (900, list(state))]
        else:
            slow, on = [], rng.random() < 0.5
            for _ in range(n):
                on = on if rng.random() > 0.03 else not on
                slow.append(on)
            L[name] = []
            for u in range(3):
                s, on = [], rng.random() < 0.5
                for j in range(n):
                    on = on if rng.random() > 0.12 else not on
                    s.append(ON * (on and slow[j]))
                L[name].append((600 * u, s))
    return R, S, B, L


def counts(v):
    f = lambda d: sum(1 for x in v if x[0] == d)
    return f"above {f(1)}, below {f(-1)}, small {sum(1 for x in v if x[0] == 0 and x[1])}, open {sum(1 for x in v if x[0] == 0 and not x[1])}, no verdict {f(None)}"


if __name__ == "__main__":
    for world in sys.argv[1:] or WORLDS:
        a, m, before, final, failed = [], [], [], [], 0
        for seed in range(100):
            R, S, B, L = season(seed, world)
            rows, ref, ok, lines, v, last = W.decide(R, S, B, L, W.prepare(R, L))
            a.append(W.point(rows, "A"))
            m.append(W.mean(ref["A"]))
            before.append(v)
            final.append(last)
            failed += not ok
            print(f"\r  {world} {seed + 1}  ", end="", file=sys.stderr)
        print("\r" + " " * 30 + "\r", end="", file=sys.stderr)
        se = (sum((y - W.mean(a)) ** 2 for y in a) / (len(a) - 1) / len(a)) ** 0.5
        called = max(sum(1 for x in final if x[0] == d) for d in (1, -1))
        limit = "no limit applies" if world == "history" else "Holds" if abs(W.mean(a)) <= W.BIAS * W.LIMIT and called <= 7 else "FAILS"
        print(f"  {world:12s} A {float(W.mean(a)):+.4f} (se {float(se):.4f}), null scores {float(W.mean(m)):+.4f}. The null check fails in {failed} seasons. "
              f"Before it: {counts(before)}. Verdicts that count: {counts(final)}. {limit}", flush=True)
