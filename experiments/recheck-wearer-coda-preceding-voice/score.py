"""Matched preceding-voice comparison. Python 3.11, standard library only."""

import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
import hashlib
from itertools import accumulate, combinations, product
import json
import math
from pathlib import Path
from statistics import mean, median

HASHES = [
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda",
]


def records(path):
    with path.open(newline="", encoding="utf-8-sig") as source:
        return list(csv.DictReader(source))


def unique_index(rows, field):
    counts = Counter(row[field].strip() for row in rows)
    return {row[field].strip(): row for row in rows
            if row[field].strip() and counts[row[field].strip()] == 1}


def number(value):
    try:
        value = float(value)
        return value if math.isfinite(value) else None
    except (TypeError, ValueError):
        return None


def calendar(value):
    try:
        day, month, year = map(int, value.strip().replace("/", "-").split("-"))
        return date(year, month, day).isoformat()
    except ValueError:
        return ""


def mode(values):
    top = Counter(value for value in values if value).most_common(2)
    return top[0][0] if top and (len(top) == 1 or top[0][1] > top[1][1]) else ""


@dataclass
class Mark:
    line: int
    tag: str
    rec: str
    start: float | None
    n: int
    gaps: tuple
    clicks: tuple
    end: float | None
    bound: float | None
    role: int | None
    label: str
    kind: str
    linked_date: str
    clan: str
    day: str = ""
    offdate: bool = False
    flagged: bool = False


def mark(line, row, catalogue):
    start = number(row["TsTo"])
    size = number(row["nClicks"])
    n = int(size) if size is not None and size.is_integer() else 0
    gaps = tuple(number(row[f"ICI{i}"]) for i in range(1, max(1, min(n, 41))))
    own_role = number(row["Focal"])
    label = row["Whale"].strip()
    role = int(own_role) if own_role in (0, 1) else None
    linked = catalogue.get(row["codaNUM2018"].strip(), {})
    linked_date = calendar(linked.get("Date", ""))
    complete = start is not None and 2 <= n <= 41 and all(g is not None for g in gaps)
    usable = complete and min(gaps) >= 0.015
    clicks = tuple(start + value for value in accumulate((0.0,) + gaps)) if complete else ()
    end = clicks[-1] if usable else None
    partial = 0.0
    for gap in gaps:
        if gap is None or gap <= 0:
            break
        partial += gap
    bound = end
    if end is None and start is not None:
        bound = start + 10.0 + (partial if partial > 10 else 0.0)
    return Mark(line, row["Tag"].strip(), row["REC"].strip(), start, n, gaps, clicks,
                end, bound, role, label, row["guy_coda_type"].strip(), linked_date,
                linked.get("Clan", "").strip())


def intersects(item, left, right, *, closed=False):
    return item.bound >= left and (item.start <= right if closed else item.start < right)


def assign_dates(tags):
    cohorts = {}
    for tag, marks in tags.items():
        day = mode(item.linked_date for item in marks)
        if not day or not tag or mode(item.clan for item in marks) != "EC1":
            continue
        cohorts[tag] = day
        for item in marks:
            item.day = day
            item.offdate = bool(item.linked_date and item.linked_date != day)
    return cohorts


def flag_marks(tags, marks):
    by_date_count = defaultdict(list)
    for item in marks:
        day = item.linked_date or item.day
        if item.clicks and day:
            by_date_count[day, item.n].append(item)
    for candidates in by_date_count.values():
        for left, right in combinations(candidates, 2):
            if left.tag != right.tag and 1 in (left.role, right.role) and all(
                abs(a - b) <= 0.002 + 1e-12 for a, b in zip(left.gaps, right.gaps)
            ):
                left.flagged = right.flagged = True
    for cohort in tags.values():
        complete = sorted((item for item in cohort if item.clicks), key=lambda item: item.start)
        for offset, left in enumerate(complete):
            for right in complete[offset + 1:]:
                if right.start > left.clicks[-1] + 1e-12:
                    break
                if any(abs(a - b) <= 0.002 + 1e-12 for a in left.clicks for b in right.clicks):
                    left.flagged = right.flagged = True


