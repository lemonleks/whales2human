"""From how far away does a recorder on the sea floor hear a sperm whale's buzz? plan-far.md

    python3 far.py hours         the hours in which whales with a known distance were followed. Looks at no buzz
    python3 far.py try           made-up buzzes put into these hours: does the count find what was put in?
    python3 far.py count         the answer, once, after the plan is public and buzzes.csv is there

A whale does not know where the recorder stands, so it hunts as often near as far. If fewer buzzes are heard in an hour from far whales, that is the hearing.
At one recorder: buzzes = hours * exp(a + b * km). b by greatest likelihood with an `a` for each recorder (or day, or recording), the range of error by drawing whole days"""

import collections
import csv
import gzip
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ALONE = 8  # degrees: no other whale followed in this recording is nearer, so that a buzz can be given to one
NEAR, FAR = 1.5, 3.5  # km: the verdict compares these two
CLASSES = (0, 1.5, 2, 2.5, 3, 3.5, 9)  # km
DRAWS = 2000


def table(path):
    with (gzip.open(path, "rt") if path.suffix == ".gz" else open(path)) as f:
        return list(csv.DictReader(f))


def turn(a, b):
    return abs((float(a) - float(b) + 180) % 360 - 180)


def whales():
    """Every time a whale with a known distance was followed: recorder, recording, side, hours, km to the recorder, whether it is alone on its side, whether it was loud at some time, its depth in m"""
    rows = table(HERE / "whales.csv")
    deep = {r["recorder"]: float(r["depth_m"]) for r in table(HERE.parent / "whale-minutes" / "recorders.csv")}
    known, there = {}, collections.defaultdict(list)
    for rec in {r["recorder"] for r in rows}:
        path = HERE.parent / "whale-minutes" / "whales" / f"{rec}.csv.gz"
        for r in table(path) if path.exists() else []:
            if r["range"]:
                known[rec, r["recording"], r["bearing"]] = np.hypot(float(r["range"]), deep[rec] - float(r["depth"])) / 1000, float(r["depth"])
    for r in rows:
        there[r["recorder"], r["recording"]].append(r["bearing"])
    out = []
    for r in rows:
        k = r["recorder"], r["recording"], r["bearing"]
        if k in known and float(r["followed"]):
            alone = all(turn(r["bearing"], q) >= ALONE for q in there[k[:2]] if q != r["bearing"])
            out.append((*k, float(r["followed"]) / 3600, known[k][0], alone, float(r["over33"]) > 0, known[k][1]))
    return out


def slope(km, hours, n, group):
    """b of the model for many draws at once. n and hours: whales x draws"""
    low, high = np.full(n.shape[1], -8.), np.full(n.shape[1], 8.)
    some = np.zeros((group.max() + 1, len(km)))
    some[group, np.arange(len(km))] = 1
    all_n, seen = some @ n, (n * km[:, None]).sum(0)
    for _ in range(40):
        b = (low + high) / 2
        w = hours * np.exp(np.outer(km - 2.5, b))
        down = some @ w
        with np.errstate(divide="ignore", invalid="ignore"):
            hoped = (all_n * np.where(down > 0, (some @ (w * km[:, None])) / down, 0)).sum(0)
        up = hoped < seen
        low, high = np.where(up, b, low), np.where(up, high, b)
    return (low + high) / 2


def drawn(day, seed=5):
    """How often each whale is taken in each draw of days, the first column is what was seen"""
    days, at = np.unique(day, return_inverse=True)
    rng = np.random.default_rng(seed)
    times = np.stack([np.bincount(rng.integers(0, len(days), len(days)), minlength=len(days)) for _ in range(DRAWS)], 1)
    return np.c_[np.ones(len(day)), times[at]]


def ratio(km, hours, n, day, group, seed=5):
    """Buzzes in an hour at FAR for one at NEAR, with 95%"""
    take = drawn(day, seed)
    q = np.exp((FAR - NEAR) * slope(km, take * hours[:, None], take * n[:, None], np.unique(group, return_inverse=True)[1]))
    return q[0], *np.percentile(q[1:], (2.5, 97.5))


def verdict(low, high):
    return "far whales are heard less than half as often" if high < .5 else "far whales are heard more than half as often" if low > .5 else "open"


def setup(alone=True):
    w = [x for x in whales() if x[5] or not alone]
    rec, stamp = np.array([x[0] for x in w]), np.array([x[1] for x in w])
    return w, np.array([x[4] for x in w]), np.array([x[3] for x in w]), rec, np.char.add(rec, [s[:8] for s in stamp]), np.char.add(rec, stamp)


