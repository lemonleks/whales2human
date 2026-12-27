"""Draws the sounds for by-ear.html by lot, before anybody has listened: python3 draw.py CLIPS

CLIPS: the folder that listen.py clips has filled. Writes sets.csv, and candidates.csv with what was measured in each"""

import collections
import csv
import pathlib
import sys

import numpy as np
import soundfile
from listen import EXAMPLES, FS, NOISE, table

HERE = pathlib.Path(__file__).resolve().parent
SETS = 10
MANY = {"both": 12, "none": 8, "between": 6, "empty": 4}  # sounds of each kind in a set


def sounds(rows):
    """Rows that are one sound in several beams, together"""
    up = {r["buzz"]: r["buzz"] for r in rows}

    def root(x):
        while up[x] != x:
            x = up[x]
        return x
    for r in rows:
        for q in r["same_sound"].split():
            up[root(q)] = root(r["buzz"])
    out = collections.defaultdict(list)
    for r in rows:
        out[root(r["buzz"])].append(r)
    return list(out.values())


def before(path):
    """What a listener hears before the question begins, 5 to 2 s before the mark: loudness in dB over the noise, and the share of samples that are cut off. None if the sound is shorter than 12 s"""
    x, _ = soundfile.read(path)
    if len(x) != 12 * FS:
        return None
    y = x[: 3 * FS] / NOISE
    return 10 * np.log10(np.mean(y**2)), np.mean(np.abs(y) > 8.9)


if __name__ == "__main__":
    clips, rng = pathlib.Path(sys.argv[1]), np.random.default_rng(27)
    kinds = collections.defaultdict(list)
    shown = {r["recording"] for r in table(HERE.parent / "buzzes.csv") if r["buzz"] in EXAMPLES.values()}
    for rows in sounds(table(HERE.parent / "buzzes.csv")):
        said = {r["reader_one"] + r["reader_two"] for r in rows}
        kind = "both" if "BB" in said else "none" if said == {"NN"} else "between"
        rows = [r for r in rows if kind != "both" or r["both_say_buzz"] == "yes"]
        kinds[kind].append(dict(rows[rng.integers(len(rows))], kind=kind))
    kinds["empty"] = [dict(r, kind="empty", recorder=r["buzz"].split("_")[0]) for r in table(HERE / "empty.csv")]
    for kind, rows in kinds.items():
        for r in rows:
            r["before"] = before(clips / f"{r['buzz']}.flac")
        kinds[kind] = [r for r in rows if r["before"] and r["recording"] not in shown]
    with open(HERE / "candidates.csv", "w", newline="") as f:
        o = csv.writer(f, lineterminator="\n")
        o.writerow("kind buzz db_before cut_off_before".split())
        for kind in MANY:
            for r in sorted(kinds[kind], key=lambda r: r["buzz"]):
                o.writerow([kind, r["buzz"], f"{r['before'][0]:.2f}", f"{r['before'][1]:.4f}"])
    lot = {kind: [rows[i] for i in rng.permutation(len(rows))] for kind, rows in kinds.items()}
    out = []
    for s in range(1, SETS + 1):
        taken, chosen = set(), []

        def take(kind, best=None):
            """The next one by lot, or the one nearest to `best`, from a recording that this set does not have yet. A lot says whether it may have more or fewer clicks cut off, or all pairs would lean one way"""
            k = [r for r in lot[kind] if r["recording"] not in taken]
            if best:
                more = rng.choice((-1, 1))
                k = [r for r in k if r["recorder"] == best["recorder"] and more * (r["before"][1] - best["before"][1]) >= 0] or [r for r in k if r["recorder"] == best["recorder"]] or k
                k.sort(key=lambda r: abs(r["before"][0] - best["before"][0]) + 300 * abs(r["before"][1] - best["before"][1]))
            r = k[0]
            lot[kind].remove(r)
            taken.add(r["recording"])
            chosen.append(r)
            return r
        for i in range(MANY["both"]):
            r = take("both")
            r["pair"] = i + 1 if i < MANY["none"] else ""
        for r in chosen[: MANY["none"]]:
            take("none", r)["pair"] = r["pair"]
        for kind in ("between", "empty"):
            for _ in range(MANY[kind]):
                take(kind)["pair"] = ""
        out += [(s, n, chosen[i]) for n, i in enumerate(rng.permutation(len(chosen)), 1)]
    with open(HERE / "sets.csv", "w", newline="") as f:
        o = csv.writer(f, lineterminator="\n")
        o.writerow("set sound kind pair buzz second_in_recording late1_us late2_us late3_us late4_us recording".split())
        for s, n, r in out:
            o.writerow([s, n, r["kind"], r["pair"], r["buzz"], *(r[k] for k in ("second_in_recording", "late1_us", "late2_us", "late3_us", "late4_us", "recording"))])
    print({kind: len(rows) for kind, rows in kinds.items()}, "sounds to draw from")
    side = lambda a, b: np.mean([(x > y) + (x == y) / 2 for x in a for y in b])
    pairs = [[next(r for s, _, r in out if (s, r["kind"], r["pair"]) == (n, kind, p)) for kind in ("both", "none")] for n in range(1, SETS + 1) for p in range(1, MANY["none"] + 1)]
    print(len(pairs), "pairs, of one recorder", sum(a["recorder"] == b["recorder"] for a, b in pairs))
    for name, k, unit in (("loudness, dB", 0, 1), ("cut off, % of the samples", 1, 100)):
        d = unit * np.array([a["before"][k] - b["before"][k] for a, b in pairs])
        print(f"{name}, before the question: the buzz has more in {(d > 0).sum()} pairs, less in {(d < 0).sum()}, the difference is {np.median(abs(d)):.2f} in the middle and under {np.percentile(abs(d), 90):.2f} in nine of ten. "
              f"In all candidates a buzz for both has more than a none in {side([r['before'][k] for r in kinds['both']], [r['before'][k] for r in kinds['none']]):.0%} of cases")