def screen(item, cohort, context):
    if not item.day or item.offdate:
        return "tag_or_date", None
    if item.kind != "1+1+3" or item.n != 5:
        return "form", None
    if item.end is None or item.flagged or not item.rec or not item.label:
        return "target_mark", None
    if any(row.start is None for row in cohort):
        return "unknown_tag_start", None
    t0 = item.start
    neighbors = [row for row in cohort if row is not item]
    if any(intersects(row, t0, item.end, closed=True) for row in neighbors):
        return "target_overlap", None
    within = [row for row in neighbors if row.rec == item.rec]
    if not any(row.start <= t0 - 60 for row in within) or not any(
        row.start > item.end for row in within
    ):
        return "recording_edge", None
    history = [row for row in neighbors if intersects(row, t0 - 60, t0)]
    if any(row.flagged or row.offdate or row.role is None or not row.label
           or not row.rec or row.end is None for row in history):
        return "history_uncertain", None
    if any(row.rec != item.rec and t0 - 60 <= row.start < t0 for row in neighbors):
        return "recording_boundary", None
    completed = [row for row in history if row.rec == item.rec and row.end < t0]
    if not completed:
        return "cue_missing", None
    cue = max(completed, key=lambda row: row.end)
    lag = t0 - cue.end
    if not 2 - 1e-12 <= lag <= 10 + 1e-12:
        return "cue_lag", None
    if any(row is not cue and (row.end >= cue.end or row.start >= cue.start)
           for row in completed):
        return "cue_order", None
    if any(row is not cue and intersects(row, cue.start, cue.end, closed=True)
           for row in neighbors):
        return "cue_overlap", None
    motion = context.get(str(item.line), {})
    depth = number(motion.get("depth_m"))
    speed = number(motion.get("vertical_ms"))
    if (motion.get("tag") != item.tag or motion.get("motion") != "ok"
            or depth is None or depth < 1 or speed is None):
        return "motion", None
    recent = Counter(row.role for row in completed if row is not cue)
    return "eligible", (item, cue, lag, depth, speed, recent)


def duration(mark):
    return math.fsum(mark.gaps)


def pairs(candidates, *, strict):
    groups = defaultdict(lambda: ([], []))
    for entry in candidates:
        item, cue, *_ = entry
        groups[item.day, item.tag, item.rec][cue.role].append(entry)
    used = set()
    results = []
    edge_count = 0
    for group in sorted(groups):
        own, other = groups[group]
        edges = []
        for a, b in product(other, own):
            target, cue, lag, depth, speed, recent = a
            target_b, cue_b, lag_b, depth_b, speed_b, recent_b = b
            time_distance = abs(target.start - target_b.start)
            lag_distance = abs(lag - lag_b)
            lines = (target.line, cue.line, target_b.line, cue_b.line)
            if time_distance > 120 or lag_distance > 1 + 1e-12 or len(set(lines)) != 4:
                continue
            if strict and (
                abs(depth - depth_b) > 10 + 1e-12 or abs(speed - speed_b) > 0.2 + 1e-12
                or cue.n != cue_b.n
                or max(duration(cue), duration(cue_b)) > 1.25 * min(duration(cue), duration(cue_b)) + 1e-12
                or any(abs(recent[k] - recent_b[k]) > 1 for k in (0, 1))
            ):
                continue
            edges.append((round(time_distance, 12), round(lag_distance, 12),
                          target.line, target_b.line, lines, target, target_b))
        edge_count += len(edges)
        for _, _, _, _, lines, target, target_b in sorted(edges):
            if not used.intersection(lines):
                used.update(lines)
                results.append((group, lines, target, target_b))
    return results, edge_count


def errors(values, training=None):
    training = values if training is None else training
    means = {day: mean(ds) for day, ds in training.items()}
    result = {}
    for day, ds in values.items():
        prediction = median(value for key, value in means.items() if key != day)
        result[day] = {"zero": mean(abs(d) for d in ds),
                       "cue": mean(abs(d - prediction) for d in ds),
                       "sign": mean(0.5 if d * prediction == 0 else float(d * prediction > 0) for d in ds)}
    return {key: mean(values[key] for values in result.values()) for key in ("zero", "cue", "sign")}


def gain(values):
    result = errors(values)
    return result["zero"] - result["cue"]


