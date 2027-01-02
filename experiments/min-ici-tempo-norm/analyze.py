"""Offline full-endpoint replay and tempo audit. Python 3.11+, stdlib."""
import argparse
import csv
import hashlib
import json
import math
import os
import random
import re
import statistics
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from runpy import run_path
as_published = run_path(str(Path(__file__).resolve().parents[2] / 'tools/as_published.py'))['as_published']

HERE = Path(__file__).resolve().parent
PLAN = "de75db5459c820cf26ef98289a4b06e351b4441a85eba207f7f79371927c756a"
K = range(3, 10)
PRIMARY = ("S02_FP S02_PALI S02_PO S02_REG S02_RI S02_SH S02_SI "
           "S782M_BAL S782M_HEL S01_EC1 S01_EC2 S03_GAL2023").split()
FOCAL = "S19A_FOCAL"
MASKS = ["late", "both", "joined", "twice", "union"]
REPEATS = {*range(135, 149), 278, 279, 1029, 1030, *range(1032, 1039),
           2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101}


def verify(directory):
    plan = (HERE / "plan.md").read_bytes()
    if hashlib.sha256(plan).hexdigest() != PLAN:
        raise ValueError("Plan mismatch")
    paths = {}
    for digest, name in re.findall(r"^([a-f0-9]{64})  (.+)$", plan.decode(), re.M):
        path = as_published((directory if name.startswith("S") else HERE.parents[1]) / name, digest)
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Wrong input: {name}")
        paths[name.split("/")[0] if name.startswith("S") else path.name] = path
    if len(paths) != 10:
        raise ValueError("Incomplete manifest")
    return paths


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def screens(paths, tagged):
    second = defaultdict(set)
    masks = defaultdict(set)
    focal = {i for i, r in tagged.items() if r["Focal"].strip() == "1.0"}
    for p in read(paths["coda-pairs.csv"]):
        a, b = int(p["line"]), int(p["other_line"])
        second[p["table"]].add(int(p["click_twice"] or 0) or max(a, b))
        if p["table"] == "S19A" and {a, b} <= focal:
            masks["both"].update((a, b))
    for i in focal:
        r = tagged[i]
        if r["Tag"].strip() == "sw106a" and float(r["TsTo"]) > 30625:
            masks["late"].add(i)
    for r in read(paths["rows.csv"]):
        if len(r["clicks"].split()) > 1:
            masks["joined"].add(int(r["line"]))
        if int(r["twice"]) > 0:
            masks["twice"].add(int(r["line"]))
    masks["union"] = set().union(*masks.values())
    return second, {key: masks[key] & focal for key in MASKS}


def identify(source, r):
    if source == "S02":
        day = r["date"].strip()
        if re.fullmatch(r"\d{4}-\d\d-\d\d", day):
            return "S02_" + r["clan_name"].strip(), date.fromisoformat(day)
    elif source == "S782M":
        if r["codacontam"].strip().lower() == "clean" and int(r["codanum"]) not in REPEATS:
            day = date(*(int(r[k]) for k in ("year", "month", "day")))
            return "S782M_" + r["loc"].strip(), day
    elif source == "S01":
        if not r["CodaType"].strip().upper().endswith("-NOISE"):
            d, m, y = re.split("[-/]", r["Date"].strip())
            return "S01_" + r["Clan"].strip(), date(int(y), int(m), int(d))
    elif source == "S03":
        return "S03_GAL2023", date.fromisoformat(r["date"].strip())
    elif r["Focal"].strip() == "1.0" and len(r["Tag"].strip()) >= 2:
        return FOCAL, r["Tag"].strip()[:-1]
    return None, None


def load(paths):
    records = defaultdict(list)
    tagged = dict(enumerate(read(paths["S19A"]), 2))
    second, masks = screens(paths, tagged)
    seen = set()
    counts = Counter()
    for source in ("S02", "S782M", "S01", "S03", "S19A"):
        skip = second["DominicaCodas" if source == "S01" else source]
        rows = tagged.values() if source == "S19A" else read(paths[source])
        for i, r in enumerate(rows, 2):
            counts[source] += 1
            if i in skip:
                continue
            try:
                cohort, day = identify(source, r)
                if cohort not in PRIMARY and cohort != FOCAL:
                    continue
                if source == "S03":
                    k = sum(bool(r[f"ICI{j}"].strip()) for j in range(1, 26))
                else:
                    k = int(float(r.get("nClicks", r.get("nclicks")))) - 1
                if k not in K:
                    continue
                gaps = tuple(float(r[f"ICI{j}"]) for j in range(1, k + 1))
            except ValueError:
                continue
            if not all(math.isfinite(g) and g >= .015 for g in gaps):
                continue
            key = cohort, day, tuple(round(g, 6) for g in gaps)
            if key not in seen:
                seen.add(key)
                records[cohort].append((i, day, gaps))
    return records, counts, masks


