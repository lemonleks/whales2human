"""Pictures of the buzzes of way.py in the Gulf of Maine for two blind readers, with others among them, and what the readers say (plan-look.md)

look.py draw FOLDER OUT KEY.csv        FOLDER holds the outputs of hear.py. Writes the sheets into OUT and the key beside them
look.py draw FOLDER OUT KEY.csv towards-cases.csv        the same for the buzzes of plan-towards.md, at the recorders off the south-eastern USA
look.py say KEY.csv ONE.csv TWO.csv OUT.csv    joins the answers, writes OUT.csv (look.csv, look-south.csv), prints the counts
"""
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


def rows_of(cases):
    """The rows to be judged: those of the Gulf, or the buzzes of A in the cases of plan-towards.md, in the beam in which way.py found them"""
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
                            if name in found and name not in used:
                                used.add(name)
                                mine.append(t[i:j + 1])
                                item("found", t[i], found[name])
                        for a in at[loud >= 33]:  # moments of loud whales at which nothing is found
                            if rng.random() < .012 and not any(abs(a - t[i]) < 15 for i, _ in rows):
                                item("none", a)
                    else:
                        for i, j in rows:  # rows beside the whale that are not the same sound
                            if not any(np.mean(np.abs(t[i:j + 1, None] - x[None]).min(1) < .002) > .3 for x in mine):
                                item("aside", t[i])
    kinds = {k: [i for i in items if i[0] == k] for k in ("found", "aside", "none")}
    rng.shuffle(kinds["aside"])
    rng.shuffle(kinds["none"])
    some = kinds["found"] + kinds["aside"][:60] + kinds["none"][:40]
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
    print({k: len(x) for k, x in kinds.items()}, len(order), "pictures")


def say(key, one, two, target):
    rows = list(csv.DictReader(open(key)))
    a, b = ({int(r["number"]): r["label"].strip() for r in csv.DictReader(open(x))} for x in (one, two))
    for r in rows:
        r["one"], r["two"] = a[int(r["number"])], b[int(r["number"])]
        assert {r["one"], r["two"]} <= set("BPN"), r
    with open(target, "w", newline="") as f:
        o = csv.DictWriter(f, list(rows[0]))
        o.writeheader()
        o.writerows(rows)
    for kind, name in (("found", "found by way.py"), ("aside", "found in the beams aside"), ("none", "moments of loud whales at which nothing is found")):
        k = [r for r in rows if r["kind"] == kind]
        n = collections.Counter(r["one"] + r["two"] for r in k)
        print(f"{len(k)} {name}: certain for both {n['BB']}, for one of them {sum(v for q, v in n.items() if q.count('B') == 1)}, no buzz for both {n['NN']}. First reader {sum(r['one'] == 'B' for r in k)}, second {sum(r['two'] == 'B' for r in k)}")
    empty = [r["one"] + r["two"] == "BB" for r in rows if r["kind"] == "none"]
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
