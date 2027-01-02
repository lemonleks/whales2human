"""Independently reconstruct the S02 sample, rank fits and interval."""
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal, DecimalException
from fractions import Fraction
from hashlib import sha256
from itertools import permutations
import json
from math import exp, fsum, isclose, log, log2
from pathlib import Path
from random import Random
import sys


EXPECTED = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
EMPTY = {"", "na", "#n/a", "nan", "unk"}
CLAN_SET = {"FP", "PALI", "PO", "REG", "RI", "SH", "SI"}
PERMS = list(permutations((1, 2, 3, 4)))
TOGETHER = {p for p in PERMS if any({a, b} == {1, 4} for a, b in zip(p, p[1:]))}
MILLIS2 = Fraction(2, 1000)


def defined(label):
    return label.casefold() not in EMPTY


def integer(value):
    try:
        return int(value)
    except ValueError:
        return None


def parse_date(text, year):
    try:
        value = datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        return None
    return text if text == value.isoformat() and integer(year) == value.year else None


def record_gaps(row):
    output = []
    for index in range(1, 31):
        text = row[f"ICI{index}"]
        try:
            output.append(Fraction(Decimal(text)) if defined(text) else Fraction(0))
        except (ValueError, OverflowError, DecimalException):
            output.append(None)
    return output


def rebuild(path):
    assert sha256(path.read_bytes()).hexdigest() == EXPECTED
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        header = next(reader)
        data = [dict(zip(header, map(str.strip, row))) for row in reader]
    dates = [parse_date(row["date"], row["year"]) for row in data]
    by_group, by_season = defaultdict(set), defaultdict(set)
    graph = {day: set() for day in dates if day}
    unresolved_groups, coarse = set(), set()
    for day, row in zip(dates, data):
        group = row["grpvar"]
        if not day:
            if defined(group):
                unresolved_groups.add(group)
            continue
        if defined(group):
            by_group[group].add(day)
        if defined(row["loc"]):
            by_season[row["loc"], day[:4]].add(day)
        n = integer(row["nclicks"])
        if day[:4] in ("1992", "1993") and "1992-06-01" <= day <= "1993-04-30" and n in range(3, 32):
            head = record_gaps(row)[:n - 1]
            if all(g is not None and g > 0 and abs(g * 200 - round(g * 200)) < Fraction(51, 5000)
                   for g in head):
                coarse.add(day)
    for family in (by_group, by_season):
        for group_dates in family.values():
            anchor = min(group_dates)
            graph[anchor].update(group_dates)
            for day in group_dates:
                graph[day].add(anchor)
    unsafe_seeds = set().union(*(by_group[group] for group in unresolved_groups))
    blocks, blocked = {}, set()
    for day in sorted(graph):
        if day in blocks:
            continue
        component, pending = set(), [day]
        while pending:
            node = pending.pop()
            if node not in component:
                component.add(node)
                pending.extend(graph[node] - component)
        blocks.update(dict.fromkeys(component, day))
        if unsafe_seeds & component:
            blocked.update(component)
    eligible, excluded = {}, {}
    kept_by_day = defaultdict(list)
    checked_keys = set()
    for row_id, (day, row) in enumerate(zip(dates, data), 1):
        group, location, clan, form = (row[k] for k in ("grpvar", "loc", "clan_name", "coda_type"))
        if not day or day in blocked or not defined(group):
            excluded[row_id] = "unresolved_group_or_date"
        elif day in coarse:
            excluded[row_id] = "coarse_date"
        elif clan not in CLAN_SET or not all(map(defined, (location, form, row["coda_number"]))):
            excluded[row_id] = "metadata"
        elif integer(row["nclicks"]) != 5:
            excluded[row_id] = "click_count"
        else:
            gaps = record_gaps(row)
            if any(g is None or g < Fraction(15, 1000) for g in gaps[:4]) or any(g != 0 for g in gaps[4:]):
                excluded[row_id] = "gap_fields"
                continue
            head = gaps[:4]
            record_key = (day, location, group, row["coda_number"])
            assert record_key not in checked_keys
            checked_keys.add(record_key)
            if any(max(abs(a - b) for a, b in zip(head, earlier)) <= MILLIS2 for earlier in kept_by_day[day]):
                excluded[row_id] = "near_duplicate"
                continue
            kept_by_day[day].append(head)
            ordered = sorted(head)
            spacing = min(ordered[i + 1] - ordered[i] for i in range(3))
            ranks = tuple(1 + sum(other < gap for other in head) for gap in head)
            bin_key = sum(head) > Fraction(3, 4), 2 * ordered[-1] > 3 * ordered[0]
            eligible[row_id] = (day, blocks[day], clan, form, spacing, ranks, bin_key)
    return eligible, excluded, blocks, blocked, coarse, len(data)


