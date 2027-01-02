import argparse
import csv
import io
import json
import math
import re
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from pathlib import Path
from statistics import mean

DIGEST = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
TYPES = {"1+1+3", "2+3", "5R1", "5R2", "5R3"}
CODE = re.compile(r"\b(?!0000)[0-9]{4}\b")


def intake(path):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError("unexpected S01 hash")
    seen, counts, historical = set(), Counter(), []
    fingerprints = Counter()
    for record in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))):
        key = int(record["codaNUM2018"])
        if key in seen:
            raise ValueError("duplicate catalogue key")
        seen.add(key)
        if not 1 <= key <= 4930:
            continue
        clicks = Decimal(record["nClicks"])
        gaps = fingerprint = None
        if clicks == 5:
            try:
                values = tuple(Decimal(record[f"ICI{i}"]) for i in range(1, 5))
                if all(value.is_finite() for value in values):
                    fingerprint = tuple(round(value * 10_000_000) for value in values)
                    fingerprints[fingerprint] += 1
                    gaps = values
            except InvalidOperation:
                pass
        historical.append((record, key, clicks, gaps, fingerprint))

    rosters, incomplete, calls = defaultdict(set), set(), defaultdict(list)
    for record, key, clicks, gaps, fingerprint in historical:
        unit = record["Unit"].strip()
        if record["Clan"].strip() != "EC1" or unit not in set("ADFJNRTUV"):
            counts["clan_or_unit"] += 1
            continue
        unit = "F+U" if unit in {"F", "U"} else unit
        try:
            date = datetime.strptime(record["Date"].strip().replace("/", "-"), "%d-%m-%Y").date()
        except ValueError:
            counts["date"] += 1
            continue
        if not 2005 <= date.year <= 2012:
            counts["date"] += 1
            continue
        panel = (date, unit)
        name = record["IDN"].strip()
        rosters[panel].update(CODE.findall(name))
        if clicks != 5:
            counts["other_count"] += 1
            continue
        if not CODE.fullmatch(name):
            incomplete.add(panel)
        if fingerprint is not None and fingerprints[fingerprint] > 1:
            counts["repeated_fingerprint"] += 1
            continue
        if gaps is None or min(gaps) <= Decimal(".015"):
            counts["gaps"] += 1
            continue
        if not CODE.fullmatch(name):
            counts["name"] += 1
            continue
        form = record["CodaType"].strip().upper()
        if form not in TYPES:
            counts["type"] += 1
            continue
        calls[date, unit, form].append((key, sum(gaps)))
        counts["scorable"] += 1
    chains = {}
    previous = start = None
    for date in sorted({panel[0] for panel in rosters}):
        if previous is None or (date - previous).days > 3:
            start = date
        chains[date] = start
        previous = date
    return rosters, incomplete, calls, chains, counts


def donor_rank(row):
    key = row[0]
    return sha256(f"w2h-span-v1|{key}".encode()).digest(), key


def evaluate(rosters, incomplete, calls, chains, strict):
    matches, funnel = [], Counter()
    for (date, unit, form), target in sorted(calls.items()):
        if len(target) < 3 or strict and (date, unit) in incomplete:
            continue
        funnel["target_panels"] += 1
        eligible = []
        for (day, donor, kind), rows in calls.items():
            if (kind != form or len(rows) < 5 or not 4 <= (date - day).days <= 1825
                    or chains[day] == chains[date] or strict and (day, donor) in incomplete
                    or rosters[day, donor] & rosters[date, unit]):
                continue
            eligible.append((day, donor, rows))
        same_unit = sorted((d for d in eligible if d[1] == unit), reverse=True)
        if same_unit:
            funnel["same_donor_available"] += 1
        for same in same_unit:
            rivals = [d for d in eligible if d[1] != unit and abs((d[0] - same[0]).days) <= 90]
            if not rivals:
                continue
            rival = min(rivals, key=lambda d: (abs((d[0] - same[0]).days),
                                               abs(len(d[2]) - len(same[2])),
                                               -d[0].toordinal(), d[1]))
            same_span, rival_span = (
                sorted(span for _, span in sorted(arm[2], key=donor_rank)[:5])[2]
                for arm in (same, rival)
            )
            cases = [(key, abs(math.log(span) - math.log(same_span)),
                      abs(math.log(span) - math.log(rival_span))) for key, span in target]
            matches.append((date, unit, form, same[0], rival[0], cases))
            break
    return matches, funnel


def average(matches, chains):
    if not matches:
        return None
    by_cell = defaultdict(list)
    for day, unit, _, _, _, cases in matches:
        by_cell[day, unit].append((mean(x[1] for x in cases), mean(x[2] for x in cases)))
    by_day, by_chain = defaultdict(list), defaultdict(list)
    for (day, _), values in by_cell.items():
        by_day[day].append(tuple(map(mean, zip(*values))))
    for day, values in by_day.items():
        by_chain[chains[day]].append(tuple(map(mean, zip(*values))))
    same, other = map(mean, zip(*(tuple(map(mean, zip(*v))) for v in by_chain.values())))
    return dict(same=same, other=other, gain=other - same)


def report(matches, chains, funnel):
    dates = {m[0] for m in matches}
    units = {m[1] for m in matches}
    blocks = {chains[day] for day in dates}
    touched = {chains[m[i]] for m in matches for i in (0, 3, 4)}
    chain_drops = {str(block): average([m for m in matches if all(
        chains[m[i]] != block for i in (0, 3, 4))], chains) for block in sorted(touched)}
    unit_drops = {unit: average([m for m in matches if m[1] != unit], chains)
                  for unit in sorted(units)}
    omission_gains = [v["gain"] for v in [*chain_drops.values(), *unit_drops.values()]
                      if v is not None]
    losses = average(matches, chains)
    support = len(dates) >= 8 and len(blocks) >= 6 and len(units) >= 3
    hold = support and losses["gain"] >= .02 and all(x > 0 for x in omission_gains)
    return dict(funnel=dict(funnel), panels=len(matches), calls=sum(len(m[5]) for m in matches),
                dates=len(dates), chains=len(blocks), units=len(units), losses=losses,
                support=support, hold=hold, chain_drops=chain_drops, unit_drops=unit_drops,
                dates_used=sorted(map(str, dates)),
                days=[dict(date=str(day), n=sum(len(m[5]) for m in matches if m[0] == day),
                           losses=average([m for m in matches if m[0] == day], chains))
                      for day in sorted(dates)])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("csv")
    parser.add_argument("--cases", help="private JSON output of individual losses")
    args = parser.parse_args()
    rosters, incomplete, calls, chains, counts = intake(args.csv)
    native, funnel = evaluate(rosters, incomplete, calls, chains, False)
    strict, strict_funnel = evaluate(rosters, incomplete, calls, chains, True)
    if args.cases:
        Path(args.cases).write_text(json.dumps(native, default=str, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(dict(intake=counts, native=report(native, chains, funnel),
                          strict=report(strict, chains, strict_funnel)), indent=2))


if __name__ == "__main__":
    main()
