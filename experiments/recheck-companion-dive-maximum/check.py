"""Independently reconstruct the matched departures, losses and clock checks."""
import argparse
from bisect import bisect_left
from collections import Counter
import csv
from datetime import datetime, timedelta, timezone
from fractions import Fraction
from hashlib import sha256
from io import StringIO
from itertools import product
import json
import math
from pathlib import Path
import subprocess


DIRECTORY = Path(__file__).resolve().parent
VERSION = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d:experiments/up-together/dives.csv"


def utc(value):
    epoch = datetime(1970, 1, 1, tzinfo=timezone.utc)
    return (datetime.fromisoformat(value[:-1] + "+00:00") - epoch) // timedelta(seconds=1)


PANELS = {
    "march": (utc("2007-03-27T21:50:00Z"), utc("2007-03-30T00:00:00Z"), (4400837, 4405841, 4405843, 4405963)),
    "april": (utc("2007-04-03T01:41:00Z"), utc("2007-04-10T06:00:00Z"), (4400829, 4405883, 4405910, 4405922)),
}


def source():
    data = subprocess.run(
        ["git", "show", VERSION], cwd=DIRECTORY.parents[1], capture_output=True, check=True,
    ).stdout
    assert sha256(data).hexdigest() == "9a72544b91ca200d9db8b70e3905960f76bc344816eed11281f455d4b26eadc6"
    lines = list(csv.reader(StringIO(data.decode("utf-8"))))
    assert len(lines) == 2107 and lines[0] == ["whale", "leaves", "turns", "back", "deepest_m"]
    tags = {}
    for tag, start, turn, back, value in lines[1:]:
        first, middle, last = map(utc, (start, turn, back))
        value = Fraction(value)
        assert first <= middle < last and value >= 200
        tags.setdefault(int(tag), []).append((first, last, value))
    for rows in tags.values():
        rows.sort()
        assert all(a[0] < b[0] and a[1] <= b[0] for a, b in zip(rows, rows[1:]))
    return tags


def make_predictions(own, peer):
    center = (own[-1] + sorted(own[:3])[1]) / 2
    recent = center + (peer[-1] - sorted(peer[1:4])[1]) / 2
    stale = center + (peer[-2] - sorted(peer[:3])[1]) / 2
    return tuple(max(Fraction(200), value) for value in (center, recent, stale))


def rebuild(panel, rows, offsets=None, exclude_clock_pair=False):
    start, stop, members = PANELS[panel]
    offsets = offsets or dict.fromkeys(members, 0)
    returns = {tag: [r[1] + offsets[tag] for r in rows[tag]] for tag in members}
    scored, rejected = {}, {}
    for target in members:
        for i, (native_issue, native_back, actual) in enumerate(rows[target]):
            issue = native_issue + offsets[target]
            if issue < start or issue + 5400 > stop:
                continue
            locator = target, i + 1
            j = bisect_left(returns[target], issue)
            if j < 4 or returns[target][j - 4] < issue - 21600:
                rejected[locator] = "own_history"
                continue
            preferred = []
            for donor in members:
                if donor == target or (exclude_clock_pair and {target, donor} == {4405841, 4405963}):
                    continue
                k = bisect_left(returns[donor], issue - 180)
                if (
                    k >= 5 and returns[donor][k - 1] >= issue - 3600
                    and returns[donor][k - 5] >= issue - 21600
                ):
                    preferred.append((-returns[donor][k - 1], donor, k))
            if not preferred:
                rejected[locator] = "donor_history"
                continue
            _, donor, k = min(preferred)
            if native_back - native_issue > 5400:
                rejected[locator] = "outcome_horizon"
                continue
            b = [item[2] for item in rows[target][j - 4:j]]
            a = [item[2] for item in rows[donor][k - 5:k]]
            predicted = make_predictions(b, a)
            scored[locator] = {
                "whale": target, "index": i + 1, "time": issue, "block": (issue - start) // 21600,
                "donor": donor, "donor_indices": list(range(k, k - 5, -1)),
                "own_indices": list(range(j, j - 4, -1)),
                "actual": actual, "predicted": predicted, "signed_error": tuple(p - actual for p in predicted),
            }
    return scored, rejected


