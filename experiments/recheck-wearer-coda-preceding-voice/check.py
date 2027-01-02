"""Independent decimal reconstruction of frozen preceding-voice opportunities."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from statistics import median

D = Decimal
F = Fraction
ZERO = D(0)
GUARD = D("0.002")
HASHES = (
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda",
)


def load(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def singleton(rows, key):
    indexed = defaultdict(list)
    for row in rows:
        indexed[row[key].strip()].append(row)
    return {value: group[0] for value, group in indexed.items() if value and len(group) == 1}


def dec(text):
    try:
        value = D(text)
        return value if value.is_finite() else None
    except (InvalidOperation, TypeError):
        return None


def parse_date(text):
    try:
        return datetime.strptime(text.strip().replace("/", "-"), "%d-%m-%Y").date().isoformat()
    except ValueError:
        return ""


def assigned_value(values):
    counts = Counter(value for value in values if value)
    maxima = [value for value in counts if counts[value] == max(counts.values())]
    return maxima[0] if len(maxima) == 1 else ""


def build_marks(raw, source):
    marks = {}
    per_tag = defaultdict(list)
    for line, row in enumerate(raw, 2):
        linked = source.get(row["codaNUM2018"].strip(), {})
        tag, rec, role = row["Tag"].strip(), row["REC"].strip(), dec(row["Focal"])
        begin, n = dec(row["TsTo"]), dec(row["nClicks"])
        n = int(n) if n is not None and n == n.to_integral_value() else 0
        gaps = [dec(row[f"ICI{i}"]) for i in range(1, min(n, 41))]
        prefix = ZERO
        for gap in gaps:
            if gap is None or gap <= ZERO:
                break
            prefix += gap
        all_gaps = 2 <= n <= 41 and all(gap is not None for gap in gaps)
        times = []
        if begin is not None and all_gaps:
            times = [begin + sum(gaps[:k], ZERO) for k in range(n)]
        end = times[-1] if times and all(gap >= D(".015") for gap in gaps) else None
        limit = end
        if end is None and begin is not None:
            limit = begin + 10 + (prefix if prefix > 10 else 0)
        marks[line] = {
            "tag": tag, "rec": rec, "role": int(role) if role in (0, 1) else None,
            "label": row["Whale"].strip(), "n": n, "gaps": gaps, "times": times,
            "form": row["guy_coda_type"].strip(), "begin": begin, "end": end, "limit": limit,
            "linked": parse_date(linked.get("Date", "")), "clan": linked.get("Clan", "").strip(),
        }
        per_tag[tag].append(line)
    for tag, lines in per_tag.items():
        day = assigned_value(marks[i]["linked"] for i in lines)
        clan = assigned_value(marks[i]["clan"] for i in lines)
        for line in lines:
            row = marks[line]
            row["date"] = day if tag and clan == "EC1" else ""
            row["offdate"] = bool(row["linked"] and row["linked"] != row["date"])
    return marks, per_tag


def ambiguity(marks, per_tag):
    suspect = set()
    grouped = defaultdict(list)
    for i, row in marks.items():
        date = row["linked"] or row["date"]
        if date and row["times"]:
            grouped[date, row["n"]].append(i)
    for lines in grouped.values():
        for i, j in combinations(lines, 2):
            left, right = marks[i], marks[j]
            if (left["tag"] != right["tag"] and (left["role"] == 1 or right["role"] == 1)
                    and max(abs(a - b) for a, b in zip(left["gaps"], right["gaps"])) <= GUARD):
                suspect.update((i, j))
    for lines in per_tag.values():
        for i, j in combinations((i for i in lines if marks[i]["times"]), 2):
            first, second = sorted((marks[i], marks[j]), key=lambda row: row["begin"])
            if second["begin"] <= first["times"][-1] and min(
                abs(a - b) for a, b in product(first["times"], second["times"])
            ) <= GUARD:
                suspect.update((i, j))
    return suspect


def target_phase(line, marks, cohort, suspect, context):
    row = marks[line]
    if not row["date"] or row["offdate"]:
        return "tag_or_date", None
    if (row["form"], row["n"]) != ("1+1+3", 5):
        return "form", None
    if row["end"] is None or line in suspect or not row["rec"] or not row["label"]:
        return "target_mark", None
    peers = [(i, marks[i]) for i in cohort if i != line]
    if any(obj["begin"] is None for _, obj in peers):
        return "unknown_tag_start", None
    t0, finish = row["begin"], row["end"]
    if any(obj["limit"] >= t0 and obj["begin"] <= finish for _, obj in peers):
        return "target_overlap", None
    file_peers = [(i, obj) for i, obj in peers if obj["rec"] == row["rec"]]
    seen_edges = [obj["begin"] for _, obj in file_peers]
    if not seen_edges or min(seen_edges) > t0 - 60 or max(seen_edges) <= finish:
        return "recording_edge", None
    history = [(i, obj) for i, obj in peers if obj["begin"] < t0 and obj["limit"] >= t0 - 60]
    if any(i in suspect or obj["offdate"] or obj["role"] is None or not obj["label"]
           or not obj["rec"] or obj["end"] is None for i, obj in history):
        return "history_uncertain", None
    if any(obj["rec"] != row["rec"] and t0 - 60 <= obj["begin"] < t0 for _, obj in peers):
        return "recording_boundary", None
    choices = sorted((obj["end"], obj["begin"], i) for i, obj in history
                     if obj["rec"] == row["rec"] and obj["end"] < t0)
    if not choices:
        return "cue_missing", None
    cue_end, cue_start, cue = choices.pop()
    lag = t0 - cue_end
    if not D(2) <= lag <= D(10):
        return "cue_lag", None
    if any(end == cue_end or begin >= cue_start for end, begin, _ in choices):
        return "cue_order", None
    if any(i != cue and obj["begin"] <= cue_end and obj["limit"] >= cue_start
           for i, obj in peers):
        return "cue_overlap", None
    motion = context.get(str(line), {})
    depth, speed = dec(motion.get("depth_m")), dec(motion.get("vertical_ms"))
    if (motion.get("tag") != row["tag"] or motion.get("motion") != "ok"
            or depth is None or depth < 1 or speed is None):
        return "motion", None
    activity = Counter(marks[i]["role"] for _, _, i in choices)
    return "eligible", (cue, lag, depth, speed, activity)


def pair_support(cases, marks):
    edges = {"primary": [], "broad": []}
    same_file = lag_fit = time_fit = both_fit = 0
    for (i, left), (j, right) in combinations(cases.items(), 2):
        a, b = marks[i], marks[j]
        p, q = marks[left[0]], marks[right[0]]
        if (a["date"], a["tag"], a["rec"]) != (b["date"], b["tag"], b["rec"]) or p["role"] == q["role"]:
            continue
        same_file += 1
        distance, elapsed = abs(a["begin"] - b["begin"]), abs(left[1] - right[1])
        lag_fit += elapsed <= 1
        time_fit += distance <= 120
        both_fit += distance <= 120 and elapsed <= 1
        if distance > 120 or elapsed > 1 or len({i, j, left[0], right[0]}) < 4:
            continue
        payload = (j, right[0], i, left[0]) if p["role"] == 1 else (i, left[0], j, right[0])
        group = a["date"], a["tag"], a["rec"]
        key = (group, distance, elapsed, payload[0], payload[2], payload)
        edges["broad"].append(key)
        smallest, largest = sorted((sum(p["gaps"]), sum(q["gaps"])))
        if (abs(left[2] - right[2]) <= 10 and abs(left[3] - right[3]) <= D(".2")
                and p["n"] == q["n"] and largest <= D("1.25") * smallest
                and abs(left[4][0] - right[4][0]) <= 1 and abs(left[4][1] - right[4][1]) <= 1):
            edges["primary"].append(key)
    selected = {}
    for name, pool in edges.items():
        used = set()
        selected[name] = []
        for *_, lines in sorted(pool):
            if used.isdisjoint(lines):
                selected[name].append(list(lines))
                used.update(lines)
    selected["duration"] = [lines for lines in selected["primary"]
                            if duration_match(marks[lines[0]], marks[lines[2]])]
    waterfall = {"same_file_opposing": same_file, "lag_within_one_second": lag_fit,
                 "onsets_within_120_seconds": time_fit, "both": both_fit}
    return selected, {name: len(pool) for name, pool in edges.items()}, waterfall


def duration_match(a, b):
    short, long = sorted((sum(a["gaps"]), sum(b["gaps"])))
    return long <= D("1.10") * short


def avg(values):
    values = list(values)
    return sum(values, F(0)) / len(values)


def predicted_error(values, training=None):
    training = values if training is None else training
    centers = {day: avg(group) for day, group in training.items()}
    zero, cue, sign = [], [], []
    for day, group in values.items():
        center = median([point for name, point in centers.items() if name != day])
        zero.append(avg(abs(d) for d in group))
        cue.append(avg(abs(d - center) for d in group))
        sign.append(avg(F(1, 2) if d * center == 0 else F(d * center > 0) for d in group))
    return avg(zero), avg(cue), avg(sign)


def evaluate(values):
    zero, cue, _ = predicted_error(values)
    return zero - cue


def compare_panels(scorer, selected, edges, marks):
    def check_number(left, right):
        if abs(float(left) - right) > 1e-12:
            raise ValueError("independent panel score differs")

    all_values = {}
    for name, pairs in selected.items():
        score = scorer["summary"][name]
        dates = Counter(marks[lines[0]]["date"] for lines in pairs)
        files = {(marks[lines[0]]["date"], marks[lines[0]]["tag"], marks[lines[0]]["rec"])
                 for lines in pairs}
        assert (len(pairs), 4 * len(pairs), dates, len(files), edges.get(name)) == (
            score["pairs"], score["marks"], score["dates"], score["files"], score["edges"])
        if len(dates) < 6:
            assert "gain" not in score and name + "_score" not in scorer
            continue
        values = defaultdict(list)
        for lines, case in zip(pairs, scorer[name + "_score"], strict=True):
            a, b = (marks[lines[i]] for i in (0, 2))
            delta = F(a["gaps"][-1]) / F(sum(a["gaps"])) - F(b["gaps"][-1]) / F(sum(b["gaps"]))
            assert case["lines"] == lines and case["date"] == a["date"]
            check_number(delta, case["difference"])
            values[a["date"]].append(delta)
        all_values[name] = values
        for key, metric in zip(("zero", "cue", "sign"), predicted_error(values)):
            check_number(metric, score[key])
        observed = evaluate(values)
        check_number(observed, score["gain"])
        ordered = sorted(values)
        check_number(F(sum(evaluate({day: [sign * d for d in values[day]]
                                     for day, sign in zip(ordered, signs)})
                           >= observed - F("1e-14") for signs in product((-1, 1), repeat=len(ordered))),
                       2 ** len(ordered)), score["p"])
        for day in ordered:
            check_number(evaluate({key: group for key, group in values.items() if key != day}),
                         score["omission"][day])
    if "primary" in all_values and "broad" in all_values:
        for key, metric in zip(("zero", "cue", "sign"),
                               predicted_error(all_values["primary"], all_values["broad"])):
            check_number(metric, scorer["summary"]["broad_predictor_on_primary"][key])


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    parser.add_argument("catalogue", type=Path)
    parser.add_argument("context", type=Path)
    parser.add_argument("--cases", type=Path, required=True)
    args = parser.parse_args()
    for path, expected in zip((args.retag, args.catalogue, args.context), HASHES):
        if sha256(path.read_bytes()).hexdigest() != expected:
            parser.error(f"checksum mismatch: {path.name}")
    marks, per_tag = build_marks(load(args.retag), singleton(load(args.catalogue), "codaNUM2018"))
    context = singleton(load(args.context), "row")
    suspect = ambiguity(marks, per_tag)
    statuses, candidates = {}, {}
    for i, row in marks.items():
        if row["role"] == 1:
            state, features = target_phase(i, marks, per_tag[row["tag"]], suspect, context)
            statuses[str(i)] = state
            if features is not None:
                candidates[i] = features
    selected, edges, diagnostic = pair_support(candidates, marks)
    scorer = json.loads(args.cases.read_text(encoding="utf-8"))
    differences = [i for i in statuses.keys() | scorer["decisions"].keys()
                   if statuses.get(i) != scorer["decisions"].get(i)]
    if differences:
        raise ValueError(f"{len(differences)} target-screen disagreements")
    supplied = {str(i): {"cue": item[0], "class": marks[item[0]]["role"],
                         "date": marks[i]["date"], "rec": marks[i]["rec"], "tag": marks[i]["tag"]}
                for i, item in candidates.items()}
    assert supplied == scorer["features"], "candidate or cue disagreement"
    for name, pairs in selected.items():
        assert scorer[name] == pairs, f"{name} pair mismatch"
    compare_panels(scorer, selected, edges, marks)
    strata = {(marks[i]["date"], marks[i]["tag"], marks[i]["rec"]) for i in candidates}
    dates = {g[0] for g in strata}
    print(json.dumps({"verified_targets": len(statuses), "verified_candidates": len(candidates),
                      "candidate_files": len(strata), "candidate_dates": len(dates),
                      "primary_edges": edges["primary"], "broad_edges": edges["broad"],
                      "coverage_diagnostic": diagnostic}, sort_keys=True))


if __name__ == "__main__":
    main()
