"""Selection in Gulf echo pairs. Run from the repository root. See plan.md."""
import csv
import hashlib
import math
import random
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from statistics import fmean

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EARLY = "120 s before"


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def inputs():
    paths = []
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        path = ROOT / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Version mismatch for {name}")
        paths.append(path)
    return map(read, paths)


def date_groups(rows):
    times = defaultdict(list)
    for r in rows:
        times[int(r["encounter"])].append(float(r["moment"]))
    def stamp(t):
        return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")

    expected = {(int(v["id"]), v["deployment"], v["parent_training"],
                 v["first_moment_utc"], v["last_moment_utc"])
                for v in read(HERE / "views.csv")}
    actual = {(int(r["encounter"]), r["deployment"], r["training"]) for r in rows}
    assert {(e, d, f, stamp(min(times[e])), stamp(max(times[e]))) for e, d, f in actual} == expected
    groups = {}
    last = -1
    # Sorted closed date intervals form components, including bridge dates.
    for start, end, e in sorted((min(t)-1200, max(t)+1200, e) for e, t in times.items()):
        if start // 86400 > last:
            group = []
        last = max(last, end // 86400)
        group.append(e)
        groups[e] = group
    return {e: min(ids) for e, ids in groups.items()}


def residual(r):
    prediction = (-.407 + .350 * float(r["strength"]) + .441 * float(r["last"])
                  + .050 * math.log(float(r["age"])) - .335 * abs(float(r["before"])))
    return float(r["next"] or "nan") - prediction


def moments(rows, rejects, *, pooled=False, strongest=False, allow_own=False, distant=False):
    # Create a bin even if there is no line. Dropping the empty bins here
    # would silently turn the marginal comparison back into paired data.
    bins = defaultdict(list)
    labels = {}
    counts = Counter()
    for r in rows:
        if not pooled and r["training"] != "0":
            continue
        if r["call"] in rejects:
            counts["rejected rows"] += 1
            continue
        if r["what"] == "hole":
            counts["hole rows"] += 1
            continue
        if r["what"] not in (EARLY, "bout", "quiet"):
            continue
        key = int(r["encounter"]), r["what"], round(1000 * float(r["moment"]))
        if labels.setdefault(key, r["call"]) != r["call"]:
            raise ValueError(f"Ambiguous moment {key}")
        lines = bins[key]
        if distant and r["what"] == "bout":
            if not r["caller"] or not r["delay"]:
                counts["no measured pair"] += 1
                continue
            if any(abs(float(r["delay"]) - float(d)) <= 14 for d in r["caller"].split()):
                counts["within 14 ms"] += 1
                continue
        if not r["delay"]:
            counts["blank rows"] += 1
        elif r["own_ms"] and not allow_own:
            counts["caller veto"] += 1
        else:
            counts["lines"] += 1
            lines.append(r)

    events = defaultdict(dict)
    quiet = defaultdict(dict)
    for (e, kind, t), lines in bins.items():
        if strongest and lines:
            lines = [max(lines, key=lambda r: float(r["strength"]))]
        scores = list(map(residual, lines))
        good = list(filter(math.isfinite, scores))
        counts["nonfinite"] += len(scores) - len(good)
        counts[f"{kind} scores"] += len(good)
        value = fmean(good) if good else None
        if kind == "quiet":
            quiet[e][t] = value
        else:
            event = events[e, labels[e, kind, t]]
            assert kind not in event
            event[kind] = value
    calls = {(e, k): (v[EARLY], v["bout"]) for (e, k), v in events.items()
             if EARLY in v and "bout" in v}
    counts["incomplete records"] = len(events) - len(calls)
    print(dict(counts))
    return calls, quiet


def neighbours(quiet, lag):
    return {(e, t): (x, q[t + lag]) for e, q in quiet.items()
            for t, x in q.items() if t + lag in q}


def contrasts(pairs):
    """The two changes in endpoint means reconstruct P minus M."""
    data = defaultdict(list)
    for (e, _), pair in pairs.items():
        data[e].append(pair)
    table = {}
    for e, sample in data.items():
        complete = [(x, y) for x, y in sample if x is not None and y is not None]
        if not complete:
            continue
        a, b = map(fmean, zip(*complete))
        x = fmean(u for u, v in sample if u is not None)
        y = fmean(v for u, v in sample if v is not None)
        table[e] = dict(n=len(complete), P=b-a, M=y-x, S=(b-a)-(y-x),
                        early=a-x, late=b-y, first=x, second=y)
    return table


def count(pairs, keep):
    values = Counter((x is not None, y is not None)
                     for (e, _), (x, y) in pairs.items() if e in keep)
    return tuple(values[k] for k in [(True, True), (True, False), (False, True), (False, False)])


def summarize(groups, weights, measures):
    blocks = defaultdict(list)
    for e in weights:
        blocks[groups[e]].append(e)
    ids = sorted(blocks)
    print(f"{len(weights)} encounters, {len(ids)} date groups, {sum(weights.values())} call pairs")
    print("estimate   mean       95% interval        delete one group")
    sizes = [sum(weights[e] for e in blocks[i]) for i in ids]
    rng = random.Random(2886)
    draws = [rng.choices(range(len(ids)), k=len(ids)) for _ in range(10000)]
    totals = [sum(map(sizes.__getitem__, draw)) for draw in draws]
    for name, values in measures.items():
        sums = [sum(weights[e] * values[e] for e in blocks[i]) for i in ids]
        point = sum(sums) / sum(sizes)
        if len(ids) < 2:
            print(name, point, "inconclusive")
            continue
        sims = sorted(sum(map(sums.__getitem__, draw)) / size for draw, size in zip(draws, totals))
        left = [(sum(sums)-v)/(sum(sizes)-n) for v, n in zip(sums, sizes)]
        print(f"{name:10} {point:+.5f}  [{sims[250]:+.5f},{sims[9749]:+.5f}]"
              f"  [{min(left):+.5f},{max(left):+.5f}]")


def compare(calls, quiet, groups, detail=False):
    c, q = contrasts(calls), contrasts(quiet)
    keep = sorted(c.keys() & q.keys())
    print("both / earlier only / later only / neither")
    for name, pairs in (("call", calls), ("quiet", quiet)):
        print(name, "all", count(pairs, groups), "supported", count(pairs, keep))
    if not keep:
        print("no common support")
        return
    weights = {e: c[e]["n"] for e in keep}
    measures = {}
    for key in ("S", "P", "M"):
        measures["quiet " + key] = {e: q[e][key] for e in keep}
        measures["call " + key] = {e: c[e][key] for e in keep}
        measures["excess " + key] = {e: c[e][key]-q[e][key] for e in keep}
    if detail:
        for key in ("early", "late", "first", "second"):
            for name, table in (("call", c), ("q", q)):
                measures[name+" "+key] = {e: table[e][key] for e in keep}
    summarize(groups, weights, measures)
    if detail and len({groups[e] for e in keep}) >= 2:
        # Descriptive counts and influence details added after the first run.
        shifts = [b-a for (e, _), (a, b) in calls.items()
                  if e in weights and a is not None and b is not None]
        print("call drops / increases", sum(d < 0 for d in shifts), sum(d > 0 for d in shifts))
        for setting, pairs in (("call", calls), ("quiet", quiet)):
            changed = {e for (e, _), (a, b) in pairs.items()
                       if e in weights and (a is None) != (b is None)}
            print(setting, "encounters with one-sided observations", len(changed),
                  "covering", sum(weights[e] for e in changed), "call pairs")
        totals = Counter()
        for e, w in weights.items():
            totals[groups[e]] += w
        largest = max(totals, key=totals.get)
        remaining = [e for e in keep if groups[e] != largest]
        print("drop largest group", largest, "of weight", totals[largest])
        for name in ("call P", "call S", "quiet S", "excess M"):
            value = fmean([measures[name][e] for e in remaining],
                          weights=[weights[e] for e in remaining])
            print(name, f"{value:+.5f}")
        print("encounter group call_n quiet_n call_P call_M call_S quiet_P quiet_M quiet_S")
        for e in keep:
            print(e, groups[e], weights[e], q[e]["n"],
                  *(f"{t[e][k]:+.5f}" for t in (c, q) for k in ("P", "M", "S")))
        print("encounter call supported earlier later difference")
        for (e, label), (a, b) in sorted(calls.items()):
            if a is not None and b is not None:
                print(e, label, int(e in weights), f"{a:+.5f} {b:+.5f} {b-a:+.5f}")


def longer(calls, quiet, groups):
    print("\nQuiet spacing check")
    c = contrasts(calls)
    short, long = (contrasts(neighbours(quiet, t)) for t in (180000, 360000))
    ids = sorted(c.keys() & short.keys() & long.keys())
    if ids:
        print("complete 360 s quiet pairs", sum(long[e]["n"] for e in ids))
        summarize(groups, {e: c[e]["n"] for e in ids}, {
            "180s S": {e: short[e]["S"] for e in ids},
            "360s S": {e: long[e]["S"] for e in ids},
            "360-180": {e: long[e]["S"] - short[e]["S"] for e in ids}})
    else:
        print("no common support")


if __name__ == "__main__":
    corrected, original, looks = inputs()
    rejects = {r["call"] for r in looks if r["eye"] == "not"}
    groups = date_groups(corrected)
    assert groups == date_groups(original)
    print(len(rejects), "rejected call IDs,", len(groups), "encounters,", len(set(groups.values())), "groups")
    for title, rows, n, target in (("corrected", corrected, 168, -.196),
                                  ("original", original, 165, -.255)):
        print(title)
        calls, quiet = moments(rows, rejects)
        deltas = [y-x for x, y in calls.values() if x is not None and y is not None]
        print("parent", len(deltas), f"{fmean(deltas):+.6f}")
        assert len(deltas) == n and round(fmean(deltas), 3) == target
    for title, rows, opts in (("primary", corrected, {}), ("old detector", original, {}),
                              ("all encounters", corrected, {"pooled": True}),
                              ("strongest", corrected, {"strongest": True}),
                              ("no veto", corrected, {"allow_own": True})):
        print("\n" + title)
        calls, quiet = moments(rows, rejects, **opts)
        compare(calls, neighbours(quiet, 180000), groups, title == "primary")
        if title == "primary":
            longer(calls, quiet, groups)

    print("\nDistant from listed caller echoes")
    calls, _ = moments(corrected, rejects, distant=True)
    diffs = {k: y-x for k, (x, y) in calls.items() if x is not None and y is not None}
    for (e, label), diff in sorted(diffs.items()):
        print(e, label, f"{diff:+.5f}")
    print(len(diffs), "pairs,", sum(d < 0 for d in diffs.values()), "negative,",
          sum(d > 0 for d in diffs.values()), "positive")
    table = contrasts(calls)
    if table:
        summarize(groups, {e: v["n"] for e, v in table.items()},
                  {"call P": {e: v["P"] for e, v in table.items()}})