def summarize(scored):
    totals = {}
    for (tag, _), row in scored.items():
        errors = totals.setdefault(tag, [[], [], []])
        for column, value in zip(errors, row["signed_error"]):
            column.append(abs(value))
    by_target = {}
    for tag, errors in totals.items():
        n = len(errors[0])
        by_target[str(tag)] = {"n": n, "mae": [sum(column) / n for column in errors]}
    mae = (
        [sum(tag["mae"][i] for tag in by_target.values()) / len(by_target) for i in range(3)]
        if by_target else None
    )
    return {
        "n": len(scored),
        "targets": len(by_target),
        "blocks": len({row["block"] for row in scored.values()}),
        "mae": mae,
        "gains": [mae[0] - mae[1], mae[2] - mae[1]] if mae is not None else None,
        "by_target": by_target,
    }


def complete(scored, excluded):
    result = summarize(scored)
    rejected = Counter(excluded.values())
    date = Counter(
        datetime.fromtimestamp(row["time"], timezone.utc).date().isoformat() for row in scored.values()
    )
    donors = Counter(str(row["donor"]) for row in scored.values())
    uses = Counter((row["donor"], row["donor_indices"][0]) for row in scored.values())
    result.update(
        candidates=len(scored) + len(excluded),
        issue_eligible=len(scored) + rejected["outcome_horizon"],
        exclusions={name: rejected[name] for name in ("own_history", "donor_history", "outcome_horizon")},
        by_utc_date=dict(date),
        donor_counts=dict(donors),
        donor_dive_reuse={str(repeat): n for repeat, n in Counter(uses.values()).items()},
    )
    return result


def compare(actual, expected):
    if isinstance(actual, dict):
        assert set(actual) == set(expected)
        for field in actual:
            compare(actual[field], expected[field])
    elif isinstance(actual, (list, tuple)):
        assert len(actual) == len(expected)
        for value, published in zip(actual, expected):
            compare(value, published)
    elif isinstance(actual, Fraction):
        assert math.isclose(float(actual), expected, rel_tol=0, abs_tol=1e-12), (actual, expected)
    else:
        assert actual == expected, (actual, expected)


def support(result):
    return result["n"] >= 10 and len(result["by_target"]) >= 2


def bounds(summaries):
    gains = [value["gains"] for value in summaries if value["gains"] is not None]
    return [(min(axis), max(axis)) for axis in zip(*gains)]


