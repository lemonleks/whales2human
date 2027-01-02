"""Second calculation with indexed records, integer grid checks and rank distances."""
from bisect import bisect_left, bisect_right
from collections import Counter
from csv import reader
from decimal import Decimal
from functools import cache
from hashlib import file_digest
from itertools import combinations, permutations
from json import loads
from math import factorial, log, sqrt
from os import environ
from pathlib import Path
from runpy import run_path
as_published = run_path(str(Path(__file__).resolve().parents[2] / 'tools/as_published.py'))['as_published']
from random import Random
from statistics import quantiles

FOLDER = Path(__file__).resolve().parent
PLAN_HASH = "97cdc42ec4024faee5832ac8194743b0bb9dcab9446c1df641348bf0ded675e0"
TOTAL = factorial(7)


def guard(condition, label):
    if not condition:
        raise SystemExit(f"INCONCLUSIVE {label}")


def verify_file(path, digest):
    guard(path.is_file(), path.name)
    with as_published(path, digest).open("rb") as stream:
        guard(file_digest(stream, "sha256").hexdigest() == digest, path.name)


def inputs():
    plan = FOLDER / "plan.md"
    verify_file(plan, PLAN_HASH)
    directory = Path(environ.get("WHALES_DATA_DIR", "~/whales2human-inputs")).expanduser()
    manifest = plan.read_text().split("```text\n")[1].split("```")[0].splitlines()
    guard(len(manifest) == 9, "pin count")
    for item in manifest:
        digest, rel = item.split()
        verify_file((directory if rel.startswith("S02/") else FOLDER.parents[1]) / rel, digest)
    with as_published(FOLDER.parents[1] / "tools/known-faults.csv",
                      "ed537ed2999cc279830cafca421fe6d26ceda0210f13296c2ba57771d68d4049").open() as f:
        listed = sorted(row[0] for row in reader(f) if "S02" in row[1].split())
    guard(set(listed) == {"pacific-coarse-days", "pacific-coda-number",
                          "pacific-dates", "coda-odd-rows"}, "register")
    print("verified plan+9 inputs | S02", *listed)
    return directory / "S02/pacific_coda_data.csv", loads(
        (FOLDER.parent / "clan-acoustic-packing/results.json").read_text())


def records(path, expected):
    # Retain CSV positions. The integer representation covers the entire pinned precision.
    with path.open(encoding="utf-8-sig") as stream:
        header, *rows = reader(stream)
    guard(header[12:] == ["ICI%d" % j for j in range(1, 31)], "interval columns")
    days, coarse, old, uncertain = {}, set(), set(), set()
    distinct, data = {}, {}
    audit = dict.fromkeys(expected, 0)
    audit["raw_rows"] = len(rows)
    for i, row in enumerate(rows):
        c, _, typ, grp, loc, year, day = map(str.strip, row[:7])
        if len(day) != 10 or day[:4] != year:
            uncertain.add(i)
        else:
            days[i] = day
        cells = row[12:]
        ns = [int(Decimal(x)*10**9) if x else 0 for x in cells]
        positive = [v for v in ns if v > 0]
        if len(day) == 10 and 199206 <= int(day[:7].replace("-", "")) <= 199304:
            if positive and max(abs((v+2500000) % 5000000-2500000) for v in positive) < 51000:
                coarse.add(i)
        if any(round(v/10**9*1000) % 10 for v in positive):
            old.add(i)
        k = int(row[10])
        if {c.upper(), typ.upper(), grp.upper(), loc.upper()} & {"NA", "#N/A", "UNK", ""}:
            audit["dropped_missing_meta"] += 1
        elif k not in range(3, 32):
            audit["dropped_nclicks"] += 1
        elif int(year) not in range(1900, 2101):
            audit["dropped_year"] += 1
        elif (min(ns[:k-1]) <= 20000000 or max(ns[:k-1]) > 3000000000
              or ns.count(0) != 31-k):
            audit["dropped_ici"] += 1
        else:
            seconds = [v/10**9 for v in ns[:k-1]]
            fingerprint = (c, grp, loc, day, typ, k, *[round(x, 6) for x in seconds])
            if distinct.setdefault(fingerprint, i) != i:
                audit["dropped_exact_dup"] += 1
                continue
            duration = sum(ns)/10**9
            data[i] = (typ, (log(duration), *(x/duration for x in seconds)))
    audit["kept_rows"] = len(data)
    guard(audit == expected, "cleaning")
    guard((len(coarse), len({days[i] for i in coarse})) == (2276, 21), "grid")
    print("hygiene raw metadata clicks year gaps duplicates kept | uncertain raw kept")
    print(len(rows), audit["dropped_missing_meta"], audit["dropped_nclicks"],
          audit["dropped_year"], audit["dropped_ici"], audit["dropped_exact_dup"],
          len(data), "|", len(uncertain), len(uncertain.intersection(data)))
    print("old screen | clan passed/flagged percent unflagged_rejected")
    labels = sorted({row[0] for row in rows})
    for stage, ids in [("raw", set(range(len(rows)))), ("kept", set(data))]:
        for label in labels + ["ALL"]:
            subset = ids if label == "ALL" else {i for i in ids if rows[i][0] == label}
            flagged = subset & coarse
            retained = len(flagged & old)
            pct = "%.3f" % (100*retained/len(flagged)) if flagged else "-"
            print(stage, label, "%d/%d" % (retained, len(flagged)), pct, len(subset-old-coarse))
    per_day = Counter(days[i] for i in old & coarse)
    peak = max(per_day.values())
    print("coarse days", 21, "largest raw leak", min(d for d in per_day if per_day[d] == peak), peak)
    clans = sorted({rows[i][0] for i in data})
    guard(len(clans) == 7, "clan count")
    ids = [[i for i in data if rows[i][0] == c] for c in clans]
    return clans, ids, data, old, coarse, days, [r[6] for r in rows]


