"""Counts what follow.py found. Rules: plan.md. No sound is needed.

python3 tally.py ROWS.csv TAGS.csv > result.txt            ROWS: follow.py real. TAGS: follow.py laid, one table or several with commas between them
python3 tally.py practice ROWS.csv TAGS.csv > practice.txt      ROWS: follow.py practice. All rows that begin in a way that W01 can use and are no dolphins, whatever became of their forecast. No answer"""
import csv
import importlib.util
import pathlib
import sys
from collections import Counter, defaultdict

import numpy as np
from scipy.stats import beta

HERE = pathlib.Path(__file__).resolve().parent
DRAWS = 20000
GULF = dict(all=(846, 795), long=(193, 171), short=(653, 624))       # sure forecasts of T-3250 in the Gulf, and the right ones: all, in long rows, in short ones
HUNTS = dict(all=.59, long=.48)                                      # W01 is right in so many of the hunting rows of T-4390 as the microphone hears them, upper end of the range, every tag alike
OTHER_HUNTS = dict(all=.71, long=.67)                                # the same with all rows together. Without a say
ASKED = dict(louder10="10 dB louder", louder20="20 dB louder", other_louder10="10 dB louder, another voice", other_louder20="20 dB louder, another voice", fainter10="10 dB fainter")
SHOWN = dict(other="as loud, another voice", other_fainter10="10 dB fainter, another voice", fainter20="20 dB fainter", real="as whales off Norway", constant="no change")
SIZES = "long", "short"
LONG = 25                                                            # rows of more clicks are long
ALIKE = .15                                                          # how much rows of one encounter or tag may be alike (intraclass correlation), for the ends of a range that hangs on few rows
CUT, AGAIN = .8, .95                                                 # no answer if fewer false ends are seen through, or if fewer rows are the same as in T-3250
DOLPHIN = -7                                                         # dB, the colour of a click above which T-3250 leaves a row out


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


cover = module("cover", HERE.parent / "day-intervals" / "cover.py")
length = lambda r: "long" if int(r["clicks"]) > LONG else "short"
percent = lambda x: "{:.0f}% ({:.0f}% to {:.0f}%)".format(*(100 * v for v in x))
points = lambda x: "{:+.0f} ({:+.0f} to {:+.0f})".format(*(100 * v for v in x))


def found(r, side, what="ours"):
    """Somebody starts there. A row for which the measure has no answer counts as if somebody did. what: ours is the measure of the answer, any the second one"""
    if r[side + "_same"] == "":
        return True
    return int(r[side + "_any"]) > 0 if what == "any" else int(r[side + "_same"]) + int(r[side + "_new"]) > 0


def drawn(units, floor=0.):
    """units: (how many, of how many) for each encounter or tag. The share and its 95% range: whole units drawn anew, both arms made longer for few or uneven units (T-2716).
    The range of a share is never shorter than the exact one of as many independent rows as these are worth if rows of one unit are alike by ALIKE."""
    u = np.array([x for x in units if x[1]], float)
    if not len(u):
        return np.nan, floor, 1.
    pick = np.random.default_rng(1).integers(len(u), size=(DRAWS, len(u)))
    many = u[pick, 0].sum(1) / u[pick, 1].sum(1)
    x, (low, high) = u[:, 0].sum() / u[:, 1].sum(), np.quantile(many, [.025, .975])
    wide = float(cover.factor(np.sort(u[:, 1])[::-1])) if len(u) > 1 else np.inf
    low, high = x - wide * (x - low) if x > low else low, x + wide * (high - x) if high > x else high
    if floor == 0.:
        worth = u[:, 1].sum() / (1 + ((u[:, 1] ** 2).sum() / u[:, 1].sum() - 1) * ALIKE)
        low, high = min(low, beta.ppf(.025, x * worth, worth - x * worth + 1) if x > 0 else 0.), max(high, beta.ppf(.975, x * worth + 1, worth - x * worth) if x < 1 else 1.)
    return x, max(low, floor), min(high, 1.)


def by_encounter(rows, value):
    n = defaultdict(lambda: [0, 0])
    for r in rows:
        n[r["encounter"]][0] += value(r)
        n[r["encounter"]][1] += 1
    return list(n.values())


def by_tag(rows, what, of, size=None):
    n = defaultdict(lambda: [0, 0])
    for r in rows:
        if size in (None, r["length"]):
            n[r["tag"]][0] += int(r[what])
            n[r["tag"]][1] += int(r[of])
    return list(n.values())


