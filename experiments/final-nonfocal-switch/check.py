"""Independent rational-arithmetic recount for the final-switch timing plan."""
import csv
import hashlib
import json
import subprocess
import sys
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import combinations, product
from math import isclose
from pathlib import Path
from statistics import mean

TAGS = "sw106a sw114b sw119b sw061b sw078a sw085a sw090b sw091b sw097a sw100b sw103a sw115b sw133a sw134a".split()
DAYS = "2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31 2015-04-01 2015-04-07 2015-04-10 2016-04-12 2016-04-24 2016-05-12 2016-05-13".split()
DAY = dict(zip(TAGS, DAYS, strict=True))
CLEAR = Q(1, 10)
TOL = Q(1, 500)
FOCAL = ("early_focal", "later_focal")


def q(value):
    try:
        return Q(value)
    except ValueError:
        return None


def read(path):
    with path.open("rb") as handle:
        digest = hashlib.file_digest(handle, "sha256").hexdigest()
    assert digest == (
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    )
    data = {}
    with path.open(newline="", encoding="utf-8-sig") as handle:
        for line, row in enumerate(csv.DictReader(handle), 2):
            if row["Tag"] == "sw133b":
                continue
            size = q(row["nClicks"])
            gaps = [q(row[f"ICI{i}"]) for i in range(1, int(size))] if (
                size is not None and size.denominator == 1 and 3 <= size <= 41
            ) else []
            if any(value is None or value <= 0 for value in gaps):
                gaps = []
            start = q(row["TsTo"])
            start = start if start is not None and start >= 0 else None
            role, focal, duration = (q(row[key]) for key in ("Whale", "Focal", "Duration"))
            valid = (bool(gaps) and duration is not None and abs(sum(gaps) - duration) <= TOL
                     and role is not None and role.denominator == 1 and role > 0
                     and focal in (0, 1) and (role == 1) == bool(focal) and start is not None)
            data[line] = {"group": (row["Tag"], row["REC"].strip()), "role": role,
                          "focal": focal, "gaps": gaps, "time": start,
                          "end": start + sum(gaps) if start is not None and gaps else None,
                          "valid": valid}
    return data


def recount(data):
    groups, credits = defaultdict(list), defaultdict(list)
    bad = set()
    for line, mark in data.items():
        tag, rec = mark["group"]
        if tag in DAY and rec:
            groups[tag, rec].append(line)
        if mark["role"] == mark["focal"] == 1 and mark["gaps"]:
            credits[tag[:5], len(mark["gaps"])].append(line)
        if not mark["valid"]:
            bad.add(line)
    for lines in credits.values():
        for i, j in combinations(lines, 2):
            left, right = data[i], data[j]
            if left["group"][0] != right["group"][0] and max(
                abs(a - b) for a, b in zip(left["gaps"], right["gaps"])
            ) <= TOL:
                bad.update((i, j))
    opportunities, stages = {}, defaultdict(Counter)
    for group, lines in groups.items():
        if any(data[line]["time"] is None for line in lines):
            continue
        lines.sort(key=lambda line: (data[line]["time"], line))
        times = Counter(data[line]["time"] for line in lines)
        bad.update(line for line in lines if times[data[line]["time"]] > 1)
        for i in range(2, len(lines)):
            x, y, z = lines[i - 2:i + 1]
            first, mid, tail = data[x], data[y], data[z]
            roles = [mark["role"] for mark in (first, mid, tail)]
            if None in roles or min(roles) <= 1 or len(set(roles)) != 2:
                continue
            label = "ABA" if roles[0] == roles[2] else "BAA" if roles[1] == roles[2] else None
            if label is None:
                continue
            stages[label]["pattern"] += 1
            if bad.intersection((x, y, z)):
                stages[label]["cue_invalid"] += 1
                continue
            gap1, gap2 = mid["time"] - first["end"], tail["time"] - mid["end"]
            span = tail["end"] - first["time"]
            if min(gap1, gap2) < CLEAR or max(gap1, gap2) > 5 or span > 15:
                stages[label]["cue_gap_or_span"] += 1
                continue
            history = lines[:i - 2]
            earlier = [line for line in history if data[line]["time"] < first["time"]]
            if any(line not in bad and data[line]["end"] > first["time"] for line in earlier):
                stages[label]["older_overlap"] += 1
                continue
            cut = tail["end"] + CLEAR
            successor = lines[i + 1] if i + 1 < len(lines) else None
            if successor and data[successor]["time"] <= cut:
                stages[label]["start_by_decision"] += 1
                continue
            focal = [line for line in history if 1 in (data[line]["role"], data[line]["focal"])]
            if not focal or focal[-1] in bad:
                stages[label]["focal_history"] += 1
                continue
            recent = data[focal[-1]]
            if recent["end"] > first["time"] - CLEAR or cut - recent["end"] > 30:
                stages[label]["focal_history"] += 1
                continue
            interval = None
            if len(focal) > 1 and focal[-2] not in bad:
                elapsed = recent["time"] - data[focal[-2]]["time"]
                if 0 < elapsed <= 60:
                    interval = elapsed
            b, a = (mid, first) if label == "ABA" else (first, mid)
            features = (cut, cut - recent["end"], interval, gap2, span, tail["end"] - tail["time"],
                        cut - a["end"], cut - b["end"],
                        sum(line not in bad and data[line]["time"] >= cut - 30 for line in earlier))
            category = "no_followup"
            if successor is not None:
                wait = data[successor]["time"] - cut
                if wait > 5:
                    category = "beyond_horizon"
                elif successor in bad:
                    category = "invalid_followup"
                elif data[successor]["focal"] == 0:
                    category = "other"
                else:
                    category = "early_focal" if wait <= Q(3, 2) else "later_focal"
            stages[label]["eligible"] += 1
            opportunities[z] = (label, group + (roles[2], b["role"], interval is None),
                                (first["time"], cut), features, category, successor, [x, y, z])
    return opportunities, stages


