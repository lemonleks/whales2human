"""T02. Display displacement at a later annotated mark. Python 3.11+."""
from collections import Counter, defaultdict, namedtuple
import csv
from fractions import Fraction as F
from hashlib import sha256
from math import dist
from pathlib import Path
from statistics import mean
import sys

E = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(E))
from sparring_view import PAIRS, past, pace

Case = namedtuple("Case", "scene name j i h change prior base target take predictions")
NAMES = "energy zero full half base reverse own paceA paceB shift".split()


def number(s):
    try:
        return F(s)
    except (ValueError, ZeroDivisionError):
        return None


def read(root):
    marks, optical = defaultdict(list), defaultdict(list)
    for line in (E/"sparring-view.sha256").read_text().splitlines():
        digest, file = line.split()
        p = root/file
        if sha256(p.read_bytes()).hexdigest() != digest:
            raise ValueError(file)
        with p.open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        print(file, len(rows))
        for n, r in enumerate(rows, 2):
            s = int(r["session_id"])
            if "T_H0_clust" in r:
                optical[s, F(r["T_H0_clust"])].append(r)
            elif r["track"]:
                marks[s, r["scene_id"], F(r["track"])].append((F(r["T_H0"]), n))
    data = {}
    for scene, (s, ali, daren) in PAIRS.items():
        for name, track in (("Ali", ali), ("Daren", daren)):
            positions, energy = [], []
            for t, _ in sorted(marks[s, f"scene{scene}", track]):
                join = optical[s, t]
                xy = db = None
                if len(join) == 1:
                    r = join[0]
                    if (r["scene_id"] == f"scene{scene}" and r["track"]
                            and F(r["track"]) == track and r["final_ID"] == name
                            and abs(F(r["T_H0_loc"])-t) <= F(1, 1000)):
                        db = number(r["energy_dB"])
                        x, y = (number(r[f"ref_anat_{axis}_fov"]) for axis in "xy")
                        if (r["optical_subset"] == "1" and None not in (x, y)
                                and abs(x) <= 59 and abs(y) <= F(69, 2)):
                            xy = (x, y)
                positions.append((t, xy))
                energy.append(db)
            data[scene, name] = positions, energy
    return data


def change(series, j):
    a, b, c, d = series[j-3:j+1]
    if None not in (a, b, c, d):
        return float(min(1, max(-1, (c+d-a-b)/20)))


def distance(series, j, k):
    return dist(series[j][1], series[k][1])/float(2*(series[j][0]-series[k][0]))


def issue(a, ea, b, eb, j):
    t, x = b[j]
    if x is None:
        return "positionB"
    k = past(b, t)
    if k is None:
        return "pastB"
    i = past(a, t, 100, 600)
    if i is None:
        return "positionA"
    h = past(a, a[i][0])
    if h is None:
        return "pastA"
    qb, qa = pace(b, j), pace(a, i)
    if qb is None:
        return "paceB"
    if qa is None:
        return "paceA"
    u, v = change(ea, i), change(eb, j)
    if u is None or v is None:
        return "energy" + ("A" if u is None else "") + ("B" if v is None else "")
    prior = distance(b, j, k)
    base = (3*prior+distance(a, i, h))/8
    predictions = (base*(1+u/2), 0, prior, prior/2, base, base*(1-u/2),
                   base*(1+v/2), base*(1+2*float(qa)), base*(1+2*float(qb)))
    return i, u, prior, base, predictions


def collect(scene, name, data):
    a, ea = data[scene, "Daren" if name == "Ali" else "Ali"]
    b, eb = data[scene, name]
    lost, cases, last = Counter(), [], None
    issued = defaultdict(list)
    for j, (t, xy) in enumerate(b):
        p = issue(a, ea, b, eb, j)
        n = sum(s <= t for s, _ in a)
        assert p == issue(a[:n], ea[:n], b[:j+1], eb[:j+1], j)
        if isinstance(p, str):
            lost[p] += 1
            continue
        i, u, prior, base, predictions = p
        issued[u > 0].append(prior)
        targets = [(abs(1000*(s-t)-500), h) for h, (s, y) in enumerate(b)
                   if y is not None and 350 <= 1000*(s-t) <= 650]
        if not targets:
            lost["missing"] += 1
            continue
        h = min(targets)[1]
        take = last is None or t > last
        if take:
            last = b[h][0]
        cases.append(Case(scene, name, j+1, i+1, h+1, u, prior, base,
                          dist(xy, b[h][1]), take, predictions))
    assert len(b) == sum(lost.values())+len(cases)
    print(scene, name, "marks", len(b), "lost", dict(lost), "scored", len(cases))
    for sign, values in sorted(issued.items()):
        print("rise" if sign else "other", "issued", len(values), "scored",
              sum((r.change > 0) == sign for r in cases), "mean prior", fmt(mean(values)))
    return cases


