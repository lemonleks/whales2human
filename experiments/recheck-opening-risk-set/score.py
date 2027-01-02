"""Compare two observation times for one next-listed-role forecast."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction as Q
import hashlib
import json
from math import log, log1p
from pathlib import Path
import random
from statistics import mean
import subprocess

import numpy as np


DIGEST = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
PAIRS = "e53c56648399f475e24362a5442157bb6596e90f"
SHARED = "ba595c1890613f6619598b8293ba375d1e04f14f"
REPAIRS = "7138223b62b4a8869ad4e5764afc3c8036bdc17a"
DATES = dict(
    zip(
        "106a 114a 119a 061b 078a 085a 090a 091a 097a 100a 103a 115b 133a 134a".split(),
        "2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 "
        "2015-03-31 2015-04-01 2015-04-07 2015-04-10 2016-04-12 2016-04-24 "
        "2016-05-12 2016-05-13".split(),
        strict=True,
    )
)
TAGS = {f"sw{date[2:4]}_{tag}": date for tag, date in DATES.items()}
TAG_ALIASES = {f"sw{suffix}": f"sw{date[2:4]}_{suffix}" for suffix, date in DATES.items()}
LINKED_DATES = {"2015-03-19", "2015-03-26", "2015-03-31", "2015-04-01"}
FIXED, BUFFER, CAP = Q(".750"), Q(".100"), Q("4.750")
CLEARANCE, GAP = Q(".002"), Q(".015")
MODELS = {"P": 19, "G": 21, "R": 22}


@dataclass(frozen=True)
class Call:
    line: int
    tag: str
    group: tuple
    onset: Q
    role: int
    idn: int
    gaps: tuple
    clicks: tuple
    complete: bool
    disputed: bool

    @property
    def older_usable(self):
        return self.complete and len(self.clicks) >= 3 and min(self.gaps) >= GAP


def number(value):
    try:
        return Q(value)
    except (ValueError, ZeroDivisionError):
        return None


def integer(value):
    n = number(value)
    return n.numerator if n is not None and n.denominator == 1 else 0


def bytes_csv(data):
    return csv.DictReader(data.decode("utf-8-sig").splitlines())


def blob_csv(blob):
    data = subprocess.check_output(["git", "cat-file", "blob", blob])
    pointer = b"blob " + str(len(data)).encode("ascii") + b"\0"
    if hashlib.sha1(pointer + data).hexdigest() != blob:
        raise ValueError("Unexpected pinned file")
    return bytes_csv(data)


def catalogue(path):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("Unexpected S19A release")
    source = dict(enumerate(bytes_csv(data), 2))
    disputed = {int(row["line"]) for row in blob_csv(REPAIRS)}
    for row in blob_csv(SHARED):
        if row["table"] == "S19A":
            disputed.update(int(row[key]) for key in ("line", "other_line"))
    for row in blob_csv(PAIRS):
        if row["table"] != "S19A":
            continue
        a, b = (int(row[key]) for key in ("line", "other_line"))
        if all(number(source[i]["Focal"]) == 1 for i in (a, b)):
            disputed.update((a, b))
    calls = defaultdict(list)
    wearer_ids = defaultdict(set)
    rejected = {}
    seen = set()
    for line, row in source.items():
        tag = TAG_ALIASES.get(row["Tag"], row["Tag"])
        if tag not in TAGS:
            continue
        seen.add(tag)
        onset = number(row["TsTo"])
        if onset is None:
            rejected[tag] = "unorderable tag"
            continue
        focal = number(row["Focal"])
        label = integer(row["Whale"])
        idn = integer(row["IDN"])
        role = 0
        if focal == 1 and label == 1 and idn > 0:
            wearer_ids[tag].add(idn)
            role = 1
        elif focal == 0 and label > 1:
            role = label
        count = integer(row["nClicks"])
        gaps = []
        clicks = [onset]
        for i in range(1, min(count, 41)):
            gap = number(row[f"ICI{i}"])
            if gap is None or gap <= 0:
                break
            gaps.append(gap)
            clicks.append(clicks[-1] + gap)
        calls[tag].append(Call(line, tag, (row["REC"], row["Bout"]), onset, role, idn,
                               tuple(gaps), tuple(clicks), count == len(clicks),
                               line in disputed))
    if seen != TAGS.keys():
        raise ValueError(f"Planned tags missing from release: {sorted(TAGS.keys() - seen)}")
    for tag in TAGS:
        if tag not in rejected and len(wearer_ids[tag]) != 1:
            rejected[tag] = "unresolved wearer"
    for tag in rejected:
        calls.pop(tag, None)
    return calls, rejected


def bounds(tag, onset):
    if tag == "sw14_106a" and onset + CAP >= 30625:
        return False
    return tag != "sw15_091a" or not onset - 30 <= 6432 <= onset + CAP


def after(decision, cap, other, anchor):
    if not other:
        return "no mark by cap", None
    first = other[0]
    if first.onset <= decision:
        return "mark by decision", None
    if first.onset > cap:
        return "no mark by cap", None
    if len(other) != 1:
        return "tied target", None
    if not all(first.group):
        return "unknown target group", None
    if first.group != anchor.group:
        return "different target group", None
    if first.disputed or first.role == 0:
        return "uncertain target source", None
    if first.role not in (1, anchor.role):
        return "third target role", None
    return "scored endpoint", int(first.role == 1)


def competition(calls, issue, marks, mark_times):
    for call in calls:
        for t in call.clicks[:3]:
            lo = bisect_left(mark_times, t - CLEARANCE)
            hi = bisect_right(mark_times, min(t + CLEARANCE, issue))
            if any(line != call.line for _, line in marks[lo:hi]):
                return True
    return False


def history(anchor, rows, latest_a, last_b, issue):
    a = anchor.role
    features = []
    for role, last, interval in (
        (a, latest_a, anchor.onset - latest_a.onset),
        (1, last_b[-1], last_b[-1].onset - last_b[-2].onset),
    ):
        age = issue - last.onset
        features.extend(log(gap) for gap in last.gaps[:2])
        features.extend(map(log1p, (age, interval, abs(age - interval))))
        for width in (10, 30):
            features.append(log1p(sum(row.role == role and row.onset >= issue - width
                                       for row in (*rows, anchor))))
    run = 1
    for row in reversed(rows):
        if row.role != a:
            break
        run += 1
    features.extend((log1p(run), float(rows[-1].role == a), log1p(len(rows)),
                     log1p(issue - rows[0].onset), log1p(issue - anchor.onset)))
    return features


def view(anchor, rows, earlier_a, earlier_b, next_rows, issue, marks, mark_times):
    if issue is None:
        return {"cue": "no usable issue time", "end": "no decision", "y": None}
    onset = anchor.onset
    if len(anchor.clicks) < 3:
        cue = "no third mark"
    elif anchor.clicks[2] > issue:
        cue = "third pending"
    elif anchor.clicks[2] + BUFFER > issue:
        cue = "buffer pending"
    elif min(anchor.gaps[:2]) < GAP:
        cue = "invalid anchor gaps"
    elif competition((anchor, earlier_a), issue, marks, mark_times):
        cue = "prefix conflict"
    else:
        cue = "cue available"
    end, y = after(issue, onset + CAP, next_rows, anchor)
    output = {"cue": cue, "end": end, "y": y, "issue": str(issue)}
    if end == "scored endpoint":
        features = history(anchor, rows, earlier_a, earlier_b, issue)
        if cue == "cue available":
            current, prior = anchor.gaps[:2], earlier_a.gaps[:2]
            repeat = int(all(Q(".80") * p <= c <= Q("1.25") * p
                             for c, p in zip(current, prior, strict=True)))
            features.extend(log(gap) for gap in current)
            features.append(repeat)
        output["x"] = features
    return output


def enumerate_cases(calls):
    rows = []
    flow = defaultdict(Counter)
    for tag, unsorted in calls.items():
        date = TAGS[tag]
        ordered = sorted(unsorted, key=lambda a: (a.onset, a.line))
        times = [row.onset for row in ordered]
        counts = Counter(times)
        marks = sorted((t, row.line) for row in ordered for t in row.clicks)
        mark_times = [t for t, _ in marks]
        for i, anchor in enumerate(ordered):
            if anchor.role <= 1:
                continue
            s = anchor.onset
            reason = None
            local = ordered[bisect_left(times, s - 30):i]
            prior = [row for row in local if row.group == anchor.group]
            if anchor.disputed or not all(anchor.group) or counts[s] != 1:
                reason = "anchor source, group or tie"
            elif not bounds(tag, s):
                reason = "attachment or clock window"
            elif any(row.onset >= s - 3 and (not row.complete or row.clicks[-1] >= s)
                     for row in local):
                reason = "earlier active or unresolved"
            elif any(row.disputed or not row.older_usable or counts[row.onset] != 1
                     or row.role not in (1, anchor.role) or row.clicks[-1] >= s
                     for row in prior):
                reason = "ambiguous or active prefix"
            older_a = [row for row in prior if row.role == anchor.role]
            older_b = [row for row in prior if row.role == 1]
            if reason is None and (not older_a or len(older_b) < 2):
                reason = "insufficient prefix"
            if reason is not None:
                flow[date][reason] += 1
                continue
            flow[date]["base prefix eligible"] += 1
            k = i + 1
            next_rows = ordered[k:bisect_right(times, times[k])] if k < len(times) else []
            issue = anchor.clicks[2] + BUFFER if len(anchor.clicks) >= 3 else None
            record = {
                "anchor": anchor.line, "date": date, "tag": tag, "rec": anchor.group[0],
                "bout": anchor.group[1], "onset": str(s), "role": anchor.role,
                "prior": [row.line for row in prior], "target": [row.line for row in next_rows],
                "target_onset": str(next_rows[0].onset) if next_rows else None,
            }
            for key, d in (("F", s + FIXED), ("V", issue)):
                record[key] = view(anchor, prior, older_a[-1], older_b, next_rows,
                                   d, marks, mark_times)
                flow[date][key + " cue: " + record[key]["cue"]] += 1
                flow[date][key + " endpoint: " + record[key]["end"]] += 1
            if next_rows and issue is not None:
                t = next_rows[0].onset
                if issue < t <= s + FIXED:
                    flow[date]["target after V by F"] += 1
                elif s + FIXED < t <= issue and t <= s + CAP:
                    flow[date]["target after F by V within cap"] += 1
            if scored(record, "F") and scored(record, "V"):
                if record["F"]["y"] != record["V"]["y"] or len(next_rows) != 1:
                    raise ValueError("Nonidentical common outcome")
            rows.append(record)
    return rows, dict(sorted(flow.items()))


def scored(row, clock):
    return row[clock]["end"] == "scored endpoint" and row[clock]["cue"] == "cue available"


def sigmoid(z):
    return np.exp(-np.logaddexp(0.0, -z))


def held_predictions(rows, clock, models):
    buckets = Counter(row["date"] for row in rows)
    folds = {}
    predictions = {}
    for date in sorted(buckets):
        train = [row for row in rows if row["date"] != date]
        test = [row for row in rows if row["date"] == date]
        y = np.array([row[clock]["y"] for row in train], dtype=float)
        if len(set(y)) != 2:
            continue
        weights = np.array([1 / ((len(buckets) - 1) * buckets[row["date"]]) for row in train])
        fold = {}
        for model in models:
            n = MODELS[model]
            train_x = np.array([row[clock]["x"][:n] for row in train])
            test_x = np.array([row[clock]["x"][:n] for row in test])
            center = weights @ train_x
            scale = np.sqrt(weights @ (train_x - center) ** 2)
            scale[scale <= 1e-12] = 1
            design = np.column_stack((np.ones(len(train)), (train_x - center) / scale))
            target = np.column_stack((np.ones(len(test)), (test_x - center) / scale))
            learning_rate = 1 / (1 + .25 * (weights @ np.sum(design ** 2, axis=1)))
            beta = np.zeros(n + 1)
            for _ in range(10000):
                gradient = design.T @ (weights * (sigmoid(design @ beta) - y))
                gradient[1:] += beta[1:]
                if max(abs(gradient)) <= 1e-9:
                    break
                beta -= learning_rate * gradient
            else:
                raise RuntimeError(f"Fit failed: {clock} {date} {model}")
            if model == "R":
                fold["repeat_slope"] = float(beta[-1])
            forecast = sigmoid(target @ beta)
            for row, probability in zip(test, forecast, strict=True):
                predictions.setdefault(row["anchor"], {})[model] = float(probability)
        folds[date] = fold
    return predictions, folds


def quantile(ordered, p):
    position = (len(ordered) - 1) * p
    lo = int(position)
    return ordered[lo] + (position - lo) * (ordered[lo + 1] - ordered[lo])


def uncertainty(values):
    if not values:
        return None
    rng = random.Random(73)
    draws = sorted(mean(rng.choices(values, k=len(values))) for _ in range(10000))
    return [quantile(draws, .025), quantile(draws, .975)]


def loss_table(rows, clock, predictions):
    by_date = defaultdict(lambda: defaultdict(list))
    for row in rows:
        for key, p in predictions.get(row["anchor"], {}).items():
            by_date[row["date"]][key].append((p - row[clock]["y"]) ** 2)
    result = {}
    for date, models in sorted(by_date.items()):
        measures = {model: mean(errors) for model, errors in models.items()}
        if "R" in measures:
            measures["G-R"] = measures["G"] - measures["R"]
            measures["P-G"] = measures["P"] - measures["G"]
        result[date] = measures
    return result


def summarize(by_date, intervals=True):
    if not by_date:
        return {}
    summary = {}
    for model in next(iter(by_date.values())):
        values = [measures[model] for measures in by_date.values()]
        entry = {"mean": mean(values)}
        if intervals:
            entry["interval"] = uncertainty(values)
        if len(values) > 1:
            omit = [mean(values[:i] + values[i+1:]) for i in range(len(values))]
            entry["omit_range"] = [min(omit), max(omit)]
        summary[model] = entry
    return summary


def support(rows, clock):
    by_date = defaultdict(list)
    for row in rows:
        by_date[row["date"]].append((row[clock]["y"], int(row[clock]["x"][-1])))
    joint_dates = 0
    for pairs in by_date.values():
        labels, repeats = map(Counter, zip(*pairs))
        joint_dates += min(labels[0], labels[1]) >= 2 and len(repeats) == 2
    ys = Counter(row[clock]["y"] for row in rows)
    rs = Counter(int(row[clock]["x"][-1]) for row in rows)
    return {"n": len(rows), "dates": len(by_date), "joint_dates": joint_dates,
            "label_counts": dict(ys), "repeat_counts": dict(rs),
            "floor": len(rows) >= 30 and min(ys[0], ys[1], rs[0], rs[1]) >= 6 and joint_dates >= 3}


def panel(rows, clock, models="PGR", intervals=True):
    predictions, folds = held_predictions(rows, clock, models)
    by_date = loss_table(rows, clock, predictions)
    result = {"by_date": by_date, "summary": summarize(by_date, intervals), "folds": folds}
    if "R" in models:
        result["support"] = support(rows, clock)
    return result, predictions


def analyze(path):
    calls, rejected = catalogue(path)
    cases, flow = enumerate_cases(calls)
    panels = {clock: [row for row in cases if scored(row, clock)] for clock in ("F", "V")}
    common = [row for row in panels["F"] if scored(row, "V")]
    subsets = {key: Counter(row[clock]["y"] for row in panel_rows)
               for key, clock, panel_rows in (
                   ("common", "F", common),
                   ("F_only", "F", [row for row in panels["F"] if not scored(row, "V")]),
                   ("V_only", "V", [row for row in panels["V"] if not scored(row, "F")]),
               )}
    score = {}
    private = {}
    for clock in ("F", "V"):
        for name, rows in (("native", panels[clock]), ("common", common)):
            result, probabilities = panel(rows, clock)
            score[clock + "_" + name] = result
            private[clock + "_" + name] = probabilities
        native = private[clock + "_native"]
        on_common = loss_table(common, clock, native)
        same_dates = {d: s for d, s in score[clock + "_native"]["by_date"].items()
                      if d in on_common}
        score[clock + "_selection"] = {"on_common": summarize(on_common, False),
                                        "native_on_common_dates": summarize(same_dates, False)}
    for clock in ("F", "V"):
        date_counts = Counter(row["date"] for row in common)
        largest = min(date_counts, key=lambda d: (-date_counts[d], d)) if date_counts else None
        for name, dates in (("largest", {largest}), ("linked", LINKED_DATES)):
            rows = [row for row in common if row["date"] not in dates]
            score[clock + "_drop_" + name] = panel(rows, clock, intervals=False)[0]
    p_rows = [row for row in cases if row["F"]["end"] == "scored endpoint"]
    score["F_prior_all"], private["F_prior_all"] = panel(p_rows, "F", "P")
    for key, cues in (
        ("unavailable", {"no third mark", "third pending", "buffer pending"}),
        ("conflict", {"prefix conflict"}),
        ("invalid", {"invalid anchor gaps"}),
    ):
        subset = [row for row in p_rows if row["F"]["cue"] in cues]
        dates = loss_table(subset, "F", private["F_prior_all"])
        score["F_prior_" + key] = {"n": len(subset), "by_date": dates, "summary": summarize(dates)}
    fc, vc = (score[key]["by_date"] for key in ("F_common", "V_common"))
    diff = {date: {"V-F": vc[date]["G-R"] - fc[date]["G-R"]} for date in fc.keys() & vc.keys()}
    score["common_clock_difference"] = {"by_date": dict(sorted(diff.items())),
                                         "summary": summarize(dict(sorted(diff.items())))}
    uses = {
        clock: {"targets": len({tuple(row["target"]) for row in rows}),
                "prior": len({line for row in rows for line in row["prior"]}),
                "groups": len({(row["tag"], row["rec"], row["bout"]) for row in rows})}
        for clock, rows in (*panels.items(), ("C", common))
    }
    statuses = Counter((row["F"]["cue"], row["F"]["end"], row["V"]["cue"], row["V"]["end"])
                       for row in cases)
    result = {"flow": flow, "tag_exclusions": rejected, "subsets": subsets, "uses": uses,
              "statuses": [[*keys, n] for keys, n in sorted(statuses.items())], "scores": score}
    return result, {"rows": cases, "predictions": private}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input", type=Path)
    cli.add_argument("--cases", type=Path)
    cli.add_argument("--summary", type=Path)
    args = cli.parse_args()
    result, cases = analyze(args.input)
    for key in ("F_native", "V_native", "F_common", "V_common"):
        entry = result["scores"][key]
        losses = entry["summary"]
        status = entry["support"]
        values = " ".join(f"{model}={losses[model]['mean']:.9f}" for model in ("P", "G", "R", "G-R")
                          if model in losses)
        print(f"{key}: n={status['n']} dates={status['dates']} floor={status['floor']} {values}")
    print("NEXT-ROLE SUBSETS", json.dumps(result["subsets"], sort_keys=True))
    if args.cases:
        args.cases.write_text(json.dumps(cases, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if args.summary:
        args.summary.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