def panel(selected, edges=None):
    counts = Counter(group[0] for group, *_ in selected)
    result = {"pairs": len(selected), "edges": edges, "dates": dict(sorted(counts.items())),
              "files": len({group for group, *_ in selected}), "marks": 4 * len(selected)}
    if len(counts) < 6:
        return result, {}
    values = defaultdict(list)
    for (day, *_), _, a, b in selected:
        values[day].append(a.gaps[-1] / duration(a) - b.gaps[-1] / duration(b))
    observed = gain(values)
    result.update(errors(values))
    result["gain"] = observed
    result["date_errors"] = {}
    date_means = {day: mean(ds) for day, ds in values.items()}
    for day, ds in values.items():
        prediction = median(value for key, value in date_means.items() if key != day)
        result["date_errors"][day] = {"prediction": prediction, "mean_difference": date_means[day],
                                        "zero": mean(abs(d) for d in ds),
                                        "cue": mean(abs(d - prediction) for d in ds)}
    days = sorted(values)
    permutations = 2 ** len(days)
    exceed = 0
    for signs in product((-1, 1), repeat=len(days)):
        signed = {day: [sign * d for d in values[day]] for day, sign in zip(days, signs)}
        exceed += gain(signed) >= observed - 1e-14
    result["p"] = exceed / permutations
    result["omission"] = {day: gain({key: ds for key, ds in values.items() if key != day})
                          for day in days}
    result["dominant"] = min(days, key=lambda day: (-counts[day], day))
    result["passed"] = observed >= 0.005 and result["p"] <= 0.05 and min(result["omission"].values()) > 0
    return result, values


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("retag", "catalogue", "context"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--cases", required=True, type=Path)
    args = parser.parse_args()
    for path, declared in zip((args.retag, args.catalogue, args.context), HASHES):
        if hashlib.sha256(path.read_bytes()).hexdigest() != declared:
            parser.error(f"input checksum mismatch: {path.name}")
    if args.cases.resolve() in {path.resolve() for path in (args.retag, args.catalogue, args.context)}:
        parser.error("cases must be a separate output file")
    catalogue = unique_index(records(args.catalogue), "codaNUM2018")
    context = unique_index(records(args.context), "row")
    marks = [mark(i, row, catalogue) for i, row in enumerate(records(args.retag), 2)]
    tags = defaultdict(list)
    for item in marks:
        tags[item.tag].append(item)
    cohorts = assign_dates(tags)
    flag_marks(tags, marks)
    candidates = []
    decisions = {}
    for item in marks:
        if item.role == 1:
            reason, entry = screen(item, tags[item.tag], context)
            decisions[item.line] = reason
            if entry is not None:
                candidates.append(entry)
    primary, primary_edges = pairs(candidates, strict=True)
    broad, broad_edges = pairs(candidates, strict=False)
    duration_subset = [entry for entry in primary if max(duration(entry[2]), duration(entry[3]))
                       <= 1.10 * min(duration(entry[2]), duration(entry[3])) + 1e-12]
    summary = {"screen": dict(Counter(decisions.values())), "tag_dates": len(set(cohorts.values())),
               "class_support": dict(Counter(entry[1].role for entry in candidates))}
    cases = {"decisions": decisions, "features": {
        entry[0].line: {"cue": entry[1].line, "class": entry[1].role, "date": entry[0].day,
                        "rec": entry[0].rec, "tag": entry[0].tag}
        for entry in candidates}}
    values = {}
    for name, selected, edges in (("primary", primary, primary_edges), ("broad", broad, broad_edges),
                                  ("duration", duration_subset, None)):
        summary[name], values[name] = panel(selected, edges)
        cases[name] = [list(lines) for _, lines, *_ in selected]
        if values[name]:
            cases[name + "_score"] = [
                {"lines": list(lines), "date": group[0],
                 "difference": a.gaps[-1] / duration(a) - b.gaps[-1] / duration(b),
                 "miss": abs(a.gaps[-1] / duration(a) - b.gaps[-1] / duration(b)
                             - summary[name]["date_errors"][group[0]]["prediction"])
                         >= abs(a.gaps[-1] / duration(a) - b.gaps[-1] / duration(b))}
                for group, lines, a, b in selected]
    if values["primary"] and values["broad"]:
        summary["broad_predictor_on_primary"] = errors(values["primary"], values["broad"])
    # S19A name is a tag-wearer label only on Focal = 1 rows. Use exact non-unknown
    # codes when two or more deployments establish a repeated label.
    wearer_names = defaultdict(set)
    for raw in records(args.retag):
        name = raw.get("Name", "").strip().casefold()
        if number(raw["Focal"]) == 1 and name and name not in {"unknown", "unid", "nan", "na", "none"}:
            wearer_names[raw["Tag"].strip()].add(name)
    wearer_tags = defaultdict(set)
    for tag, names in wearer_names.items():
        if len(names) == 1:
            wearer_tags[next(iter(names))].add(tag)
    repeated = sorted((covered for covered in wearer_tags.values() if len(covered) > 1),
                      key=lambda covered: sorted(covered))
    if values["primary"]:
        summary["repeated_wearer_omissions"] = [
            panel([entry for entry in primary if entry[0][1] not in covered])[0]
            for covered in repeated if any(entry[0][1] in covered for entry in primary)]
    cases["summary"] = summary
    args.cases.write_text(json.dumps(cases, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
