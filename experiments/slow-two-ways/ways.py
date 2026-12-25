"""Does the average of T-2038 hide a change of hunting whales at the first slow click of another whale?

    python3 -I ways.py count DIR 2022 2023 2024          cases of each season, no click of a listener is decoded
    python3 -I ways.py score DIR 2023                    the development season: null check, scores, verdict, checks
    python3 -I ways.py plant DIR 2023                    what the test can see, effects put into data with no reaction
    python3 -I ways.py score DIR 2022 2024 --frozen      the test, once, after the plan commit and the owner's word

Standard library only, Python 3.9 or later. DIR is experiments/slow-listeners with its
SEASON-bouts.csv, SEASON-listeners.csv and SEASON-recordings.csv, unchanged. The rules are in plan.md.
Version 4 of 2026-12-24. Version 1 is commit 506b1caac, version 2 is 4657723e2, version 3 is 56a6bc070."""
import csv
import hashlib
import random
import re
import sys
from datetime import datetime, timezone
from fractions import Fraction as Q
from pathlib import Path

BIN = 500          # hundredths of a second in a step, as in the tables
K = 12             # steps in a minute
QUIET = 9000       # hundredths of a second between bout beginnings that count apart, from slow.py
EDGE = 6000        # hundredths of a second from both ends of the recording, from slow.py
ACTIVE = 2         # clicks in a step, from slow.py
APART = 30         # degrees between the two listeners of a pair
LIVE = 3           # active steps before of each whale: a pair that can move apart
FIRST = 37         # the earliest onset step: three whole minutes of the recording lie before it
CLEAN = 37         # steps before the onset step without a slow click of another bout
ENOUGH = 30        # clicks of a listener, from slow.py
LIMIT = Q(30, 1000)  # the size of A called small, a share of the minute
LEAST = (200, 12)  # cases and weeks that a verdict needs
CANCEL = Q(4, 100)  # the margin of T-2038 for the mean change with its sign
REPS = 4000        # draws of whole weeks
NULLS = 500        # rotations
BIAS = Q(1, 4)     # the mean null score may be this share of LIMIT at most
FALSE = 25         # of 500 rotations: one direction is called at most this often
READ = 475         # of 500 rotations: at least so many must be large enough for a verdict
DROP = Q(1, 5)     # share of clicks removed in steps with a slow click
TEST = {"2022", "2024"}
SHA = {
    "2022-bouts.csv": "878f60ef1afe452a83ef5816ed780e85558904712715928db47b3d4b824498c4",
    "2022-listeners.csv": "01e179d55243d1827a63ee76e056ce7fdfdd1058361b3facabc45f975d35ddc4",
    "2022-recordings.csv": "22ec33ad9579764df90b7f5d3177e659757175592b4c7417262e843241182fa0",
    "2023-bouts.csv": "173ab1419467840f841c5035e98b006350da9f2a594736bb25e9c401c1a4456b",
    "2023-listeners.csv": "43efac6587e6ae61284d1f19120b24bb905b542831c3fabddf20fc2ed9d9a919",
    "2023-recordings.csv": "fdcc87b1291b2166dc0f486262f3da84774782bb155b7d290681914793d95c4d",
    "2024-bouts.csv": "65db8ffbea482673b53457f2f982d5a8b177654b8b3011293566818ab83c1c31",
    "2024-listeners.csv": "9c61016fb902dd0abf1f399e08a63284492d5b171a97932cc2da00efd3ee6e40",
    "2024-recordings.csv": "62cef8f0a606af10ee9e07f8a38aafa64662bd86eb1b370f0af50131019fa5e9",
}
# Every score is a sum of whole numbers over cases, divided by the cases and by this number. Scores are exact fractions.
PER = {"A": K, "U": K, "D": K, "S": K, "F": K, "G": K, "B": K, "P": K, "H": 1}
KEYS = tuple(PER)
hundredths = lambda text: int(round(float(text) * 100))


