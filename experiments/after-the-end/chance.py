"""Will the test give an answer, and a true one? Made-up tests: the encounters of the right forecasts are as big as the real ones, and after a given share of the rows somebody goes on. Rules: plan.md.

python3 chance.py CALLS-1.csv,CALLS-2.csv PRACTICE-ROWS.csv PRACTICE-TAGS.csv ../hunts-in-sound/rows.csv > chance.txt
CALLS: the tables of ../own-clicks, of which we read place, clicks and encounter. PRACTICE: follow.py on the practice recorder. The last table gives the lines: how often W01 is right in hunting rows (T-4390)"""
import csv
import functools
import sys
from collections import Counter, defaultdict

import numpy as np

import tally

TESTS, SHARES = 400, (.01, .03, .05, .07, .1, .13, .16, .2, .3)
NEIGHBOURS, HIDDEN = (0, .03, .07), (0, .1, .2, .3, .37, .5)         # by chance somebody is found after so many rows, and before so many; so many of the right forecasts are lost hunts


def line(rows):
    """W01 is right in so many of the hunting rows that the microphone hears: every tag alike, as count.py of T-4390 counts it, and all rows together"""
    tags = defaultdict(list)
    for r in rows:
        tags[r["tag"]].append(r["word"] == "right")
    u = np.array([np.mean(v) for v in tags.values()])
    many = u[np.random.default_rng(1).integers(len(u), size=(20000, len(u)))].mean(1)
    wide, (low, high) = float(tally.cover.factor(np.ones(len(u)))), np.quantile(many, [.025, .975])
    return (u.mean(), u.mean() - wide * (u.mean() - low), u.mean() + wide * (high - u.mean())), tally.drawn([(sum(v), len(v)) for v in tags.values()]), len(u)


def main(calls, practice, tags, hunts):
    sure = [r for r in csv.DictReader(open(hunts)) if r["kind"] == "hunts" and r["word"] in ("right", "wrong")]
    for name, q in (("all", sure), ("26 clicks and more", [r for r in sure if r["clicks_read"] == "26 and more"]), ("9 to 25 clicks", [r for r in sure if r["clicks_read"] != "26 and more"])):
        alike, together, n = line(q)
        print(f"Hunting rows of T-4390, {name}: W01 is right in {tally.percent(alike)}, every tag alike, and in {tally.percent(together)}, all rows together. {len(q)} rows of {n} tags")

    rows = [r for p in calls.split(",") for r in csv.DictReader(open(p)) if r["sea"] == "gulf" and r["place"] == "right"]
    size = {s: sorted(Counter(r["encounter"] for r in rows if tally.length(r) == s).items()) for s in tally.SIZES}
    n = {s: sum(m for _, m in c) for s, c in size.items()}
    for s, c in size.items():
        print(f"Right forecasts of T-3250 in the Gulf, {s} rows: {n[s]} in {len(c)} encounters, the biggest ones {sorted((m for _, m in c), reverse=True)[:3]}")

    laid = tally.kinds(tags)
    eye = tally.eyes([r for r in csv.DictReader(open(practice)) if float(r["colour"]) <= tally.DOLPHIN], laid)[2]
    # 2,000 draws are enough here, and what was worked out once is kept
    FACTOR, DRAWN, tally.DRAWS = tally.cover.factor, tally.drawn, 2000
    factor, drawn = functools.cache(lambda w: FACTOR(np.array(w))), functools.cache(lambda units, floor=0.: DRAWN(units, floor))
    tally.cover.factor = lambda w: factor(tuple(w))
    seen = {k: tally.sight(laid, k, eye) for k in tally.ASKED}

    def found(g, share):
        """after how many rows of each encounter somebody is found, long and short ones, if it is after this share of all"""
        s = 1 / tally.ALIKE - 1
        p = {e: g.beta(share * s, (1 - share) * s) if share else 0. for e in sorted({r["encounter"] for r in rows})}
        return {w: [(int(g.binomial(m, p[e])), m) for e, m in c] for w, c in size.items()}

    def lows(after):
        """W01 is right in at least so many: by each change alone, and by any mixture of them"""
        most = {k: {w: tally.at_most(drawn(tuple(after[w])), v[w]) for w in tally.SIZES} for k, v in seen.items()}
        most["mixture"] = {w: max(m[w] for m in most.values()) for w in tally.SIZES}
        return {k: tally.least(m, n) for k, m in most.items()}

    print(f"\n{TESTS} made-up tests for each share. Rows of one encounter are alike by {tally.ALIKE}. How often the answer is: the difference stays")
    print("   somebody goes on after so many of the rows: " + "  ".join(f"{s:4.0%}" for s in SHARES))
    out = [[lows(found(g, share)) for _ in range(TESTS)] for share in SHARES for g in [np.random.default_rng([int(100 * share), 1])]]
    for k, name in (*tally.ASKED.items(), ("mixture", "any mixture of the five, the answer")):
        print(f"   {name}: " + "  ".join(f"{np.mean([tally.stays(low[k]) for low in o]):4.0%}" for o in out))
    print("   the answer by the two lines with all hunting rows together: " + "  ".join(f"{np.mean([tally.stays(low['mixture'], tally.OTHER_HUNTS) for low in o]):4.0%}" for o in out))

    sees = sum(n[w] * np.mean([v[w][0] for v in seen.values()]) for w in tally.SIZES) / sum(n.values())
    print(f"\nThe same if so many of the right forecasts are lost hunts, an equal mixture of the five changes. We see {sees:.0%} of such whales. How often the answer is: the difference stays, or: somebody does go on")
    print("   lost hunts: " + "  ".join(f"{h:10.0%}" for h in HIDDEN))
    for chance in NEIGHBOURS:
        line_ = []
        for h in HIDDEN:
            g, stays, on = np.random.default_rng([int(100 * chance), int(100 * h), 2]), 0, 0
            for _ in range(TESTS):
                after, before = found(g, 1 - (1 - chance) * (1 - h * sees)), found(g, chance)
                if tally.stays(lows(after)["mixture"]):
                    stays += 1
                else:
                    on += any(drawn(tuple((a - b, m) for (a, m), (b, _) in zip(after[w], before[w])), -1.)[1] > 0 for w in tally.SIZES)
            line_.append(f"{stays / TESTS:4.0%} {on / TESTS:5.0%}")
        print(f"   by chance somebody after {chance:.0%} of the rows: " + "  ".join(line_), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
