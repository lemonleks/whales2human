"""Independent reconstruction of T-1334 case eligibility, weights and scores."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from hashlib import sha256
from itertools import groupby
import json
import math
from pathlib import Path
from random import Random
import re
import statistics
import subprocess
import sys
from tempfile import TemporaryDirectory

HASH = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
NAMES = {"FP", "PALI", "PO", "REG", "RI", "SH", "SI"}
MISSING = {"", "nan", "#n/a", "na"}
K = range(3, 11)
POOL = "pool", ""
NOVEL = "novel", ""


def known(value):
    return value.lower() not in MISSING


def table(path):
    assert sha256(path.read_bytes()).hexdigest() == HASH
    kept = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for index, raw in enumerate(csv.DictReader(stream), 1):
            row = {k: v.strip() for k, v in raw.items()}
            d = row["date"]
            try:
                stamp = date(*map(int, d.split("-")))
                if stamp.isoformat() != d or stamp.year != int(row["year"]):
                    continue
            except (TypeError, ValueError):
                continue
            if known(row["grpvar"]):
                kept.append((d, row["grpvar"], index, row))
    return kept


def get_position(records):
    points = []
    for row in records:
        try:
            a, b = [float(row[k]) for k in ("latitude", "longitude")]
        except ValueError:
            continue
        if abs(a) <= 90 and abs(b) <= 180 and (a, b) not in points:
            points.append((a, b))
    if not points:
        return None
    origin = points[0][1]
    longitudes = [origin] + [origin + ((p[1] - origin + 180) % 360 - 180) for p in points[1:]]
    return round(statistics.median(x for x, _ in points)), round((statistics.median(longitudes) + 180) % 360 - 180)


def parse(raw, variant):
    panels = {}
    for key, group in groupby(sorted(raw), key=lambda r: r[:2]):
        day, group_id = key
        if variant == "COARSE_OMITTED" and "1992-06-01" <= day <= "1993-04-30":
            continue
        all_marks = [(idx, row) for _, _, idx, row in group]
        contexts = {(r["loc"], r["clan_name"]) for _, r in all_marks}
        numbers = [r["coda_number"] for _, r in all_marks]
        if len(contexts) != 1 or len(set(numbers)) != len(numbers) or not all(map(known, numbers)):
            continue
        area, clan = contexts.pop()
        if clan not in NAMES or not known(area):
            continue
        types = {}
        duplicate = set()
        for i, row in all_marks:
            try:
                k = int(row["nclicks"])
            except ValueError:
                continue
            name = row["coda_type"]
            if k not in K or not known(name):
                continue
            if variant == "EXACT_VECTOR_THINNED":
                try:
                    vector = tuple(Decimal(row["ICI"+str(j)]) for j in range(1, k))
                except InvalidOperation:
                    vector = ()
                if vector and all(x.is_finite() and x > 0 for x in vector):
                    if vector in duplicate:
                        continue
                    duplicate.add(vector)
            types[i] = k, name
        if len(types) < 10:
            continue
        prefixes = Counter(re.match("[A-Za-z]*", n)[0].upper() for n in numbers)
        y = int(day[:4])
        start = date(y, 1, 1)
        fraction = (date.fromisoformat(day) - start).days / (date(y+1, 1, 1)-start).days
        panels[key] = {
            "campaign": (area, y), "clan": clan, "types": types, "n": len(numbers),
            "prefix": sorted(prefixes.items(), key=lambda it: (-it[1], it[0]))[0][0],
            "season": fraction, "position": get_position([r for _, r in all_marks]),
        }
    return panels


def links(raw):
    years_by_group = defaultdict(set)
    groups_by_area = defaultdict(set)
    for day, grp, _, row in raw:
        years_by_group[grp].add(int(day[:4]))
        groups_by_area[row["loc"]].add(grp)
    across = {}
    for y in {int(d[:4]) for d, *_ in raw}:
        connected = {y}
        while True:
            expanded = connected.union(*(ys for ys in years_by_group.values() if connected & ys))
            if expanded == connected:
                across[y] = connected
                break
            connected = expanded
    dates = {a: {d for d, g, *_ in raw if g in gs} for a, gs in groups_by_area.items()}
    return across, dates


def spatial(a, b):
    if a is None or b is None:
        return 1
    def sphere(p):
        lat, lon = [math.radians(x) for x in p]
        return math.cos(lat)*math.cos(lon), math.cos(lat)*math.sin(lon), math.sin(lat)
    half_chord = math.dist(sphere(a), sphere(b)) / 2
    return (2*6371/3500) * math.asin(min(1, half_chord))


def context(a, b):
    year = math.exp(-abs(a["campaign"][1]-b["campaign"][1])/8)
    season = abs(a["season"]-b["season"])
    season = math.exp(-4*min(season, 1-season))
    effort = (min(a["n"], b["n"])/max(a["n"], b["n"]))**(2/3)
    loc = math.exp(-spatial(a["position"], b["position"]))
    prefix = 1 if a["prefix"] == b["prefix"] else .5
    return year*season*effort*loc*prefix


def training(panels, keys):
    cells = Counter((panels[k]["clan"], panels[k]["campaign"], k[0]) for k in keys)
    days = Counter((c, block) for c, block, _ in cells)
    weights = {}
    stats = defaultdict(Counter)
    used_dates, used_campaigns = defaultdict(set), defaultdict(set)
    for key in keys:
        panel = panels[key]
        c, block = panel["clan"], panel["campaign"]
        weight = Fraction(1, cells[c, block, key[0]]*days[c, block])
        weights[key] = weight
        for form, count in Counter(panel["types"].values()).items():
            stats[c][form] += weight*count/len(panel["types"])
            used_dates[c, form].add(key[0])
            used_campaigns[c, form].add(block)
    forms = set().union(*(set(d) for d in stats.values()))
    specificity = {}
    for form in sorted(forms):
        mass = sum(o[form] for o in stats.values())
        for c, counts in stats.items():
            if (5*counts[form] >= 4*mass and len(used_dates[c, form]) >= 5
                    and len(used_campaigns[c, form]) >= 2):
                specificity[form] = c
    return weights, stats, forms, specificity


def evidence(target, c, panels, weights, stats, forms, markers):
    state = stats[c]
    weighted = [(float(w), context(target, panels[k])) for k, w in weights.items() if panels[k]["clan"] == c]
    ctx = .05 + math.fsum(w*x for w, x in weighted)/math.fsum(w for w, _ in weighted)
    masked = 0.0
    extra = 0.0
    detail_probs = {}
    n = len(target["types"])
    total = sum(state.values())
    for length in K:
        vocab = [key for key in forms if key[0] == length]
        marked = [key for key in vocab if key in markers]
        mass = sum(state[f] for f in vocab)
        pool_mass = sum(state[f] for f in marked)
        categories = 1 + len(vocab) - len(marked) + bool(marked)
        for form, count in Counter(target["types"].values()).items():
            if form[0] != length:
                continue
            use_mass = pool_mass if form in markers else state[form]
            joint = (mass+Fraction(1, 8))*(use_mass+Fraction(1, categories))/((total+1)*(mass+1))
            masked += count * math.log(float(joint)) / n
            if form in markers:
                term = (state[form]+Fraction(1, len(marked)))/(pool_mass+1)
                detail_probs[form] = float(term)
                extra += count * math.log(float(term)) / n
    return math.log(ctx) + masked, math.log(ctx) + masked + extra, detail_probs


def distribution(logs, i):
    values = {c: math.exp(v[i]) for c, v in logs.items()}
    return {c: p/math.fsum(values.values()) for c, p in values.items()}


def close(a, b):
    assert abs(a-b) < 1e-11, (a, b)


def compare(panels, across, dates, audit):
    given = {tuple(c["key"]): c for c in audit["cases"]}
    folds = {tuple(f["campaign"]): f for f in audit["folds"]}
    losses = {}
    informative = defaultdict(set)
    target_keys = defaultdict(list)
    for k, panel in panels.items():
        target_keys[panel["campaign"]].append(k)
    expected_folds = set()
    for block, members in sorted(target_keys.items()):
        a, y = block
        donor_keys = [k for k, p in panels.items() if p["campaign"][0] != a
                      and p["campaign"][1] not in across[y] and k[0] not in dates[a]]
        candidates = sorted(c for c in NAMES if
            len({k[0] for k in members if panels[k]["clan"] == c}) >= 2 and
            len({panels[k]["campaign"] for k in donor_keys if panels[k]["clan"] == c}) >= 2)
        if len(candidates) < 2:
            continue
        expected_folds.add(block)
        supplied = folds[block]
        assert candidates == supplied["candidates"]
        weights, counts, forms, markers = training(panels, donor_keys)
        assert markers == {(k, t): c for k, t, c in supplied["markers"]}
        assert set(weights) == {tuple(k) for k, _, _, _ in supplied["donors"]}
        for k, _, _, w in supplied["donors"]:
            close(float(weights[tuple(k)]), w)
        for k in members:
            panel = panels[k]
            truth = panel["clan"]
            if truth not in candidates:
                continue
            row = given[k]
            assert row["clan"] == truth and tuple(row["campaign"]) == block
            assert list(panel["types"]) == row["typed_rows"]
            logs = {c: evidence(panel, c, panels, weights, counts, forms, markers) for c in candidates}
            used = {f for f in panel["types"].values() if f in markers}
            assert used == {(n, t) for _, n, t, _ in row["marker_rows"]}
            differs = any(len({logs[c][2][form] for c in candidates}) > 1 for form in used)
            assert differs == row["differentiating"]
            if differs:
                informative[block].add(k[0])
            for i, field in enumerate(("baseline", "revealed")):
                p = distribution(logs, i)
                for c in candidates:
                    close(p[c], row[field][c])
            losses[k] = [-math.log(distribution(logs, i)[truth]) for i in (0, 1)]
    assert set(given) == set(losses)
    assert expected_folds == set(folds)
    if not losses:
        assert audit["summary"]["scores"] is None
        return 0, 0
    date_counts = Counter((panels[k]["campaign"], panels[k]["clan"], k[0]) for k in losses)
    clan_counts = Counter((block, clan) for block, clan, _ in date_counts)
    campaign_counts = Counter(block for block, _ in clan_counts)
    weighted = defaultdict(list)
    for k, pair in losses.items():
        block, clan = panels[k]["campaign"], panels[k]["clan"]
        divisor = date_counts[block, clan, k[0]]*clan_counts[block, clan]*campaign_counts[block]
        close(given[k]["weight"], 1/(divisor*len(campaign_counts)))
        weighted[block].append([p/divisor for p in pair])
    means = {block: [math.fsum(v) for v in zip(*values)] for block, values in weighted.items()}
    supplied = {(a, y): (b, r) for a, y, b, r in audit["summary"]["per_campaign"]}
    for block in means:
        for expected, seen in zip(means[block], supplied[block]):
            close(expected, seen)
    def gain(blocks):
        return statistics.mean(b-r for b, r in blocks)
    b, r = [statistics.mean(v) for v in zip(*means.values())]
    summary = audit["summary"]
    for expected, seen in zip([b, r, b-r], summary["scores"]):
        close(expected, seen)
    for a, values in summary["omit_area"].items():
        close(gain([v for (area, _), v in means.items() if area != a]), values[2])
    for year, values in summary["omit_year"].items():
        close(gain([v for (_, y), v in means.items() if min(across[y]) != int(year)]), values[2])
    dates = Counter(k[0] for k in losses)
    largest_date = min(dates, key=lambda d: (-dates[d], d))
    assert largest_date == summary["dominant_date"]
    remaining = defaultdict(list)
    for k, pair in losses.items():
        if k[0] != largest_date:
            block, clan = panels[k]["campaign"], panels[k]["clan"]
            remaining[block, clan, k[0]].append(pair)
    date_scores = defaultdict(list)
    for (block, clan, _), rows in remaining.items():
        date_scores[block, clan].append([statistics.mean(col) for col in zip(*rows)])
    clan_scores = defaultdict(list)
    for (block, _), rows in date_scores.items():
        clan_scores[block].append([statistics.mean(col) for col in zip(*rows)])
    remaining_campaign_scores = [
        [statistics.mean(col) for col in zip(*rows)] for rows in clan_scores.values()
    ]
    left_b, left_r = [statistics.mean(col) for col in zip(*remaining_campaign_scores)]
    for expected, observed in zip((left_b, left_r, left_b-left_r), summary["omit_date"]):
        close(expected, observed)
    assert summary["dates"] == len(dates) and summary["panels"] == len(losses)
    assert summary["campaigns"] == len(means)
    assert summary["areas"] == len({block[0] for block in means})
    informative_blocks = {block for block, ds in informative.items() if len(ds) >= 2}
    assert summary["informative_campaigns"] == len(informative_blocks)
    assert summary["informative_areas"] == len({block[0] for block in informative_blocks})
    assert summary["informative_dates"] == len(set().union(*informative.values()))
    components = sorted({min(across[y]) for _, y in means})
    rng = Random(1334)
    draws = []
    for _ in range(10_000):
        counts = Counter(rng.choice(components) for _ in components)
        points = [(v, counts[min(across[y])]) for (_, y), v in means.items()]
        n = sum(count for _, count in points)
        x, z = [math.fsum(pair[i]*count for pair, count in points)/n for i in (0, 1)]
        draws.append((x, z, x-z))
    for independently, observed in zip(zip(*draws), summary["intervals"]):
        ordered = sorted(independently)
        close(ordered[249], observed[0])
        close(ordered[9749], observed[1])
    return len(losses), len(means)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--audit", type=Path)
    args = parser.parse_args()
    raw = table(args.source)
    across, dates = links(raw)
    if args.audit:
        audit = json.loads(args.audit.read_text(encoding="utf-8"))
    else:
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / "audit.json"
            subprocess.run([sys.executable, "-I", "-B", "-X", "utf8",
                            str(Path(__file__).with_name("score.py")), str(args.source),
                            "--audit", str(out)], check=True, capture_output=True, text=True)
            audit = json.loads(out.read_text(encoding="utf-8"))
    for variant, supplied in audit["variants"].items():
        count, campaigns = compare(parse(raw, variant), across, dates, supplied)
        print(f"CHECK_PASS {variant} panels={count} campaigns={campaigns}")


if __name__ == "__main__":
    main()