def mean(x):
    return sum(x) / len(x) if x else None


def middle(x):
    """The two ends of the middle 95% of a list: as many values lie below the first as above the second"""
    x, k = sorted(x), int(0.025 * len(x))
    return x[k], x[len(x) - 1 - k]


# ------------------------------------------------------------------ the tables
def table(folder, name):
    data = (Path(folder) / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA[name]:
        sys.exit(f"{name} is not the file of the plan. Nothing was scored.")
    return csv.DictReader(data.decode().splitlines())


def read(folder, seasons, clicks=True):
    """R: seconds of a recording. S: its season. B: its bouts. L: its listeners, each a bearing in tenths of a degree and the clicks of every step"""
    R, S, B, L = {}, {}, {}, {}
    for y in seasons:
        for r in table(folder, f"{y}-recordings.csv"):
            if r["recording"] in R:
                sys.exit(f"{r['recording']} is in two tables. Nothing was scored.")
            R[r["recording"]], S[r["recording"]] = int(r["seconds"]), y
        for r in table(folder, f"{y}-bouts.csv"):
            clear = int(r["clicks"]) >= 7 and int(round(float(r["scatter"]) * 1000)) < 50
            B.setdefault(r["recording"], []).append((hundredths(r["begin"]), hundredths(r["end"]), clear))
        for r in table(folder, f"{y}-listeners.csv"):
            if r["who"] == "listener":
                steps = [int(c, 36) for c in r["clicks_in_5s"]] if clicks else None
                L.setdefault(r["recording"], []).append((int(round(float(r["bearing"]) * 10)), steps))
    return R, S, B, L


def week(name):
    d, t = re.search(r"(\d{8})T(\d{6})", name).groups()
    m = datetime(int(d[:4]), int(d[4:6]), int(d[6:]), int(t[:2]), int(t[2:4]), tzinfo=timezone.utc).timestamp() // 60
    return int(m // 10080)


def first_day(w):
    """A week begins on a Thursday, as 1970 did"""
    return datetime.fromtimestamp(w * 10080 * 60, timezone.utc).strftime("%Y-%m-%d")


def fits(i, seconds, first=FIRST):
    """The minutes before step i and the one after it lie inside the recording"""
    return i >= first and (i + K + 1) * 5 <= seconds


def filled(bouts):
    """Steps with a slow click: from the step of the first click of a bout to the step of its last"""
    return {k for b, e, _ in bouts for k in range(b // BIN, e // BIN + 1)}


def beginnings(R, B, first=FIRST, clean=CLEAN, every=False):
    """Recording, onset step, clear bout or not, no other bout in the minute after or not.
    every: also those that only T-2038 counts, with the reason why this plan leaves them out, or None."""
    for name in sorted(B):
        last, rows = None, sorted(B[name])
        for at, (b, e, clear) in enumerate(rows):
            i = b // BIN
            if (last is None or b - last > QUIET) and EDGE <= b <= R[name] * 100 - EDGE:
                others = filled(rows[:at] + rows[at + 1:])
                why = ("too early or too late in the recording" if not fits(i, R[name], first) else
                       "a slow click of another bout in the three minutes before" if any(k in others for k in range(i - clean, i)) else None)
                if every:
                    yield name, i, why
                elif why is None:
                    yield name, i, clear, not any(k in others for k in range(i, i + K + 1))
            last = b


def away(a, b):
    """Tenths of a degree between two bearings, the short way round"""
    return abs((a - b + 1800) % 3600 - 1800)


# ------------------------------------------------------------------ three minutes of a recording
def minutes(s, i):
    """Earlier, before, after. Steps i - 13 and i are left out."""
    return s[i - 2 * K - 1:i - K - 1], s[i - K:i], s[i + 1:i + K + 1]


def together(x, y):
    """Twelve times: steps with both active, beyond the number that their own activity gives. A whole number."""
    return K * sum(p and q for p, q in zip(x, y)) - sum(x) * sum(y)


def handover(x, y):
    """Steps k and k + 1 of one minute where only one whale is active in the first and only the other in the second"""
    s = [1 if p and not q else 2 if q and not p else 0 for p, q in zip(x, y)]
    return sum(1 for u, v in zip(s, s[1:]) if u and v and u != v)


def moved(x, y):
    """Rule B plant: the second whale keeps its number of active steps and moves them to the steps where the first is silent, earliest first. If these are too few, to the earliest steps where the first is active."""
    order = [j for j in range(K) if not x[j]] + [j for j in range(K) if x[j]]
    return [j in order[:sum(y)] for j in range(K)]


def around(ls, i, apart=APART, plant=None, share=0, rng=None, full=()):
    """The cases of one recording at onset step i: for every score the sum over its cases and their number, and the live pairs.
    plant: "A" or "B", an effect in the minute after. "drop" or "one": clicks lost in steps with a slow click."""
    steps = [s for _, s in ls]
    if plant == "drop":                                                   # every click is lost with the same chance
        steps = [[sum(rng.random() >= share for _ in range(c)) if k in full and i - 2 * K - 1 <= k <= i + K else c for k, c in enumerate(s)] for s in steps]
    if plant == "one":                                                    # one click is lost in every such step
        steps = [[max(c - 1, 0) if k in full and i - 2 * K - 1 <= k <= i + K else c for k, c in enumerate(s)] for s in steps]
    on = [[c >= ACTIVE for c in s] for s in steps]
    out = {k: [0, 0] for k in KEYS}
    out["live"] = 0

    def add(key, value):
        out[key][0] += value
        out[key][1] += 1

    for s, o in zip(steps, on):
        e, a, b = map(sum, minutes(o, i))
        if plant == "A":
            r = rng.random()
            b = b if r >= share else 0 if r < share / 2 else K
        add("A", abs(b - a) - abs(a - e))
        add("U", max(b - a, 0) - max(a - e, 0))                           # rises. A is U + D
        add("D", max(a - b, 0) - max(e - a, 0))                           # falls
        add("S", b - a)
        if sum(s) - sum(s[i + 1:i + K + 1]) >= ENOUGH:
            add("F", abs(b - a) - abs(a - e))
        if sum(s[:i]) >= ENOUGH:
            add("G", abs(b - a) - abs(a - e))
    for u in range(len(ls)):
        for v in range(u + 1, len(ls)):
            if away(ls[u][0], ls[v][0]) < apart * 10:
                continue
            (xe, xa, xb), (ye, ya, yb) = minutes(on[u], i), minutes(on[v], i)
            live = min(sum(xa), sum(ya)) >= LIVE
            out["live"] += live
            if plant == "B" and live and rng.random() < share:
                yb = moved(xb, yb)
            add("B", together(xb, yb) - together(xa, ya))
            add("P", together(xa, ya) - together(xe, ye))
            add("H", handover(xb, yb) - handover(xa, ya))
    return out


def prepare(R, L):
    """around() for every recording and every step with two minutes before it, so that a rotation only has to look up"""
    return {name: {i: around(ls, i) for i in range(2 * K + 1, R[name] // 5 + 1) if fits(i, R[name], 2 * K + 1)} for name, ls in L.items()}


EMPTY = dict({k: [0, 0] for k in KEYS}, live=0)


def measure(R, S, B, L, T=None, apart=APART, plant=None, share=0, rng=None, first=FIRST, clean=CLEAN):
    """One row for each beginning. With T and no plant the rows are looked up."""
    rows = []
    for name, i, clear, alone in beginnings(R, B, first, clean):
        if name not in L:
            got = EMPTY
        elif T is not None and plant is None and apart == APART:
            got = T[name][i]
        else:
            got = around(L[name], i, apart, plant, share, rng, filled(B[name]))
        rows.append(dict(got, week=week(name), season=S[name], clear=clear, alone=alone))
    return rows


# ------------------------------------------------------------------ scores, intervals and verdicts
DRAWS = {}


def point(rows, key):
    n = sum(r[key][1] for r in rows)
    return Q(sum(r[key][0] for r in rows), n * PER[key]) if n else None


def interval(rows, key):
    """Score: the sum over all cases, divided by their number. 95% interval from whole weeks. Cases, beginnings with a case, weeks,
    lowest and highest score when one week is left out, share of the largest week, weeks by weight. All scores are exact."""
    x = [(r["week"], r[key]) for r in rows if r[key][1]]
    if not x:
        return None
    weeks = sorted({w for w, _ in x})
    tot = [(sum(v[0] for u, v in x if u == w), sum(v[1] for u, v in x if u == w)) for w in weeks]
    n, per = len(weeks), PER[key]
    if n not in DRAWS:
        rng = random.Random(0)
        DRAWS[n] = [[rng.randrange(n) for _ in range(n)] for _ in range(REPS)]
    draws = [(sum(tot[k][0] for k in pick), sum(tot[k][1] for k in pick)) for pick in DRAWS[n]]
    draws.sort(key=lambda d: d[0] / d[1])                                 # two different draws lie further apart than a float can blur
    k = int(0.025 * REPS)
    low, high = (Q(d[0], d[1] * per) for d in (draws[k], draws[REPS - 1 - k]))
    s, m = sum(t[0] for t in tot), sum(t[1] for t in tot)
    out = [Q(s - t[0], (m - t[1]) * per) for t in tot if m > t[1]] or [Q(s, m * per)]
    return dict(score=Q(s, m * per), low=low, high=high, cases=m, beginnings=len(x), weeks=n,
                least=min(out), most=max(out), largest=max(t[1] for t in tot) / m, weight=m * m / sum(t[1] ** 2 for t in tot))


def verdict(rows, null):
    """Rule A: (direction, small), or (None, reason) when no verdict can be given. null: the scores of 500 rotations of the same tables.
    A direction needs three things: the week interval leaves out 0, no single week carries the sign, and the score lies outside 95% of the null scores.
    Small needs the week interval, every score with one week left out and the score minus 95% of the null scores inside the limit, and a null mean near 0.
    Every comparison is one of exact fractions; a value equal to its limit is not beyond it."""
    r = interval(rows, "A")
    if r is None or r["cases"] < LEAST[0] or r["weeks"] < LEAST[1]:
        return None, "too few cases"
    if len(null) != NULLS or None in null:
        return None, "a rotation without a score"
    bottom, top = middle(null)
    up = r["low"] > 0 and r["least"] > 0 and r["score"] > top
    down = r["high"] < 0 and r["most"] < 0 and r["score"] < bottom
    small = (-LIMIT < min(r["low"], r["least"], r["score"] - top) and max(r["high"], r["most"], r["score"] - bottom) < LIMIT
             and abs(mean(null)) <= BIAS * LIMIT)
    return (1 if up else -1 if down else 0), small


def words(v):
    """Rule A in words"""
    lim = float(LIMIT)
    if v[0] is None:
        return f"no verdict, {v[1]}"
    if v[0]:
        return ("MORE" if v[0] > 0 else "LESS") + " CHANGE ACROSS THE ONSET THAN A MINUTE EARLIER" + (f", and small: within {lim}" if v[1] else "")
    return f"NO HIDDEN CHANGE OF {lim} OR MORE" if v[1] else "open"


def show(name, r, unit=""):
    if r is None:
        print(f"  {name:52s} no cases")
    else:
        print(f"  {name:52s} {float(r['score']):+.4f}  95% [{float(r['low']):+.4f}, {float(r['high']):+.4f}] {unit}  {r['cases']} cases at {r['beginnings']} beginnings, {r['weeks']} weeks")


# ------------------------------------------------------------------ data with no reaction
def rotated(R, S, B, seed):
    """Every recording with a bout gets the bouts of another one of the same season and length, a number of places further in the order of the names"""
    rng, out = random.Random(seed), {}
    group = lambda n: (S[n], R[n] < 400)
    for g in sorted({group(n) for n in B}):
        names = sorted(n for n in B if group(n) == g)
        if len(names) > 1:
            k = rng.randrange(1, len(names))
            for j, n in enumerate(names):
                out[n] = B[names[(j + k) % len(names)]]
    return out


def nulls(R, S, B, L, T, seeds):
    """Scores of rotations, one for each seed in turn. None where a rotation has no case of a score."""
    out = {k: [] for k in KEYS}
    for seed in seeds:
        rows = measure(R, S, rotated(R, S, B, seed), L, T)
        for k in out:
            out[k].append(point(rows, k))
    return out


def trials(R, S, B, L, T, seeds, ref, plant=None, share=0):
    """Scores of rotations and the verdict of A, read against the null scores ref of other rotations"""
    out = []
    for seed in seeds:
        rows = measure(R, S, rotated(R, S, B, seed), L, T, plant=plant if plant != "AB" else "A", share=share, rng=random.Random(10000 + seed))
        a, s, v = point(rows, "A"), point(rows, "S"), verdict(rows, ref["A"])
        if plant == "AB":
            rows = measure(R, S, rotated(R, S, B, seed), L, T, plant="B", share=share, rng=random.Random(10000 + seed))
        out.append(dict(A=a, S=s, v=v, B=point(rows, "B")))
        print(f"\r  trial {len(out)} of {len(seeds)}     ", end="", file=sys.stderr)
    print("\r" + " " * 40 + "\r", end="", file=sys.stderr)
    return out


def tally(t):
    """Every pair of direction and size, counted"""
    v = [x["v"] for x in t]
    f = lambda d, s: sum(1 for x in v if x[0] == d and bool(x[1]) == s)
    return (f"above {f(1, False)}, above and small {f(1, True)}, below {f(-1, False)}, below and small {f(-1, True)}, "
            f"small {f(0, True)}, open {f(0, False)}, no verdict {sum(1 for x in v if x[0] is None)}")


def check(R, S, B, L, T, ref):
    """The null check of rule A: the rotations of seeds 0 to 499, read against those of seeds 500 to 999. May A be read? With the lines to print."""
    other = nulls(R, S, B, L, T, range(NULLS, 2 * NULLS))
    t = trials(R, S, B, L, T, range(NULLS), other)
    lines = [f"Null check: {NULLS} rotations of the bouts among recordings of the same season and length, read against {NULLS} other rotations"]
    v = [x["v"][0] for x in t]
    missing = ref["A"].count(None) + other["A"].count(None)
    bias = not missing and abs(mean(ref["A"])) <= BIAS * LIMIT
    read, false = NULLS - v.count(None), max(v.count(1), v.count(-1))
    if missing:
        lines.append(f"  {missing} of {2 * NULLS} rotations have no score: FAILS")
    else:
        lines.append(f"  null scores of A: mean {float(mean(ref['A'])):+.4f}, 95% of them from {float(middle(ref['A'])[0]):+.4f} to {float(middle(ref['A'])[1]):+.4f}. "
                     f"Bias limit {float(BIAS * LIMIT):.4f}: {'holds' if bias else 'FAILS'}")
    lines.append(f"  verdicts: {tally(t)}")
    lines.append(f"  large enough for a verdict: {read}, at least {READ}: {'holds' if read >= READ else 'FAILS'}. "
                 f"A direction at most {FALSE} times: {'holds' if false <= FALSE else 'FAILS'}")
    return bool(bias) and read >= READ and false <= FALSE, lines


def decide(R, S, B, L, T):
    """Rule A, whole: its rows, the null scores, the null check with its lines, the verdict, and the verdict that counts"""
    rows = measure(R, S, B, L, T)
    ref = nulls(R, S, B, L, T, range(NULLS))
    ok, lines = check(R, S, B, L, T, ref)
    v = verdict(rows, ref["A"])
    return rows, ref, ok, lines, v, (v if ok else (None, "the null check fails"))


def plant(folder, seasons):
    R, S, B, L = read(folder, seasons)
    T = prepare(R, L)
    ref = nulls(R, S, B, L, T, range(NULLS, 2 * NULLS))
    print(f"{'+'.join(seasons)}: an effect put into data with no reaction, 100 rotations each, read against {NULLS} other rotations")
    for share in (Q(5, 100), Q(10, 100), Q(20, 100), Q(25, 100), Q(30, 100), Q(50, 100)):
        t = trials(R, S, B, L, T, range(100), ref, "AB", share)
        print(f"  in {float(share):.0%}: A {float(mean([x['A'] for x in t])):+.4f}, with its sign {float(mean([x['S'] for x in t])):+.4f}, verdicts: {tally(t)}")
        print(f"          B {float(mean([x['B'] for x in t])):+.4f}")
    t = trials(R, S, B, L, T, range(100), ref)
    for how, name in (("drop", f"{float(DROP):.0%} of the clicks removed in steps with a slow click"), ("one", "one click removed in every step with a slow click")):
        d = trials(R, S, B, L, T, range(100), ref, how, DROP)
        print(f"{name}, the same 100 rotations with and without")
        for rule in "AB":
            print(f"  {rule}: {float(mean([x[rule] for x in t])):+.4f} without, {float(mean([x[rule] for x in d])):+.4f} with, mean difference {float(mean([y[rule] - x[rule] for x, y in zip(t, d)])):+.4f}, "
                  f"largest {float(max(abs(y[rule] - x[rule]) for x, y in zip(t, d))):.4f}")
        print(f"     verdicts of A without: {tally(t)}")
        print(f"     verdicts of A with:    {tally(d)}. Changed in {sum(x['v'] != y['v'] for x, y in zip(t, d))} trials")


# ------------------------------------------------------------------ the score
def score(folder, seasons):
    R, S, B, L = read(folder, seasons)
    T = prepare(R, L)
    rows, ref, ok, lines, v, final = decide(R, S, B, L, T)
    every = list(beginnings(R, B, every=True))
    print(f"{'+'.join(seasons)}: {len(every)} beginnings of T-2038, {sum(w is not None and w.startswith('too') for _, _, w in every)} too early or too late in the recording, "
          f"{sum(w is not None and w.startswith('a slow') for _, _, w in every)} with a slow click of another bout in the three minutes before")
    print(f"  {len(rows)} beginnings in {len({r['week'] for r in rows})} weeks, {sum(r['A'][1] for r in rows)} listeners at them, "
          f"{sum(r['B'][1] for r in rows)} pairs at {sum(r['B'][1] > 0 for r in rows)}, {sum(r['live'] for r in rows)} live pairs at {sum(r['live'] > 0 for r in rows)}")
    print("\n".join(lines))
    r = interval(rows, "A")
    show("A. change across the onset minus change a minute earlier", r, "of the minute")
    if r:
        print(f"     one week left out: from {float(r['least']):+.4f} to {float(r['most']):+.4f}. Largest week {r['largest']:.0%} of the cases, {r['weight']:.1f} weeks by weight")
    print("    ->", words(final) if ok else f"NO VERDICT, the null check fails. Without it: {words(v)}")
    print("Weeks: first day, cases and score for A, for B")
    for w in sorted({r["week"] for r in rows}):
        a, b = ((sum(r[k][0] for r in rows if r["week"] == w), sum(r[k][1] for r in rows if r["week"] == w)) for k in "AB")
        print(f"  {first_day(w)}  " + "  ".join(f"{x[1]:3d} {x[0] / x[1] / K:+.3f}" if x[1] else "  0       " for x in (a, b)))
    print("Without a vote")
    for key, name in (("U", "the rises in A"), ("D", "the falls in A"), ("S", "change with its sign, after minus before"),
                      ("F", f"A, {ENOUGH} clicks or more outside the minute after"), ("G", f"A, {ENOUGH} clicks or more before the onset step"),
                      ("B", "B. both at once, after minus before"), ("P", "B one minute earlier: before minus the minute earlier"), ("H", "handovers, after minus before")):
        r = interval(rows, key)
        show(name, r)
        if None not in ref[key]:
            print(f"     null scores: mean {float(mean(ref[key])):+.4f}, 95% of them from {float(middle(ref[key])[0]):+.4f} to {float(middle(ref[key])[1]):+.4f}")
        if key == "S" and r:
            print("     " + ("the mean did not move by 0.04" if -CANCEL < r["low"] and r["high"] < CANCEL else "the mean moved" if r["low"] > 0 or r["high"] < 0 else "whether the mean moved by 0.04 is not known"))
    for y in seasons if len(seasons) > 1 else []:
        show(f"{y} alone: A", interval([r for r in rows if r["season"] == y], "A"))
        show(f"{y} alone: B", interval([r for r in rows if r["season"] == y], "B"))
    show("pairs 60 degrees apart or more: B", interval(measure(R, S, B, L, apart=60), "B"))
    for key, name in (("clear", "clear bouts only"), ("alone", "no other bout in the minute after either")):
        show(f"{name}: A", interval([r for r in rows if r[key]], "A"))
    show(f"beginnings from step {2 * K + 1}: A", interval(measure(R, S, B, L, T, first=2 * K + 1), "A"))
    show("and two minutes without a slow click, not three: A", interval(measure(R, S, B, L, T, first=2 * K + 1, clean=2 * K + 1), "A"))
    print("For a recount, in full")
    for key in KEYS:
        r = interval(rows, key)
        print(f"  {key} {r['cases']} cases at {r['beginnings']} beginnings in {r['weeks']} weeks, score {float(r['score'])!r}, interval {float(r['low'])!r} {float(r['high'])!r}, "
              f"one week left out {float(r['least'])!r} {float(r['most'])!r}" if r else f"  {key} no cases")
    for rule in KEYS:
        have = [x for x in ref[rule] if x is not None]
        print(f"  {rule} null scores: {len(have)}" + (f", mean {float(mean(have))!r}, 13th {float(middle(have)[0])!r}, 488th {float(middle(have)[1])!r}" if len(have) == NULLS else ""))
        print("    " + " ".join(f"seed {k}: {'none' if x is None else repr(float(x))}" for k, x in enumerate(ref[rule][:5])))


def count(folder, seasons):
    """What a season holds, from the bouts, the lengths and the bearings. No click of a listener is decoded."""
    for y in seasons:
        R, S, B, L = read(folder, [y], clicks=False)
        rows = list(beginnings(R, B))
        apart = lambda n: sum(1 for u in range(len(L.get(n, []))) for v in range(u + 1, len(L[n])) if away(L[n][u][0], L[n][v][0]) >= APART * 10)
        print(f"  {y}: {sum(1 for _ in beginnings(R, B, every=True))} beginnings of T-2038, {len(rows)} of this plan in {len({week(r[0]) for r in rows})} weeks, {sum(r[2] for r in rows)} of clear bouts, "
              f"{sum(len(L.get(r[0], [])) for r in rows)} listeners at them, {sum(apart(r[0]) for r in rows)} pairs {APART} degrees apart at {sum(apart(r[0]) > 0 for r in rows)}")


if __name__ == "__main__":
    what, folder, *rest = sys.argv[1:]
    seasons = [x for x in rest if not x.startswith("--")]
    if what != "count" and TEST & set(seasons) and "--frozen" not in rest:
        sys.exit("2022 and 2024 are the test. Run them once, after the plan commit and the owner's word, with --frozen.")
    {"score": score, "plant": plant, "count": count}[what](folder, seasons)