def rng(kind, cohort):
    digest = hashlib.sha256(f"20261228:{kind}:full:{cohort}".encode()).digest()
    return random.Random(int.from_bytes(digest[:8], "big"))


def reference(pool, mult, coefficients, total):
    """Contract the exact order-statistic curve with the seven OLS weights.

    Visit gaps largest first for minima, smallest first for maxima. At each
    cumulative fraction t, P(t) = sum a_k t^k. A gap contributes its log
    times the jump of P. Tied values telescope, even across date clusters.
    """
    a, b, c, d, e, f, g = coefficients
    mass = 0
    prior = value = 0.0
    inv = 1 / total
    for lv, day, copies in pool:
        m = mult[day]
        if m:
            mass += copies * m
            t = mass * inv
            current = t*t*t * (a + t*(b + t*(c + t*(d + t*(e + t*(f + t*g))))))
            value += lv * (current - prior)
            prior = current
    return value


def analyze_cohort(cohort, rows, scale):
    by_day = defaultdict(list)
    for _, day, gaps in rows:
        mean = statistics.fmean(gaps)
        divisor = {"seconds": 1, "mean": mean, "median": statistics.median(gaps)}[scale]
        by_day[day].append((tuple(g / divisor for g in gaps), mean))
    days = sorted(by_day)
    n = len(days)
    pool, stats = [], []
    for index, day in enumerate(days):
        calls = by_day[day]
        xs = [math.log(len(gaps)) for gaps, _ in calls]
        center = statistics.fmean(xs)
        w = low = pace = high = 0.0
        coeff = Counter()
        hist = Counter()
        for (gaps, mean), x in zip(calls, xs):
            dx = x - center
            w += dx**2
            low += dx * math.log(min(gaps))
            pace += dx * math.log(mean)
            high += dx * math.log(max(gaps))
            coeff[len(gaps)] += dx
            hist.update(gaps)
        stats.append((w, low, pace, high, hist.total(), *(coeff[k] for k in K)))
        pool.extend((math.log(v), index, count) for v, count in hist.items())
    pool.sort(reverse=True)
    effective = [i for i, row in enumerate(stats) if row[0] > 1e-15]

    def fit(mult):
        totals = [sum(m*v for m, v in zip(mult, col)) for col in columns]
        w, low, pace, high, total, *coeff = totals
        if w <= 1e-15:
            return None
        null = reference(pool, mult, coeff, total)
        out = {scale: (low-null)/w}
        if scale == "seconds":
            top = reference(reversed(pool), mult, coeff, total)
            out.update(minimum=low/w, average=pace/w, maximum=high/w, max_adj=(high-top)/w)
        elif scale == "mean":
            out["ratio"] = low/w
        return out

    columns = list(zip(*stats))
    unit = [1] * n
    point = fit(unit)
    # Recover the seven separate expectations for the date sign test.
    curve = [reference(pool, unit, [int(j == k) for j in K], sum(columns[4])) for k in K]
    scores = [stats[i][1] - sum(a*v for a, v in zip(stats[i][5:], curve)) for i in effective]
    if abs(sum(scores)/sum(columns[0]) - point[scale]) > 1e-9:
        raise ArithmeticError("Reference contraction disagrees")
    perm = rng("perm", cohort)
    limit = abs(sum(scores)) - 1e-15
    ge = sum(abs(sum(s if perm.getrandbits(1) else -s for s in scores)) >= limit
             for _ in range(10000))
    lodo = []
    for i in effective:
        unit[i] = 0
        lodo.append(fit(unit)[scale])
        unit[i] = 1
    boot = rng("boot", cohort)
    draws = defaultdict(list)
    for _ in range(2000):
        mult = [0] * n
        for _ in days:
            mult[boot.randrange(n)] += 1
        sample = fit(mult)
        if sample:
            for key, val in sample.items():
                draws[key].append(val)
    return {"size": (len(rows), n, len(effective)), "point": point, "draws": draws,
            "test": ((1+ge)/10001, min(lodo), max(lodo))}


def dl_meta(pairs):
    if any(s <= 0 or not math.isfinite(s) for _, s in pairs):
        raise ValueError("Invalid bootstrap SE")
    a = [1/s**2 for _, s in pairs]
    fixed = sum(w*b for w, (b, _) in zip(a, pairs))/sum(a)
    q = sum(w*(b-fixed)**2 for w, (b, _) in zip(a, pairs))
    excess = max(0, q-len(a)+1)
    tau = excess / (sum(a) - sum(w*w for w in a)/sum(a))
    weights = [1/(s*s + tau) for _, s in pairs]
    beta = sum(w*b for w, (b, _) in zip(weights, pairs))/sum(weights)
    se = 1/math.sqrt(sum(weights))
    p = math.erfc(abs(beta/se)/math.sqrt(2))
    return beta, se, beta-1.96*se, beta+1.96*se, p, q, 100*excess/q if q else 0, tau