def average(vectors):
    return tuple(sum(column)/len(column) for column in zip(*vectors))


def score(indices, data):
    # Accumulate coordinate sums online. Dimensionality equals click count.
    groups = {}
    for i in indices:
        typ, v = data[i]
        key = len(v), typ
        if key not in groups:
            groups[key] = [1, *v]
        else:
            acc = groups[key]
            acc[0] += 1
            for j, value in enumerate(v, 1):
                acc[j] += value
    levels = {}
    for (k, _), (n, *sums) in groups.items():
        if n >= 5:
            levels.setdefault(k, []).append([x/n for x in sums])
    count = paired = 0
    total_distance = total_nearest = 0.
    for centers in levels.values():
        m = len(centers)
        count += m
        if m == 1:
            continue
        paired += m
        nearest = [float("inf")]*m
        sums = [0.]*m
        for i, j in combinations(range(m), 2):
            sq = sum((x-y)**2 for x, y in zip(centers[i], centers[j]))
            nearest[i] = min(nearest[i], sq)
            nearest[j] = min(nearest[j], sq)
            sums[i] += sq
            sums[j] += sq
        # Mean squared distance from point i to all points minus total variance
        # equals squared distance from i to the center.
        variance = sum(sums)/(2*m*m)
        total_distance += sum(sqrt(max(x/m-variance, 0.)) for x in sums)
        total_nearest += sum(map(sqrt, nearest))
    guard(paired, "unpaired")
    return count, total_distance/paired, total_nearest/paired


def select(generator, choices, k):
    return [choices[i] for i in generator.sample(range(len(choices)), k)]


def simple(lists, data, n=500):
    guard(min(map(len, lists)) >= 500, "sample size")
    if n is None:
        return [[score(ids, data)] for ids in lists]
    generator = Random(20261228)
    runs = [[score(select(generator, ids, n), data) for ids in lists] for _ in range(200)]
    return list(zip(*runs))


def balance(index, calendar, data, size, omit=None):
    pool = sorted(set(calendar)-{omit})
    guard(len(pool) >= size, "day count")
    rng = Random(20261228+index)
    out = []
    for _ in range(200):
        selected = select(rng, pool, size)
        indices = []
        for day in selected:
            indices.extend(select(rng, calendar[day], 50))
        out.append(score(indices, data))
    return out


def ordered(values):
    alphabet = sorted(values)
    return tuple(bisect_left(alphabet, x)+bisect_right(alphabet, x)+1 for x in values)


def distance(x, y):
    return sum((a-b)**2 for a, b in zip(x, y))


@cache
def distribution(x, y):
    # All labelled arrangements count, even in the presence of tied ranks.
    return Counter(distance(x, p) for p in permutations(y))


def correlation(rows, column=1, permute=False, allow_constant=False):
    a = ordered([row[0] for row in rows])
    b = ordered([row[column] for row in rows])
    mid = [len(rows)+1]*len(rows)
    aa, bb = distance(a, mid), distance(b, mid)
    if allow_constant and not aa*bb:
        return 0.
    guard(aa*bb, "rank variance")
    delta = aa+bb-distance(a, b)
    r = delta/(2*sqrt(aa*bb))
    if not permute:
        return r
    freq = distribution(tuple(sorted(a)), tuple(sorted(b)))
    return r, sum(n for d, n in freq.items() if abs(aa+bb-d) >= abs(delta))


def omit_clan(table):
    return [(correlation(table[:i]+table[i+1:]), correlation(table[:i]+table[i+1:], 2))
            for i in range(len(table))]


