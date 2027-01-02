"""Score the frozen S02 comparison. Keep row-level audit files off-tree."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from decimal import Decimal, InvalidOperation
import hashlib
from itertools import permutations
import json
import math
from pathlib import Path
import random
from statistics import mean


PIN = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
CLANS = {"FP", "PALI", "PO", "REG", "RI", "SH", "SI"}
ORDERS = tuple(permutations(range(1, 5)))
ORDER_INDEX = {order: index for index, order in enumerate(ORDERS)}
ADJACENT = tuple(abs(order.index(1) - order.index(4)) == 1 for order in ORDERS)
GAP_FIELDS = [f"ICI{i}" for i in range(1, 31)]
MISSING = {"", "na", "#n/a", "nan", "unk"}
MODES = ("primary", "distinct", "tempo_spread", "foreign_other_form")
NEAR = Decimal("0.002")


def missing(value):
    return value.lower() in MISSING


def number(value):
    try:
        return int(value)
    except ValueError:
        return None


def gaps(row):
    values = []
    for field in GAP_FIELDS:
        raw = row[field]
        try:
            value = Decimal(raw) if not missing(raw) else Decimal(0)
        except InvalidOperation:
            value = Decimal("NaN")
        values.append(value)
    return values


def usable_date(row):
    try:
        day = date.fromisoformat(row["date"])
    except ValueError:
        return None
    return day.isoformat() if row["date"] == day.isoformat() and day.year == number(row["year"]) else None


def blocks_and_coarse(rows):
    owners = {}
    invalid_groups = set()
    coarse = set()
    for row in rows:
        day = usable_date(row)
        group = row["grpvar"]
        if day is None:
            if not missing(group):
                invalid_groups.add(group)
            continue
        keys = [("date", day)]
        if not missing(group):
            keys.append(("group", group))
        if not missing(row["loc"]):
            keys.append(("season", row["loc"], day[:4]))
        for key in keys:
            owners.setdefault(key, key)
        root = keys[0]
        while owners[root] != root:
            root = owners[root]
        for key in keys[1:]:
            while owners[key] != key:
                key = owners[key]
            owners[key] = root
        count = number(row["nclicks"])
        if "1992-06-01" <= day <= "1993-04-30" and count is not None and 3 <= count <= 31:
            head = gaps(row)[:count - 1]
            step = Decimal("0.005")
            if all(g.is_finite() and g > 0 and abs(g - round(g / step) * step) < Decimal("0.000051")
                   for g in head):
                coarse.add(day)

    def find(key):
        trail = []
        while owners[key] != key:
            trail.append(key)
            key = owners[key]
        for part in trail:
            owners[part] = key
        return key

    forbidden = {find(key) for key in owners if key[0] == "group" and key[1] in invalid_groups}
    by_root = defaultdict(list)
    for key in owners:
        if key[0] == "date":
            by_root[find(key)].append(key[1])
    blocks = {day: min(days) for days in by_root.values() for day in days}
    excluded = {day for root in forbidden for day in by_root[root]}
    return blocks, excluded, coarse


def filter_rows(rows):
    blocks, excluded_days, coarse = blocks_and_coarse(rows)
    exclusions = {}
    retained = []
    kept = defaultdict(list)
    keys = set()
    for locator, row in enumerate(rows, 1):
        day = usable_date(row)
        if day is None or day in excluded_days or missing(row["grpvar"]):
            exclusions[locator] = "unresolved_group_or_date"
            continue
        if day in coarse:
            exclusions[locator] = "coarse_date"
            continue
        clan, form = row["clan_name"], row["coda_type"]
        if clan not in CLANS or any(missing(row[field]) for field in ("loc", "coda_number", "coda_type")):
            exclusions[locator] = "metadata"
            continue
        if number(row["nclicks"]) != 5:
            exclusions[locator] = "click_count"
            continue
        all_gaps = gaps(row)
        prefix = all_gaps[:4]
        if any(not g.is_finite() or g < Decimal("0.015") for g in prefix) or any(
                not g.is_finite() or g != 0 for g in all_gaps[4:]):
            exclusions[locator] = "gap_fields"
            continue
        key = (day, row["loc"], row["grpvar"], row["coda_number"])
        if key in keys:
            raise ValueError(f"Repeated locator metadata at row {locator}")
        keys.add(key)
        if any(all(abs(a - b) <= NEAR for a, b in zip(previous, prefix)) for previous in kept[day]):
            exclusions[locator] = "near_duplicate"
            continue
        kept[day].append(prefix)
        sorted_gaps = sorted(prefix)
        separation = min(b - a for a, b in zip(sorted_gaps, sorted_gaps[1:]))
        order = tuple(sorted_gaps.index(g) + 1 for g in prefix)
        bin_key = (sum(prefix) > Decimal("0.75"), max(prefix) > Decimal("1.5") * min(prefix))
        retained.append((locator, day, blocks[day], clan, form, separation, order, bin_key))
    return retained, exclusions, blocks, excluded_days, coarse


BY_POSITION = tuple(tuple(tuple(i for i, order in enumerate(ORDERS) if order[position] == rank)
                          for rank in range(1, 5)) for position in range(4))


def fit(marginal, tilt):
    probabilities = [math.exp(tilt * adjacency) for adjacency in ADJACENT]
    normalizer = sum(probabilities)
    probabilities = [value / normalizer for value in probabilities]
    for _ in range(10_000):
        for position, groups in enumerate(BY_POSITION):
            for rank, group in enumerate(groups):
                scale = marginal[position][rank] / sum(probabilities[i] for i in group)
                for i in group:
                    probabilities[i] *= scale
        if max(abs(sum(probabilities[i] for i in group) - marginal[pos][rank])
               for pos, groups in enumerate(BY_POSITION) for rank, group in enumerate(groups)) <= 1e-10:
            return probabilities
    raise ValueError("Marginal fitting did not converge")


def rate(probabilities):
    return sum(p for p, adjacent in zip(probabilities, ADJACENT) if adjacent)


def strata(records, stratified):
    result = defaultdict(list)
    for record in records:
        result[(record[3], record[4], record[7] if stratified else None)].append(record)
    return result


def train_cell(records):
    by_date = Counter(row[1] for row in records)
    if len(records) < 12 or len(by_date) < 3 or len({row[2] for row in records}) < 2:
        return None
    marks = [[0.0] * 4 for _ in range(4)]
    actual = 0.0
    for _, day, _, _, _, _, order, _ in records:
        weight = 1 / (len(by_date) * by_date[day])
        for i, rank in enumerate(order):
            marks[i][rank - 1] += weight
        actual += ADJACENT[ORDER_INDEX[order]] * weight
    margins = [[0.95 * share + 0.0125 for share in position] for position in marks]
    baseline = fit(margins, 0.0)
    return margins, baseline, 0.95 * actual + 0.025, rate(baseline)


def coefficient(cells):
    a = mean(mean(cell[2] for cell in forms) for forms in cells.values())
    e = mean(mean(cell[3] for cell in forms) for forms in cells.values())
    tilt = math.log(a / (1 - a)) - math.log(e / (1 - e))
    return max(-math.log(4), min(math.log(4), tilt))


def compare(records, mode):
    stratified = mode == "tempo_spread"
    by_block = defaultdict(list)
    for row in records:
        by_block[row[2]].append(row)
    results, abstentions, inventory = {}, {}, {}
    for block in sorted(by_block):
        training = strata((row for row in records if row[2] != block), stratified)
        cells = {key: cell for key, rows in training.items() if (cell := train_cell(rows)) is not None}
        fold = inventory.setdefault(block, {})
        for key, test in strata(by_block[block], stratified).items():
            clan, tested_form, bin_key = key
            if key not in cells:
                abstentions.update((row[0], "local_support") for row in test)
                continue
            foreign = defaultdict(list)
            local = defaultdict(list)
            donor_rows = set()
            donor_strata = 0
            for donor_key, cell in cells.items():
                donor_clan, donor_form, donor_bin = donor_key
                if donor_bin != bin_key:
                    continue
                if donor_clan == clan:
                    local[donor_clan].append(cell)
                elif mode != "foreign_other_form" or donor_form != tested_form:
                    foreign[donor_clan].append(cell)
                    donor_strata += 1
                    donor_rows.update((row[1], row[2]) for row in training[donor_key])
            if len(foreign) < 2:
                abstentions.update((row[0], "foreign_support") for row in test)
                continue
            foreign_tilt = coefficient(foreign)
            local_tilt = coefficient(local)
            margins, baseline, _, _ = cells[key]
            models = [baseline, fit(margins, foreign_tilt), fit(margins, local_tilt)]
            adjacency = [rate(model) for model in models]
            fold["|".join(map(str, key))] = dict(
                donor_clans=sorted(foreign), donor_strata=donor_strata,
                donor_dates=sorted({day for day, _ in donor_rows}),
                donor_blocks=sorted({block_id for _, block_id in donor_rows}),
                local_training_dates=sorted({row[1] for row in training[key]}),
                foreign_tilt=foreign_tilt, local_tilt=local_tilt,
            )
            for locator, day, _, _, form, _, order, _ in test:
                index = ORDER_INDEX[order]
                probabilities = [model[index] for model in models]
                results[locator] = dict(date=day, block=block, clan=clan, form=form, order=order,
                                        observed_adjacency=ADJACENT[index],
                                        order_probabilities=probabilities, adjacency_probabilities=adjacency,
                                        tilt=foreign_tilt, losses=[-math.log2(p) for p in probabilities])
    return results, abstentions, inventory


def summarize(cases, include_bootstrap=False):
    if not cases:
        return {"calls": 0, "dates": 0, "blocks": 0, "supported": False, "verdict": "inadequate coverage"}
    by_block = defaultdict(lambda: defaultdict(list))
    clan_dates = defaultdict(set)
    for row in cases.values():
        by_block[row["block"]][row["date"]].append(row)
        clan_dates[row["clan"]].add(row["date"])
    block_scores = {}
    correct = Counter()
    for block, dates in sorted(by_block.items()):
        daily = []
        for rows in dates.values():
            metrics = []
            for row in rows:
                loss = row["losses"]
                gain = loss[0] - loss[1]
                metrics.append([*loss, gain, loss[2] - loss[1], *row["order_probabilities"],
                                *row["adjacency_probabilities"], int(row["observed_adjacency"])])
                correct["tie" if abs(gain) <= 1e-10 else "win" if gain > 0 else "loss"] += 1
                decisions = tuple(1 if p > 0.5 else -1 if p < 0.5 else 0
                                  for p in row["adjacency_probabilities"][:2])
                correct["agree_adjacency" if decisions[0] == decisions[1] else "differ_adjacency"] += 1
            daily.append(list(map(mean, zip(*metrics))))
        block_scores[block] = list(map(mean, zip(*daily)))
    estimates = list(map(mean, zip(*block_scores.values())))
    counts = {block: sum(map(len, days.values())) for block, days in by_block.items()}
    busiest = min(counts, key=lambda block: (-counts[block], block))
    omissions = {block: mean(other[3] for key, other in block_scores.items() if key != block)
                 for block in block_scores if len(block_scores) > 1}
    dates = sum(len(days) for days in by_block.values())
    support = len(cases) >= 100 and len(counts) >= 6 and sum(len(days) >= 5 for days in clan_dates.values()) >= 2
    summary = dict(calls=len(cases), dates=dates, blocks=len(counts), clan_dates={c: len(d) for c, d in clan_dates.items()},
                   forms=len({case["form"] for case in cases.values()}), supported=support, estimates=estimates,
                   block_scores=block_scores, block_counts=counts, busiest=busiest, omissions=omissions,
                   counts=dict(correct))
    if include_bootstrap:
        rng = random.Random(81781)
        roster = [scores[:4] for scores in block_scores.values()]
        draws = []
        for _ in range(10_000):
            samples = [roster[rng.randrange(len(roster))] for _ in roster]
            draws.append(list(map(mean, zip(*samples))))
        intervals = [[sorted(series)[249], sorted(series)[9749]] for series in zip(*draws)]
        lo, hi = intervals[3]
        verdict = "inadequate coverage"
        if support:
            verdict = "unresolved"
            if estimates[3] >= 0.01 and lo > 0 and omissions[busiest] > 0:
                verdict = "supported"
            elif hi < 0.01:
                verdict = "useful gain not held"
        summary.update(intervals=intervals, verdict=verdict)
    return summary


def weights(cases):
    within_date = Counter(row["date"] for row in cases.values())
    within_block = defaultdict(set)
    for row in cases.values():
        within_block[row["block"]].add(row["date"])
    for row in cases.values():
        row["weight"] = 1 / (len(within_block) * len(within_block[row["block"]]) * within_date[row["date"]])


def synthetic_rows(selected):
    values = ("0.060", "0.090", "0.130", "0.180")
    rows = []
    for year in range(2001, 2005):
        for day in (1, 2):
            for clan, order in ((clan, order) for clan in ("FP", "PO", "REG") for order in selected):
                # Separate clans by slightly shifting all gap values so the duplicate guard retains all cases.
                offset = Decimal({"FP": "0.000", "PO": "0.004", "REG": "0.008"}[clan])
                row = dict(date=f"{year}-01-{day:02d}", year=str(year), loc="SYN", grpvar=f"{year}-{day}",
                           coda_number=str(len(rows) + 1), clan_name=clan, coda_type="synthetic", nclicks="5")
                row.update({field: (str(Decimal(values[order[i] - 1]) + offset) if i < 4 else "0")
                            for i, field in enumerate(GAP_FIELDS)})
                rows.append(row)
    return rows


def synthetic_checks():
    cyclic = [(1, 4, 2, 3), (4, 2, 3, 1), (2, 3, 1, 4), (3, 1, 4, 2)]
    for name, orders in (("uniform", ORDERS), ("adjacent", cyclic)):
        records, excluded, *_ = filter_rows(synthetic_rows(orders))
        assert not excluded
        cases, abstentions, _ = compare(records, "primary")
        assert not abstentions and len(cases) == len(records)
        gain = summarize(cases)["estimates"][3]
        assert abs(gain) < 1e-9 if name == "uniform" else gain > 0.01
        print(f"synthetic {name}: gain={gain:+.8f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, nargs="?")
    parser.add_argument("--audit", type=Path)
    parser.add_argument("--self-test", action="store_true")
    arguments = parser.parse_args()
    if arguments.self_test:
        synthetic_checks()
        return
    if arguments.source is None:
        parser.error("provide the pinned S02 file or --self-test")
    if hashlib.sha256(arguments.source.read_bytes()).hexdigest() != PIN:
        raise ValueError("S02 digest mismatch")
    with arguments.source.open(encoding="utf-8-sig", newline="") as stream:
        rows = [{key: value.strip() for key, value in row.items()} for row in csv.DictReader(stream)]
    records, exclusions, blocks, excluded_days, coarse = filter_rows(rows)
    styles = {}
    for mode in MODES:
        minimum_gap = Decimal(0) if mode == "distinct" else NEAR
        ignored = {row[0]: "rank_tie_or_near_tie" for row in records if row[5] <= minimum_gap}
        cases, abstentions, training = compare([row for row in records if row[0] not in ignored], mode)
        weights(cases)
        summary = summarize(cases, include_bootstrap=True)
        summary["clan_summaries"] = {
            clan: summarize({key: row for key, row in cases.items() if row["clan"] == clan})
            for clan in sorted({row["clan"] for row in cases.values()})
        }
        counts = Counter((exclusions | ignored | abstentions).values())
        print(f"{mode}: {summary['calls']} calls, {summary['dates']} dates, {summary['blocks']} blocks")
        print("exclusions: " + ", ".join(f"{key}={n}" for key, n in sorted(counts.items())))
        if cases:
            loss0, loss1, loss_local, gain, *_ = summary["estimates"]
            lo, hi = summary["intervals"][3]
            print(f"loss: position={loss0:.6f}, foreign={loss1:.6f}, same-clan={loss_local:.6f}; "
                  f"gain={gain:+.6f} [{lo:+.6f}, {hi:+.6f}] bits")
            print(f"without busiest: {summary['omissions'].get(summary['busiest'], math.nan):+.6f}")
        print(f"verdict: {summary['verdict']}")
        if mode != "primary":
            common = cases.keys() & styles["primary"]["cases"].keys()
            summary["intersection"] = {
                label: summarize({key: variant[key] for key in sorted(common)})
                for label, variant in (("primary", styles["primary"]["cases"]), (mode, cases))
            }
        styles[mode] = dict(cases=cases, exclusions=exclusions | ignored | abstentions,
                            summary=summary, training=training)
    assert all(len(style["cases"]) + len(style["exclusions"]) == len(rows) for style in styles.values())
    if arguments.audit:
        arguments.audit.write_text(json.dumps(dict(pin=PIN, rows=len(rows), blocks=blocks,
                                                   excluded_dates=sorted(excluded_days), coarse_dates=sorted(coarse),
                                                   modes=styles), ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
