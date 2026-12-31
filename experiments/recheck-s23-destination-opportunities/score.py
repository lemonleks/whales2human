"""Score the frozen S23 opportunity comparison. Keep the case ledger private."""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
from math import isfinite, log2
from pathlib import Path
from statistics import mean, median


DIGEST = "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"
TAGS = set("""sw05_196a sw05_199a sw05_199b sw05_199c sw08_152a sw09_141a
              sw09_142a sw09_153a sw09_160a sw10_147a sw10_149a sw10_150a""".split())
YEARS = ("2005", "2008", "2009", "2010")
BASELINE = "Baseline"
ACTIVE = {"SON 05", "MFAS", "LFAS", "LFAS-DS"}
INTERVENTIONS = ACTIVE | {"Control approach", "Killer whale sound PB", "Noise control PB"}
METRICS = ("active_rate", "baseline_rate", "active_bits", "baseline_bits",
           "total", "hazard", "residual", "mix_low", "mix_high")


def numeric(value):
    try:
        return float(value)
    except ValueError:
        return float("nan")


def load(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("S23 digest mismatch")
    tags = defaultdict(dict)
    with path.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            tag = row["tagid"].strip()
            seconds = numeric(row["sfromtot"])
            if not isfinite(seconds):
                raise ValueError("Invalid elapsed time")
            stamp = round(seconds)
            minute = stamp // 60
            if abs(stamp - seconds) > 0.01 or stamp % 60 or minute in tags[tag]:
                raise ValueError("Mistimed or duplicate row")
            tags[tag][minute] = (row["experiment"].strip(), numeric(row["state"]),
                                 numeric(row["depth"]))
    if set(tags) != TAGS:
        raise ValueError("Unexpected tag set")
    return tags


def extract(tags, persistent):
    cases = {}
    eligible = {}
    for tag, rows in sorted(tags.items()):
        cutoff = min((minute for minute, row in rows.items() if row[0] in INTERVENTIONS),
                     default=float("inf"))
        for minute, (regime, origin, _) in sorted(rows.items()):
            key = f"{tag}/{minute}"
            arm = "baseline" if regime == BASELINE else "active"
            end = minute + (2 if persistent else 1)
            window = [rows.get(t) for t in range(minute - 4, end + 1)]
            if regime != BASELINE and regime not in ACTIVE:
                cases[key] = {"status": "other_regime"}
            elif any(row is None or row[0] != regime for row in window):
                cases[key] = {"status": "coverage_or_regime", "arm": arm}
            elif arm == "baseline" and end >= cutoff:
                cases[key] = {"status": "baseline_after_intervention", "arm": arm}
            elif any(row[1] not in range(1, 7) for row in window):
                cases[key] = {"status": "invalid_state", "arm": arm}
            else:
                depths = [row[2] for row in window[:5]]
                if any(not isfinite(depth) or depth < 0 for depth in depths):
                    cases[key] = {"status": "invalid_depth", "arm": arm}
                    continue
                middle = median(depths)
                pace = (depths[-1] - depths[0]) / 4
                cell = (int(origin), int(middle >= 100) + int(middle >= 500),
                        -1 if pace < -10 else int(pace > 10))
                destination = int(window[5][1])
                changed = destination != origin and (not persistent or destination == window[6][1])
                eligible[key] = (tag, cell, arm, destination if changed else 0)
    return cases, eligible


def cell_metrics(arms, training, cell, cases):
    denom = sum(training.values()) + 5
    probability = {label: (training[label] + 1) / denom
                   for label in range(1, 7) if label != cell[0]}
    surprise = {label: -log2(prob) for label, prob in probability.items()}
    entropy = sum(prob * surprise[label] for label, prob in probability.items())
    stats = {}
    for arm, items in arms.items():
        scores = []
        for key, destination in items:
            score = surprise.get(destination, 0.0)
            count = int(destination != 0)
            cases[key].update(score=score, entropy=entropy, excess=score - count * entropy)
            scores.append(score)
        stats[arm] = (mean(destination != 0 for _, destination in items), mean(scores))
    active_rate, active_bits = stats["active"]
    baseline_rate, baseline_bits = stats["baseline"]
    delta_rate = active_rate - baseline_rate
    total = active_bits - baseline_bits
    hazard = delta_rate * entropy
    low, high = sorted((delta_rate * min(surprise.values()), delta_rate * max(surprise.values())))
    return dict(zip(METRICS, (active_rate, baseline_rate, active_bits, baseline_bits,
                              total, hazard, total - hazard, low, high)))


def summarize(values):
    if not values:
        return {}
    weight_sum = sum(weight for weight, _ in values)
    return {metric: sum(weight * stats[metric] for weight, stats in values) / weight_sum
            for metric in METRICS}


def compare(tags, persistent):
    cases, eligible = extract(tags, persistent)
    campaigns = {}
    for year in YEARS:
        training = defaultdict(Counter)
        cells = defaultdict(lambda: defaultdict(list))
        for key, (tag, cell, arm, destination) in eligible.items():
            if "20" + tag[2:4] == year:
                cells[tag, cell][arm].append((key, destination))
            elif arm == "baseline" and destination:
                training[cell][destination] += 1
        counts = Counter()
        tag_results = defaultdict(list)
        for (tag, cell), arms in cells.items():
            status = "matched"
            if len(arms) != 2:
                status = "no_same_tag_match"
            elif not training[cell]:
                status = "no_training_change"
            for arm, items in arms.items():
                counts[f"eligible_{arm}"] += len(items)
                counts[f"{status}_{arm}"] += len(items)
                for key, destination in items:
                    if status == "matched":
                        counts[f"matched_changes_{arm}"] += int(destination != 0)
                    cases[key] = {"status": status, "arm": arm, "cell": list(cell),
                                  "destination": destination}
            if status == "matched":
                stats = cell_metrics(arms, training[cell], cell, cases)
                tag_results[tag].append((len(arms["active"]), stats))
        tags_metrics = [(1, summarize(values)) for values in tag_results.values()]
        campaigns[year] = {"counts": dict(counts), "tags": len(tags_metrics),
                           "metrics": summarize(tags_metrics)}
    supported = {year: part["metrics"] for year, part in campaigns.items() if part["metrics"]}
    omissions = {year: summarize([(1, stats) for other, stats in supported.items() if other != year])
                 for year in supported}
    exclusions = Counter(row["status"] for row in cases.values() if "cell" not in row)
    return {"campaigns": campaigns, "metrics": summarize([(1, stats) for stats in supported.values()]),
            "omissions": omissions, "exclusions": dict(exclusions), "cases": cases}


def decision(results):
    if any(len(panel["omissions"]) < 2 for panel in results.values()):
        return "INCONCLUSIVE COVERAGE"
    primary = results["primary"]["metrics"]
    every_campaign = all(part["metrics"][metric] > 0
                         for panel in results.values() for part in panel["campaigns"].values()
                         if part["metrics"] for metric in ("total", "residual"))
    if primary["total"] >= 0.025 and primary["residual"] >= 0.025 and every_campaign:
        return "DESCRIPTIVE PATTERN MET"
    return "REGISTERED PATTERN UNSUPPORTED"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("ledger", type=Path)
    args = parser.parse_args()
    tags = load(args.csv)
    panels = {"primary": compare(tags, False), "persistent": compare(tags, True)}
    verdict = decision(panels)
    for name, panel in panels.items():
        print(name, json.dumps({k: v for k, v in panel.items() if k != "cases"}, sort_keys=True))
        if panel["metrics"]:
            metrics = panel["metrics"]
            print(f"{name}: total {metrics['total']:+.6f}, hazard {metrics['hazard']:+.6f}, "
                  f"destination residual {metrics['residual']:+.6f} bits/minute")
    print(verdict)
    args.ledger.write_text(json.dumps({"panels": panels, "verdict": verdict}, sort_keys=True),
                           encoding="utf-8")


if __name__ == "__main__":
    main()
