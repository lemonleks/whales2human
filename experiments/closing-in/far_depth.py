"""After the count of far.py, so exploratory: how much of the fall with distance is depth? Minute by minute, with the depth and the distance of the whale in that minute

    python3 far_depth.py

A whale has a depth and a distance in a minute if enough of its clicks have an echo (../whale-minutes/minutes). Between two such minutes, three or fewer apart, they are drawn as a line"""

import collections
import csv
import gzip

import numpy as np

from far import ALONE, HERE, drawn, ratio, table, turn

RECORDERS = {"AMAR384": "BLE2018-384", "AMAR705": "BLE2019-705", "AMAR509": "SAV2018-509", "AMAR679": "SAV2019-679"}  # of T-3287, as in towards.py
DEPTHS = (0, 200, 400, 600, 9000)
KM = (0, 1.5, 2.5, 6)


def minutes(alone=True):
    """One line for each minute of a whale that is alone on its side (or of every whale): recorder, recording, side, minute, km, depth"""
    rows = [r for r in table(HERE / "tracks.csv") if not r["same_whale_as"]]  # far.py counts echoes and second tracks as other whales, so it leaves out many that are alone
    deep = {r["recorder"]: float(r["depth_m"]) for r in table(HERE.parent / "whale-minutes" / "recorders.csv")}
    there = collections.defaultdict(list)
    for r in rows:
        there[r["recorder"], r["recording"]].append(r["bearing"])
    for rec in sorted({r["recorder"] for r in rows}):
        path = HERE.parent / "whale-minutes" / "minutes" / f"{rec}.csv.gz"
        if not path.exists():
            continue
        names = {(r["recording"], r["whale"]): r["bearing"] for r in table(HERE.parent / "whale-minutes" / "whales" / f"{rec}.csv.gz")}
        known = collections.defaultdict(list)
        with gzip.open(path, "rt") as f:
            for r in csv.DictReader(f):
                if (rec, r["recording"]) in there and r["range"]:
                    known[r["recording"], names[r["recording"], r["whale"]]].append((int(r["minute"]), float(r["range"]), float(r["depth"])))
        for (stamp, side), k in known.items():
            if side not in there[rec, stamp] or alone and any(turn(side, q) < ALONE for q in there[rec, stamp] if q != side):
                continue
            k.sort()
            at = {m: (far, down) for m, far, down in k}
            for (m, a, b), (n, c, d) in zip(k, k[1:]):
                if n - m <= 4:
                    at |= {q: (a + (c - a) * (q - m) / (n - m), b + (d - b) * (q - m) / (n - m)) for q in range(m + 1, n)}
            for m, (far, down) in at.items():
                yield rec, stamp, side, m, np.hypot(far, deep[rec] - down) / 1000, down