RANK_GROUPS = {(rank, position): tuple(p for p in PERMS if p[position] == rank)
               for rank in (1, 2, 3, 4) for position in range(4)}


def fit_by_rank(margins, beta):
    init = {p: exp(beta) if p in TOGETHER else 1.0 for p in PERMS}
    total = fsum(init.values())
    probabilities = {p: v / total for p, v in init.items()}
    for _ in range(10_000):
        for slot, permutations_in_slot in RANK_GROUPS.items():
            current = fsum(probabilities[p] for p in permutations_in_slot)
            correction = margins[slot] / current
            for permutation in permutations_in_slot:
                probabilities[permutation] *= correction
        deviation = max(abs(fsum(probabilities[p] for p in members) - margins[key])
                        for key, members in RANK_GROUPS.items())
        if deviation < 2e-12:
            return probabilities, fsum(probabilities[p] for p in TOGETHER)
    raise AssertionError("Rank-projection fit failed")


def cell_statistics(entries):
    by_day = defaultdict(Counter)
    for day, _, _, _, _, order, _ in entries:
        by_day[day][order] += 1
    n_dates = len(by_day)
    if n_dates < 3 or len(entries) < 12 or len({row[1] for row in entries}) < 2:
        return None
    weights = {perm: fsum(hist[perm] / hist.total() for hist in by_day.values()) / n_dates for perm in PERMS}
    margins = {key: 0.0125 + 0.95 * fsum(weights[p] for p in perms) for key, perms in RANK_GROUPS.items()}
    prior = fit_by_rank(margins, 0)
    actual = 0.025 + 0.95 * fsum(weights[p] for p in TOGETHER)
    return margins, prior, actual


def tilt(donor_groups):
    n_clans = len(donor_groups)
    a = fsum(fsum(cell[2] for cell in group) / len(group) for group in donor_groups) / n_clans
    e = fsum(fsum(cell[1][1] for cell in group) / len(group) for group in donor_groups) / n_clans
    return min(log(4), max(-log(4), log(a * (1 - e) / (e * (1 - a)))))


def close(a, b):
    assert isclose(a, b, rel_tol=0, abs_tol=2e-8), (a, b)


