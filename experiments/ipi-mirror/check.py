#!/usr/bin/env python3
"""Independent standard-library arithmetic for experiments/ipi-mirror/plan.md."""

import argparse
import csv
import hashlib
import itertools
import math
import random
import re
import statistics
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal, localcontext
from pathlib import Path

EXPECTED_SHA256 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
EFFECT = Decimal("1.005").ln()
SEED = 20261224
IPI_COLUMNS = [f"IPI{i}" for i in range(1, 41)]
ICI_COLUMNS = [f"ICI{i}" for i in range(1, 41)]

DEVELOPMENT = [
    ("2014-04-16", "sw106a"),
    ("2014-04-24", "sw114b"),
    ("2014-04-29", "sw119b"),
    ("2015-03-02", "sw061b"),
    ("2015-03-19", "sw078a"),
    ("2015-03-26", "sw085a"),
    ("2015-03-31", "sw090b"),
]
LATER = [
    ("2015-04-01", "sw091b"),
    ("2015-04-07", "sw097a"),
    ("2015-04-10", "sw100b"),
    ("2016-04-24", "sw115b"),
    ("2016-05-12", "sw133b"),
    ("2016-05-13", "sw134a"),
    ("2016-04-12", "sw103a"),
]
EXCLUDED = {
    "sw106a": "excluded before sequence construction: reported large within-label IPI jumps",
    "sw103a": "excluded before sequence construction: reported large within-label IPI jumps",
    "sw133b": "excluded before sequence construction: lacks wearer flags",
}


def canonical_date(value):
    # The source spells March and May in Hebrew on some rows.
    value = value.replace("מרץ", "03").replace("מאי", "05")
    return datetime.strptime(value, "%d-%m-%Y").strftime("%Y-%m-%d")


def decimal_or_none(value):
    try:
        result = Decimal(value.strip())
    except Exception:
        return None
    return result if result.is_finite() else None


def median_decimal(values):
    values = sorted(values)
    middle = len(values) // 2
    if len(values) % 2:
        return values[middle]
    return (values[middle - 1] + values[middle]) / Decimal(2)


def focal_or_none(value):
    number = decimal_or_none(value)
    return int(number) if number in (Decimal(0), Decimal(1)) else None


def load_rows(path):
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    if digest.hexdigest() != EXPECTED_SHA256:
        raise ValueError(f"SHA-256 mismatch: {digest.hexdigest()}")
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as stream:
        for raw_index, raw in enumerate(csv.DictReader(stream), 1):
            start = decimal_or_none(raw["TsTo"])
            duration = decimal_or_none(raw["Duration"])
            ipis = []
            for column in IPI_COLUMNS:
                value = decimal_or_none(raw[column])
                if value is not None and Decimal(0) < value < Decimal(20):
                    ipis.append(value)
            focal = focal_or_none(raw["Focal"])
            row = {
                "raw_index": raw_index,
                "tag": raw["Tag"],
                "rec": raw["REC"],
                "date": canonical_date(raw["Date"]),
                "source_date": raw["Date"],
                "start": start,
                "duration": duration,
                "end": start + duration if start is not None and duration is not None else None,
                "focal": focal,
                "nclicks": decimal_or_none(raw["nClicks"]),
                "ipis": ipis,
                "ipi": median_decimal(ipis) if len(ipis) >= 3 else None,
                "icis": [decimal_or_none(raw[column]) for column in ICI_COLUMNS],
            }
            row["retained"] = (
                row["start"] is not None
                and row["duration"] is not None
                and row["duration"] > 0
                and row["focal"] is not None
                and row["ipi"] is not None
            )
            rows.append(row)
    return rows


def dual_credit_screen(all_rows, dates):
    """Flag every focal row having at least one literal matching cross-tag row."""
    flagged = set()
    matching_pairs = []
    by_date = defaultdict(list)
    for row in all_rows:
        if row["date"] in dates and row["focal"] == 1 and row["nclicks"] is not None and row["nclicks"] >= 2:
            by_date[row["date"]].append(row)
    for date, rows in sorted(by_date.items()):
        by_clicks = defaultdict(list)
        for row in rows:
            by_clicks[row["nclicks"]].append(row)
        for nclicks, group in sorted(by_clicks.items()):
            for left_index, left in enumerate(group):
                for right in group[left_index + 1:]:
                    if left["tag"] == right["tag"]:
                        continue
                    common = 0
                    for a, b in zip(left["icis"], right["icis"]):
                        if a is not None and b is not None and a > 0 and b > 0:
                            common += 1
                            if abs(a - b) > Decimal("0.002"):
                                break
                    else:
                        if common:
                            flagged.add(left["raw_index"])
                            flagged.add(right["raw_index"])
                            matching_pairs.append((date, left["raw_index"], right["raw_index"], common))
    return flagged, matching_pairs