def pair_rows(opportunities, stricter):
    limits = list(map(Q, ("60", "3", "3", "1", "2.5", ".25", "2.5", "2.5", "3")))
    if stricter:
        for index in (1, 6, 7):
            limits[index] /= 2
    switches = [line for line, o in opportunities.items() if o[0] == "ABA"]
    repeats = [line for line, o in opportunities.items() if o[0] == "BAA"]
    edges = []
    for x, y in product(switches, repeats):
        a, b = opportunities[x], opportunities[y]
        if a[1] != b[1]:
            continue
        distances = [abs(v - w) / cap if v is not None else 0
                     for v, w, cap in zip(a[3], b[3], limits)]
        if max(distances) <= 1:
            edges.append((sum(distances), x, y))
    pairs, blocked = [], defaultdict(list)
    for _, x, y in sorted(edges):
        a, b = opportunities[x], opportunities[y]
        candidate = [a[2], b[2]]
        group = a[1][:2]
        old = blocked[group]
        start, stop = sorted(candidate)
        if start[1] < stop[0] and all(j < k or l < i for i, j in candidate for k, l in old):
            pairs.append((x, y))
            old.extend(candidate)
    return pairs, len(edges)


def verify_pairs(got, support, opportunities, stricter):
    pairs, edges = pair_rows(opportunities, stricter)
    assert support["edges"] == edges
    assert len(pairs) == got["pairs"]
    counts = [Counter(), Counter()]
    means, bounds = defaultdict(list), defaultdict(list)
    early, discordant = [0, 0], 0
    ordered = []
    for x, y in pairs:
        a, b = opportunities[x], opportunities[y]
        date = DAY[a[1][0]]
        for side, cue in enumerate((a, b)):
            counts[side][cue[4]] += 1
        left, right = (int(cue[4] == "early_focal") for cue in (a, b))
        if a[4] in FOCAL and b[4] in FOCAL:
            means[date].append(left - right)
            early[0] += left
            early[1] += right
            discordant += left != right
        unknown_a, unknown_b = (cue[4] not in FOCAL + ("other",) for cue in (a, b))
        bounds[date].append((left - right - unknown_b, left + unknown_a - right))
        ordered.append({"day": date, "switch": a[6], "repeat": b[6],
                        "switch_outcome": [a[4], a[5]], "repeat_outcome": [b[4], b[5]]})
    assert ordered == got["details"] and counts == got["categories"]
    assert early == got["paired_early"] and discordant == got["discordant"]
    assert sum(map(len, means.values())) == got["focal_pairs"]
    assert means.keys() == got["daily"].keys()
    for day, values in means.items():
        assert len(values) == got["daily"][day]["n"]
        assert isclose(mean(values), got["daily"][day]["effect"], abs_tol=1e-12)
    limits = [mean(mean(pair[i] for pair in values) for values in bounds.values())
              for i in (0, 1)] if pairs else None
    if limits is None:
        assert got["all_pair_bounds"] is None
    else:
        assert all(isclose(a, b, abs_tol=1e-12) for a, b in zip(limits, got["all_pair_bounds"]))
    return {"matched": len(pairs), "focal_pairs": got["focal_pairs"], "categories": counts}


def main(path):
    baseline = Path(__file__).with_name("run.py")
    # Execute only to obtain the values to compare with the separate recount.
    original = json.loads(subprocess.check_output([sys.executable, "-I", str(baseline), str(path)]))
    opportunities, stages = recount(read(path))
    assert {label: dict(stages[label]) for label in ("ABA", "BAA")} == original["selection"]
    results = defaultdict(Counter)
    for value in opportunities.values():
        results[value[0]][value[4]] += 1
    assert dict(results) == original["risk_outcomes"]
    assert len(opportunities) == original["prefix_checks"]
    details = [{"cue": row[6], "pattern": row[0], "day": DAY[row[1][0]],
                "successor": [row[4], row[5]]} for row in opportunities.values()]
    assert details == original["risk_details"]
    primary = verify_pairs(original["primary"], original["match_support"], opportunities, False)
    sensitivity = verify_pairs(original["sensitivity"], original["sensitivity_support"], opportunities, True)
    print(json.dumps({"verified": True, "selection": original["selection"],
                      "primary": primary, "sensitivity": sensitivity}, indent=2))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