def check_mode(mode, eligible, exclusions, audit):
    stratified = mode == "tempo_spread"
    sample = {key: row for key, row in eligible.items() if row[4] > (0 if mode == "distinct" else MILLIS2)}
    omitted = exclusions | {key: "rank_tie_or_near_tie" for key in eligible.keys() - sample.keys()}
    predictions = {}
    observed_results = {int(k): v for k, v in audit["cases"].items()}
    for held in sorted({row[1] for row in sample.values()}):
        train, test = defaultdict(list), defaultdict(list)
        for key, row in sample.items():
            stratum = (row[2], row[3], row[6] if stratified else None)
            destination = test if row[1] == held else train
            destination[stratum].append(key)
        libraries = {}
        for stratum, keys in train.items():
            library = cell_statistics([sample[key] for key in keys])
            if library is not None:
                libraries[stratum] = library
        for key, keys in test.items():
            clan, form, bin_key = key
            if key not in libraries:
                omitted.update(dict.fromkeys(keys, "local_support"))
                continue
            donors = defaultdict(list)
            for (source_clan, source_form, source_bin), library in libraries.items():
                if source_bin == bin_key and (source_clan == clan or mode != "foreign_other_form" or source_form != form):
                    donors[source_clan].append(library)
            own = donors.pop(clan)
            if len(donors) < 2:
                omitted.update(dict.fromkeys(keys, "foreign_support"))
                continue
            local_matrix, baseline, _ = libraries[key]
            beta = tilt(list(donors.values()))
            models = (baseline, fit_by_rank(local_matrix, beta), fit_by_rank(local_matrix, tilt([own])))
            for locator in keys:
                day, block, _, _, _, order, _ = sample[locator]
                entry = observed_results[locator]
                assert (entry["date"], entry["block"], entry["clan"], entry["form"]) == (day, block, clan, form)
                assert entry["order"] == list(order)
                assert entry["observed_adjacency"] == (order in TOGETHER)
                close(entry["tilt"], beta)
                predicted_losses = []
                for index, (probability, adjacent) in enumerate(models):
                    loss = -log2(probability[order])
                    close(entry["order_probabilities"][index], probability[order])
                    close(entry["adjacency_probabilities"][index], adjacent)
                    close(entry["losses"][index], loss)
                    predicted_losses.append(loss)
                predictions[locator] = predicted_losses
    assert set(predictions) == set(observed_results)
    assert omitted == {int(k): v for k, v in audit["exclusions"].items()}
    dates_in_block = defaultdict(set)
    calls_per_date = Counter()
    for locator in predictions:
        day, block, *_ = sample[locator]
        dates_in_block[block].add(day)
        calls_per_date[day] += 1
    aggregated = defaultdict(lambda: [0.0, 0.0, 0.0])
    for locator, values in predictions.items():
        day, block, *_ = sample[locator]
        weight = 1 / (len(dates_in_block[block]) * calls_per_date[day])
        close(weight / len(dates_in_block), observed_results[locator]["weight"])
        for index, value in enumerate(values):
            aggregated[block][index] += weight * value
    block_losses = []
    for block in sorted(aggregated):
        position, foreign, local = aggregated[block]
        gain = position - foreign
        actual = audit["summary"]["block_scores"][block]
        for a, b in zip(actual, (position, foreign, local, gain)):
            close(a, b)
        block_losses.append((position, foreign, local, gain))
        others = [scores for other, scores in aggregated.items() if other != block]
        close(audit["summary"]["omissions"][block], fsum(a - b for a, b, _ in others) / len(others))
    bootstrap = [[] for _ in range(4)]
    rng = Random(81781)
    n_blocks = len(block_losses)
    for _ in range(10_000):
        resample = [rng.choice(block_losses) for _ in range(n_blocks)]
        for bucket, values in zip(bootstrap, zip(*resample)):
            bucket.append(fsum(values) / n_blocks)
    for index, (bucket, values) in enumerate(zip(bootstrap, zip(*block_losses))):
        bucket.sort()
        close(audit["summary"]["estimates"][index], fsum(values) / n_blocks)
        for a, b in zip(audit["summary"]["intervals"][index], (bucket[249], bucket[9749])):
            close(a, b)
    goal = audit["summary"]
    assert (goal["calls"], goal["dates"], goal["blocks"]) == (len(predictions), len(calls_per_date), n_blocks)
    clan_dates = defaultdict(set)
    for locator in predictions:
        day, _, clan, *_ = sample[locator]
        clan_dates[clan].add(day)
    supported = len(predictions) >= 100 and n_blocks >= 6 and sum(len(days) >= 5 for days in clan_dates.values()) >= 2
    assert goal["supported"] == supported
    counts = Counter(sample[locator][1] for locator in predictions)
    busiest = min(counts, key=lambda block: (-counts[block], block))
    assert goal["busiest"] == busiest
    avg_gain = fsum(row[-1] for row in block_losses) / n_blocks
    lower, upper = bootstrap[3][249], bootstrap[3][9749]
    without_busiest = fsum(a - b for block, (a, b, _) in aggregated.items() if block != busiest) / (n_blocks - 1)
    if not supported:
        verdict = "inadequate coverage"
    elif avg_gain >= 0.01 and lower > 0 and without_busiest > 0:
        verdict = "supported"
    elif upper < 0.01:
        verdict = "useful gain not held"
    else:
        verdict = "unresolved"
    assert goal["verdict"] == verdict
    print(f"{mode}: independently verified {len(predictions)} cases across {n_blocks} blocks")


def main():
    source, audit_file = map(Path, sys.argv[1:])
    audit = json.loads(audit_file.read_text(encoding="utf-8"))
    eligible, exclusions, blocks, blocked, coarse, n_source = rebuild(source)
    assert n_source == audit["rows"]
    assert audit["blocks"] == blocks
    assert blocked == set(audit["excluded_dates"])
    assert coarse == set(audit["coarse_dates"])
    for mode, result in audit["modes"].items():
        check_mode(mode, eligible, exclusions, result)


if __name__ == "__main__":
    main()