def pooled(results, key):
    pairs = [(r["point"][key], statistics.stdev(r["draws"][key])) for r in results
             if r["size"][2] >= 3 and 0 < statistics.stdev(r["draws"][key]) < math.inf]
    if len(pairs) != 12:
        return None
    drops = [dl_meta(pairs[:i]+pairs[i+1:])[0] for i in range(len(pairs))]
    return *dl_meta(pairs), sum(b < 0 for b, _ in pairs), min(drops), max(drops)


def check_replay(data, baseline):
    for saved in data["primary_cohorts"] + [data["validation_s19a_focal"]["full"]]:
        r = baseline[saved["cohort"]]
        if r["size"] != tuple(saved[k] for k in ("n_codas", "n_dates", "n_eff_dates")):
            raise ValueError("Row or date mismatch")
        if (abs(r["point"]["seconds"]-saved["beta_delta"]) > 1e-8 or
                abs(statistics.stdev(r["draws"]["seconds"])-saved["se_delta"]) > 1e-8):
            raise ValueError("Slope or SE mismatch")
    parent = data["meta_primary_delta"]
    meta = pooled([baseline[c] for c in PRIMARY], "seconds")
    expected = (parent["beta_re"], parent["se_re"], *parent["ci95_re"], parent["p_re"])
    if not all(abs(x-y) <= 1e-8 for x, y in zip(expected, meta)):
        raise ValueError("Pooled replay failed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=os.getenv("WHALES_DATA_DIR",
                        Path.home() / "whales2human-inputs"))
    paths = verify(parser.parse_args().data_dir)
    records, counts, masks = load(paths)
    base = {c: analyze_cohort(c, records[c], "seconds") for c in PRIMARY + [FOCAL]}
    check_replay(json.loads(paths["results.json"].read_text()), base)
    for mask, excluded in masks.items():
        records[mask] = [r for r in records[FOCAL] if r[0] not in excluded]
        base[mask] = analyze_cohort(FOCAL, records[mask], "seconds")
    for c, r in base.items():
        r["tests"] = {"seconds": r["test"]}
        for scale in ("mean", "median"):
            fit = analyze_cohort(c if c in PRIMARY else FOCAL, records[c], scale)
            r["point"].update(fit["point"])
            r["draws"].update(fit["draws"])
            r["tests"][scale] = fit["test"]
        r["point"]["change"] = r["point"]["mean"] - r["point"]["seconds"]
        r["draws"]["change"] = [a-b for a, b in zip(r["draws"]["mean"],
                                                   r["draws"]["seconds"], strict=True)]
    report(base, counts, masks)


def report(base, counts, masks):
    primary = [base[c] for c in PRIMARY]
    outcomes = "seconds mean median change minimum average maximum max_adj ratio".split()
    fits = {k: pooled(primary, k) for k in outcomes}
    verdict = "INCONCLUSIVE"
    if fits["mean"]:
        _, _, low, high, p, _, _, _, neg, _, last = fits["mean"]
        if high < 0 and p < .01 and neg >= 8 and last < 0:
            verdict = "PASS"
        elif low > -.169370333641469:
            verdict = "FAIL"
    print("T-4569 replay OK | persistence:", verdict)
    print("source rows kept excluded")
    for source, n in counts.items():
        kept = sum(v["size"][0] for c, v in base.items() if c.startswith(source+"_"))
        print(source, n, kept, n-kept)
    print("primary codas, cohort-days, effective cohort-days:",
          *map(sum, zip(*(r["size"] for r in primary))))
    print("S19A mask focal_flagged removed retained")
    for mask in MASKS:
        n = base[mask]["size"][0]
        print(mask, len(masks[mask]), base[FOCAL]["size"][0]-n, n)
    print("\nDL outcome beta SE lo95 hi95 p Q I2_pct tau2 negative LOCO_min LOCO_max")
    for key, row in fits.items():
        if row is None:
            print(key, "ineligible")
            continue
        print(key, "%.9f %.9f %.9f %.9f %.8g %.4f %.3f %.6f %d %.6f %.6f" % row)
    print("\ncohort codas days effective all_three_negative")
    for c, r in base.items():
        print(c, *r["size"], int(all(r["point"][k] < 0 for k in ("minimum", "average", "maximum"))))
    print("\ncohort outcome beta SE lo95 hi95 valid_boot [flip_p LODO_min LODO_max]")
    for c, r in base.items():
        for key in outcomes:
            draws = r["draws"][key]
            q = statistics.quantiles(draws, n=40, method="inclusive")
            fields = (r["point"][key], statistics.stdev(draws), q[0], q[-1], len(draws))
            line = "%.6f %.6f %.6f %.6f %d" % fields
            if key in r["tests"]:
                line += " %.6f %.6f %.6f" % r["tests"][key]
            print(c, key, line)


if __name__ == "__main__":
    main()
