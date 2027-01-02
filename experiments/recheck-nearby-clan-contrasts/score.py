"""Score the frozen S02 within-date contrast comparison using Python 3.11+."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from hashlib import sha256
from itertools import combinations
import json
import math
from pathlib import Path
import random
from statistics import fmean

DIGEST = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
CLANS = set("FP PALI PO REG RI SH SI".split())
SEED = 48261226


def mean_vector(vectors):
    return tuple(fmean(coordinate) for coordinate in zip(*vectors, strict=True))


def present(value):
    return value.strip() not in ("", "#N/A")


def read_rows(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("S02 v2 digest mismatch")
    assignments, repertoire_contexts, raw = defaultdict(set), defaultdict(set), []
    refusals = []
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for line, row in enumerate(csv.DictReader(handle), 2):
            day, year, area, clan, code, number = (
                row[name].strip() for name in
                ("date", "year", "loc", "clan_name", "grpvar", "coda_number")
            )
            try:
                parsed = date.fromisoformat(day)
                valid_day = parsed.isoformat() == day and year == day[:4]
            except ValueError:
                valid_day = False
            if not valid_day or not present(area) or clan not in CLANS:
                refusals.append((line, "date or assignment", day, area, clan, code))
                continue
            assignments[day].add((area, clan))
            if present(code):
                repertoire_contexts[code].add((year, area, clan))
            if not present(code) or not present(number):
                refusals.append((line, "missing key", day, area, clan, code))
                continue
            raw.append((line, day, area, clan, code, number, row))
    return assignments, repertoire_contexts, raw, refusals


def call_vectors(path):
    assignments, contexts, raw, refusals = read_rows(path)
    by_key = defaultdict(list)
    for line, day, area, clan, code, number, row in raw:
        if len(assignments[day]) > 1 or len(contexts[code]) > 1:
            refusals.append((line, "ambiguous date or repertoire", day, area, clan, code))
            continue
        by_key[day, code, number].append((line, area, clan, row))

    calls, codes = defaultdict(list), defaultdict(set)
    for key, rows in sorted(by_key.items()):
        day, code, _ = key
        signatures = set()
        for _, _, _, row in rows:
            count_text = row["nclicks"].strip()
            count = int(count_text) if count_text.isascii() and count_text.isdecimal() else 0
            kind = row["coda_type"].strip()
            gaps = tuple(row[f"ICI{i}"].strip() for i in range(1, count)) if 4 <= count <= 10 else ()
            signatures.add((count_text, kind, gaps))
        line, area, clan, _ = rows[0]
        if len(signatures) != 1:
            for bad_line, *_ in rows:
                refusals.append((bad_line, "conflicting identifier", day, area, clan, code))
            continue
        codes[day].add(code)
        for extra_line, *_ in rows[1:]:
            refusals.append((extra_line, "exact key duplicate", day, area, clan, code))
        count_text, kind, gaps = signatures.pop()
        if not gaps or not present(kind):
            refusals.append((line, "missing type or click count outside 4–10", day, area, clan, code))
            continue
        try:
            gaps = tuple(map(float, gaps))
        except ValueError:
            gaps = ()
        if not gaps or not all(math.isfinite(gap) and gap > 0 for gap in gaps):
            refusals.append((line, "invalid interval", day, area, clan, code))
            continue
        calls[day].append((key, (int(count_text), kind), gaps))
    return assignments, calls, codes, refusals


def date_contrasts(calls, collapse_vectors):
    features, duplicates = {}, []
    for day, day_calls in calls.items():
        by_type = defaultdict(list)
        used = set()
        for key, kind, raw in day_calls:
            if raw in used:
                duplicates.append((day, key))
                if collapse_vectors:
                    continue
            used.add(raw)
            duration = math.fsum(raw)
            by_type[kind].append(tuple(gap / duration for gap in raw))
        means = {kind: mean_vector(rows) for kind, rows in by_type.items() if len(rows) >= 2}
        features[day] = {
            (kind_a, kind_b): tuple(a - b for a, b in zip(means[kind_a], means[kind_b], strict=True))
            for kind_a, kind_b in combinations(sorted(means), 2) if kind_a[0] == kind_b[0]
        }
    return features, duplicates


def loss(target, reference):
    return fmean((actual - expected) ** 2 for actual, expected in zip(target, reference, strict=True))


def candidate_pairs(features, codes, assignments):
    dates_by_area_year, donors = defaultdict(list), defaultdict(dict)
    refusals = []
    for day, contrasts in sorted(features.items()):
        if not contrasts:
            refusals.append((day, "no within-date type pair"))
            continue
        area, clan = next(iter(assignments[day]))
        dates_by_area_year[area, day[:4]].append((day, clan))
        for pair, contrast in contrasts.items():
            donors[area, clan, pair][day] = contrast

    candidates = []
    for (area, year), date_clans in sorted(dates_by_area_year.items()):
        for (day_a, clan_a), (day_b, clan_b) in combinations(date_clans, 2):
            if clan_a == clan_b:
                refusals.append((day_a, day_b, "same clan"))
                continue
            if codes[day_a] & codes[day_b]:
                refusals.append((day_a, day_b, "shared repertoire"))
                continue
            gap = (date.fromisoformat(day_b) - date.fromisoformat(day_a)).days
            target_codes = codes[day_a] | codes[day_b]
            cases = []
            shared_types = features[day_a].keys() & features[day_b].keys()
            if not shared_types:
                refusals.append((day_a, day_b, "no shared type pair"))
                continue
            for pair in sorted(shared_types):
                donor_days = [
                    [(day, vector) for day, vector in donors[area, clan, pair].items()
                     if day[:4] != year and not (codes[day] & target_codes)]
                    for clan in (clan_a, clan_b)
                ]
                if any(len(rows) < 2 for rows in donor_days):
                    refusals.append((day_a, day_b, pair, "donor floor", [len(rows) for rows in donor_days]))
                    continue
                cases.append((pair, donor_days))
            if cases:
                candidates.append(((gap, day_a, day_b, area, clan_a, clan_b), cases))
            else:
                refusals.append((day_a, day_b, "no supported type pair"))
    return sorted(candidates), refusals


def select(candidates, refusals):
    used_dates = set()
    layers = {}
    for label, near in (("near", True), ("farther", False)):
        eligible = [(key, cases) for key, cases in candidates if (key[0] <= 7) == near]
        selected = []
        for key, cases in eligible:
            _, day_a, day_b, *_ = key
            if day_a in used_dates or day_b in used_dates:
                refusals.append((day_a, day_b, "selected date already used", label))
                continue
            used_dates.update((day_a, day_b))
            selected.append((key, cases))
        layers[label] = (selected, len(eligible))
    return layers


def score_pairs(selected, features):
    result = []
    for key, cases in selected:
        _, day_a, day_b, *_ = key
        details = []
        for pair, donor_days in cases:
            own_a, own_b = [mean_vector(vector for _, vector in rows) for rows in donor_days]
            common = mean_vector((own_a, own_b))
            sides = [
                [loss(features[day][pair], option) for option in (own, common, swapped)]
                for day, own, swapped in ((day_a, own_a, own_b), (day_b, own_b, own_a))
            ]
            details.append({"type_pair": pair, "donors": [[day for day, _ in rows] for rows in donor_days],
                            "sides": sides})
        sides = [mean_vector(entry["sides"][i] for entry in details) for i in range(2)]
        result.append({"key": key, "losses": mean_vector(sides), "sides": sides, "types": details})
    return result


def grouped_losses(pairs):
    by_area_year, by_year = defaultdict(list), defaultdict(list)
    for pair in pairs:
        _, day, _, area, *_ = pair["key"]
        by_area_year[day[:4], area].append(pair["losses"])
    for (year, _), losses in sorted(by_area_year.items()):
        by_year[year].append(mean_vector(losses))
    return {year: mean_vector(rows) for year, rows in sorted(by_year.items())}


def gain(losses):
    return losses[1] - losses[0]


def percentile(values, p):
    index = p * (len(values) - 1)
    lo, hi = math.floor(index), math.ceil(index)
    return values[lo] + (index - lo) * (values[hi] - values[lo])


def summarize(pairs, candidates):
    by_year = grouped_losses(pairs)
    clan_pairs = {tuple(sorted(pair["key"][-2:])) for pair in pairs}
    donor_dates = {day for pair in pairs for case in pair["types"] for rows in case["donors"] for day in rows}
    targets = {day for pair in pairs for day in pair["key"][1:3]}
    tally = Counter((p["key"][1][:4], p["key"][3]) for p in pairs)
    both_win = sum(all(gain(side) > 0 for side in pair["sides"]) for pair in pairs)
    output = {
        "candidates": candidates, "pairs": len(pairs), "target_dates": len(targets),
        "years": len(by_year), "area_years": len(tally), "clan_pairs": len(clan_pairs),
        "type_cases": sum(len(p["types"]) for p in pairs),
        "distinct_type_pairs": len({c["type_pair"] for p in pairs for c in p["types"]}),
        "donor_dates": len(donor_dates), "both_sides_win": both_win,
        "own_pair_wins": sum(gain(pair["losses"]) > 0 for pair in pairs),
        "ties": sum(gain(pair["losses"]) == 0 for pair in pairs),
    }
    if not pairs:
        output["verdict"] = "descriptive"
        return output

    def restricted_gain(keep):
        retained = grouped_losses(pair for pair in pairs if keep(pair["key"]))
        return gain(mean_vector(retained.values())) if retained else None

    largest = min(tally, key=lambda block: (-tally[block], block))
    losses = mean_vector(by_year.values())
    gains = tuple(map(gain, by_year.values()))
    rng = random.Random(SEED)
    bootstrap = sorted(fmean(rng.choices(gains, k=len(gains))) for _ in range(10000))
    interval = [percentile(bootstrap, p) for p in (0.025, 0.975)]
    largest_out = restricted_gain(lambda key: (key[1][:4], key[3]) != largest)
    verdict = "unresolved"
    if len(by_year) < 6 or len(clan_pairs) < 3:
        verdict = "descriptive"
    elif largest_out is not None:
        if interval[0] > 0 and largest_out > 0:
            verdict = "own"
        if interval[1] < 0 and largest_out < 0:
            verdict = "common"
    output.update(losses=losses, gain=gain(losses), interval=interval, verdict=verdict,
                  year_losses=by_year, largest_block=largest, largest_out=largest_out,
                  galapagos_out=restricted_gain(lambda key: key[3] != "GAL"),
                  year_out={year: restricted_gain(lambda key: key[1][:4] != year) for year in by_year},
                  clan_out={clan: restricted_gain(lambda key: clan not in key[-2:]) for clan in sorted(CLANS)})
    return output


def run(path):
    assignments, calls, codes, row_refusals = call_vectors(path)
    output, details = {}, {"row_refusals": row_refusals, "layers": {}}
    output["retained"] = {"calls": sum(map(len, calls.values())), "dates": len(calls)}
    output["row_refusals"] = Counter(row[1] for row in row_refusals)
    for name, collapse in (("main", False), ("deduplicated", True)):
        features, duplicates = date_contrasts(calls, collapse)
        candidates, refusals = candidate_pairs(features, codes, assignments)
        selected = select(candidates, refusals)
        output[name], details["layers"][name] = {}, {"pair_refusals": refusals}
        output[name]["identical_vectors"] = len(duplicates)
        output[name]["pair_refusals"] = Counter(item[-2] if isinstance(item[-1], list) or item[-1] in
                                                  ("near", "farther") else item[-1] for item in refusals)
        dates_by_layer = {}
        for layer, (pairs, eligible_count) in selected.items():
            scored = score_pairs(pairs, features)
            output[name][layer] = summarize(scored, eligible_count)
            details["layers"][name][layer] = scored
            dates_by_layer[layer] = {day for key, _ in pairs for day in key[1:3]}
        layer_codes = [{code for day in dates for code in codes[day]} for dates in dates_by_layer.values()]
        output[name]["repertoires_in_both_layers"] = len(set.intersection(*layer_codes))
        output[name]["dates_in_both_layers"] = len(set.intersection(*dates_by_layer.values()))
    details["date_repertoires"] = {day: sorted(values) for day, values in sorted(codes.items())}
    return output, details


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--cases", type=Path, help="Private JSON output containing source locators.")
    args = parser.parse_args()
    output, details = run(args.csv)
    if args.cases:
        args.cases.write_text(json.dumps(details, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
