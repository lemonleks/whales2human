"""Draws what the listening model hears: every row of ../buzzes.csv, and for each sound that both readers call a buzz an empty moment on the same track in the same recording. plan.md

    python3 moments.py CLOSING-IN TRIED.txt FOLDER... > moments.csv

CLOSING-IN: experiments/closing-in of the branch research/closing-in of github.com/lemonleks/whales2human. TRIED.txt: the rows that were heard in the pilot. FOLDER: what its hear.py keeps of each recording. Needs numpy"""

import collections
import csv
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
LONG = 12  # s of each sound
EARLY, LATE = 2, 9  # s in it between which the row begins, by lot: the model is not told, and the readers did not know that it would be asked
AWAY = 3  # s between an empty sound and any row of any beam


def main(programs, tried, *folders):
    sys.path.insert(0, programs)
    import buzzes

    def track(rec, stamp, bearing):
        """The folder that has the beam of this row, the clicks of its recording, and those of the whale that is followed in this beam"""
        cal = buzzes.buzz_sides.listen.array(rec, stamp)
        for folder in folders:
            for path in (pathlib.Path(folder) / rec).glob(f"*.{stamp}.npz"):
                with np.load(path) as z:
                    clicks, where = z["clicks"], z["where"]
                for whale in np.unique(where[:, 0]):
                    if buzzes.buzz_sides.bearing({"where": where}, whale, cal) == bearing:
                        return folder, clicks[:, 1], clicks[clicks[:, 0] == whale, 1]
        raise SystemExit(f"no track for {rec} {stamp} {bearing}")

    rng = np.random.default_rng(20261227)
    tried = set(pathlib.Path(tried).read_text().split())
    with open(HERE.parent / "buzzes.csv") as f:
        rows = list(csv.DictReader(f))
    busy = collections.defaultdict(list)
    for r in rows:
        at = float(r["second_in_recording"])
        busy[r["recording"]].append((at, at + float(r["lasts_s"] or 0)))
    out, seen, without = [], set(), 0
    for r in (rows[i] for i in rng.permutation(len(rows))):
        rec, stamp, _, bearing = r["buzz"].split("_")
        bearing, at, lasts = f"{float(bearing):.1f}", float(r["second_in_recording"]), float(r["lasts_s"] or 0)
        folder, all_, t = track(rec, stamp, bearing)
        end = max(all_.max(), at + lasts)  # the recording is at least so long
        start = min(max(at - rng.uniform(EARLY, LATE), 0), end - LONG)
        row = dict(kind="row", buzz=r["buzz"], pilot="yes" if r["buzz"] in tried else "", recording=r["recording"], starts_s=round(start, 2), mark_s=round(at - round(start, 2), 2), lasts_s=lasts)
        out.append(row | {f"late{k}_us": r[f"late{k}_us"] for k in range(1, 5)})
        first = min([r["buzz"], *r["same_sound"].split()])
        if r["both_say_buzz"] != "yes" or first in seen:
            continue
        seen.add(first)
        free = [s for s in np.arange(np.ceil(t[0]), t[-1] - LONG, 0.5)
                if np.sum(np.abs(t - s - LONG / 2) < 5) >= 4 and all(s + LONG + AWAY < a or s - AWAY > b for a, b in busy[r["recording"]])]
        if not free:
            without += 1
            continue
        s = float(free[rng.integers(len(free))])
        busy[r["recording"]].append((s, s + LONG))  # the next empty sound lies elsewhere
        aim = dict(bearing=bearing, second=s + LONG / 2, lasts=0)
        buzzes.delays(folder, rec, stamp, [aim])
        out.append(row | dict(kind="empty", starts_s=s) | {f"late{k}_us": round(float(v)) for k, v in enumerate(aim["late"], 1)})
    out = [out[i] for i in rng.permutation(len(out))]
    # One row stands for each sound in the count, whatever the model will say: the one with the empty moment, else one that both call a buzz, else the first. If a beam of it was in the pilot, no other
    same, twins, both, sounds = {r["buzz"]: r["same_sound"].split() for r in rows}, {r["buzz"] for r in out if r["kind"] == "empty"}, {r["buzz"] for r in rows if r["both_say_buzz"] == "yes"}, collections.defaultdict(list)
    for r in out:
        if r["kind"] == "row":
            beams, new = set(), {r["buzz"]}
            while new:
                beams |= new
                new = {q for b in new for q in same[b]} - beams
            sounds[min(beams)].append(r)
    stands = {min(k, key=lambda r: (r["pilot"] != "yes", r["buzz"] not in twins, r["buzz"] not in both))["buzz"] for k in sounds.values()}
    for r in out:
        r["stands"] = "yes" if r["buzz"] in stands else ""
    o = csv.DictWriter(sys.stdout, ["moment", *out[0]], lineterminator="\n")
    o.writeheader()
    for n, r in enumerate(out, 1):
        o.writerow({"moment": n} | r)
    print(collections.Counter((r["kind"], r["pilot"]) for r in out), f"{len(seen)} sounds that both call a buzz, {without} have no empty moment on their track", file=sys.stderr)


if __name__ == "__main__":
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
