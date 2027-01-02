#!/usr/bin/env python3
"""The count of plan.md: version 3 (old) against the newest version (new), all regions together and each by itself.

    python3 count_six.py test.csv FOLDER        FOLDER: the tables of read_here.py, and weather.csv

The single steps are those of ../california-four/count_here.py. What differs is written here: half-minutes with the beat of a ship are out for both versions, and every range has 10,000 draws.
"""
import csv, pathlib, sys
import numpy as np
import places_six, count_here as c, after_here as h

SHIP, RUNS = 4.41, 10000             # strength of a row of equal steps from which a half-minute is a ship's (the limit of T-5021, where 1 of 100 half-minutes reach it by lot)


def ship(r): return c.number(r["row"]) >= SHIP                 # under 30 sounds: no number, so no ship. An engine of 25 beats a second or more would leave far more sounds than that


def find(F, keep, aside=True, loud=True):
    A, R = ([r for r in c.table(F / f"islands-{k}.csv.gz") if r["recording"] in keep] for k in ("said", "recordings")); R = [r for r in R if not r["error"]]; K = sorted({c.week(r) for r in R}); A = [r for r in A if r["finder"] in ("old", "new")]; L = [r for r in A if not (aside and ship(r))]; old, new = ([r for r in L if r["finder"] == f] for f in ("old", "new"))
    a = [r for r in A if c.number(r["by_lot"]) >= SHIP]; say = c.say; out = len({(r["recording"], r["mid"]) for r in A}) - len({(r["recording"], r["mid"]) for r in L}); few = {(r["recording"], r["mid"]) for r in L if int(r["in_30s"]) < 30}
    if loud: print(f"  {len(R)} recordings, {len(K)} weeks of a recorder, {len({c.parts(r) for r in R})} days of a recorder; half-minutes with a line {len({(r['recording'], r['mid']) for r in A})}, out as a ship's {out}, by lot {len({(r['recording'], r['mid']) for r in a})}; under 30 sounds {len(few)}")
    U = c.Units(K, *((c.halves(q, k), c.one) for q in (old, new) for k in ("follow", "wrong"))); net = U.get(lambda x: 100 * ((x[2] - x[3]) / np.maximum(x[0] - x[1], 1e-9) - 1)); V = c.Units(K, *(q for R_ in (old, new) for q in ((R_, c.sure), (R_, c.one)))); b = V.get(c.of(2, 3)); a = V.get(c.of(0, 1))
    W = c.Units(K, *((R, lambda r, k=k: c.number(r[k])) for k in ("lines_old", "shaken_old", "lines_new", "shaken_new"))); s = W.get(c.of(3, 2)); enough = len(old) >= 20; e = h.equal(L, K, RUNS) if enough and loud else (np.nan,) * 3
    if loud:
        print(f"   half-minutes with a confirmed line: old {U.all[0]:.0f}, new {U.all[2]:.0f}; 73 ms later: old {U.all[1]:.0f}, new {U.all[3]:.0f}; more, less those: {say(net, True)} of 100")
        print(f"   lines confirmed: old {V.all[0]:.0f} of {V.all[1]:.0f} = {say(a)}, new {V.all[2]:.0f} of {V.all[3]:.0f} = {say(b)}; shaken lines: old {W.all[1]:.0f} of {W.all[0]:.0f}, new {W.all[3]:.0f} of {W.all[2]:.0f} = {say(s)}")
        print(f"   the new one made as reliable as the old one, more half-minutes: {say(e, True)} of 100" if enough else "   under 20 old lines, no look at equal reliability")
    return dict(net=net, share=b, shaken=s, equal=e, old=U.all[0] - U.all[1], new=U.all[2] - U.all[3])


def marks(q): return [bool(q["net"][1] > 0), bool(q["share"][0] >= c.SHARE), bool(q["shaken"][0] <= c.FALSE), bool(q["equal"][1] > 0)]
def word(q): return "more, sure" if q["net"][1] > 0 and q["equal"][1] > 0 else "fewer, sure" if q["net"][2] < 0 else "not sure"