def baseline(saved, names, lists, data, old):
    fine = [[x for x in ids if x in old] for ids in lists]
    arms = {"original": simple(lists, data), "n300": simple(lists, data, 300),
            "full": simple(lists, data, None), "old10": simple(fine, data)}
    compare = saved["sensitivities"]
    blocks = [saved["primary_n500_min5"], compare["rarefaction_n300_min5"],
              compare["full_sample_min5"], compare["fine_grid_min5"]]
    decisions = []
    for arm, block in zip(arms, blocks):
        expected, actual = [], []
        values = list(map(average, arms[arm]))
        for label, ids, metrics in zip(names, fine if arm == "old10" else lists, values):
            guard(block["clan_counts"][label] == len(ids), "clan size")
            expected.extend(block["per_clan"][label][k] for k in ("K", "mean_Spread", "mean_NND"))
            actual.extend(metrics)
        pair = []
        for j, key in enumerate(("mean_Spread", "mean_NND"), 1):
            coeff, tail = correlation(values, j, True)
            pair.append((coeff, tail/TOTAL))
            result = block["correlations"][key]
            expected.extend([result["rho"], result["p_two_sided"]])
            actual.extend(pair[-1])
            if arm == "original":
                deletions = omit_clan(values)
                lookup = {v["dropped_clan"]: v["rho"] for v in block["loco"][key]["subsets"]}
                expected.extend(lookup[c] for c in names)
                actual.extend(v[j-1] for v in deletions)
        guard(max(abs(x-y) for x, y in zip(actual, expected, strict=True)) <= 1e-10, arm)
        decisions.append(pair)
    spread, nnd = decisions[0]
    positive = (spread[0] >= .75 and spread[1] <= .05 and decisions[1][0][0] > 0
                and decisions[2][0][0] > 0 and sum(x > 0 for x, _ in deletions) >= 6)
    negative = (nnd[0] <= -.75 and nnd[1] <= .05 and decisions[1][1][0] < 0
                and decisions[2][1][0] < 0 and sum(y < 0 for _, y in deletions) >= 6)
    guard(positive and not negative and saved["decision"]["verdict"] == "EXPANSION", "replay")
    print("replay PASS EXPANSION")
    return arms


def report(arms, names):
    print("arm Spread_rho tail p NND_rho tail p Spread_draw_2.5% 97.5%")
    tables = {key: list(map(average, runs)) for key, runs in arms.items()}
    for label, table in tables.items():
        rs, ts = correlation(table, 1, True)
        rn, tn = correlation(table, 2, True)
        draws = [correlation(row, allow_constant=True) for row in zip(*arms[label])]
        cuts = quantiles(draws, n=40, method="inclusive") if len(draws) > 1 else draws
        print("%s %+.4f %d/5040 %.4f %+.4f %d/5040 %.4f %+.4f %+.4f" %
              (label, rs, ts, ts/TOTAL, rn, tn, tn/TOTAL, cuts[0], cuts[-1]))
        if label == "joint":
            passed = rs >= .75 and ts/TOTAL <= .05
            crowded = rn <= -.75 and tn/TOTAL <= .05
    screen = ["NULL_OR_UNDERPOWERED", "EXPANSION", "CROWDING", "BOTH_OR_MIXED"]
    print("joint screen", "PASS" if passed else "FAIL", screen[passed+2*crowded])
    print("arm clan K Spread NND")
    for label, table in tables.items():
        for c, row in zip(names, table):
            print(label, c, "%.6f %.6f %.6f" % row)
    print("joint omit_clan Spread NND")
    for c, pair in zip(names, omit_clan(tables["joint"])):
        print(c, "%+.4f %+.4f" % pair)


def jackknife(calendars, data):
    print("nine days omit_date Spread tail p")
    nine = [average(balance(j, cal, data, 9)) for j, cal in enumerate(calendars)]
    dates = sorted({day for cal in calendars for day in cal})
    values, wins = [], 0
    for d in [None]+dates:
        table = [average(balance(j, cal, data, 9, d)) if d in cal else nine[j]
                 for j, cal in enumerate(calendars)]
        r, n = correlation(table, permute=True)
        print(d or "reference", "%+.4f %d/5040 %.4f" % (r, n, n/TOTAL))
        if d:
            values.append(r)
            wins += r >= .75 and n/TOTAL <= .05
    print("omissions", len(dates), "%+.4f %+.4f" % (min(values), max(values)), "passing", wins)


def run():
    source, saved = inputs()
    names, lists, data, old, coarse, dates, strings = records(source, saved["hygiene"])
    arms = baseline(saved, names, lists, data, old)
    filtered = [[i for i in ids if i not in coarse] for ids in lists]
    arms["resolution"] = simple(filtered, data)
    print("support arm clan codas dates valid_date_codas eligible_days eligible_codas")
    schedules = {}
    for label, source_ids in [("dates", lists), ("joint", filtered)]:
        calendars, candidates = [], []
        for c, ids in zip(names, source_ids):
            freq = Counter(dates[i] for i in ids if i in dates)
            eligible = {d for d in freq if freq[d] >= 50}
            selected = [i for i in ids if dates.get(i) in eligible]
            candidates.append(selected)
            calendars.append({d: [i for i in selected if dates[i] == d] for d in eligible})
            print(label, c, len(ids), len(set(map(strings.__getitem__, ids))),
                  freq.total(), len(eligible), len(selected))
        schedules[label] = calendars
        arms[label+"Pool"] = simple(candidates, data)
        arms[label] = [balance(j, cal, data, 10) for j, cal in enumerate(calendars)]
    report(arms, names)
    jackknife(schedules["joint"], data)


if __name__ == "__main__":
    run()
