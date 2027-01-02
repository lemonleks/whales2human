#!/usr/bin/env python3
"""The main numbers of right_line.py counted by a second program that shares no line with the first and uses nothing outside of Python itself.

    python3 recount_right.py > recount_right.txt
"""
import csv, gzip, math, os
from statistics import median

here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here)


def read(*path):
    p = os.path.join(up, *path)
    with (gzip.open(p, "rt") if p.endswith(".gz") else open(p)) as f: return list(csv.DictReader(f))


def heard(name):
    book = {}
    for row in read("found-again", name): book.setdefault((row["recording"], row["whale"]), []).append((float(row["t"]), float(row["ms"])))
    return book


def runs_through(line, clicks, middle):
    """does this line pass the whale's echoes? and the delay that it gives at these clicks"""
    start = float(line["mid"])
    if abs(start - middle) > 20: return None
    here_ = [(float(line["ms"]) + float(line["way"]) * (t - start), ms) for t, ms in clicks if middle - 30 < t < middle + 30]
    return median(a for a, _ in here_) if median(abs(a - 1 - ms) for a, ms in here_) < 4 else None


def kilometres(ms, water): deep = min(430., .8 * water); t = 1.5 * ms; return (4 * water * deep - t * t) / (2 * t) / 1000


def backed(row): return None if row["answer"] == row["side"] == "-1" else "1" in (row["answer"], row["side"])


votes = "BLE2018-384 BLE2019-705 SAV2018-509 WIL2018-504 HAT2018-501 HAT2019-378 VAC2018-510 VAC2019-510".split(); clicks = heard("version4.csv.gz"); water = {r["recording"]: r["depth"] for r in read("echo-version-4", "new", "atlantic-recordings.csv.gz")}
minutes = [m for m in read("echo-version-4", "new", "atlantic-minutes.csv.gz") if float(m["ms"]) >= 26]; one, two = read("echo-version-4", "new", "atlantic-lines.csv.gz"), read("mended-finder", "mended", "atlantic-lines.csv.gz"); goal = None
for name, table, finder in (("version 3", one, "old"), ("version 4", one, "new"), ("mended", two, "new")):
    by = {}; [by.setdefault(r["recording"], []).append(r) for r in table if r["finder"] == finder]; found, best = {}, {}
    for i, m in enumerate(minutes):
        fits = [(float(l["score"]), d) for l in by.get(m["recording"], []) for d in [runs_through(l, clicks[m["recording"], m["whale"]], float(m["mid"]))] if d is not None]
        if fits: found[i], best[i] = max(fits)
    vote = [i for i, m in enumerate(minutes) if m["recording"].rsplit("_", 1)[0] in votes]; faint = [i for i in vote if minutes[i]["level"] and float(minutes[i]["level"]) < 21]; maine = [i for i in range(len(minutes)) if i not in set(vote)]; n = lambda q: f"{sum(i in found for i in q)} of {len(q)} = {100 * sum(i in found for i in q) / len(q):.1f}"
    print(f"{name}: voted places {n(vote)}, faint {n(faint)}, Gulf of Maine {n(maine)}", end="")
    judged = sorted(((float(r["score"]), backed(r)) for r in table if r["finder"] == finder and r["recording"].rsplit("_", 1)[0] in votes and backed(r) is not None), reverse=True)
    if goal is None: goal = sum(b for _, b in judged) / len(judged); print()
    else:
        limit = min(s for s in {s for s, _ in judged} if sum(x >= s for x, _ in judged) >= 20 and sum(b for x, b in judged if x >= s) / sum(x >= s for x, _ in judged) >= goal - 1e-12); print(f"; as reliable as version 3 (limit {limit:.2f}): {sum(found.get(i, -math.inf) >= limit for i in vote)} = {100 * sum(found.get(i, -math.inf) >= limit for i in vote) / len(vote):.1f}")
    whales = {}
    for i in vote:
        m = minutes[i]
        if i in best and m["recording"][:3] in ("BLE", "SAV", "WIL"):
            far = kilometres(best[i], float(water[m["recording"]]))
            if far > 0: whales.setdefault((m["recording"], m["whale"]), []).append((far, float(m["range"]) / 1000))
    pairs = [(1.53 * median(a for a, _ in v) ** .48, median(b for _, b in v)) for v in whales.values()]; ok = lambda a, b: 2 / 3 <= a / b <= 1.5; print(f"  distance: {len(pairs)} whales, learned within a factor of 1.5 {100 * sum(ok(a, b) for a, b in pairs) / len(pairs):.1f}, always 2.31 km {100 * sum(ok(2.31, b) for _, b in pairs) / len(pairs):.1f}")

clicks = heard("four.csv.gz"); lines = {}; [lines.setdefault(f"{r['recorder']}_{r['stamp']}", []).append(r) for r in read("one-against-four", "new", "lines.csv") if r["look"] == "2"]; minutes = read("one-against-four", "new", "minutes.csv")
for m in minutes: m["recording"] = f"{m['recorder']}_{m['stamp']}"; m["hit"] = any(runs_through(l, clicks[m["recording"], m["whale"]], float(m["mid"])) is not None for l in lines.get(m["recording"], []))
late = [m for m in minutes if float(m["ms"]) >= 26]; say = lambda q: f"{sum(m['hit'] for m in q)} of {len(q)} = {100 * sum(m['hit'] for m in q) / len(q):.1f}"; print(f"T-4255: {say(late)}; fewer than 15 clicks {say([m for m in late if int(m['pairs']) < 15])}, 60 or more {say([m for m in late if int(m['pairs']) >= 60])}; under 50 ms {say([m for m in late if float(m['ms']) < 50])}, 200 ms or more {say([m for m in late if float(m['ms']) >= 200])}")
clean = {f"{r['recorder']}_{r['stamp']}" for r in read("one-against-four", "new", "recordings.csv") if not r["error"] and int(r["lines_twice"]) >= 5 and 5 * int(r["turned_twice"]) <= int(r["lines_twice"])}; groups = {}; [groups.setdefault((m["recording"], m["mid"]), []).append(m) for m in minutes if m["recording"] in clean and m["recording"][:3] in ("BLE", "SAV", "WIL")]
for name, some in (("one whale", [g for g in groups.values() if g[0]["whales"] == "1"]), ("one or more", list(groups.values()))):
    line = right = 0
    for g in some:
        near = [l for l in lines.get(g[0]["recording"], []) if abs(float(l["mid"]) - float(g[0]["mid"])) <= 20]
        if near: w = max(g, key=lambda m: int(m["pairs"])); line += 1; right += runs_through(max(near, key=lambda l: float(l["score"])), clicks[w["recording"], w["whale"]], float(w["mid"])) is not None
    print(f"  without help, minutes with {name}: {len(some)}, a line in {line}, the right whale's in {right}")
