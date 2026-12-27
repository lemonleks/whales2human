"""../closing-in/look.py with one thing added: among the pictures are 40 moments of whales as faint as these (12 to 25 dB) at which the rule finds nothing

    python3 look.py draw FOLDER OUT KEY.csv rest          FOLDER: the beams of these recordings, and those of ../closing-in for what was read before and for the 40 loud empty moments
    python3 look.py say KEY.csv ONE.csv TWO.csv OUT.csv"""
import collections
import csv
import pathlib
import sys

import numpy as np

import way

HERE = pathlib.Path(__file__).parent
PLACES = {"Entrance": ("2022", "2023", "2024"), "85 km inside": ("AEON2-507", "AEON2ECS-507", "AE22023-705"), "Jordan Basin": ("AEON4-504", "AEON4JOB-929")}
GULF = ("AEON4-504", "AEON4JOB-929", "AEON2-507", "AEON2ECS-507", "AE22023-705", "2022", "2023", "2024")
PER = 12


def near(k, names):
    """The same row in `names`: the files round the second differently"""
    return next((q for d in (0, -.1, .1) if (q := (*k[:3], round(k[3] + d, 1))) in names), None)


def rows_of(cases):
    """The rows to be judged: those of the Gulf, or the buzzes of A in the cases of plan-towards.md, in the beam in which way.py found them"""
    if cases == "rest":
        read = {(r["recorder"], r["recording"], r["bearing"], round(float(r["second"]), 1)): r["one"] + r["two"] for f in ("look.csv", "look-south.csv") for r in csv.DictReader(open(HERE / f)) if r["kind"] == "found"}
        every = [(r["recorder"], r["recording"], r["bearing"], round(float(f"{float(r['second']):.5g}"), 1)) for r in csv.DictReader(open(HERE / "buzz-sides.csv"))]
        known = {k: read[near(k, read)] for k in every if near(k, read)}
        rng = np.random.default_rng(8)
        again = {}
        for word, ok in (("again, both said B", lambda x: x == "BB"), ("again, neither said B", lambda x: "B" not in x)):
            these = sorted(k for k, x in known.items() if ok(x))
            again |= {these[i]: word for i in rng.permutation(len(these))[:30]}
        return {k: "" for k in every if k not in known} | again
    if not cases:
        return {(r["recorder"], r["recording"], r["bearing"], round(float(r["second"]), 1)): r["here"] for r in csv.DictReader(open(HERE / "ways.csv")) if r["recorder"] in GULF}
    want = {(r["recorder"], r["recording"], r["a"], r["second"]) for r in csv.DictReader(open(cases))}
    return {(r["recorder"], r["recording"], r["bearing"], round(float(f"{float(r['second']):.5g}"), 1)): "" for r in csv.DictReader(open(HERE / "buzz-sides.csv")) if (r["recorder"], r["recording"], r["owner"], f"{float(r['second']):.1f}") in want}