def at_most(after, seen):
    """The upper end for the share of right forecasts that can be lost whales: how often somebody goes on after the end, by how often a lost whale is seen. The two arms are joined as in T-4390, by the root of the sum of their squares, here of logarithms"""
    if not seen[1] > 0:
        return 1.
    if not after[0] > 0:
        return min(1., after[2] / seen[1])
    return min(1., after[0] / seen[0] * np.exp(np.hypot(np.log(after[2] / after[0]), np.log(seen[0] / seen[1]))))


def right(which, hidden):
    """W01 is right in so many of the sure forecasts of the Gulf if this share of the right ones are lost hunts"""
    sure, yes = GULF[which]
    return yes / sure * (1 - hidden)


def least(most, n):
    """W01 is right in at least so many: of all rows, of the long and of the short ones. For all rows together we take the mean of the two upper ends, by the number of rows n"""
    return dict(all=right("all", sum(n[s] * most[s] for s in SIZES) / sum(n[s] for s in SIZES)), long=right("long", most["long"]), short=right("short", most["short"]))


def sight(laid, k, eye, what="seen"):
    """How often a lost whale is seen, after long rows and after short ones. eye: a real whale is seen so much more seldom than a laid one"""
    return {s: tuple(eye * v for v in drawn(by_tag(laid[k], what, "lost", s))) for s in SIZES}


def stays(low, hunts=HUNTS):
    return all(low[w] > hunts[w] for w in hunts)


def kinds(paths):
    """the tables of follow.py laid, by the kind of change"""
    out = defaultdict(list)
    for p in paths.split(","):
        for r in csv.DictReader(open(p)):
            out[r["kind"]].append(r)
    return dict(out)


def eyes(real, laid):
    """The trial with false ends: how often the whale is seen to go on, in real rows and in laid ones without a change, and how much more seldom in real ones"""
    a, b = [r["cut"] == "1" for r in real if r["cut"] != ""], [(int(r["cut"]), int(r["cuts"])) for r in laid["constant"]]
    a, b = (sum(a), len(a)), tuple(map(sum, zip(*b)))
    return a, b, min(1., a[0] / a[1] / (b[0] / b[1]))


