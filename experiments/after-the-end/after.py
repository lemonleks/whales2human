"""Counted after the answer was known: how firm it is, a second line, and which lost whales we do not see. No sound is needed. tally.py, the program of the plan, works out the shares and ranges.

python3 after.py tables test-five-rows.csv CLALL.txt words.csv lost.csv      from the lines for single laid rows, which we do not publish: counts by tag, and by pace and loudness
python3 after.py count > after.txt"""
import csv
import functools
import pathlib
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import tally

HERE = pathlib.Path(__file__).resolve().parent
PACE = {"below 150 ms": 0, "150 to 250 ms": 150, "250 ms and more": 250}                       # the middle one of the three gaps after the click that ends the wide gap
LEVEL = {"22 to 24 dB": 22, "24 to 26 dB": 24, "26 to 32 dB": 26, "32 dB and more": 32}       # over the noise
step = lambda steps, x: [name for name, low in steps.items() if x >= low][-1]


def tables(lines, clicks, words_out, lost_out):
    import follow                                                    # needs SciPy, Numba and soundfile
    words, lost, laid = Counter(), Counter(), follow.lay.hunts(clicks)
    for r in csv.DictReader(open(lines)):
        if r["kind"] in tally.ASKED:
            words[r["kind"], r["tag"], tally.length(r), r["word"]] += 1
            words[r["kind"], r["tag"], tally.length(r), "lost"] += int(r["lost"])
        if r["kind"] in tally.ASKED and r["lost"] == "1":
            gaps = np.asarray(laid[int(r["number"]) % len(laid)][1])
            _, k, left = follow.words.forecast(np.r_[0, np.cumsum(gaps)])
            for steps in (step(LEVEL, float(r["level"])), step(PACE, 1e3 * np.median(gaps[k:k + 3])) if left > 2 else "another wide gap"):
                lost[r["kind"], tally.length(r), steps, "lost"] += 1
                lost[r["kind"], tally.length(r), steps, "seen"] += int(r["seen"])
    for path, head, n, what in ((words_out, "kind tag length", words, "right wrong lost"), (lost_out, "kind length step", lost, "lost seen")):
        with open(path, "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow((head + " " + what).split())
            w.writerows([*k, *(n[k + (x,)] for x in what.split())] for k in sorted({k[:-1] for k in n}))


@functools.cache
def data():
    read = lambda name: list(csv.DictReader(open(HERE / name)))
    every, laid = read("rows.csv"), tally.kinds(f"{HERE / 'test-five.csv'},{HERE / 'test-more.csv'}")
    return [r for r in every if r["word"] in ("right", "wrong")], laid, tally.eyes(every, laid)[2], read("words.csv"), read("lost.csv")


@functools.cache
def drawn(units, alike=tally.ALIKE):
    """tally.drawn, worked out once for the same units"""
    tally.ALIKE = alike
    return tally.drawn(units)


parts = lambda rows: {s: [r for r in rows if tally.length(r) == s] for s in tally.SIZES}
fixed = lambda units: tuple(map(tuple, units))
total = lambda rows, what: sum(int(r[what]) for r in rows)


def seldom(what, value, kind, s, right):
    """A lost whale is seen so many times as often as in the table of the test, if ..."""
    lost = [r for r in data()[4] if r["length"] == s]
    if what == "slow":                                               # so many of the lost whales went on slowly. All five changes together
        slow, rest = ([r for r in lost if r["step"] in names] for names in ([list(PACE)[-1]], list(PACE)[:-1]))
        now = total(slow + rest, "seen") / total(slow + rest, "lost")
        return (value * total(slow, "seen") / total(slow, "lost") + (1 - value) * total(rest, "seen") / total(rest, "lost")) / now
    if what == "quiet":                                              # they were as loud as the rows of the Gulf
        lost, gulf = [r for r in lost if r["kind"] == kind and r["step"] in LEVEL], Counter(step(LEVEL, float(r["level"])) for r in right)
        return sum(gulf[r["step"]] / len(right) * int(r["seen"]) / int(r["lost"]) for r in lost) / (total(lost, "seen") / total(lost, "lost"))
    return 1 / value if what == "seldom" else 1


def least(job):
    """W01 is right in at least so many of all rows and of the long ones, for any mixture of the five changes, if one thing is changed. The sure forecasts are counted anew each time"""
    what, value = job
    sure, laid, eye = data()[:3]
    leave = dict(encounter="encounter", recorder="deployment").get(what)
    sure = [r for r in sure if r[leave] != value] if leave else sure
    if what == "by recorder":
        sure = [dict(r, encounter=r["deployment"]) for r in sure]
    if what == "two more":
        two = [r for r in sure if r["encounter"] == value and r["word"] == "right" and tally.length(r) == "long" and not tally.found(r, "after")][:2]
        sure = [r for r in sure if r not in two] + [dict(r, after_same=1) for r in two]
    if what == "tag":
        laid = {k: [r for r in v if r["tag"] != value] for k, v in laid.items()}
    alike = value if what == "alike" else .15
    right, most = parts([r for r in sure if r["word"] == "right"]), {}
    for s, q in right.items():
        after = drawn(fixed(tally.by_encounter(q, lambda r: tally.found(r, "after"))), alike)
        most[s] = max(tally.at_most(after, tuple(eye * seldom(what, value, k, s, q) * v for v in drawn(fixed(tally.by_tag(laid[k], "seen", "lost", s)), alike))) for k in tally.ASKED)
    left = {s: len(q) * (1 - most[s]) for s, q in right.items()}
    return job, sum(left.values()) / len(sure), left["long"] / len(parts(sure)["long"])


def really(job):
    """W01 is right and the whale is not lost: the share of all sure forecasts with every tag alike, and with all tags together"""
    k, sizes = job
    n = defaultdict(lambda: [0, 0])
    for r in data()[3]:
        if r["kind"] == k and r["length"] in sizes:
            n[r["tag"]][0] += int(r["right"]) - int(r["lost"])
            n[r["tag"]][1] += int(r["right"]) + int(r["wrong"])
    n = [x for x in n.values() if x[1]]
    v = np.array([a / b for a, b in n])
    m, wide = v[np.random.default_rng(1).integers(len(v), size=(20000, len(v)))].mean(1), float(tally.cover.factor(np.ones(len(v))))
    return (v.mean(), *(v.mean() + wide * (np.quantile(m, q) - v.mean()) for q in (.025, .975))), tally.drawn(n)


def main():
    sure, laid, eye, words, lost = data()
    right, wrong = ([r for r in sure if r["word"] == w] for w in ("right", "wrong"))
    print("1. WHO GOES ON after the end, and before the start, of so many right forecasts")
    for name, q in (("long rows", parts(right)["long"]), ("short rows", parts(right)["short"]), ("all", right)):
        found = Counter(r["encounter"] for r in q if tally.found(r, "after"))
        print(f"   {name}: {sum(found.values())} and {sum(tally.found(r, 'before') for r in q)} of {len(q)}. By the second measure {sum(tally.found(r, 'after', 'any') for r in q)} and {sum(tally.found(r, 'before', 'any') for r in q)}. "
              f"The rows with somebody after them come from {len(found)} encounters, most of them {[n for _, n in found.most_common(3)]}")
    u = defaultdict(lambda: np.zeros(4))
    for r in sure:
        u[r["encounter"]][[0, 1] if r["word"] == "wrong" else [2, 3]] += tally.found(r, "after"), 1
    u = np.array(list(u.values()))
    x, draws = u.sum(0), u[np.random.default_rng(1).integers(len(u), size=(20000, len(u)))].sum(1)
    d = draws[:, 0] / draws[:, 1] - draws[:, 2] / draws[:, 3]
    print(f"   after the wrong forecasts: {x[0]:.0f} of {x[1]:.0f}, {x[0] / x[1]:.0%}, after the right ones {x[2] / x[3]:.1%}. The one less the other {x[0] / x[1] - x[2] / x[3]:+.0%} ({np.nanquantile(d, .025):+.0%} to {np.nanquantile(d, .975):+.0%}, encounters drawn anew)")

    print("\n2. THE MIDDLE, without the ends of the ranges")
    share = lambda k, s: total([r for r in laid[k] if r["length"] == s], "seen") / total([r for r in laid[k] if r["length"] == s], "lost")
    middle = {s: max(np.mean([tally.found(r, "after") for r in q]) / (eye * share(k, s)) for k in tally.ASKED) for s, q in parts(right).items()}
    rows = {s: middle[s] * len(q) for s, q in parts(right).items()}
    print(f"   {sum(rows.values()):.0f} lost hunts, {sum(rows.values()) / len(right):.0%} of the right forecasts, {middle['long']:.0%} in long rows. W01 is then right in {(len(right) - sum(rows.values())) / len(sure):.0%} of all rows and {(len(parts(right)['long']) - rows['long']) / len(parts(sure)['long']):.0%} of the long ones")

    print("\n3. A SECOND LINE: how often is W01 really right in hunting rows that change, as the microphone hears them? Really right means right, and the whale is not lost. Of all sure forecasts")
    line, sizes = defaultdict(list), {"all rows": tally.SIZES, "long rows": ("long",)}
    with ProcessPoolExecutor(7) as pool:
        shares = pool.map(really, [(k, sizes[what]) for k in tally.ASKED for what in sizes])
        for name in tally.ASKED.values():
            out = []
            for what in sizes:
                alike, together = next(shares)
                line[what].append((alike[0], alike[2], together[2]))
                out.append(f"{what} {tally.percent(alike)}, with all tags together {tally.percent(together)}")
            print(f"   {name}: " + "; ".join(out))
    line = {what: np.array(v) for what, v in line.items()}
    for what, v in line.items():
        print(f"   {what}: {v[:, 0].min():.0%} to {v[:, 0].max():.0%}, at most {v[:, 1].max():.1%}. With all tags together at most {v[:, 2].max():.1%}")
    fits = [v[:, 1].max() for v in line.values()]

    jobs = [("the plan", 0)] + [("seldom", v) for v in (1.05, 1.1, 1.15, 1.2, 1.3, 1.35, 2)] + [("slow", v) for v in (.1, .2, .3, .4)] + [("quiet", 0), ("alike", .2), ("by recorder", 0)]
    each = {what: [(what, x) for x in sorted(v)] for what, v in dict(encounter={r["encounter"] for r in sure}, recorder={r["deployment"] for r in sure}, tag={r["tag"] for v in laid.values() for r in v}).items()}
    each["two more"] = [("two more", e) for e, n in sorted(Counter(r["encounter"] for r in parts(right)["long"] if not tally.found(r, "after")).items()) if n > 1]
    with ProcessPoolExecutor(7) as pool:
        got = {job: x for job, *x in pool.map(least, jobs + sum(each.values(), []), chunksize=4)}
    ok = lambda x, lines: x[0] > lines[0] and x[1] > lines[1]
    plan = list(tally.HUNTS.values())
    show = lambda x: f"{x[0]:.1%} of all rows, {x[1]:.1%} of the long ones. " + ("Above both lines of the plan" if ok(x, plan) else "All rows above their line, the long ones not" if x[0] > plan[0] else "Not above the lines of the plan") + (", and above those of 3" if ok(x, fits) else ", and not above those of 3")
    print("\n4. HOW FIRM IS THE ANSWER? One thing is changed at a time. W01 is right in the Gulf in at least")
    for name, job in [("nothing changed", jobs[0])] + [(f"we see real lost whales {v} times less often than ours", (w, v)) for w, v in jobs if w == "seldom"] + [(f"{v:.0%} of the lost whales go on slowly, with 250 ms and more", (w, v)) for w, v in jobs if w == "slow"] + [
            ("lost whales are as loud as the rows of the Gulf", ("quiet", 0)), ("rows of one encounter are alike by 0.2 and not 0.15", ("alike", .2)), ("rows are drawn by recorder and not by encounter", ("by recorder", 0))]:
        print(f"   {name}: {show(got[job])}")
    for what, name in (("encounter", "without one encounter"), ("recorder", "without one recorder"), ("tag", "without one tag"), ("two more", "somebody goes on after two more long rows of one encounter")):
        g = {x: got[what, x] for _, x in each[what]}
        print(f"   {name}: above both lines of the plan in {sum(ok(x, plan) for x in g.values())} of {len(g)} cases, above those of 3 in {sum(ok(x, fits) for x in g.values())}. The least is {min(x[0] for x in g.values()):.1%} of all rows and {min(x[1] for x in g.values()):.1%} of the long ones")
        for x, v in g.items():
            if not ok(v, plan) and what in ("encounter", "recorder"):
                q = [r for r in right if r[dict(encounter="encounter", recorder="deployment")[what]] == x]
                print(f"      without {x}, {len(q)} right forecasts, {len(parts(q)['long'])} of them long, somebody goes on after {sum(tally.found(r, 'after') for r in q)}: {v[0]:.1%} and {v[1]:.1%}")

    print("\n5. WHICH LOST WHALES DO WE SEE? All five changes together")
    for head, steps in (("by the middle one of the next three gaps", PACE), ("by loudness over the noise", LEVEL)):
        for name in steps:
            q = {s: [r for r in lost if r["step"] == name and r["length"] in s] for s in (tally.SIZES, ("long",), ("short",))}
            print(f"   {head}, {name}: {total(q[tally.SIZES], 'seen')} of {total(q[tally.SIZES], 'lost')}, {total(q[tally.SIZES], 'seen') / total(q[tally.SIZES], 'lost'):.0%}. After long rows {total(q['long',], 'seen')} of {total(q['long',], 'lost')}, after short ones {total(q['short',], 'seen')} of {total(q['short',], 'lost')}")
    print(f"   left out of the first three lines, because the program took another gap for the wide one: {total([r for r in lost if r['step'] == 'another wide gap'], 'lost')}")
    quiet = [r for r in lost if r["step"] in list(LEVEL)[:2]]
    print(f"   below 26 dB lie {sum(float(r['level']) < 26 for r in right) / len(right):.0%} of the right forecasts of the Gulf and {total(quiet, 'lost') / total([r for r in lost if r['step'] in LEVEL], 'lost'):.0%} of our lost whales")


if __name__ == "__main__":
    tables(*sys.argv[2:]) if sys.argv[1] == "tables" else main()