def locator(sequence):
    return (
        f"{sequence['date']}|{sequence['tag']}|{sequence['rec']}|triple={sequence['ordinal']}|"
        f"B1row={sequence['b1']['raw_index']},Arow={sequence['a']['raw_index']},B2row={sequence['b2']['raw_index']}"
    )


def make_sequences(rows, split, all_rows):
    split_rows = [row for row in rows if (row["date"], row["tag"]) in split]
    dates = {date for date, tag in split}
    dual_flags, dual_pairs = dual_credit_screen(all_rows, dates)
    groups = defaultdict(list)
    for row in split_rows:
        groups[(row["date"], row["tag"], row["rec"])].append(row)

    sequences = []
    audits = []
    funnels = {}
    for date, tag in split:
        selected = [row for row in split_rows if row["date"] == date and row["tag"] == tag]
        all_date = [row for row in all_rows if row["date"] == date]
        invalid_ipi = sum(len(row["ipis"]) < 3 for row in selected)
        invalid_focal = sum(row["focal"] is None for row in selected)
        invalid_duration = sum(row["duration"] is None or row["duration"] <= 0 for row in selected)
        invalid_start = sum(row["start"] is None for row in selected)
        funnel = {
            "date": date,
            "tag": tag,
            "raw_primary_rows": len(selected),
            "raw_all_documented_tag_rows": len(all_date),
            "source_date_spellings": sorted({row["source_date"] for row in all_date}),
            "unusable_ipi": invalid_ipi,
            "unusable_focal": invalid_focal,
            "unusable_duration": invalid_duration,
            "unusable_start": invalid_start,
            "unusable_union": sum(not row["retained"] for row in selected),
            "retained": sum(row["retained"] for row in selected),
            "focal_triples": 0,
            "overlap_or_horizon_failures": 0,
            "strict_overlap_failures": 0,
            "horizon_failures": 0,
            "dual_credit_exclusions": 0,
            "insufficient_decoys": 0,
            "scored": 0,
            "excluded_intervening_all_triples": 0,
            "excluded_intervening_scored": 0,
            "dual_flagged_primary_focal_rows": sum(row["raw_index"] in dual_flags for row in selected if row["focal"] == 1),
            "dual_flagged_all_tag_focal_rows": sum(row["raw_index"] in dual_flags for row in all_date if row["focal"] == 1),
            "dual_matching_pairs": sum(pair[0] == date for pair in dual_pairs),
            "excluded_before_sequences": EXCLUDED.get(tag),
        }
        funnels[(date, tag)] = funnel
        if tag in EXCLUDED:
            continue

        recs = [row for row in selected if row["retained"]]
        by_rec = defaultdict(list)
        for row in recs:
            by_rec[row["rec"]].append(row)
        for rec, retained in sorted(by_rec.items()):
            retained.sort(key=lambda row: (row["start"], row["raw_index"]))
            raw_group = sorted(groups[(date, tag, rec)], key=lambda row: (row["start"] or Decimal(0), row["raw_index"]))
            excluded_between = {}
            for i, b1 in enumerate(retained):
                for j in range(i + 2, len(retained)):
                    b2 = retained[j]
                    count = sum(
                        not row["retained"]
                        and row["start"] is not None
                        and b1["start"] < row["start"] < b2["start"]
                        for row in raw_group
                    )
                    excluded_between[(b1["raw_index"], b2["raw_index"])] = count
            for i in range(len(retained) - 2):
                b1, a, b2 = retained[i:i + 3]
                if (b1["focal"], a["focal"], b2["focal"]) != (1, 0, 1):
                    continue
                ordinal = funnel["focal_triples"] + 1
                funnel["focal_triples"] += 1
                removed = excluded_between[(b1["raw_index"], b2["raw_index"])]
                funnel["excluded_intervening_all_triples"] += removed
                base = {
                    "date": date, "tag": tag, "rec": rec, "ordinal": ordinal,
                    "b1": b1, "a": a, "b2": b2, "excluded_intervening": removed,
                }
                overlap = not (b1["end"] < a["start"] and a["end"] < b2["start"])
                horizon = b2["start"] - b1["end"] > 60
                if overlap or horizon:
                    funnel["overlap_or_horizon_failures"] += 1
                    funnel["strict_overlap_failures"] += int(overlap)
                    funnel["horizon_failures"] += int(horizon)
                    audits.append((base, f"EXCLUDED timing overlap={int(overlap)} horizon={int(horizon)} excluded_intervening={removed}", None))
                    continue
                if b1["raw_index"] in dual_flags or b2["raw_index"] in dual_flags:
                    funnel["dual_credit_exclusions"] += 1
                    audits.append((base, f"EXCLUDED dual_credit B1={int(b1['raw_index'] in dual_flags)} B2={int(b2['raw_index'] in dual_flags)} excluded_intervening={removed}", None))
                    continue
                decoys = [
                    row for row in retained
                    if row["raw_index"] != a["raw_index"]
                    and row["focal"] == 0
                    and a["nclicks"] is not None
                    and row["nclicks"] is not None
                    and abs(row["nclicks"] - a["nclicks"]) <= 1
                    and abs(row["start"] - a["start"]) >= 120
                ]
                if len(decoys) < 3:
                    funnel["insufficient_decoys"] += 1
                    audits.append((base, f"EXCLUDED insufficient_decoys n={len(decoys)} excluded_intervening={removed}", None))
                    continue
                base["decoys"] = decoys
                sequences.append(base)
                funnel["scored"] += 1
                funnel["excluded_intervening_scored"] += removed
                audits.append((base, f"SCORED decoys={len(decoys)} excluded_intervening={removed}", None))
    return sequences, audits, funnels, dual_flags, dual_pairs