def best(F, keep):
    """Beside: only the line with the highest score of each half-minute."""
    L = [r for r in c.table(F / "islands-said.csv.gz") if r["recording"] in keep and not ship(r)]
    for f in ("old", "new"):
        B = {}
        for r in L:
            k = r["recording"], r["mid"]
            if r["finder"] == f and (k not in B or float(r["score"]) > float(B[k]["score"])): B[k] = r
        n = sum(map(c.sure, B.values())); print(f"   best line of each half-minute, {f}: {n} of {len(B)} confirmed = {100 * n / max(len(B), 1):.1f}")


def distance(F, keep):
    D = {k: (float(r["depth_m"]) - float(r["mic_m"])) for k, r in places_six.NEW.items()}
    for f in ("old", "new"):
        L = [r for r in c.table(F / "islands-said.csv.gz") if r["recording"] in keep and r["finder"] == f and c.sure(r) and not ship(r)]; d = np.array([1.53 * c.alone(float(r["ms"]), H) ** .48 for r in L for H in [D[r["recording"][2:].rsplit("_", 2)[0]]] if c.alone(float(r["ms"]), H) > 0])
        if len(d): print(f"   {f}: {len(d)} confirmed lines, {np.median(d):.1f} km in the middle, 80 of 100 between {np.quantile(d, .1):.1f} and {np.quantile(d, .9):.1f}; {100 * np.mean(d > 3):.0f} of 100 over 3 km, where our distance was never borne out")


def main(lst, folder):
    T = list(csv.DictReader(open(lst))); F = pathlib.Path(folder); name = lambda r: "p_" + r["deployment"] + "_20" + "_".join(r["file"].split("/")[-1].split(".")[0].split("_")[-2:]); G = {}; [G.setdefault((r["region"], r["kind"]), set()).add(name(r)) for r in T]; whales = set().union(*(v for k, v in G.items() if k[1] == "whales")); quiet = {name(r) for r in T} - whales; regions = sorted({k[0] for k in G}); V = {}
    print("1 FIND, all regions together (vote)"); q = find(F, whales); V["1 find"] = marks(q); best(F, whales)
    print(" quiet recordings"); find(F, quiet); print(" with the half-minutes of ships, no vote"); find(F, whales, aside=False); c.ALSO[0] = False; print(" a line with as much at twice the delay may be confirmed, too, no vote"); find(F, whales); c.ALSO[0] = True
    print(" each region by itself"); W = {}
    for g in regions: print(f" {g}"); W[g] = find(F, G[g, "whales"]); best(F, G[g, "whales"])
    print(" without one region"); [print(f"   without {g}: more {c.say(find(F, whales - G[g, 'whales'], loud=False)['net'], True)}") for g in regions]
    print("\n2 TAKE OUT as first counted, with the half-minutes of ships still in it. That is not what the plan says, the right count is in count_clean.txt"); V["2 take out"] = c.take_out(F, whales); X = {}
    for g in regions: print(f" {g}"); X[g] = c.take_out(F, G[g, "whales"])
    print("\n3 DISTANCE, no vote"); [(print(f" {g}"), distance(F, G[g, "whales"])) for g in regions]
    print("\n4 WAVES, the tail of the echo against the steepness of the waves, days of one recorder against each other (vote)"); V["4 waves"] = c.waves(F, whales)
    for g in regions: print(f" {g}"); c.waves(F, G[g, "whales"])
    print("\n5 THE TWO NUMBERS of the ground, no vote")
    for k in ("first", "new"):
        R = [r for r in c.table(F / f"ground-{k}.csv")]
        for g in regions: o = [r for r in R if r.get("file", r.get("recording", "")).removesuffix(".npz") in G[g, "whales"]]; print(f"   {g}, lines of {'version 1' if k == 'first' else 'the newest version'}: {len(o)} whales followed, {sum(not r['no'] for r in o)} can be used")
    print("\nVERDICTS"); print("1 find:", "yes" if all(V["1 find"]) else "no", dict(zip(("more", "half confirmed", "few when shaken", "more at equal reliability"), V["1 find"]))); print("2 take out, as first counted:", V["2 take out"]); print("4 waves:", V["4 waves"]); [print(f"   {g}: find {word(W[g])}, take out as first counted {X[g]}") for g in regions]


if __name__ == "__main__": main(*sys.argv[1:3])