def fmt(x):
    return "-" if x is None else f"{x:.6f}"


def errors(rows):
    if not rows:
        return [None]*len(NAMES)
    result = []
    for r in rows:
        # Across all nonzero shifts each other issue supplies one change.
        other = [abs(r.base*(1+s.change/2)-r.target) for s in rows
                 if s.name == r.name and s.j != r.j]
        result.append([abs(p-r.target) for p in r.predictions]+[mean(other) if other else None])
    return [None if None in col else mean(col) for col in zip(*result)]


def gain(r):
    return abs(r.base-r.target)-abs(r.predictions[0]-r.target)


def omissions(rows, key):
    ids = Counter((r.scene, r.name, getattr(r, key)) for r in rows)
    changes = []
    for scene, name, rank in ids:
        groups = [[gain(r) for r in rows if r.scene == s
                   and (r.scene, r.name, getattr(r, key)) != (scene, name, rank)] for s in (3, 8)]
        if not all(groups):
            print(key, "empty after omission", scene, name, rank)
            continue
        changes.append((mean(map(mean, groups)), scene, name, rank))
    if not changes:
        return False
    lo, *case = min(changes)
    print(key, "distinct", len(ids), "max uses", max(ids.values()),
          "gain range", fmt(lo), fmt(max(changes)[0]), "minimum at", *case)
    return lo > 0 and len(changes) == len(ids)


def slope(rows):
    return mean((r.base*r.change if r.base > r.target else
                 -r.base*r.change if r.base < r.target else abs(r.base*r.change))
                for r in rows)


def weights(rows):
    # Each absolute residual is convex and piecewise linear.
    knots = {0., 1.}
    for r in rows:
        if r.base*r.change:
            w = (r.target-r.base)/(r.base*r.change)
            if 0 < w < 1:
                knots.add(w)
    best = min((mean(abs(r.base*(1+w*r.change)-r.target) for r in rows), w)
               for w in knots)
    print("right slope", fmt(slope(rows)), "knots", len(knots),
          "minimum error and weight", *map(fmt, best))
    if len(knots) == 2:
        print("nearest absolute residual", fmt(min(abs(r.base*(1+w*r.change)-r.target)
                                                  for r in rows for w in knots)))
    ids = Counter((r.name, r.i) for r in rows)
    print("A endpoints", len(ids), "max uses", max(ids.values()))
    if len(ids) > 1:
        vals = [slope([r for r in rows if (r.name, r.i) != key]) for key in ids]
        print("slope omissions", fmt(min(vals)), fmt(max(vals)))


def report_details(primary):
    print("scene B j A-rank target-rank spaced gain-vs-base")
    for r in primary:
        print(r.scene, r.name, r.j, r.i, r.h, int(r.take), fmt(gain(r)))
    spaced = [r for r in primary if r.take]
    groups = [[r for r in spaced if r.scene == scene] for scene in (3, 8)]
    if not all(groups):
        print("spaced equal scenes and omissions unavailable: empty scene")
        return
    scores = [errors(group) for group in groups]
    print("spaced equal scenes", *[
        "-" if None in col else fmt(mean(col)) for col in zip(*scores)])
    for key in ("i", "h"):
        print("spaced omissions", key)
        omissions(spaced, key)


def main(data, details=False):
    print("MAE", *NAMES)
    primary, scores = [], []
    for scene in PAIRS:
        rows = []
        for name in ("Ali", "Daren"):
            part = collect(scene, name, data)
            rows.extend(part)
            print(name, "MAE", *map(fmt, errors(part)))
        for label, subset in (("all", rows), ("spaced", [r for r in rows if r.take])):
            print(scene, label, len(subset), *map(fmt, errors(subset)))
            if scene in (3, 8) and subset:
                weights(subset)
        if scene in (3, 8):
            primary.extend(rows)
            scores.append((len(rows), errors(rows)))
            if rows:
                for r in (min(rows, key=gain), max(rows, key=gain)):
                    print("B j A-rank target-rank change base predicted actual gain",
                          r.name, r.j, r.i, r.h, *map(fmt, (r.change, r.base,
                          r.predictions[0], r.target, gain(r))))
    if details:
        report_details(primary)
    if any(None in e for n, e in scores):
        return "inconclusive"
    print("equal scenes", *[fmt(mean(col)) for col in zip(*(e for n, e in scores))])
    stable = [omissions(primary, key) for key in ("i", "h")]
    if any(n < 10 for n, e in scores):
        return "inconclusive"
    return "held here" if all(stable) and all(e[0] < min(e[1:]) for _, e in scores) else "retire"


if __name__ == "__main__":
    print("primary", main(read(Path(sys.argv[1])), details="--details" in sys.argv[2:]))