def main(real, tags, practice=False):
    every, laid = list(csv.DictReader(open(real))), kinds(tags)
    if practice:
        again = R = [dict(r, encounter=r["file"][:11]) for r in every if float(r["colour"]) <= DOLPHIN]
        print(f"PRACTICE. {len(R)} rows of the practice recorder that begin in a way that W01 can use and are no dolphins, whatever became of their forecast. {sum(r['word'] == 'right' for r in R)} have a right one")
    else:
        again = [r for r in every if r["as_table"] == "1"]
        R = [r for r in again if r["word"] == "right"]
        print(f"{len(every)} of {GULF['all'][0]} rows found again, {len(again)} the same as in the table of T-3250 ({len(again) / GULF['all'][0]:.0%}, {AGAIN:.0%} are asked for). {len(R)} right forecasts in {len({r['encounter'] for r in R})} encounters")
    a, b, eye = eyes(again, laid)
    print(f"False ends: we say that a row ends in its middle. The whale is seen to go on in {a[0]} of {a[1]} real rows, {a[0] / a[1]:.0%} ({CUT:.0%} are asked for), and in {b[0]} of {b[1]} laid ones, {b[0] / b[1]:.0%}. So we take a lost whale to be seen {eye:.2f} times as often as a laid one")
    passed = practice or a[0] / a[1] >= CUT and len(again) >= AGAIN * GULF["all"][0]
    part = {s: [r for r in R if length(r) == s] for s in SIZES}
    n = {s: len(q) for s, q in part.items()}

    def sides(what="ours"):
        """after the end, before the start, and the one less the other"""
        return {s: (*(drawn(by_encounter(q, lambda r: found(r, side, what))) for side in ("after", "before")), drawn(by_encounter(q, lambda r: found(r, "after", what) - found(r, "before", what)), -1.)) for s, q in part.items()}

    def table(names, after, what="seen", say=True):
        most = {}
        for k, name in names.items():
            seen = sight(laid, k, eye, what)
            most[k] = {s: at_most(after[s], seen[s]) for s in SIZES}
            low = least(most[k], n)
            print(f"   {name}: " + ", ".join(f"after {s} rows {sum(x for x, _ in by_tag(laid[k], what, 'lost', s))} of {sum(x for _, x in by_tag(laid[k], what, 'lost', s))} lost whales seen, {percent(seen[s])}, at most {most[k][s]:.0%} of the right forecasts" for s in SIZES))
            print(f"      W01 is right in at least {low['all']:.0%} of all rows, {low['long']:.0%} of the long and {low['short']:.0%} of the short ones" + (". The difference stays" if stays(low) else ""))
        return most

    around = sides()
    print("\nThe whale of the row or somebody louder goes on")
    for s in SIZES:
        q = [m for _, m in by_encounter(part[s], lambda r: 0)]
        after, before, more = around[s]
        print(f"   {s} rows: {n[s]} in {len(q)} encounters, worth {sum(q) ** 2 / max(1, sum(m * m for m in q)):.0f} even ones. After the end {percent(after)}, before the start {percent(before)}, the one less the other {points(more)}")
    print("\nThe changes that we ask about")
    most = table(ASKED, {s: v[0] for s, v in around.items()})
    worst = {s: max(m[s] for m in most.values()) for s in SIZES}
    low = least(worst, n)
    print(f"   Any mixture of them: at most {worst['long']:.0%} of the right forecasts of long rows and {worst['short']:.0%} of the short ones are lost hunts. W01 is right in at least {low['all']:.0%} of all rows, {low['long']:.0%} of the long and {low['short']:.0%} of the short ones")
    print(f"   Hunting rows: at most {HUNTS['all']:.0%} of all and {HUNTS['long']:.0%} of the long ones")
    answer = "THE DIFFERENCE STAYS" if stays(low) else "SOMEBODY DOES GO ON" if any(around[s][2][1] > 0 for s in SIZES) else "OPEN"
    print("\nANSWER:", "none, this is practice" if practice else answer if passed else "NONE, a check failed")

    print("\nShown without a say")
    print(f"   With all hunting rows of T-4390 together the two lines are {OTHER_HUNTS['all']:.0%} and {OTHER_HUNTS['long']:.0%}. Then the difference " + ("stays, too" if stays(low, OTHER_HUNTS) else "does not stay for certain"))
    print("   Changes that we do not ask about:")
    table(SHOWN, {s: v[0] for s, v in around.items()})
    anyone = sides("any")
    print("   A second measure: anybody at all starts a row of five clicks or more. " + ". ".join(f"{s} rows: after the end {percent(anyone[s][0])}, before the start {percent(anyone[s][1])}, the one less the other {points(anyone[s][2])}" for s in SIZES))
    most = table({**ASKED, **SHOWN}, {s: v[0] for s, v in anyone.items()}, "seen_any")
    seven = least({s: max(m[s] for k, m in most.items() if k in ASKED or k.startswith("other")) for s in SIZES}, n)
    print(f"   By the second measure, any mixture of the five changes and the two with another voice: W01 is right in at least {seven['all']:.0%} of all rows and {seven['long']:.0%} of the long ones. Then the difference " + ("stays" if stays(seven) else "does not stay for certain"))
    ends = laid["constant"]
    print(f"   Laid rows that do end where the program says so, without a change: somebody is found after {sum(int(r['after']) for r in ends)} of {sum(int(r['ended']) for r in ends)}, by the second measure after {sum(int(r['after_any']) for r in ends)}")
    print("   " + ". ".join(f"The {name}: after the end {np.mean([r['after_' + what] not in ('', '0') for r in R]):.0%}, before the start {np.mean([r['before_' + what] not in ('', '0') for r in R]):.0%}" for what, name in (("same", "voice of the row"), ("new", "loud newcomer"))))
    big = Counter(r["encounter"] for r in R).most_common(1)[0][0]
    for name, q in (("22 to 26 dB over the noise", [r for r in R if float(r["level"]) < 26]), ("26 to 32 dB", [r for r in R if 26 <= float(r["level"]) < 32]), ("32 dB and more", [r for r in R if float(r["level"]) >= 32]), ("without the biggest encounter", [r for r in R if r["encounter"] != big])):
        print(f"   {name}: after {np.mean([found(r, 'after') for r in q]):.0%}, before {np.mean([found(r, 'before') for r in q]):.0%} of {len(q)}" if q else f"   {name}: none")
    print(f"   Rows for which the measure had no answer: {sum(r['after_same'] == '' for r in R)}")


if __name__ == "__main__":
    a = sys.argv[1:]
    main(*a[1:], practice=True) if a[0] == "practice" else main(*a)
