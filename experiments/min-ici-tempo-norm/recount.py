"""Independent row and distribution-function reconstruction of the tempo audit."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from datetime import datetime
from hashlib import sha256
import io
import json
from math import erfc, fsum, isclose, isfinite, log, sqrt
from os import environ
from pathlib import Path
from runpy import run_path
as_published = run_path(str(Path(__file__).resolve().parents[2] / 'tools/as_published.py'))['as_published']
from random import Random

BASE = Path(__file__).resolve().parent
FINGERPRINT = "de75db5459c820cf26ef98289a4b06e351b4441a85eba207f7f79371927c756a"
GROUPS = {
    "S02": "FP PALI PO REG RI SH SI".split(),
    "S782M": ["BAL", "HEL"],
    "S01": ["EC1", "EC2"],
    "S03": ["GAL2023"],
    "S19A": ["FOCAL"],
}
SAMPLES = [prefix + "_" + label for prefix, labels in GROUPS.items() for label in labels]
LABELS = ["late", "both", "joined", "twice", "union"]
MEDITERRANEAN = {135, 136, 137, 138, 139, 140, 141, 142, 143, 144, 145, 146,
                 147, 148, 278, 279, 1029, 1030, 1032, 1033, 1034, 1035,
                 1036, 1037, 1038, 2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101}


def inputs():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--data-dir", default=environ.get("WHALES_DATA_DIR", "~/whales2human-inputs"))
    folder = Path(cli.parse_args().data_dir).expanduser()
    spec = BASE.joinpath("plan.md").read_bytes()
    if sha256(spec).hexdigest() != FINGERPRINT:
        raise SystemExit("Invalid plan")
    buffers = {}
    for line in spec.decode().split("```text\n")[1].split("```")[0].splitlines():
        pin, filename = line.split()
        path = Path(filename)
        source = path.parts[0]
        external = source in GROUPS
        content = as_published((folder if external else BASE.parent.parent) / path, pin).read_bytes()
        if sha256(content).hexdigest() != pin:
            raise SystemExit("Invalid checksum for " + filename)
        buffers[source if external else path.stem] = content.decode("utf-8-sig")
    if len(buffers) != 10:
        raise SystemExit("Input count mismatch")
    return buffers


def parse(text):
    reader = csv.reader(io.StringIO(text, newline=""))
    header = next(reader)
    return [dict(zip(header, (v.strip() for v in values))) for values in reader]


def extract(files):
    events = {name: {} for name in SAMPLES}
    rejected = defaultdict(set)
    focal = parse(files["S19A"])
    labelled = {n for n, row in enumerate(focal, 2) if row["Focal"] == "1.0"}
    conflicts = set()
    for link in parse(files["coda-pairs"]):
        t = link["table"]
        pair = [int(link[col]) for col in ("line", "other_line")]
        rejected[t].add(int(link["click_twice"] or "0") or max(pair))
        if t == "S19A" and all(line in labelled for line in pair):
            conflicts.update(pair)
    faults = {int(r["line"]): r for r in parse(files["rows"])}
    errors = {
        "late": {n for n in labelled if focal[n-2]["Tag"] == "sw106a"
                 and float(focal[n-2]["TsTo"]) > 30625},
        "both": conflicts,
        "joined": {n for n in labelled & faults.keys() if " " in faults[n]["clicks"]},
        "twice": {n for n in labelled & faults.keys() if int(faults[n]["twice"])},
    }
    errors["union"] = set().union(*errors.values())
    sizes = {}
    for src in GROUPS:
        table = focal if src == "S19A" else parse(files[src])
        sizes[src] = len(table)
        used = set()
        for number, row in enumerate(table, 2):
            try:
                if src == "S01":
                    if number in rejected["DominicaCodas"] or row["CodaType"].upper().endswith("-NOISE"):
                        continue
                    label = row["Clan"]
                    day = datetime.strptime(row["Date"].replace("-", "/"), "%d/%m/%Y")
                elif src == "S02":
                    label = row["clan_name"]
                    day = datetime.strptime(row["date"], "%Y-%m-%d")
                elif src == "S03":
                    label = "GAL2023"
                    day = datetime.strptime(row["date"], "%Y%m%d")
                elif src == "S782M":
                    label = row["loc"]
                    if row["codacontam"].casefold() != "clean" or int(row["codanum"]) in MEDITERRANEAN:
                        continue
                    day = datetime(int(row["year"]), int(row["month"]), int(row["day"]))
                else:
                    if number in rejected["S19A"] or number not in labelled or len(row["Tag"]) < 2:
                        continue
                    label = "FOCAL"
                    day = row["Tag"][:-1]
                if label not in GROUPS[src]:
                    continue
                if src == "S03":
                    values = [row["ICI"+str(i)] for i in range(1, 26)]
                    while values and not values[-1]:
                        values.pop()
                    gaps = list(map(float, values))
                else:
                    length = int(float(row["nclicks" if src in ("S02", "S782M") else "nClicks"]))
                    if not 4 <= length <= 10:
                        continue
                    gaps = [float(row["ICI"+str(i)]) for i in range(1, length)]
            except ValueError:
                continue
            if not 3 <= len(gaps) <= 9 or any(g < .015 or not isfinite(g) for g in gaps):
                continue
            key = (day, label, *(round(g, 6) for g in gaps))
            if key not in used:
                used.add(key)
                events[src+"_"+label][number] = day, gaps
    for name, lines in errors.items():
        events[name] = {i: e for i, e in events["S19A_FOCAL"].items() if i not in lines}
    return events, sizes, errors


def iid(ranks, repetition):
    """Integrate the empirical survival function across log spacings.

    Start at the smallest log gap with positive weight. Across each successive
    interval the survival probability is constant. Its kth power integrates
    to the kth minimum's expectation above the start. Negating logs yields
    the maximum. No power-curve contraction or unique-value table is used.
    """
    denom = sum(repetition[day] for _, day in ranks)
    remaining = denom
    inv = 1 / denom
    e3 = e4 = e5 = e6 = e7 = e8 = e9 = 0.
    previous = ranks[0][0]
    for value, day in ranks:
        take = repetition[day]
        if not take:
            continue
        if previous != value:
            p = remaining * inv
            area = (value-previous) * p * p * p
            e3 += area
            area *= p
            e4 += area
            area *= p
            e5 += area
            area *= p
            e6 += area
            area *= p
            e7 += area
            area *= p
            e8 += area
            e9 += area * p
            previous = value
        remaining -= take
    return [ranks[0][0]+v for v in (e3, e4, e5, e6, e7, e8, e9)]


def stream(kind, sample):
    token = ":".join(("20261228", kind, "full", sample))
    return Random(int(sha256(token.encode("ascii")).hexdigest()[:16], 16))


def sd(numbers):
    avg = fsum(numbers)/len(numbers)
    return sqrt(fsum((v-avg)**2 for v in numbers)/(len(numbers)-1))


def dot(a, b):
    return fsum(x*y for x, y in zip(a, b, strict=True))


def measure(sample, events, scale):
    # Collapse responses into day by length cells and center both variables.
    calendar = sorted({day for day, _ in events.values()})
    count = len(calendar)
    indices = dict(zip(calendar, range(count)))
    cells = [defaultdict(list) for _ in calendar]
    ranks = []
    for day, gaps in events.values():
        i = indices[day]
        ordered = sorted(gaps)
        k = len(gaps)
        average = fsum(ordered)/k
        middle = (ordered[(k-1)//2]+ordered[k//2])/2
        divisor = (1, average, middle)[scale]
        cells[i][k].append((log(ordered[0]/divisor), log(average), log(ordered[-1])))
        ranks.extend((log(g/divisor), i) for g in ordered)
    ranks.sort()
    if scale == 0:
        negative = [(-v, i) for v, i in reversed(ranks)]
    factors, responses, weights = [], [], []
    for block in cells:
        size = sum(map(len, block.values()))
        xbar = fsum(log(k)*len(v) for k, v in block.items())/size
        dx = [len(block[k])*(log(k)-xbar) for k in range(3, 10)]
        factors.append(dx)
        weights.append(fsum(len(v)*(log(k)-xbar)**2 for k, v in block.items()))
        products = []
        for j in range(3):
            ybar = fsum(t[j] for items in block.values() for t in items)/size
            products.append(fsum((log(k)-xbar)*fsum(t[j]-ybar for t in items)
                                 for k, items in block.items()))
        responses.append(products)
    active = [i for i in range(count) if weights[i] > 1e-15]
    labels = ["seconds", "mean", "median"]
    key = labels[scale]

    def calculate(frequency, detailed=False):
        denom = dot(frequency, weights)
        if denom <= 1e-15:
            return {}
        null = iid(ranks, frequency)
        scores = [row[0]-dot(a, null) for a, row in zip(factors, responses)]
        if detailed:
            return [scores[i] for i in active]
        result = {key: dot(frequency, scores)/denom}
        if scale == 0:
            opposite = iid(negative, frequency)
            correction = [dot(a, opposite) for a in factors]
            for variable, column in zip(("minimum", "average", "maximum"), zip(*responses)):
                result[variable] = dot(frequency, column)/denom
            result["max_adj"] = result["maximum"] + dot(frequency, correction)/denom
        elif scale == 1:
            result["ratio"] = dot(frequency, [r[0] for r in responses])/denom
        return result

    unit = [1]*count
    estimates = calculate(unit)
    scores = calculate(unit, True)
    flips = stream("perm", sample)
    threshold = abs(fsum(scores))-1e-15
    hits = 1
    for _ in range(10000):
        value = fsum((2*flips.getrandbits(1)-1)*s for s in scores)
        hits += abs(value) >= threshold
    omitted = [calculate([int(j != i) for j in range(count)])[key] for i in active]
    resamples = defaultdict(list)
    generator = stream("boot", sample)
    for _ in range(2000):
        selected = Counter(generator.randrange(count) for _ in range(count))
        draw = calculate([selected[j] for j in range(count)])
        for label, value in draw.items():
            resamples[label].append(value)
    return (len(events), count, len(active)), estimates, resamples, (hits/10001, min(omitted), max(omitted))


def combine(values):
    slopes, variances = zip(*values)
    precision = [1/v for v in variances]
    s = fsum(precision)
    center = dot(precision, slopes)/s
    q = dot(precision, [(x-center)**2 for x in slopes])
    df = len(values)-1
    between = max(0., (q-df)*s/(s*s-dot(precision, precision)))
    w = [1/(v+between) for v in variances]
    b = dot(w, slopes)/fsum(w)
    se = fsum(w)**(-.5)
    return (b, se, b-1.96*se, b+1.96*se, erfc(abs(b)/(se*sqrt(2))),
            q, 100*(1-df/q) if q > df else 0., between)


def meta(table, field):
    values = []
    for sample in SAMPLES[:-1]:
        size, effects, draws, _ = table[sample]
        error = sd(draws[field])
        if size[-1] < 3 or not 0 < error < float("inf"):
            return None
        values.append((effects[field], error**2))
    leave_out = [combine([entry for j, entry in enumerate(values) if j != i])[0]
                 for i in range(len(values))]
    return (*combine(values), sum(beta < 0 for beta, _ in values), min(leave_out), max(leave_out))


def verify_parent(table, prior):
    def require(x, y):
        if not isclose(x, y, abs_tol=1e-8, rel_tol=0):
            raise SystemExit(f"Parent mismatch: {x} vs {y}")

    for check in [*prior["primary_cohorts"], prior["validation_s19a_focal"]["full"]]:
        size, b, draws, _ = table[check["cohort"]]
        for observed, expected in zip(size, ("n_codas", "n_dates", "n_eff_dates")):
            require(observed, check[expected])
        require(b["seconds"], check["beta_delta"])
        require(sd(draws["seconds"]), check["se_delta"])
    saved = prior["meta_primary_delta"]
    for x, y in zip(meta(table, "seconds")[:5],
                    [saved["beta_re"], saved["se_re"], *saved["ci95_re"], saved["p_re"]], strict=True):
        require(x, y)


def bounds(draws):
    values = sorted(draws)

    def at(frac):
        index = (len(values)-1)*frac
        left = int(index)
        return values[left]+(index-left)*(values[left+1]-values[left])

    return at(.025), at(.975)


def emit(table, sizes, flags):
    fields = ("seconds", "mean", "median", "change", "minimum", "average",
              "maximum", "max_adj", "ratio")
    aggregate = {field: meta(table, field) for field in fields}
    decision = "INCONCLUSIVE"
    score = aggregate["mean"]
    if score is not None:
        if score[3] < 0 and score[4] < .01 and score[8] >= 8 and score[-1] < 0:
            decision = "PASS"
        elif score[2] > -.169370333641469:
            decision = "FAIL"
    print(f"T-4569 replay OK | persistence: {decision}")
    print("source rows kept excluded")
    for src, raw in sizes.items():
        n = sum(table[src+"_"+label][0][0] for label in GROUPS[src])
        print(src, raw, n, raw-n)
    totals = [sum(table[s][0][i] for s in SAMPLES[:-1]) for i in range(3)]
    print("primary codas, cohort-days, effective cohort-days:", *totals)
    print("S19A mask focal_flagged removed retained")
    for label, problems in flags.items():
        after = table[label][0][0]
        print(label, len(problems), table["S19A_FOCAL"][0][0]-after, after)
    print("\nDL outcome beta SE lo95 hi95 p Q I2_pct tau2 negative LOCO_min LOCO_max")
    for name, metrics in aggregate.items():
        if metrics is None:
            print(name, "ineligible")
            continue
        formats = ["9f"]*4 + ["8g", "4f", "3f", "6f", None, "6f", "6f"]
        print(name, *(format(v, "."+fmt) if fmt else str(v) for v, fmt in zip(metrics, formats)))
    print("\ncohort codas days effective all_three_negative")
    for name, (size, effects, _, _) in table.items():
        print(name, *size, int(max(effects[v] for v in fields[4:7]) < 0))
    print("\ncohort outcome beta SE lo95 hi95 valid_boot [flip_p LODO_min LODO_max]")
    for name, (_, effects, draws, tests) in table.items():
        for field in fields:
            seq = draws[field]
            stats = [effects[field], sd(seq), *bounds(seq)]
            row = [name, field, *(f"{x:.6f}" for x in stats), str(len(seq))]
            row.extend(f"{x:.6f}" for x in tests.get(field, ()))
            print(" ".join(row))


def run():
    files = inputs()
    events, sizes, flags = extract(files)
    table = {}
    for scale, outcome in enumerate(("seconds", "mean", "median")):
        for name in events:
            if scale == 0 and name == LABELS[0]:
                verify_parent(table, json.loads(files["results"]))
            cohort = name if name in SAMPLES else "S19A_FOCAL"
            size, effects, draws, test = measure(cohort, events[name], scale)
            if not scale:
                table[name] = (size, {}, {}, {})
            _, b, samples, diagnostics = table[name]
            b.update(effects)
            samples.update(draws)
            diagnostics[outcome] = test
            if scale == 1:
                b["change"] = b["mean"]-b["seconds"]
                samples["change"] = [v-samples["seconds"][i] for i, v in enumerate(samples["mean"])]
    emit(table, sizes, flags)


if __name__ == "__main__":
    run()