def draw(folder, out, key, cases=""):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    sys.path.insert(1, str(HERE.parent / "pace-and-size"))
    from rows import listen, tables
    folder, out = pathlib.Path(folder), pathlib.Path(out)
    rng = np.random.default_rng(7)
    found = rows_of(cases)
    items, used = [], set()
    for rec in sorted({k[0] for k in found}) if cases else GULF:
        for path in sorted((folder / rec).glob("*.npz")):
            stamp = path.name.split(".")[1]
            with np.load(path) as z:
                up, mine = listen.array(rec, stamp)["up"], []
                for k, (whale, side, first, last) in enumerate(z["aims"]):
                    usual = z["clicks"][z["clicks"][:, 0] == whale, 1]
                    t, v, _ = way.beam(z, k, usual)
                    where = z["where"][z["where"][:, 0] == whale]
                    bearing = f"{tables.compass(np.unwrap(listen.lander.azel(where[:, 2:], up)[0], period=360).mean()):.1f}"
                    rows = way.buzzes(t)

                    def item(kind, a, here=""):
                        near = (t > a - 12) & (t < a + 10)
                        items.append((kind, rec, stamp, bearing, a, t[near] - a, v[near], here))
                    if side == 0:
                        at, loud = way.loudness(z, k, usual, first, last)
                        for i, j in rows:
                            name = (rec, stamp, bearing, round(float(f"{t[i]:.5g}"), 1))
                            if cases == "rest":
                                name = near(name, found.keys() - used)
                            if name in found and name not in used:
                                used.add(name)
                                mine.append(t[i:j + 1])
                                item("again" if found[name].startswith("again") else "found", t[i], found[name])
                        for a in at[loud >= 33]:  # moments of loud whales at which nothing is found
                            if rng.random() < .012 and not any(abs(a - t[i]) < 15 for i, _ in rows):
                                item("none", a)
                        for a in at[(loud >= 12) & (loud < 25)]:
                            if rng.random() < .012 and not any(abs(a - t[i]) < 15 for i, _ in rows):
                                item("faint", a)
                    else:
                        for i, j in rows:  # rows beside the whale that are not the same sound
                            if not any(np.mean(np.abs(t[i:j + 1, None] - x[None]).min(1) < .002) > .3 for x in mine):
                                item("aside", t[i])
    kinds = {k: [i for i in items if i[0] == k] for k in ("found", "again", "aside", "none", "faint")}
    rng.shuffle(kinds["aside"])
    rng.shuffle(kinds["none"])
    rng.shuffle(kinds["faint"])
    some = kinds["found"] + kinds["again"] + kinds["aside"][:60] + kinds["none"][:40] + kinds["faint"][:40]
    order = rng.permutation(len(some))
    with open(key, "w", newline="") as f:
        o = csv.writer(f)
        o.writerow("number kind recorder recording bearing second here".split())
        for n, k in enumerate(order):
            o.writerow([n + 1, *some[k][:4], f"{some[k][4]:.2f}", some[k][7]])
    for s in range(0, len(order), PER):
        f, ax = plt.subplots(6, 4, figsize=(20, 18), layout="constrained", gridspec_kw={"height_ratios": [3, 2] * 3})
        for a in ax.flat:
            a.set_visible(False)
        for q, k in enumerate(order[s:s + PER]):
            *_, t, v, _ = some[k]
            a, b = ax[q // 4 * 2, q % 4], ax[q // 4 * 2 + 1, q % 4]
            a.set_visible(True)
            b.set_visible(True)
            a.scatter(t, v, s=7, c="#1f5f99")
            a.set(xlim=(-12, 10), ylim=(5, 60), ylabel="dB")
            a.set_title(f"No. {s + q + 1}", fontsize=13, loc="left")
            a.axvline(0, ymax=.04, color="red", lw=2)
            b.scatter(t[1:], np.diff(t), s=6, c="#444444")
            b.set_yscale("log")
            b.set(xlim=(-12, 10), ylim=(.007, 3), ylabel="gap, s")
            b.axvline(0, ymax=.06, color="red", lw=2)
            b.set_yticks([.01, .03, .1, .3, 1], ["0.01", "0.03", "0.1", "0.3", "1"])
            b.minorticks_off()
            b.grid(alpha=.3)
        plt.savefig(out / f"sheet-{s // PER + 1:02d}.png", dpi=55)
        plt.close(f)
    print({k: len(x) for k, x in kinds.items()}, len(order), "pictures,", len(found.keys() - used), "rows not drawn", *sorted(found.keys() - used)[:5])


def say(key, one, two, target):
    rows = list(csv.DictReader(open(key)))
    a, b = ([(int(r["number"]), r["label"].strip()) for r in csv.DictReader(open(x))] for x in (one, two))
    for x in (a, b):
        assert sorted(n for n, _ in x) == list(range(1, len(rows) + 1)), "every picture once"
    a, b = dict(a), dict(b)
    for r in rows:
        r["one"], r["two"] = a[int(r["number"])], b[int(r["number"])]
        assert {r["one"], r["two"]} <= set("BPN"), r
    with open(target, "w", newline="") as f:
        o = csv.DictWriter(f, list(rows[0]))
        o.writeheader()
        o.writerows(rows)
    for kind, name in (("found", "found by way.py"), ("aside", "found in the beams aside"), ("none", "moments of loud whales at which nothing is found"), ("faint", "moments of faint whales at which nothing is found")):
        k = [r for r in rows if r["kind"] == kind]
        n = collections.Counter(r["one"] + r["two"] for r in k)
        print(f"{len(k)} {name}: certain for both {n['BB']}, for one of them {sum(v for q, v in n.items() if q.count('B') == 1)}, no buzz for both {n['NN']}. First reader {sum(r['one'] == 'B' for r in k)}, second {sum(r['two'] == 'B' for r in k)}")
    before = {w: [r["one"] + r["two"] == "BB" for r in rows if r["here"] == w] for w in ("again, both said B", "again, neither said B")}
    if any(before.values()):
        assert [sum(r["kind"] == k for r in rows) for k in ("again", "aside", "none", "faint")] == [60, 60, 40, 40] and all(len(k) == 30 for k in before.values()), "a control is missing"
        for a, b in [(1 + len(rows) * q // 8, len(rows) * (q + 1) // 8) for q in range(8)]:  # does a reader change on the way?
            k = [r for r in rows if r["kind"] == "found" and a <= int(r["number"]) <= b]
            print(f"   pictures {a} to {b}: of {len(k)} new ones the first reader calls {sum(r['one'] == 'B' for r in k)} a buzz, the second {sum(r['two'] == 'B' for r in k)}, both {sum(r['one'] + r['two'] == 'BB' for r in k)}")
    for w, k in before.items():
        if k:
            print(f"{len(k)} {w}: certain for both this time {sum(k)}")
    empty = max(([r["one"] + r["two"] == "BB" for r in rows if r["kind"] == kind] for kind in ("none", "faint")), key=np.mean)
    if all(before.values()) and (np.mean(before["again, both said B"]) < .8 or np.mean(before["again, neither said B"]) > .1):
        return print("The readers do not repeat what was read before: their answers go into the table, none counts as a buzz for both")
    if np.mean(empty) > .05:
        return print("The readers cannot tell: no list")
    same = np.mean([r["one"] == r["two"] for r in rows])
    print(f"The two agree on {same:.0%} of all pictures")
    sure = [r for r in rows if r["kind"] == "found" and r["one"] + r["two"] == "BB"]
    print(f"Certain: {len(sure)}, on {len({(r['recorder'], r['recording'][:8]) for r in sure})} days at {len({r['recorder'] for r in sure})} recorders. Whose they are: buzz-sides.csv")
    south = {r["recorder"]: (r["recorder"],) for r in rows if r["recorder"] not in GULF}
    for name, recs in sorted(south.items()) if south else PLACES.items():
        k = [r for r in sure if r["recorder"] in recs]
        print(f"   {name}: {len(k)} of {sum(r['kind'] == 'found' and r['recorder'] in recs for r in rows)} on {len({(r['recorder'], r['recording'][:8]) for r in k})} days")


if __name__ == "__main__":
    {"draw": draw, "say": say}[sys.argv[1]](*sys.argv[2:])
