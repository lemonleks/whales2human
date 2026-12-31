"""Reconstruct the cohort and fit each rank from the source using additive log loss."""

import csv
import hashlib
import io
import itertools
import json
import math
import random
import statistics
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path


SECOND = {
    135, 136, 137, 138, 139, 140, 141, 142, 143, 144, 145, 146, 147, 148,
    278, 279, 1029, 1030, 1032, 1033, 1034, 1035, 1036, 1037, 1038, 2976,
    3090, 3091, 3092, 3095, 3096, 5917, 6101,
}
FACTORS = (1, 1.25, 1.5, 2, 3, 4)


def components(groups):
    neighbors = defaultdict(set)
    for keys in groups:
        for key in keys:
            neighbors[key].update(keys)
    clusters = {}
    for node in sorted(neighbors):
        if node in clusters:
            continue
        stack = [node]
        while stack:
            key = stack.pop()
            if key not in clusters:
                clusters[key] = node
                stack.extend(neighbors[key])
    return clusters


def usable(row, threshold):
    if row["nclicks"] != "4" or row["codacontam"].strip() != "clean":
        return None
    try:
        code = float(row["codatype"])
        if code > 0 and code.is_integer() and (not threshold or float(row["codamax"]) >= 0.8):
            return int(code)
    except ValueError:
        pass
    return None


def inventory(raw, threshold):
    aliases = {
        "KeriUNK": "Keri",
        **dict.fromkeys(("PylosUNK", "PylosVeneti", "Zak", "Zante", "Zakpylos", "Veneti"), "Pylos"),
    }
    input_rows = defaultdict(list)
    names = defaultdict(set)
    exclusions = Counter()
    with io.StringIO(raw.decode("utf-8-sig")) as source:
        for row in csv.DictReader(source):
            region = row["loc"]
            if region not in ("BAL", "HEL"):
                exclusions["outside_regions"] += 1
                continue
            rank = int(row["codanum"])
            if rank in SECOND:
                exclusions["second_rows"] += 1
                continue
            day = "{:04}-{:02}-{:02}".format(int(row["year"]), int(row["month"]), int(row["day"]))
            unit = row["socunit"].strip()
            unit = aliases.get(unit, unit)
            input_rows[region, day, row["file"]].append((rank, int(row["nclicks"]), usable(row, threshold), unit))
            if region == "HEL" and unit.upper() not in ("", "NA", "UNK", "UNKNOWN"):
                names[day].add(unit)
    links = components(names.values())
    cases, catalogue = [], []
    for key, rows in sorted(input_rows.items()):
        region, day, _ = key
        rows.sort()
        ids, counts, labels, units = zip(*rows)
        assert len(ids) == len(set(ids))
        decreases = sum(a > b for a, b in itertools.pairwise(counts))
        unequal = sum(a != b for a, b in itertools.combinations(counts, 2))
        if len(rows) >= 10 and 2 * len(rows) * decreases < unequal:
            exclusions["sorted_files"] += 1
            continue
        active_units = {links[unit] for unit in units if unit in links}
        if region == "HEL" and not active_units:
            exclusions["unknown_unit_files"] += 1
            continue
        block = region + ":" + (min(active_units) if region == "HEL" else day[:4])
        for label in labels:
            if label is not None:
                catalogue.append((region, day[:4], block, label))
        for i in range(2, len(rows)):
            if counts[i-2:i+1] != (4, 4, 4):
                exclusions["nonfour_triples"] += 1
                continue
            exclusions["four_triples"] += 1
            if None in labels[i-2:i+1]:
                exclusions["unusable_type_triples"] += 1
            elif labels[i-2] == labels[i-1]:
                exclusions["equal_cue_labels"] += 1
            else:
                identifier = hashlib.sha256(json.dumps((*key, ids[i]), ensure_ascii=False).encode()).hexdigest()[:16]
                cases.append((region, day, block, identifier, labels[i], labels[max(i-8, 0):i]))
    return cases, catalogue, exclusions


def values_for(case, counts):
    context = case[-1]
    vocabulary = {*counts, 0}
    target = case[-2] if case[-2] in vocabulary else 0
    cues = (context[-1], context[-2]) if all(label in counts for label in context[-2:]) else (None, None)
    history = Counter(label if label in counts else 0 for label in context if label is not None)
    prior_total = counts.total() + len(vocabulary) / 2
    denom = history.total() + 4
    values = {
        label: (history[label] + (4 * counts[label] + 2) / prior_total) / denom
        for label in vocabulary
    }
    return values, target, cues


def choose_factors(training, counts):
    day_freq = Counter(case[1] for case in training)
    objective = defaultdict(float)
    for case in training:
        values, target, cues = values_for(case, counts)
        for rank, cue in enumerate(cues):
            for factor in FACTORS:
                change = math.log1p((factor - 1) * values.get(cue, 0))
                if target == cue:
                    change -= math.log(factor)
                objective[rank, factor] += change / day_freq[case[1]] / len(day_freq)
    result = []
    for rank in range(2):
        best, factor = math.inf, 1
        for candidate in FACTORS:
            value = objective[rank, candidate]
            if value < best - 1e-12:
                best, factor = value, candidate
        result.append(factor)
    return result