def verify(expected, rows, private):
    groups = {panel: rebuild(panel, rows) for panel in PANELS}
    groups["bar_clock_pair"] = rebuild("march", rows, exclude_clock_pair=True)
    for name, (scored, rejected) in groups.items():
        compare(complete(scored, rejected), expected[name])
        if private is not None:
            cases = private[name]
            compare(scored, {(row["whale"], row["index"]): row for row in cases["covered"]})
            compare(rejected, {(whale, index): reason for whale, index, reason in cases["excluded"]})

    march, _ = groups["march"]
    tags = PANELS["march"][2]
    by_tag = {
        str(tag): summarize({key: row for key, row in march.items() if tag not in (key[0], row["donor"])})
        for tag in tags
    }
    by_block = {
        str(block): summarize({key: row for key, row in march.items() if row["block"] != block})
        for block in {row["block"] for row in march.values()}
    }
    after_first = summarize({key: row for key, row in march.items() if row["block"] > 0})
    compare(by_tag, expected["drop_tag"])
    compare(by_block, expected["drop_six_hour_block"])
    compare(after_first, expected["omit_first_six_hours"])

    shifted_tables = [
        rebuild("march", rows, dict(zip(tags, shifts)))[0] for shifts in product((-60, 0, 60), repeat=4)
    ]
    common = set.intersection(*(set(table) for table in shifted_tables))
    union = set.union(*(set(table) for table in shifted_tables))
    changing = sum(len({
        (row["donor"], tuple(row["donor_indices"]), tuple(row["own_indices"]))
        for table in shifted_tables if (row := table.get(key)) is not None
    }) > 1 for key in union)
    summaries = list(map(summarize, shifted_tables))
    counts = [summary["n"] for summary in summaries]
    compare({
        "scenarios": len(shifted_tables),
        "n_range": [min(counts), max(counts)],
        "unsupported": sum(not support(item) for item in summaries),
        "changed_assignments": changing,
        "noncommon_rows": len(union) - len(common),
        "common_n": len(common),
        "gains_range": bounds(summaries),
        "common_gains_range": bounds([summarize({key: table[key] for key in common}) for table in shifted_tables]),
    }, expected["clock"])
    base = summarize(march)
    checks = list(by_tag.values()) + list(by_block.values()) + summaries + [
        after_first, summarize(groups["bar_clock_pair"][0]),
    ]
    verdict = "UNRESOLVED"
    if base["n"] >= 20 and base["targets"] >= 3 and base["blocks"] >= 3:
        if min(base["gains"]) <= 0:
            verdict = "DID_NOT_BEAT_BOTH_CONTROLS"
        elif min(base["gains"]) >= 5 and all(support(item) and min(item["gains"]) > 0 for item in checks):
            verdict = "RECENT_DEPTH_ADVANTAGE"
    compare(verdict, expected["verdict"])
    losses = [sum(abs(row["signed_error"][1]) >= abs(row["signed_error"][i]) for row in march.values())
              for i in (0, 2)]
    print(f"CHECK_PASS march={len(march)} april={len(groups['april'][0])} clock={len(summaries)}")
    print(f"march recent ties or losses: own={losses[0]} stale={losses[1]}")


def synthetic():
    start, _, members = PANELS["march"]
    donor, target, near_boundary, unused = members
    origin = start - 5400

    def dives(depths, first, spacing):
        return [(first + i * spacing, first + i * spacing + 120, Fraction(depth))
                for i, depth in enumerate(depths)]

    own = dives([400] * 4, origin, 600)
    # This nearer peer is on the forbidden 180 s boundary and has only four earlier returns.
    boundary = dives([800] * 4, origin, 600) + [(start - 300, start - 180, Fraction(900))]
    for last, actual, predicted in ((700, 500, (400, 500, 400)), (500, 400, (400, 400, 400))):
        history = dives([500] * 4 + [last], origin, 1200)
        roster = {donor: history, target: own + [(start, start + 120, Fraction(actual))],
                  near_boundary: boundary, unused: []}
        fixed, _ = rebuild("march", roster)
        case = fixed[(target, 5)]
        assert case["predicted"] == predicted and case["donor"] == donor, (case, predicted, donor)
        # Check the scored implementation on the same admissible synthetic roster.
        import runpy
        scorer = runpy.run_path(str(DIRECTORY / "score.py"))
        dive = scorer["Dive"]
        converted = {tag: [dive(tag, i, a, a, b, depth) for i, (a, b, depth) in enumerate(r, 1)]
                     for tag, r in roster.items()}
        scored, _ = scorer["build"](converted, scorer["MARCH"])
        hit = next(row for row in scored if (row.whale, row.index) == (target, 5))
        assert hit.predicted == predicted and hit.donor == donor
    print("SYNTHETIC_PASS recent shift, persistent level, guard boundary")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    private = json.loads(args.cases.read_text(encoding="utf-8")) if args.cases else None
    expected = json.loads((DIRECTORY / "result.json").read_text(encoding="utf-8"))
    verify(expected, source(), private)
    synthetic()


if __name__ == "__main__":
    main()
