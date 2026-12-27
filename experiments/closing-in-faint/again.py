"""The planned questions of plan.md, asked of the tables in this folder, of those in ../closing-in, and of both together

    python3 again.py hours      minutes of whales by depth and distance, by night and by day. Looks at no buzz
    python3 again.py try        made-up buzzes put into these minutes: do the rules find what was put in?
    python3 again.py count      the answers, once, after the plan is public

Programs and limits are those of ../closing-in"""

import collections
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
FIRST = HERE.parent / "closing-in"
sys.path.insert(0, str(FIRST))
import far_depth  # noqa: E402
import night  # noqa: E402

DEEP, HIGH, KM = 600, 400, (0, 1.5, 2.5)
FEW = 20  # buzzes: with fewer nothing is said


def load(folder):
    """The minutes of Blake Escarpment, as night.py has them, from the tables of a folder. all: rows of the rule with a known whale, whatever the readers say. alone: no other whale within 8 degrees"""
    far_depth.HERE = night.HERE = folder
    d = night.load()
    at = {(w, int((t - night.start(s)).total_seconds() // 60)): i for i, (w, t, s) in enumerate(zip(d["whale"], d["when"], d["recording"]))}
    d["all"], seen = np.zeros(len(d["h"])), set()
    for r in night.table(folder / "buzzes.csv"):
        i = at.get((f"{r['recorder']}_{r['buzz'].split('_')[1]}_{r['same_whale_as'] or r['whale']}", int(float(r["second_in_recording"]) // 60)))
        if i is not None and not set(r["same_sound"].split()) & seen:
            seen.add(r["buzz"])
            d["all"][i] += 1
    d["alone"] = np.array([x.split()[3] == "True" for x in d["place"]])
    return d


def only(d, k):
    return {name: v[k] for name, v in d.items()}


def unread():
    """The new minutes, without the recordings made while the other recorder, some 280 m away, made one that had been read: the same whales may be in both. A minute to spare, the clocks differ by 51 s"""
    d = load(HERE)
    lasts = {(rec, r["recording"]): float(r["seconds"]) for rec in set(d["recorder"]) for r in night.table(night.TABLES / "recordings" / f"{rec}.csv.gz")}

    def spans(folder):
        return {(k, night.start(k[1]), lasts[k]) for k in {(r["recorder"], r["recording"]) for r in night.table(folder / "tracks.csv")} if k in lasts}
    old = spans(FIRST)
    twice = {k for k, a, n in spans(HERE) if any(q[0] != k[0] and (b - a).total_seconds() < n + 60 and (a - b).total_seconds() < m + 60 for q, b, m in old)}
    print(f"{len(twice)} recordings left out, made while the other recorder made one that had been read")
    return only(d, np.array([(r, s) not in twice for r, s in zip(d["recorder"], d["recording"])]))


def join(a, b):
    return {k: np.concatenate([a[k], b[k]]) for k in a}


def depth(d, of="n", like=None, km=KM):
    """How often whales 600 m deep or deeper are heard to buzz for each time that whales less than 400 m deep are, at the same recorder and a like distance"""
    k = np.isfinite(d["depth"]) & ((d["depth"] >= DEEP) | (d["depth"] < HIGH))
    group = np.char.add(np.char.add(d["recorder"], " "), np.searchsorted(km, d["km"], side="right").astype(str))
    if like is not None:
        group = np.char.add(np.char.add(group, " "), d[like])
    deep = d["depth"] >= DEEP
    n = d[of]
    return *night.ratio(deep[k], d["h"][k], n[k], d["date"][k], group[k]), n[k & deep].sum(), d["h"][k & deep].sum(), n[k & ~deep].sum(), d["h"][k & ~deep].sum()


def holds(low):
    return "holds: more than twice as often" if low > 2 else "holds, but less than twice may be" if low > 1 else "not confirmed"


def dark(d, group="loud", of="n"):
    return night.ratio(d["night"], d["h"], d[of], d["date"], d[group])


def hours():
    d = unread()
    print(f"{d['h'].sum():.0f} hours of {len(set(d['whale']))} whales in {len(set(d['recording']))} recordings on {len(set(d['date']))} dates, {d['h'][d['night']].sum():.0f} by night")
    for low, high in ((600, 9e9), (400, 600), (0, 400)):
        k = (d["depth"] >= low) & (d["depth"] < high)
        near = [f"{d['h'][k & (d['km'] >= a) & (d['km'] < b)].sum():.1f}" for a, b in zip(KM, (*KM[1:], 99))]
        print(f"   {low:g} m and deeper" + (f", less than {high:g}" if high < 9e9 else "") + ": {} h within 1.5 km, {} h from there to 2.5 km, {} h farther".format(*near))
    print(f"   without a depth {d['h'][np.isnan(d['depth'])].sum():.0f} h")


def try_():
    d = unread()
    rng = np.random.default_rng(1)
    _, at = np.unique(d["date"], return_inverse=True)
    animals, who = np.unique(d["whale"], return_inverse=True)
    deep = d["depth"] >= DEEP
    for number in (100, 200):
        for true in (1, 3, 6):
            said, told = collections.Counter(), collections.Counter()
            for k in range(200):
                rate = d["h"] * np.where(deep, true, 1) * rng.gamma(2, .5, at.max() + 1)[at] * rng.gamma(1, 1, len(animals))[who]
                d["made"] = rng.poisson(rate * number / rate.sum()).astype(float)
                said[holds(depth(d, "made")[1])] += 1
                told[night.verdict(*dark(d, of="made")[1:])] += 1
            print(f"{number} buzzes, deep whales {true} times as often, night as day: " + ", ".join(f"{q} {v}" for q, v in sorted(said.items())) + " of 200. Night: " + ", ".join(f"{q} {v}" for q, v in sorted(told.items())))


def count():
    said = (HERE / "look-rest-said.txt").read_text()
    if "none counts as a buzz for both" in said or "The readers cannot tell" in said:
        sys.exit("NO COUNT: the readers do not meet the conditions of the plan")
    old, new = load(FIRST), unread()
    both, fresh = join(old, new), only(new, ~np.isin(new["date"], old["date"]))
    print("1. DEPTH. Whales 600 m deep or deeper for one less than 400 m deep, same recorder and like distance")
    for text, d in (("first recordings", old), ("NEW", new), ("both", both)):
        q = depth(d)
        few = q[3] + q[5] < FEW
        print(f"   {text}: " + ("" if few else f"{q[0]:.1f} times ({q[1]:.1f} to {q[2]:.1f}), ") + f"{q[3]:.0f} buzzes in {q[4]:.1f} h deep, {q[5]:.0f} in {q[6]:.1f} h high" + ((". VERDICT: " + ("too few buzzes, open" if few else holds(q[1]))) if d is new else ""))
    q = depth(fresh)
    print(f"   new, only dates from which nothing had been read: {q[0]:.1f} times ({q[1]:.1f} to {q[2]:.1f}), {q[3]:.0f} and {q[5]:.0f}")
    for text, q in (("distance alike to 250 m", depth(new, km=np.arange(0, 9, .25))), ("whales alone on their side", depth(only(new, new["alone"]))), ("all rows of the rule, whatever the readers say", depth(new, "all")),
                    ("only buzzes in which the whale's usual clicks stop", depth(new, "firm")), ("like month and loudness as well", depth(new, like="loud"))):
        print(f"   new, {text}: {q[0]:.1f} times ({q[1]:.1f} to {q[2]:.1f}), {q[3]:.0f} and {q[5]:.0f}")
    print("2. NIGHT. Buzzes in an hour by night for each one by day, like recorder, month and loudness")
    for text, d in (("first recordings", old), ("NEW", new), ("both", both)):
        q = dark(d)
        print(f"   {text}: {q[0]:.2f} ({q[1]:.2f} to {q[2]:.2f}), {d['n'][d['night']].sum():.0f} in {d['h'][d['night']].sum():.0f} h by night, {d['n'][~d['night']].sum():.0f} in {d['h'][~d['night']].sum():.0f} h by day" + ((". VERDICT: " + ("too few buzzes, open" if d["n"].sum() < FEW else night.verdict(*q[1:]))) if d is new else ""))
    q = dark(fresh)
    print(f"   new, only dates from which nothing had been read: {q[0]:.2f} ({q[1]:.2f} to {q[2]:.2f})")
    print("3. NEAR AND DEEP, no vote")
    for text, d in (("first recordings", old), ("new", new)):
        good = (d["km"] < 1.5) & (d["depth"] >= DEEP)
        print(f"   {text}: " + ", ".join(f"{t} {d['n'][k].sum():.0f} in {d['h'][k].sum():.1f} h, {d['n'][k].sum() / d['h'][k].sum():.1f}" for t, k in (("near and deep", good), ("other minutes with a depth", ~good & np.isfinite(d["depth"])), ("minutes without", np.isnan(d["depth"])))))


if __name__ == "__main__":
    {"hours": hours, "try": try_, "count": count}[sys.argv[1]]()
