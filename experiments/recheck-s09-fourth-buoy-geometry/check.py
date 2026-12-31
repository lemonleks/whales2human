"""Independent recount from pinned inputs and the scorer's private fit ledger."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
import runpy
from statistics import mean
from time import perf_counter

ENTRY = Path(__file__).with_name("score.py")
API = runpy.run_path(str(ENTRY))
SPEED = 1474.5
FS = 100000
SLACK = 1e-10


def point(arrays, name, seconds):
    if seconds < 0 or seconds > 239:
        raise ValueError("No receiver coverage")
    i = math.floor(seconds)
    if seconds == i:
        return tuple(float(x) for x in arrays[name][i])
    w = seconds - i
    return tuple(float(x)*(1-w) + float(y)*w for x, y in zip(arrays[name][i], arrays[name][i+1]))


def allowed(times, a, b, nav):
    ta, tb = times[a] / FS, times[b] / FS
    return abs(ta - tb) <= math.dist(point(nav, a, ta), point(nav, b, tb)) / SPEED + .008 + SLACK


def independent_selection(pose, ref, pub_partner):
    expect = {}
    for day, nav in pose.items():
        members = defaultdict(set)
        for c, track in ref[day]:
            members[c].add(track)
        grouped = defaultdict(list)
        for c, labels in sorted(members.items()):
            if len(labels) == 1:
                grouped[next(iter(labels))].append(c)
        for start in range(0, 240, 30):
            per_buoy = {}
            for name in "AC":
                pool = [p for p in pub_partner.get((day, name), ()) if start*FS <= p < (start+16)*FS]
                owner = Counter()
                each = {}
                for track, samples in grouped.items():
                    links = {}
                    for s in samples:
                        if (start+2)*FS <= s < (start+14)*FS:
                            links[s] = [p for p in pool if abs(s-p) <= 2*FS
                                        and allowed({"B": s, name: p}, "B", name, nav)]
                    offsets = sorted({p-s for s, ps in links.items() for p in ps})
                    if not offsets:
                        continue
                    size, neg_left = max((sum(any(left <= p-s <= left+400 for p in ps)
                                               for s, ps in links.items()), -left) for left in offsets)
                    if size < 8:
                        continue
                    lag = 200 - neg_left
                    for s, ps in links.items():
                        eligible = [p for p in ps if abs(p-s-lag) <= 800]
                        if len(eligible) == 1:
                            each[track, s] = eligible[0]
                            owner[eligible[0]] += 1
                per_buoy[name] = {k: p for k, p in each.items() if owner[p] == 1}
            for track, samples in grouped.items():
                key = day, track
                if key in expect:
                    continue
                query = [s for s in samples if (start+16)*FS <= s < (start+26)*FS]
                if len(query) < 3:
                    continue
                triples = []
                for s in samples:
                    a, c = (per_buoy[name].get((track, s)) for name in "AC")
                    if a is not None and c is not None and allowed({"A": a, "C": c}, "A", "C", nav):
                        triples.append([a, s, c])
                if len(triples) >= 8 and triples[-1][1] - triples[0][1] >= 5*FS:
                    expect[key] = (start, triples, query)
    return expect


def lag(model, coef, receiver, anchor, speed):
    if model == "finite":
        return (math.dist(coef, receiver) - math.dist(coef, anchor)) / speed
    return sum((p - q) * -u for p, q, u in zip(receiver, anchor, coef)) / speed


def bisect_arrival(nav, model, coef, b, speed=SPEED, frozen=None):
    fixed = point(nav, "B", b if frozen is None else frozen)

    def residual(t):
        rec = point(nav, "D", t if frozen is None else frozen)
        return t - b - lag(model, coef, rec, fixed, speed)

    lo, hi = max(0, b-2), min(239, b+2)
    if residual(lo) > SLACK or residual(hi) < -SLACK:
        return None
    for _ in range(26):
        middle = (lo + hi) / 2
        if residual(middle) < 0:
            lo = middle
        else:
            hi = middle
    return (lo + hi) / 2


def verify_models(primary, pose):
    inspected = 0
    tolerance_flags = 0
    for block in primary:
        nav = pose[block["day"]]
        for model, fit in block["fits"].items():
            for rms, coef, cell in fit["support"]:
                if model == "plane":
                    assert abs(math.hypot(*coef)-1.) < 1e-9
                elif not cell[2]-1e-8 <= -coef[2] <= cell[3]+1e-8:
                    raise AssertionError("Finite depth outside its profile")
                errors = []
                for a, b, c in block["triples"]:
                    anchor = point(nav, "B", b / FS)
                    errors.extend(1000 * ((m-b)/FS - lag(model, coef, point(nav, name, m/FS), anchor, SPEED))
                                  for name, m in (("A", a), ("C", c)))
                independent = math.sqrt(mean(x*x for x in errors))
                assert abs(independent-rms) < 1e-8
                assert independent <= 3 + 1e-8 and independent <= fit["best"] + 1 + 1e-8
            for query in block["queries"]:
                independent = [bisect_arrival(nav, model, coef, query["sample"]/FS)
                               for _, coef, _ in fit["support"]]
                reported = query["envelope"].get(model)
                if not independent or None in independent:
                    assert reported is None
                    continue
                assert reported is not None
                inspected += len(independent)
                endpoints = min(independent), max(independent)
                assert max(abs(a-b) for a, b in zip(endpoints, reported)) < 1.1e-6
                tolerance_flags += (endpoints[1]-endpoints[0] > .004+SLACK) != (reported[1]-reported[0] > .004+SLACK)
    return inspected, tolerance_flags


def recount(cases, d_rows, shift=0, panel="disjoint"):
    n = Counter()
    accepted = []
    owners = defaultdict(set)
    for case in cases:
        day = case["day"]
        for query in case["queries"]:
            if not query[panel]:
                continue
            key = day, case["track"], case["block"], query["sample"]
            windows = []
            for model in ("finite", "plane"):
                low, high = query["envelope"][model]
                center = (low+high)/2
                picked = []
                for c in d_rows.get((day, "D"), ()):
                    seconds = (c/FS+shift) % 240 if shift else c/FS
                    if abs(seconds-center) <= .008+SLACK:
                        picked.append(c)
                        owners[day, c].add(key)
                windows.append(picked)
            accepted.append((key, windows))
    levels = defaultdict(list)
    outcomes = {}
    for key, windows in accepted:
        flags = tuple("missing" if not p else "crowded" if len(p) > 1 else
                      "reused" if len(owners[key[0], p[0]]) > 1 else "hit" for p in windows)
        outcomes[key] = windows, flags
        f, p = (flag == "hit" for flag in flags)
        counts = "both" if f and p else "finite_only" if f else "plane_only" if p else "neither"
        n[counts] += 1
        levels[key[:2]].append((f, p))
    by_date = defaultdict(list)
    for (day, _), scores in levels.items():
        by_date[day].append(tuple(mean(column) for column in zip(*scores)))
    means = {day: tuple(mean(column) for column in zip(*scores)) for day, scores in by_date.items()}
    return outcomes, n, means


def compare(cases, d_rows, original, shift=0, panel="disjoint"):
    outcomes, paired, means = recount(cases, d_rows, shift, panel)
    assert len(outcomes) == original["n"]
    assert all(paired[k] == value for k, value in original["paired"].items())
    assert set(means) == set(original["dates"])
    for day, columns in means.items():
        assert max(abs(a-b) for a, b in zip(columns, original["dates"][day])) < 1e-12
    return outcomes


def synthetic():
    np = API["np"]
    nav = {k: np.tile(p, (240, 1)) for k, p in dict(
        B=(0., 0., -10.), A=(40., 0., -10.), C=(0., 40., -10.), D=(0., 400., -10.)
    ).items()}
    location = (100., 20., -80.)
    ray = tuple(v / math.dist(location, (0., 0., -10.))
                for v in (location[0], location[1], location[2]+10.))
    near = bisect_arrival(nav, "finite", location, 20.)
    plane = bisect_arrival(nav, "plane", ray, 20.)
    assert near > 20. and plane < 20. and abs(near-plane) > .016
    assert abs(API["fixed_point"]("finite", location, 20., nav, SPEED, None)-near) < 1e-6
    assert abs(API["fixed_point"]("plane", ray, 20., nav, SPEED, None)-plane) < 1e-6
    collinear = {k: np.tile(p, (240, 1)) for k, p in dict(
        B=(0., 0., -10.), A=(40., 0., -10.), C=(80., 0., -10.), D=(0., 400., -10.)
    ).items()}
    p1, p2 = (.8, .6, 0.), (.8, -.6, 0.)
    for name in "AC":
        rec, anchor = point(collinear, name, 20.), point(collinear, "B", 20.)
        assert abs(lag("plane", p1, rec, anchor, SPEED)-lag("plane", p2, rec, anchor, SPEED)) < 1e-12
    assert abs(bisect_arrival(collinear, "plane", p1, 20.)
               - bisect_arrival(collinear, "plane", p2, 20.)) > .004
    case = dict(day="synthetic", track=0, block=0, queries=[
        dict(sample=20*FS, envelope={"finite": [19.95]*2, "plane": [20.05]*2}, narrow=True, disjoint=True)
    ])
    d = {("synthetic", "D"): [1994900, 1995100, 2005000]}
    independent, counts, _ = recount([case], d)
    query = next(iter(independent.values()))
    assert query[1] == ("crowded", "hit") and counts["plane_only"] == 1
    main = API["evaluate"]([case], d)
    assert [a["status"] for a in main[0][1]] == ["crowded", "hit"]
    case["queries"][0]["envelope"]["finite"] = [19.95]*2
    d[("synthetic", "D")] = [1995000, 2005000]
    assert recount([case], d)[1]["both"] == 1
    print("synthetic curvature, ambiguity, crowding, earlier D arrival: verified")


def main(path):
    start = perf_counter()
    synthetic()
    if path is None:
        return
    blob = json.loads(path.read_text(encoding="utf-8"))
    cases = blob["cases"]
    pose, ref, partner = API["input_tables"]()
    seen = {(a["day"], a["track"]): (a["block"], a["triples"], a["query"]) for a in cases}
    assert seen == independent_selection(pose, ref, API["partner_rows"](partner, "AC", pose))
    n, changed = verify_models(cases, pose)
    print(f"independent prefix blocks {len(seen)}; checked projections {n}; width-boundary differences {changed}")
    d_rows = API["partner_rows"](partner, "D", pose)
    outcomes = compare(cases, d_rows, blob["report"]["primary"])
    for key, choices in blob["outcomes"]:
        ids, status = outcomes[tuple(key)]
        assert ids == [item["picks"] for item in choices]
        assert status == tuple(item["status"] for item in choices)
    compare(cases, d_rows, blob["report"]["narrow"], panel="narrow")
    for shift in (-15, -5, 5, 15):
        compare(cases, d_rows, blob["report"]["shifts"][str(shift)], shift)
    training_without_d_rows = [row for row in API["rows"](partner) if row["buoy"] != "D"]
    direct_training = defaultdict(set)
    for row in training_without_d_rows:
        if row["date"] in pose and row["buoy"] in "AC":
            direct_training[row["date"], row["buoy"]].add(int(row["c"]))
    assert {key: sorted(values) for key, values in direct_training.items()} == API["partner_rows"](partner, "AC", pose)
    decisive_blocks = {key[:3] for key, (_, status) in outcomes.items() if (status[0] == "hit") != (status[1] == "hit")}
    rotated = API["predict"]([case for case in cases if (case["day"], case["track"], case["block"]) in decisive_blocks],
                             pose, phase=math.pi/4)
    rotated_outcomes, rotated_paired, _ = recount(rotated, d_rows)
    print(f"rotated starts {len(rotated)} hit-discordant blocks; {len(rotated_outcomes)} disjoint comparisons; "
          f"{rotated_paired['finite_only']} finite-only, {rotated_paired['plane_only']} plane-only")
    serialized = json.dumps([cases, blob["variants"]], sort_keys=True, separators=(",", ":"), allow_nan=False)
    assert hashlib.sha256(serialized.encode("utf-8")).hexdigest() == blob["frozen_sha"]
    assert API["verdict"](blob["report"]) == blob["verdict"]
    print(f"independent disjoint comparisons {len(outcomes)}; verdict {blob['verdict']}")
    print(f"check_wall_seconds {perf_counter() - start:.2f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, help="private score.py JSON; omit for synthetic tests only")
    main(parser.parse_args().cases)