def separation(x, a):
    return abs((x / a).ln())


def improvement(b, a, other):
    return separation(b, a) - separation(other, a)


def score_sequences(sequences, reverse=False, minimum_readings=3):
    scored = []
    for sequence in sequences:
        b1, a, b2 = sequence["b1"], sequence["a"], sequence["b2"]
        if min(len(b1["ipis"]), len(a["ipis"]), len(b2["ipis"])) < minimum_readings:
            continue
        if reverse:
            b1, b2 = b2, b1
        actual = improvement(b1["ipi"], a["ipi"], b2["ipi"])
        decoy_values = [improvement(b1["ipi"], decoy["ipi"], b2["ipi"]) for decoy in sequence["decoys"]]
        decoy_median = median_decimal(decoy_values)
        item = dict(sequence)
        delta = actual - decoy_median
        if abs(delta) < Decimal("1e-40"):
            delta = Decimal(0)
        item.update({"actual": actual, "decoy_median": decoy_median, "delta": delta})
        scored.append(item)
    return scored


def mean_decimal(values):
    return sum(values, Decimal(0)) / Decimal(len(values))


def date_means(scored, field="delta"):
    by_date = defaultdict(list)
    for sequence in scored:
        by_date[sequence["date"]].append(sequence[field])
    return {date: mean_decimal(values) for date, values in sorted(by_date.items())}


def sign_flip_distribution(values):
    values = list(values)
    if len(values) > 20:
        rng = random.Random(SEED)
        return [mean_decimal([value if rng.randrange(2) else -value for value in values]) for _ in range(2000)]
    return [mean_decimal([value if mask & (1 << i) else -value for i, value in enumerate(values)])
            for mask in range(1 << len(values))]


def nearest_rank_95(distribution):
    ordered = sorted(distribution)
    return ordered[math.ceil(Decimal("0.95") * len(ordered)) - 1]


def inference(scored):
    dates = date_means(scored)
    overall = mean_decimal(list(dates.values())) if dates else None
    distribution = sign_flip_distribution(dates.values()) if dates else []
    if overall is not None and overall > 0:
        tail = sum(value >= overall for value in distribution)
    else:
        tail = sum(value <= overall for value in distribution) if overall is not None else 0
    return {
        "dates": dates,
        "overall": overall,
        "distribution": distribution,
        "p_numerator": tail,
        "p_denominator": len(distribution),
        "p": Decimal(tail) / Decimal(len(distribution)) if distribution else None,
        "q95": nearest_rank_95(distribution) if distribution else None,
    }


def deletion_stats(scored):
    dates = sorted({sequence["date"] for sequence in scored})
    result = {}
    for date in dates:
        remaining = [sequence for sequence in scored if sequence["date"] != date]
        result[date] = inference(remaining)["overall"] if remaining else None
    counts = Counter(sequence["date"] for sequence in scored)
    largest_n = max(counts.values(), default=0)
    largest_dates = [date for date in dates if counts[date] == largest_n]
    return result, largest_dates


