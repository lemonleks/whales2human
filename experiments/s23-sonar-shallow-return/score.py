"""Score pressure-defined shallow returns in the pinned S23 table."""

import csv
import hashlib
import io
import json
import sys
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path

SHA = "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"
ACTIVE = {"SON 05", "MFAS", "LFAS", "LFAS-DS"}
SHAM = "Control approach"
CUES = ACTIVE | {SHAM}
INTERVENTION = CUES | {"Killer whale sound PB", "Noise control PB"}


def read_tags(path):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError("unexpected S23 input digest")
    tags = defaultdict(dict)
    for row in csv.DictReader(io.StringIO(raw.decode("utf-8"))):
        tag = row["tagid"].strip()
        time = Decimal(row["sfromtot"])
        minute = round(time / 60)
        if abs(time - minute * 60) > Decimal("0.01") or minute in tags[tag]:
            raise ValueError("off-grid or duplicate time")
        try:
            depth = Decimal(row["depth"])
        except InvalidOperation:
            depth = None
        if depth is not None and (not depth.is_finite() or depth < 0):
            depth = None
        tags[tag][minute] = (row["experiment"].strip(), depth)
    return tags


def reliable_descent(history):
    start, middle, end = (depth for _, depth in history[:3])
    if None in (start, middle, end):
        return None
    if start <= middle <= end and end > 100 and end - start >= 30:
        return end, (end - start) / 2
    return None


def shallow_before_deep(trajectory, depth):
    previous_shallow = False
    for value in trajectory:
        if value >= depth + 100:
            return 0
        if previous_shallow and value <= 100:
            return 1
        previous_shallow = value <= 100
    return 0


def score_window(trajectory, depth):
    return [shallow_before_deep(trajectory, depth),
            shallow_before_deep(trajectory[1:-1], depth)]


def matched_references(pool, depth, speed):
    selected = []
    for candidate in pool:
        minute, ref_depth, ref_speed, outcome = candidate
        if selected and minute - selected[-1][0] <= 24:
            continue
        if abs(ref_depth - depth) <= 50 and abs(ref_speed - speed) <= 15:
            selected.append((minute, outcome))
    return selected


def score_tag(tag, rows):
    ordered = sorted(rows)
    first_intervention = next((t for t in ordered if rows[t][0] in INTERVENTION), ordered[-1] + 1)
    pool = []
    for t in ordered:
        if t + 20 >= first_intervention:
            break
        window = [rows.get(i) for i in range(t - 4, t + 21)]
        if any(row is None or row[0] != "Baseline" for row in window):
            continue
        descent = reliable_descent(window[:4])
        future = [row[1] for row in window[5:]]
        if descent and None not in future:
            pool.append((t, *descent, score_window(future, descent[0])))

    cases = []
    for t in ordered:
        label = rows[t][0]
        if label not in CUES or (t - 1 in rows and rows[t - 1][0] == label):
            continue
        case = {"tag": tag, "minute": t, "label": label,
                "earlier_intervention": first_intervention < t}
        cases.append(case)
        if t - 1 not in rows:
            case["status"] = "unobservable_start"
            continue
        history = [rows.get(i) for i in range(t - 4, t)]
        if None in history or len({row[0] for row in history}) != 1:
            case["status"] = "prehistory"
            continue
        descent = reliable_descent(history)
        if not descent:
            case["status"] = "descent"
            continue
        depth, speed = descent
        future = [rows.get(i) for i in range(t, t + 21)]
        if None in future or any(d is None for _, d in future[1:]):
            case["status"] = "followup"
            continue
        phase = label.casefold()
        phases = [row[0].casefold() for row in future]
        cut = next((i for i, x in enumerate(phases) if x != phase), len(phases))
        if any(x != "post " + phase for x in phases[cut:]):
            case["status"] = "followup"
            continue
        outcome = score_window([d for _, d in future[1:]], depth)
        references = matched_references(pool, depth, speed)
        case.update(status="scored" if len(references) >= 3 else "reference",
                    outcomes=outcome, references=references)
    return cases, len(pool)


def mean(values):
    return sum(values, Fraction(0)) / len(values)


def summarize(cases):
    strata = defaultdict(list)
    for case in cases:
        if case["status"] == "scored":
            tag = case["tag"]
            arm = "sham" if case["label"] == SHAM else "active"
            strata[tag, arm].append(tuple(
                outcome - mean([ref[index] for _, ref in case["references"]])
                for index, outcome in enumerate(case["outcomes"])
            ))
    years = defaultdict(list)
    for (tag, arm), values in strata.items():
        years[tag[2:4], arm].append(tuple(mean(list(column)) for column in zip(*values)))
    year_means = {year: tuple(mean(list(column)) for column in zip(*values))
                  for year, values in years.items()}
    paired = [year for year in sorted({year for year, _ in year_means})
              if (year, "active") in year_means and (year, "sham") in year_means]
    if len(paired) < 2:
        verdict = "contrast unavailable"
    else:
        differences = [tuple(a - s for a, s in zip(year_means[y, "active"], year_means[y, "sham"]))
                       for y in paired]
        main = [d[0] for d in differences]
        supported = (
            mean([year_means[y, "active"][0] for y in paired]) > 0
            and mean(main) >= Fraction(1, 5)
            and all(mean(main[:i] + main[i + 1:]) > 0 for i in range(len(main)))
            and mean([d[1] for d in differences]) > 0
        )
        verdict = "direction supported" if supported else "direction unsupported"
    return {f"{year}-{arm}": [str(value) for value in levels]
            for (year, arm), levels in sorted(year_means.items())}, paired, verdict


def main():
    tags = read_tags(sys.argv[1])
    cases = []
    pools = {}
    for tag, rows in sorted(tags.items()):
        tag_cases, pools[tag] = score_tag(tag, rows)
        cases.extend(tag_cases)
    means, paired_years, verdict = summarize(cases)
    data = {"cases": cases, "pools": pools, "campaign_means": means,
            "paired_years": paired_years, "verdict": verdict}
    Path(sys.argv[2]).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    for arm, labels in (("active", ACTIVE), ("sham", {SHAM})):
        print(arm, dict(sorted(Counter(c["status"] for c in cases if c["label"] in labels).items())))
    print("campaign means:", means)
    print("paired campaigns:", len(paired_years), "|", verdict)


if __name__ == "__main__":
    main()