def hours_():
    for alone in (False, True):
        w, km, h, rec, day, _ = setup(alone)
        print(f"{'whales alone on their side' if alone else 'all whales with a distance'}: {len(w)} at {len(set(rec))} recorders on {len(set(day))} days, {h.sum():.0f} hours, {h[np.char.startswith(rec, 'BLE')].sum():.0f} of them at Blake Escarpment")
        print("   km to the recorder, hours:", ", ".join(f"{a:g} to {b:g}: {h[(km >= a) & (km < b)].sum():.1f}" for a, b in zip(CLASSES, CLASSES[1:])))


def try_():
    w, km, h, rec, day, stamp = setup()
    rng = np.random.default_rng(1)
    names, at = np.unique(day, return_inverse=True)
    for buzzes in (80, 150):
        for true in (1, .7, .5, .35, .2, .1):
            b = np.log(true) / (FAR - NEAR)
            said, inside = collections.Counter(), 0
            for k in range(100):
                rate = h * np.exp(b * km) * rng.gamma(1, 1, len(names))[at] * rng.gamma(1, 1, len(km))  # days and whales differ as much as they like
                n = rng.poisson(rate * buzzes / rate.sum()).astype(float)
                global DRAWS
                DRAWS = 200
                _, low, high = ratio(km, h, n, day, rec, k)
                said[verdict(low, high)] += 1
                inside += low <= true <= high
            print(f"{buzzes} buzzes, a whale at {FAR} km heard {true} times as often as at {NEAR}: " + ", ".join(f"{q} {v}" for q, v in sorted(said.items())) + f" of 100. The range holds the truth in {inside}")


def count():
    w, km, h, rec, day, stamp = setup()
    where = {x[:3]: i for i, x in enumerate(w)}
    rows = table(HERE / "buzzes.csv")
    n, loud = {}, []
    for name, ok in (("both", lambda r: r["both_say_buzz"] == "yes"), ("all", lambda r: True), ("firm", lambda r: r["firm"] == "yes")):
        n[name] = np.zeros(len(w))
        for r in rows:
            i = where.get((r["recorder"], r["buzz"].split("_")[1], r["whale"]))
            if i is not None and ok(r):
                n[name][i] += 1
                if name == "both":
                    loud.append((km[i], float(r["db_over_noise"])))
    q = ratio(km, h, n["both"], day, rec)
    print(f"{n['both'].sum():.0f} buzzes for both readers of {(n['both'] > 0).sum()} whales, on {len(set(day[n['both'] > 0]))} days, in {h.sum():.0f} hours")
    print(f"In an hour a whale {FAR} km away is heard to buzz {q[0]:.2f} times as often as one {NEAR} km away ({q[1]:.2f} to {q[2]:.2f})")
    print("VERDICT:", verdict(*q[1:]))
    print("\nkm, hours, buzzes, in an hour")
    take = drawn(day)
    for a, b in zip(CLASSES, CLASSES[1:]):
        k = (km >= a) & (km < b)
        with np.errstate(divide="ignore", invalid="ignore"):
            r = (take[k] * n["both"][k, None]).sum(0) / (take[k] * h[k, None]).sum(0)
        print(f"   {a:g} to {b:g}: {h[k].sum():.1f} h, {n['both'][k].sum():.0f}, {r[0]:.1f} ({np.nanpercentile(r[1:], 2.5):.1f} to {np.nanpercentile(r[1:], 97.5):.1f})")
    print("\nThe same ratio in other ways")

    def also(text, k, of, group):
        if of[k].sum() >= 20:
            x = ratio(km[k], h[k], of[k], day[k], group[k])
            print(f"   {text}: {x[0]:.2f} ({x[1]:.2f} to {x[2]:.2f}), {of[k].sum():.0f} buzzes")
        else:
            print(f"   {text}: {of[k].sum():.0f} buzzes, too few")
    every = np.ones(len(w), bool)
    also("within the same day", every, n["both"], day)
    also("within the same ten minutes", every, n["both"], stamp)
    also("all that the rule finds, whatever the readers say", every, n["all"], rec)
    also("firm ones only", every, n["firm"], rec)
    also("Blake Escarpment alone", np.char.startswith(rec, "BLE"), n["both"], rec)
    also("whales with usual clicks of 33 dB or more at some time", np.array([x[6] for x in w]), n["both"], rec)
    also("whales deeper than 300 m", np.array([x[7] for x in w]) > 300, n["both"], rec)
    busy = collections.Counter()
    for d, v in zip(day, n["both"]):
        busy[d] += v
    also("without the day with the most", day != busy.most_common(1)[0][0], n["both"], rec)
    x, y = np.log10([a for a, _ in loud]), np.array([b for _, b in loud])
    print(f"\nLevel of the buzzes heard: {np.polyfit(x, y, 1)[0]:.0f} dB for ten times the distance. Spreading alone would give -20, but the faint ones are not heard")


if __name__ == "__main__":
    {"hours": hours_, "try": try_, "count": count}[sys.argv[1]]()