def wins_ties_losses(values):
    return (sum(value > 0 for value in values), sum(value == 0 for value in values), sum(value < 0 for value in values))


def fmt(value):
    if value is None:
        return "NA"
    if isinstance(value, Decimal):
        return f"{value:.15f}"
    return str(value)


def print_inference(label, scored):
    result = inference(scored)
    actual_values = [sequence["actual"] for sequence in scored]
    delta_values = [sequence["delta"] for sequence in scored]
    raw_overall = mean_decimal(list(date_means(scored, "actual").values())) if scored else None
    print(f"[{label}]")
    print(f"sequences={len(scored)} dates={len(result['dates'])}")
    print("date_Delta=" + ",".join(f"{date}:{fmt(value)}" for date, value in result["dates"].items()))
    print("date_raw_I=" + ",".join(f"{date}:{fmt(value)}" for date, value in date_means(scored, "actual").items()))
    print("per_tag_counts=" + ",".join(f"{tag}:{n}" for tag, n in sorted(Counter(s["tag"] for s in scored).items())))
    print(f"equal_date_raw_I={fmt(raw_overall)}")
    print(f"equal_date_Delta={fmt(result['overall'])}")
    print(f"raw_I_wins_ties_losses={wins_ties_losses(actual_values)}")
    print(f"Delta_wins_ties_losses={wins_ties_losses(delta_values)}")
    print(f"sign_flip_support_p={result['p_numerator']}/{result['p_denominator']}={fmt(result['p'])}")
    print(f"sign_flip_q95_nearest_rank={fmt(result['q95'])}")
    deletions, largest = deletion_stats(scored)
    print("date_deletions=" + ",".join(f"{date}:{fmt(value)}" for date, value in deletions.items()))
    print("largest_date_deletions=" + ",".join(f"{date}:{fmt(deletions[date])}" for date in largest))
    return result, raw_overall, deletions


def print_extremes(scored):
    for field in ("delta", "actual"):
        positive = [sequence for sequence in scored if sequence[field] > 0]
        negative = [sequence for sequence in scored if sequence[field] < 0]
        for label, candidates, function in (
            ("largest_positive", positive, max),
            ("largest_negative", negative, min),
        ):
            if candidates:
                sequence = function(candidates, key=lambda item: item[field])
                print(f"{field}_{label}={locator(sequence)} score={fmt(sequence[field])}")
            else:
                print(f"{field}_{label}=NONE")


