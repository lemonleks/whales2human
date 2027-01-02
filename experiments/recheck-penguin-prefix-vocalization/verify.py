"""Independently recount the pinned input and refit by coordinate descent."""
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean


def data(path):
    pinned = Path(path).read_bytes()
    assert hashlib.sha256(pinned).hexdigest() == (
        "1480671419ace67d8e94d819c758f2954550a7a40cba92ad43fd9ffa392a61a5"
    )
    days = defaultdict(list)
    dispositions = Counter()
    switches = []
    for record in csv.DictReader(pinned.decode("latin-1").splitlines()):
        if record["Type"] != "call":
            continue
        observed = {}
        for action in ("Vocal", "HeadsUp", "Approach"):
            mark = record[action + "Latency"]
            observed[action] = (
                math.inf if mark in ("", "NA") else float(mark)
            )
            assert 0 <= observed[action] <= 60 or observed[action] == math.inf
        approach_flag = record["ApproachYesNo"] == "1"
        if approach_flag and observed["Approach"] <= 5:
            dispositions["already approached"] += 1
            continue
        assert not approach_flag or observed["Approach"] < math.inf
        if observed["Vocal"] == math.inf:
            assert float(record["VocalNcalls"]) == 0 and record["VocalYesNo"] == "0"
        else:
            assert float(record["VocalNcalls"]) > 0
        assert (record["HeadsUpYesNo"] == "1") == (observed["HeadsUp"] < math.inf)
        early = observed["Vocal"] <= 5
        legacy = early and record["VocalYesNo"] == "1"
        assert record["CallType"] in ("flat", "mod", "tv")
        assert record["Context"] in ("commuting", "searching", "after")
        columns = [float(record["CallType"] == label) for label in ("flat", "mod")]
        columns += [float(record["Context"] == label) for label in ("commuting", "searching")]
        columns += [math.log(float(record[field])) for field in ("Npenguins", "Distance")]
        columns += [float(float(record["VocalNcallsBefore"]) > 0), float(observed["HeadsUp"] <= 5)]
        columns += [float(early), float(legacy)]
        y = int(approach_flag)
        dispositions["risk"] += 1
        dispositions["later approaches"] += y
        dispositions["early voices"] += early
        dispositions["legacy early voices"] += legacy
        dispositions["early heads"] += columns[7]
        if early != legacy:
            switches.append((record["expID"], y))
        days[record["Date"]].append((record["expID"], columns, y))
    return days, dispositions, switches


def fitted(train, test, columns):
    response_mean = mean(row[2] for row in train)
    variables = []
    for col in columns:
        values = [row[1][col] for row in train]
        origin = mean(values)
        deviation = math.sqrt(mean((value - origin) ** 2 for value in values))
        if deviation:
            normalized = [(value - origin) / deviation for value in values]
            variables.append((col, origin, deviation, normalized))
    weights = [0.0] * len(variables)
    residuals = [row[2] - response_mean for row in train]
    for _ in range(5000):
        biggest = 0.0
        for i, (_, _, _, values) in enumerate(variables):
            shift = (sum(e * x for e, x in zip(residuals, values)) - weights[i]) / (len(train) + 1)
            biggest = max(biggest, abs(shift))
            weights[i] += shift
            residuals = [e - shift * x for e, x in zip(residuals, values)]
        if biggest < 1e-13:
            break
    else:
        raise AssertionError("Independent solver did not converge")
    predictions = []
    for id_, x, actual in test:
        probability = response_mean
        for weight, (col, origin, deviation, _) in zip(weights, variables):
            probability += weight * (x[col] - origin) / deviation
        predictions.append((id_, min(max(probability, 0.0), 1.0), actual))
    return predictions


def main(table, cases_path):
    days, d, switches = data(table)
    with Path(cases_path).open(encoding="utf-8", newline="") as stream:
        cases = {row["expID"]: row for row in csv.DictReader(stream) if row["status"] == "eligible"}
    assert len(cases) == d["risk"]
    discrepancies = [row for row in cases.values() if row["prefix"] != row["legacy"]]
    assert {(row["expID"], int(row["outcome"])) for row in discrepancies} == set(switches)
    loss = defaultdict(list)
    max_delta = 0.0
    for day, test in days.items():
        train = [row for date, rows in days.items() if date != day for row in rows]
        for arm, columns in (("base", list(range(8))), ("prefix", [*range(8), 8]),
                             ("legacy", [*range(8), 9])):
            predictions = fitted(train, test, columns)
            loss[arm].append(mean((prob - actual) ** 2 for _, prob, actual in predictions))
            for id_, prob, actual in predictions:
                assert actual == int(cases[id_]["outcome"])
                max_delta = max(max_delta, abs(prob - float(cases[id_]["p_" + arm])))
    assert max_delta < 1e-9, max_delta
    print(f"Independent recount: {d['risk']} groups, {d['later approaches']} approaches,"
          f" {len(days)} dates, {len(switches)} switch, {sum(y for _, y in switches)} switch approach")
    print(f"Early observations: {d['early voices']} prefix voices,"
          f" {d['legacy early voices']} legacy voices, {int(d['early heads'])} head lifts")
    print(f"Independent losses: baseline {mean(loss['base']):.6f}, prefix {mean(loss['prefix']):.6f},"
          f" legacy {mean(loss['legacy']):.6f}")
    print(f"Maximum difference across all case forecasts: {max_delta:.2e}")


if __name__ == "__main__":
    main(*sys.argv[1:])