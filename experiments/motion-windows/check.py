"""Independent decimal replay. Enumerate every compatible subset by start time."""
import csv
import sys
from collections import defaultdict, namedtuple
from decimal import Decimal as D
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import mean

Mark = namedtuple("Mark", "time point db")
Case = namedtuple("Case", "start time target ali c e")
EPS = D("1e-10")


def inputs(root):
    acoustic, optical = defaultdict(list), defaultdict(list)
    pins = Path(__file__).resolve().parents[1] / "sparring-view.sha256"
    for entry in pins.read_text().splitlines():
        digest, path = entry.split()
        source = root / path
        if sha256(source.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Wrong input: {path}")
        with source.open(encoding="utf-8-sig", newline="") as stream:
            for r in csv.DictReader(stream):
                session = int(r["session_id"])
                if "T_H0_clust" in r:
                    optical[session, 1000 * D(r["T_H0_clust"])].append(r)
                elif r["track"]:
                    key = session, r["scene_id"], D(r["track"])
                    acoustic[key].append(1000 * D(r["T_H0"]))
    return acoustic, optical


def track(tables, session, scene, index, name):
    acoustic, optical = tables
    for t in sorted(acoustic[session, scene, index]):  # stable, milliseconds
        point = db = None
        matches = optical[session, t]
        if len(matches) == 1:
            r = matches[0]
            if (r["scene_id"] == scene and r["final_ID"] == name and r["track"]
                    and D(r["track"]) == index and abs(1000 * D(r["T_H0_loc"]) - t) <= 1):
                value = D(r["energy_dB"] or "NaN")
                db = value if value.is_finite() else None
                if r["optical_subset"] == "1":
                    x, y = (D(r[f"ref_anat_{a}_fov"] or "NaN") for a in "xy")
                    if x.is_finite() and y.is_finite() and abs(x) <= 59 and abs(y) <= D("34.5"):
                        point = x, y
        yield Mark(t, point, db)


def distance(a, b):
    return sum((x - y)**2 for x, y in zip(a.point, b.point)).sqrt()


def history(marks, end):
    past = [m for m in marks if m.point and 250 <= marks[end].time - m.time <= 750]
    last = marks[end-6:end+1]
    if not past or end < 6 or any(m.db is None for m in last[-4:]):
        return
    if any(not 50 <= y.time - x.time <= 600 for x, y in zip(last, last[1:])):
        return
    p = past[-1]
    d = distance(last[-1], p) * 500 / (last[-1].time - p.time)
    w, x, y, z = [m.db for m in last[-4:]]
    return min(last[0].time, p.time), d, max(-1, min(1, (z + y - x - w) / 20))


def rebuild(a, b, ali):
    for j, now in enumerate(b):
        t = now.time
        indices = [i for i, m in enumerate(a) if m.point and 100 <= t - m.time <= 600]
        if not now.point or not indices:
            continue
        left, right = history(a, indices[-1]), history(b, j)
        if not left or not right:
            continue
        candidates = [m for m in b if m.point and 350 <= m.time - t <= 650]
        if candidates:
            target = min(candidates, key=lambda m: abs(m.time - t - 500))
            y = distance(now, target)
            c = (left[1] + 3 * right[1]) / 8
            yield Case(min(left[0], right[0]), t, target.time, ali,
                       abs(c - y), abs(c * (1 + D(left[2]) / 2) - y))


def preflight(tables, session, scene, expected):
    ali, daren = [list(track(tables, session, f"scene{scene}", scene + i, name))
                  for i, name in enumerate(("Ali", "Daren"))]
    all_rows, spaced = [], []
    for recipient in (True, False):
        end = None
        a, b = (daren, ali) if recipient else (ali, daren)
        for row in rebuild(a, b, recipient):
            all_rows.append(row)
            if end is None or row.time > end:
                spaced.append(row)
                end = row.target
    for rows, reference in zip((all_rows, spaced), expected):
        observed = len(rows), f"{mean(r.c for r in rows):.6f}", f"{mean(r.e for r in rows):.6f}"
        if observed != reference:
            raise ValueError(f"Scene {scene} preflight failed: {observed} vs {reference}")
    return sorted(all_rows, key=lambda r: r.start)


def largest(rows, use_target=False):
    # Grow each compatible subset once in start order. No scores enter selection.
    sets = [()]
    for r in rows:
        sets += [s + (r,) for s in sets if not s or
                 (s[-1].target if use_target else s[-1].time + 650) < r.start]
    k = max(map(len, sets))
    return [s for s in sets if len(s) == k]


def gain(group):
    return mean(r.c - r.e for r in group)


def report(label, gains):
    wins = sum(g > EPS for g in gains)
    losses = sum(g < -EPS for g in gains)
    print(label, len(gains), f"{min(gains):+.9f}", f"{max(gains):+.9f}",
          wins, len(gains) - wins - losses, losses)


def main(root):
    tables = inputs(root)
    s3 = preflight(tables, 81356, 3, [(26, "3.220360", "3.258076"), (8, "4.354760", "4.290441")])
    s8 = preflight(tables, 85452, 8, [(3, "2.987137", "2.535232"), (1, "5.088805", "4.706536")])
    print("Preflight passed. C minus E: sets, min, max, wins, ties, losses")
    for short in (False, True):
        print("End:", "selected target" if short else "650 ms")
        by_scene = []
        for scene, rows in [(3, s3), (8, s8)]:
            groups = largest(rows, short)
            gains = [gain(s) for s in groups]
            by_scene.append(gains)
            report(f"Scene {scene} size {len(groups[0])}", gains)
            strata = defaultdict(list)
            for s, g in zip(groups, gains):
                strata[sum(r.ali for r in s)].append(g)
            for n, values in sorted(strata.items()):
                report(f"  Ali {n}", values)
        report("Equal scenes", [(a + b) / 2 for a, b in product(*by_scene)])
        if not short:  # Post hoc check of weighting, using the verified sizes.
            report("Equal windows", [(3*a + b) / 4 for a, b in product(*by_scene)])
    omissions = [largest(s3[:i] + s3[i+1:]) for i in range(len(s3))]
    print("Drop one: sizes", sorted({len(groups[0]) for groups in omissions}))
    report("Minima", [min(map(gain, groups)) for groups in omissions])
    report("Maxima", [max(map(gain, groups)) for groups in omissions])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