def load():
    """Kilometres, depth, recorder, day, hours and buzzes for both readers of each minute, whether T-3287 had searched the recording: the rule for a buzz was made on those. And which whale it is"""
    w = list(minutes())
    where = {x[:4]: i for i, x in enumerate(w)}
    km, depth = (np.array([x[q] for x in w]) for q in (4, 5))
    rec, stamp = np.array([x[0] for x in w]), np.array([x[1] for x in w])
    n, counted = np.zeros(len(w)), set()  # one sound once, if it stands in two beams
    searched = {(RECORDERS[amar], stamp) for name in ("series.csv", "second/series.csv", "second/recordings.csv") for r in table(HERE.parent / "buzz-ends-in-sound" / name) if r.get("searched", "yes")
                for amar, stamp in [r["recording"].split(".")[:2]] if amar in RECORDERS}
    for r in table(HERE / "buzzes.csv"):
        if r["both_say_buzz"] == "yes" and r["whale"] and not (set(r["same_sound"].split()) & counted):
            counted.add(r["buzz"])
            i = where.get((r["recorder"], r["buzz"].split("_")[1], r["same_whale_as"] or r["whale"], int(float(r["second_in_recording"]) // 60)))
            if i is not None:
                n[i] += 1
    return len({x[:3] for x in w}), km, depth, rec, np.char.add(rec, [s[:8] for s in stamp]), np.full(len(w), 1 / 60), n, np.array([x[:2] in searched for x in w]), np.array(["_".join(x[:3]) for x in w])


def rate(k, take, n, h):
    """Buzzes in an hour of these minutes, with 95% from whole days"""
    with np.errstate(divide="ignore", invalid="ignore"):
        r = (take[k] * n[k, None]).sum(0) / (take[k] * h[k, None]).sum(0)
    return r[0], *np.nanpercentile(r[1:], (2.5, 97.5))


def main():
    whales, km, depth, rec, day, h, n, used, whale = load()
    take = drawn(day)

    def tell(k):
        return f"{n[k].sum():.0f} in {h[k].sum():.1f} h, {{:.1f}} ({{:.1f}} to {{:.1f}})".format(*rate(k, take, n, h)) if h[k].sum() > .5 else f"{h[k].sum():.1f} h, too few"

    def say(text, group, k=None):
        k = np.ones(len(km), bool) if k is None else k
        q = ratio(km[k], h[k], n[k], day[k], group[k])
        print(f"   {text}: {q[0]:.2f} ({q[1]:.2f} to {q[2]:.2f}), {n[k].sum():.0f} buzzes in {h[k].sum():.0f} h")

    def times(one, two):
        """How many times as many in an hour"""
        a, b = (((take[k] * n[k, None]).sum(0) / (take[k] * h[k, None]).sum(0)) for k in (one, two))
        return "{:.1f} times ({:.1f} to {:.1f})".format((a / b)[0], *np.nanpercentile((a / b)[1:], (2.5, 97.5)))

    def bands(step):
        return np.char.add(rec, (depth // step).astype(int).astype(str))

    print(f"{len(km)} minutes of {whales} whales on {len(set(day))} days, {n.sum():.0f} buzzes for both readers")
    print("Middle depth by distance: " + ", ".join(f"{a:g} to {b:g} km {np.median(depth[(km >= a) & (km < b)]):.0f} m" for a, b in zip(KM, KM[1:])))
    print("\nBuzzes heard in an hour, by depth of the whale (lines) and its distance")
    for a, b in zip(DEPTHS, DEPTHS[1:]):
        print(f"   {a} to {b} m: " + "; ".join(f"{c:g} to {d:g} km {tell((depth >= a) & (depth < b) & (km >= c) & (km < d))}" for c, d in zip(KM, KM[1:])))
    good = (depth >= 600) & (km < 1.5)
    print(f"   deeper than 600 m and within 1.5 km: {tell(good)}. All other minutes: {tell(~good)}. {times(good, ~good)} as many")
    blake = np.char.startswith(rec, "BLE")
    print(f"      at Blake Escarpment {tell(good & blake)} against {tell(~good & blake)}")
    crossing = [q for q in np.unique(whale) if len(set(good[whale == q])) > 1]
    k = np.isin(whale, crossing)
    print(f"      {len(crossing)} of {whales} whales are on both sides of these limits within their ten minutes: {n[k & good].sum():.0f} buzzes in {h[k & good].sum():.1f} h inside, {n[k & ~good].sum():.0f} in {h[k & ~good].sum():.1f} h outside")
    for text, group in (("the same recording", np.char.rpartition(whale, "_")[:, 0]), ("the same whale", whale)):
        q = ratio(2. * good, h, n, day, group)
        print(f"      near and deep against all other minutes of {text}: {q[0]:.1f} times ({q[1]:.1f} to {q[2]:.1f})")
    print("\nHow often a whale 3.5 km away is heard to buzz for each time that one 1.5 km away is")
    say("as planned, but minute by minute", rec)
    for step in (200, 100, 50):
        say(f"within the same {step} m of depth", bands(step))
    say("whales 400 m deep or deeper", rec, depth >= 400)
    say("whales 400 m deep or deeper, within the same 100 m", bands(100), depth >= 400)
    say("Blake Escarpment, within the same 100 m", bands(100), blake)
    print(f"   without every recording that T-3287 had searched, because the rule was made there: deeper than 600 m and within 1.5 km {tell(good & ~used)}; all other minutes {tell(~good & ~used)}")
    print(f"   all other places: {n[~blake].sum():.0f} buzzes in {h[~blake].sum():.0f} h, too few")
    print("\nMinutes of whales alone on their side in which they click but have no position: {} with {} buzzes, not in any number above".format(*unplaced()))


def unplaced():
    rows = [r for r in table(HERE / "tracks.csv") if not r["same_whale_as"]]
    there, have, seen = collections.defaultdict(list), {x[:4] for x in minutes()}, {}
    for r in rows:
        there[r["recorder"], r["recording"]].append(r["bearing"])
    for rec in {r["recorder"] for r in rows}:
        path = HERE.parent / "whale-minutes" / "minutes" / f"{rec}.csv.gz"
        if not path.exists():
            continue
        names = {(r["recording"], r["whale"]): r["bearing"] for r in table(HERE.parent / "whale-minutes" / "whales" / f"{rec}.csv.gz")}
        for r in table(path):
            side, others = names[r["recording"], r["whale"]], there.get((rec, r["recording"]), [])
            key = rec, r["recording"], side, int(r["minute"])
            if side in others and int(r["clicks"]) and key not in have and all(turn(side, q) >= ALONE for q in others if q != side):
                seen[key] = 0
    for r in table(HERE / "buzzes.csv"):
        key = r["recorder"], r["buzz"].split("_")[1], r["same_whale_as"] or r["whale"], int(float(r["second_in_recording"]) // 60)
        if r["both_say_buzz"] == "yes" and key in seen:
            seen[key] += 1
    return len(seen), sum(seen.values())


if __name__ == "__main__":
    main()