def run_power(development_scored):
    # A centered null uses random signs on the observed absolute date effects.
    # The alternative adds log(1.005) to every signed date effect. No dates or
    # sequences are resampled, so each date's observed sequence count is fixed.
    observed = date_means(development_scored)
    dates = list(observed)
    magnitudes = [abs(observed[date]) for date in dates]
    sizes = [sum(sequence["date"] == date for sequence in development_scored) for date in dates]
    rng = random.Random(SEED)
    counts = Counter()
    examples = []
    for replicate in range(2000):
        signs = [1 if rng.randrange(2) else -1 for _ in dates]
        null_values = [sign * magnitude for sign, magnitude in zip(signs, magnitudes)]
        alt_values = [value + EFFECT for value in null_values]
        for label, values in (("null", null_values), ("alternative", alt_values)):
            simulated = []
            for date, size, value in zip(dates, sizes, values):
                simulated.extend({"date": date, "delta": value, "actual": EFFECT} for _ in range(size))
            result = inference(simulated)
            deletions, _ = deletion_stats(simulated)
            gates = (
                result["overall"] >= EFFECT
                and result["p"] <= Decimal("0.05")
                and all(value > 0 for value in deletions.values())
            )
            if label == "null":
                counts["zero_effect_false_positives"] += int(gates)
            else:
                counts["detections_at_useful_effect"] += int(gates)
                counts["alternative_effect_gate_failures"] += int(result["overall"] < EFFECT)
                counts["alternative_p_gate_failures"] += int(result["p"] > Decimal("0.05"))
                counts["alternative_deletion_gate_failures"] += int(any(value <= 0 for value in deletions.values()))
            if label == "alternative" and result["q95"] < EFFECT:
                counts["unsupported_replicates"] += 1
        if not all(math.isfinite(float(value)) for value in null_values + alt_values):
            counts["numerical_failures"] += 1
    print("[development_power_before_later]")
    print(f"seed={SEED} replicates=2000 date_sequence_sizes={list(zip(dates, sizes))}")
    print("centering=random signs on absolute observed date Delta values; alternative adds log(1.005) to each date")
    print("detection_gates=equal-date Delta>=effect, exact sign-flip p<=.05, every date deletion>0 (sample/raw-I gates held at observed pass)")
    for key in (
        "zero_effect_false_positives", "detections_at_useful_effect", "unsupported_replicates",
        "alternative_effect_gate_failures", "alternative_p_gate_failures", "alternative_deletion_gate_failures",
        "numerical_failures",
    ):
        print(f"{key}={counts[key]}/2000={fmt(Decimal(counts[key]) / 2000)}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("data", type=Path, help="directory containing S19A/dswp-2014-2016-retagged-maor-2025.csv")
    parser.add_argument("--split", choices=("development", "later"), required=True)
    args = parser.parse_args()
    split = DEVELOPMENT if args.split == "development" else LATER
    with localcontext() as context:
        context.prec = 60
        rows = load_rows(args.data / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv")
        sequences, audits, funnels, dual_flags, dual_pairs = make_sequences(rows, split, rows)
        scored = score_sequences(sequences)
        print(f"split={args.split}")
        print(f"sha256={EXPECTED_SHA256}")
        print(f"effect_log_1_005={fmt(EFFECT)}")
        print("date_normalization=מרץ->03 (March), מאי->05 (May); ISO dates used for grouping")
        print("dual_credit_rule=all raw focal rows on each split date, all documented tags, equal nClicks>=2, >=1 common positive ICI, every common positive pair within 0.002 seconds (2ms)")
        print("numerical_tie_rule=abs(Delta)<1e-40 canonicalized to exact zero")
        print("support_tail_rule=for observed mean>0 count sign flips>=observed; otherwise count sign flips<=observed")
        print("percentile_rule=nearest-rank 95th percentile of exact whole-date sign-flip means")
        print("[funnels]")
        for key in split:
            funnel = funnels[key]
            print(" ".join(f"{name}={value}" for name, value in funnel.items()))
        print(f"dual_flagged_rows_total={len(dual_flags)} dual_matching_pairs_total={len(dual_pairs)}")
        print("[candidate_audit]")
        for sequence, status, _ in audits:
            print(f"{locator(sequence)} {status}")
        print("[sequence_scores]")
        for sequence in scored:
            print(f"{locator(sequence)} nIPI_B1={len(sequence['b1']['ipis'])} nIPI_A={len(sequence['a']['ipis'])} nIPI_B2={len(sequence['b2']['ipis'])} decoys={len(sequence['decoys'])} excluded_intervening={sequence['excluded_intervening']} raw_I={fmt(sequence['actual'])} decoy_median_I={fmt(sequence['decoy_median'])} Delta={fmt(sequence['delta'])}")
        result, raw_overall, deletions = print_inference("primary", scored)
        enough = len(scored) >= 50 and len(result["dates"]) >= 5
        gates = {
            "at_least_50_sequences_and_5_dates": enough,
            "raw_I_positive": raw_overall is not None and raw_overall > 0,
            "Delta_at_least_effect": result["overall"] is not None and result["overall"] >= EFFECT,
            "sign_flip_p_at_most_0_05": result["p"] is not None and result["p"] <= Decimal("0.05"),
            "all_single_date_deletions_positive": bool(deletions) and all(value > 0 for value in deletions.values()),
        }
        print("development_or_transfer_gates=" + ",".join(f"{key}:{int(value)}" for key, value in gates.items()))
        print(f"all_gates={int(all(gates.values()))}")
        print_extremes(scored)
        reverse = score_sequences(sequences, reverse=True)
        print_inference("reverse_control", reverse)
        strict = score_sequences(sequences, minimum_readings=6)
        print_inference("six_readings_control", strict)
        both_close = sum(
            abs(sequence["b1"]["ipi"] / sequence["a"]["ipi"] - 1) < Decimal("0.02")
            and abs(sequence["b2"]["ipi"] / sequence["a"]["ipi"] - 1) < Decimal("0.02")
            for sequence in scored
        )
        b1_close = sum(abs(sequence["b1"]["ipi"] / sequence["a"]["ipi"] - 1) < Decimal("0.02") for sequence in scored)
        b2_close = sum(abs(sequence["b2"]["ipi"] / sequence["a"]["ipi"] - 1) < Decimal("0.02") for sequence in scored)
        print(f"within_2_percent_actual_A=B1:{b1_close},B2:{b2_close},both:{both_close},total:{len(scored)}")
        if args.split == "development":
            run_power(scored)


if __name__ == "__main__":
    main()
