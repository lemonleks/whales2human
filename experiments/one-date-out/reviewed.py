"""The counts of T-2824 after its review, 25 December 2026. Rules and readers of rules.py, decision of score.py. Nothing in them is changed.

  python3 -I reviewed.py jobs              one more command as JSON for run.py: next-move with the correction that its own page publishes
  python3 -I reviewed.py WORK [WORK ...]   the counts. A run is taken from the first work folder that holds it

Part 1  the planned count (six even cuts), in the ways that the review asked for.
Part 2  the same question with many even cuts instead of six, for every finding that loses its verdict without a day, and with next-move corrected.
Part 3  which findings an even cut loses, beside those that the day loses.
"""
import json
import sys
from math import comb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rules  # noqa: E402
import score  # noqa: E402

GAP = {"current/next-move-gap": [["experiments/next-move/gap.py", "next_move", "$D/S06", "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"]]}
SLOWDOWN = {"discoveries/closing", "discoveries/closing-retagged"}
BORROWED = {"discoveries/closing", "discoveries/closing-gap-order", "discoveries/dive", "current/way-down"}      # pages without a written rule
QUALIFIED = {"current/stillness", "current/hush-then-call", "current/next-move"}                                 # pages that limit their own yes
BLOCK = {"discoveries/closing": 1, "discoveries/closing-gap-order": 1, "discoveries/closing-retagged": 1, "discoveries/smooth-cut": 1,
         "discoveries/fourth-click-dominica": 2, "discoveries/fourth-click-tails": 2}
works = []


def runs(page, name):
    for w in works:
        f = w / "out" / page.replace("/", "_") / f"{name}.json"
        if f.exists():
            return json.loads(f.read_text())


def look(page, name, mended=True, corrected=False):
    """({condition: met}, effect), a word, or None if it was not run."""
    r = runs("current/next-move-gap" if corrected and page == "current/next-move" else page, name)
    return r and (rules.mended if mended else rules.read)(page, r)


def yes(r):
    return isinstance(r, tuple) and all(r[0].values())


def states(day, mended, corrected=False):
    """{page: state} by the plan, over the pages that use the day and can be read."""
    out = {}
    for p in rules.PAGES:
        if [r["out"] for r in runs(p, f"day-{day}")] == [r["out"] for r in runs(p, "plain")]:
            continue
        got = [look(p, n, mended, corrected) for n in (f"day-{day}", *[f"even-{day}-{k}" for k in range(1, 7)])]
        if all(isinstance(r, tuple) for r in got):
            out[p] = score.state(yes(got[0]), [yes(r) for r in got[1:]])
    return out


def say(k, n):
    low, high = score.wilson(k, n)
    return f"{k:g} of {n} = {k / n:.1%} ({max(low, 0):.1%} to {high:.1%}), {score.verdict(k, n)}"


def count(s, leave=()):
    s = [v for p, v in s.items() if p not in leave]
    return say(s.count("rests"), len(s))


def grouped(s, of):
    g = {}
    for p, v in s.items():
        g.setdefault(of.get(p, p), []).append(v == "rests")
    return say(sum(sum(v) / len(v) for v in g.values()), len(g))


def main():
    print("PART 1. The planned count, six even cuts. Findings that rest on the day")
    for d in score.DAYS:
        for word, mended in (("as planned", False), ("a missing line read as 'not met'", True)):
            s = states(d, mended)
            print(f"  {d}, {word}: {count(s)}")
            print(f"      one vote for each group of pages: {grouped(s, BLOCK)}")
            print(f"      the slowdown in two tables as one: {grouped(s, {p: 0 for p in SLOWDOWN})}")
            print(f"      only pages with a rule of their own: {count(s, BORROWED)}")
            print(f"      without the pages that limit their own yes: {count(s, QUALIFIED)}")
            print(f"      with next-move corrected: {count(states(d, mended, True))}")

    print("\nPART 2. Many even cuts. A finding rests on the day if it says no without it and yes in 5 of 6 even cuts or more, over all that were made")
    for d in score.DAYS:
        s, rests = states(d, True, True), []
        print(f"  {d}")
        for p, v in s.items():
            if v == "holds":
                continue
            full, day = look(p, "plain", True, True), look(p, f"day-{d}", True, True)
            cuts = [r for r in (look(p, f"even-{d}-{k}", True, True) for k in range(1, 501)) if r is not None]
            y, n = sum(map(yes, cuts)), len(cuts)
            low, high = score.wilson(y, n)
            rest = y >= 5 * n / 6 - 1e-9
            rests += [p] * rest
            luck = sum(comb(6, i) * (y / n) ** i * (1 - y / n) ** (6 - i) for i in (5, 6))
            print(f"    {p}: effect left {day[1] / full[1]:.0%}, yes in {sum(map(yes, cuts[:6]))} of the first 6, in {y} of {n} = {y / n:.0%} ({low:.0%} to {high:.0%}): "
                  f"{'rests' if rest else 'thin'}. With this share 5 or 6 of 6 come by luck in {luck:.0%}")
        k = len(rests)
        print(f"    all: {say(k, len(s))}")
        print(f"    without the pages that limit their own yes: {say(sum(p not in QUALIFIED for p in rests), sum(p not in QUALIFIED for p in s))}")
    print("  next-move, corrected (gap.py): bits, share left, p")
    full = look("current/next-move", "plain", True, True)
    for n in ("plain", "day-061", "day-090"):
        r = look("current/next-move", n, True, True)
        t = runs("current/next-move-gap", n)[0]["out"]
        p = rules.num(r"sound: a coda in the last minute .*?, p {} ->", t[t.index("leave:"):t.index("turn:")])[0]
        print(f"    {n}: {r[1]:+.3f}, {r[1] / full[1]:.0%}, p {p:.3f}, {'yes' if yes(r) else 'no'}")

    print("\nPART 3. Verdicts lost, finding by finding (a missing line read as 'not met')")
    for word, fixed in (("next-move as planned", False), ("next-move corrected", True)):
        for d in score.DAYS:
            s = states(d, True, fixed)
            gone = {p for p, v in s.items() if v != "holds"}
            lost = [{p for p in s if not yes(look(p, f"even-{d}-{k}", True, fixed))} for k in range(1, 7)]
            print(f"  {d}, {word}: without the day {len(gone)}. In the six even cuts {[len(x) for x in lost]}, of these the same findings "
                  f"{[len(x & gone) for x in lost]}, others {[len(x - gone) for x in lost]}")
    print("  Keep their verdict without each of the three days:", sum(all(states(d, True).get(p, "holds") == "holds" for d in score.DAYS)
                                                                      for p in rules.PAGES if p != "current/coda-order"))


if __name__ == "__main__":
    if sys.argv[1:] == ["jobs"]:
        print(json.dumps(GAP))
    else:
        works = [Path(x) for x in sys.argv[1:]]
        main()
