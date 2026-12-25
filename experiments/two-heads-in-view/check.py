"""Masked, within-scene competition on the Berkenbaum et al. S130 tables."""
import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
from statistics import mean, median
from typing import NamedTuple

VALIDATED = {
    "081356": "e51427a084b2c0930e39b2c320b3764e4335f4576076e2fa39f53de5222ff879",
    "085315": "111eb73dad8d9c91accb8c9dfeacf7abd08c8525685d74dfe9e245a22d47d4e0",
    "085452": "172a78b81424c36d5fe80a64fce8cf5d62e20fcbfe656530a05462d8b9d62f9f",
}
OPTICAL = "d7c86ff2832a5c3777c3b135004bed99ab81ace0bc2335252e6291b98d7edf9d"
NAMES = ("Ali", "Daren")
TRACKS = {("081356", "scene3"): (3, 4), ("081356", "scene4"): (6, 5),
          ("085452", "scene8"): (8, 9), ("085452", "scene9"): (11, 10)}


class Mark(NamedTuple):
    name: str
    time: D
    sound: tuple
    head: tuple


def read(path, expected):
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError("Unexpected input: " + path.name)
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load(root):
    optical = defaultdict(list)
    for r in read(root/"ground_truth_optical/localization_optical_dataset.csv", OPTICAL):
        if r["T_H0_clust"]:
            optical[r["session_id"], D(r["T_H0_clust"])].append(r)
    marks = {scene: [] for _, scene in TRACKS}
    flow = defaultdict(Counter)
    for session, digest in VALIDATED.items():
        table = read(root/"ground_truth_acoustic"/f"20230504_{session}_validated_clicks.csv", digest)
        print(session, "validated", len(table))
        if session == "085315":
            print("unresolved session excluded", len(table))
            continue
        times = [D(r["T_H0"]) for r in table]
        for i, r in enumerate(table):
            scene = r["scene_id"]
            if (session, scene) not in TRACKS:
                flow["other"]["outside"] += 1
                continue
            tracks = TRACKS[session, scene]
            track = D(r["track"]) if r["track"] else None
            c = flow[scene]
            t = times[i]
            if D(r["is_focal"]) != 1 or track not in tracks:
                c["not focal pair"] += 1
                continue
            name = NAMES[tracks.index(track)]
            links = optical[session, t]
            if len(links) != 1:
                c["no unique link"] += 1
                continue
            o = links[0]
            if (o["scene_id"] != scene or not o["track"] or D(o["track"]) != track
                    or o["final_ID"] != name or D(o["optical_subset"]) != 1):
                c["label or subset"] += 1
                continue
            if abs(D(o["T_H0_loc"]) - t) > D(".001"):
                c["clock"] += 1
                continue
            if any(i != j and abs(u-t) <= D(".003") for j, u in enumerate(times)):
                c["close mark"] += 1
                continue
            xy = [D(o[f"{kind}_{axis}_fov"] or "NaN")
                  for kind in ("acoustic", "ref_anat") for axis in ("x", "y")]
            if not all(x.is_finite() for x in xy):
                c["no coordinates"] += 1
                continue
            c["eligible"] += 1
            marks[scene].append(Mark(name, t, tuple(xy[:2]), tuple(xy[2:])))
    for scene, c in sorted(flow.items()):
        print(scene, "first exclusion or eligible", dict(c))
    print("two resolved sessions", dict(sum(flow.values(), Counter())))
    return marks


def d2(a, b):
    return sum((x-y)**2 for x, y in zip(a, b))


def credit(own, rival):
    return 1 if own < rival else .5 if own == rival else 0


def score(marks, age):
    rows = {}
    for scene, group in marks.items():
        for name in NAMES:
            rows[scene, name] = Counter()
        for q in group:
            c = rows[scene, q.name]
            c["eligible"] += 1
            names = (q.name, NAMES[1-NAMES.index(q.name)])
            history = [[p for p in group if p.name == n and p is not q] for n in names]
            ref = [max((p for p in pool if D(".05") <= q.time-p.time <= age),
                       key=lambda p: p.time, default=None) for pool in history]
            if None in ref:
                key = "both" if ref == [None, None] else "own" if ref[0] is None else "rival"
                c["missing " + key] += 1
                continue
            c["n"] += 1
            dist = [d2(q.sound, p.head) for p in ref]
            c["near"] += credit(*dist)
            c["recent"] += credit(*(q.time-p.time for p in ref))
            # Current optical coordinates are unavailable to both predictors.
            # Only the fixed-side diagnostic uses future reference positions.
            if all(history):
                centers = [tuple(median(p.head[k] for p in pool) for k in (0, 1))
                           for pool in history]
                c["side n"] += 1
                c["side"] += credit(*(d2(q.sound, center) for center in centers))
            own, other = [x <= 100 for x in dist]
            c["masked"] += int(other)
            if own != other:
                c["correct" if own else "wrong"] += 1
    return rows


def report(marks, age):
    rows = score(marks, age)
    print("max age", age, "s")
    cols = ("eligible", "missing own", "missing rival", "missing both", "n", "near",
            "recent", "side n", "side", "issued", "correct", "wrong", "masked")
    print("group | " + " | ".join(cols))

    def show(label, c):
        c["issued"] = c["correct"] + c["wrong"]
        print(label, "|", " | ".join(str(c[key]) for key in cols))

    by_scene = {}
    for scene in marks:
        a, b = (rows[scene, name] for name in NAMES)
        for name in NAMES:
            show(scene + " " + name, rows[scene, name])
        show(scene, a+b)
        if min(a["n"], b["n"]):
            by_scene[scene] = [mean(c[key]/c[den] for c in (a,b))
                               for key, den in (("near","n"), ("recent","n"), ("side","side n"))]
    show("pooled", sum(rows.values(), Counter()))
    supported = [s for s in marks if min(rows[s,n]["n"] for n in NAMES) >= 5]
    print("at least five each", supported)
    print("macro: near recent side near-minus-recent")
    for omit in [None, *marks]:
        keep = [v for s,v in by_scene.items() if s != omit]
        if keep:
            x,y,z = map(mean, zip(*keep))
            print("omit", omit, *(f"{p:.6f}" for p in (x,y,z,x-y)))
        else:
            print("omit", omit, "empty")


if __name__ == "__main__":
    observations = load(Path(sys.argv[1])/"01_data")
    for maximum in ("1.00", ".50", "2.00"):
        report(observations, D(maximum))