def independent(raw, threshold):
    cases, catalogue, flow = inventory(raw, threshold)
    groups = defaultdict(list)
    for case in cases:
        region, day, block, *_ = case
        groups[region, day[:4], block if region == "HEL" else ""].append(case)
    predicted, settings = {}, []
    for (region, year, cluster), held in sorted(groups.items()):
        keep = lambda item: item[0] == region and item[1][:4] != year and item[2] != cluster
        counts = Counter(label for loc, yr, block, label in catalogue if keep((loc, yr, block)))
        training = list(filter(keep, cases))
        if not counts or not training:
            flow["unscorable_folds"] += 1
            flow["unscored_cases"] += len(held)
            continue
        factors = choose_factors(training, counts)
        settings.append([region, year, cluster, *factors])
        for case in held:
            _, day, block, identifier, *_ = case
            values, target, cues = values_for(case, counts)
            loss = [-math.log(values[target])]
            guesses = [min(values, key=lambda label: (-values[label], label))]
            for factor, cue in zip(factors, cues):
                total = 1 - values.get(cue, 0) + factor * values.get(cue, 0)
                loss.append(-math.log(values[target]) + math.log(total) - (
                    math.log(factor) if target == cue else 0
                ))
                guesses.append(min(values, key=lambda label: (
                    -values[label] * (factor if label == cue else 1), label
                )))
            predicted[identifier] = (day, block, target, cues[0] is not None, loss, guesses)
    return predicted, settings, dict(flow)


def bootstrap(day_loss, day_groups):
    joined = any(len({key[:3] for key in groups}) > 1 for groups in day_groups.values())
    memberships = components(day_groups.values())
    blocks = defaultdict(list)
    for day, loss in day_loss.items():
        blocks[memberships[min(day_groups[day])]].append(loss)
    pools = defaultdict(list)
    for block, history in sorted(blocks.items()):
        pools["all" if joined else block[:3]].append((
            len(history),
            math.fsum(row[0] - row[1] for row in history),
            math.fsum(row[2] - row[1] for row in history),
        ))
    output = ([], [])
    rng = random.Random(2929)
    for _ in range(10_000):
        sampled = [pool[rng.randrange(len(pool))] for _, pool in sorted(pools.items()) for _ in pool]
        n = sum(el[0] for el in sampled)
        for i in (1, 2):
            output[i-1].append(math.fsum(el[i] for el in sampled) / n)
    return [[sorted(column)[i] for i in (249, 9749)] for column in output]


def compare(raw, threshold, report, audit):
    predicted, settings, exclusions = independent(raw, threshold)
    assert settings == audit["factors"]
    assert exclusions == report["flow"]
    assert len(predicted) == len(audit["rows"]) == report["n"]
    by_day, blocks = defaultdict(list), defaultdict(set)
    rank_one_errors = 0
    for row in audit["rows"]:
        day, block, target, visible, losses, guesses = predicted.pop(row["id"])
        assert (day, block, target, visible) == (row["day"], row["block"], row["target"], row["cue_seen"])
        assert guesses == row["guess"]
        assert all(math.isclose(derived, -math.log(prob), abs_tol=1e-12) for derived, prob in zip(losses, row["probability"]))
        by_day[day].append(losses)
        blocks[day].add(block)
        rank_one_errors += target != guesses[1]
    assert report["rank_one_misses"] == rank_one_errors
    assert not predicted
    day_loss = {day: [statistics.mean(column) for column in zip(*loss)] for day, loss in by_day.items()}
    loss = [statistics.mean(column) for column in zip(*day_loss.values())]
    interval = bootstrap(day_loss, blocks)
    assert len(day_loss) == report["dates"]
    assert all(math.isclose(a, b, abs_tol=1e-12) for a, b in zip(loss, report["loss"]))
    assert all(math.isclose(a, b, abs_tol=1e-12)
               for row, expected in zip(interval, report["intervals"]) for a, b in zip(row, expected))
    print(f"{'primary' if threshold else 'clean_only'}: {report['n']} decisions, "
          f"{report['dates']} dates; losses {loss[0]:.6f} / {loss[1]:.6f} / {loss[2]:.6f}; "
          f"{rank_one_errors} rank-one misses; verified {report['verdict']}")


def main():
    source = Path(sys.argv[1])
    raw = source.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
    replay = subprocess.check_output([
        sys.executable, "-I", "-B", str(Path(__file__).with_name("score.py")), str(source), "--details",
    ], encoding="utf-8")
    result = json.loads(replay)
    compare(raw, True, result["primary"], result["audit"]["primary"])
    compare(raw, False, result["clean_only"], result["audit"]["clean_only"])


if __name__ == "__main__":
    main()
