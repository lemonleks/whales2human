"""Frozen two-second pointing-change benchmark. Private case output is optional."""
import argparse
from collections import defaultdict
from decimal import Decimal, localcontext
from fractions import Fraction
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from xml.etree import ElementTree as XML
from zipfile import ZipFile

DIGEST = "0168ccd1aefaeb639f349be4db977dc1b4322ef0dc93e7b3e86efcb92a59fbf9"
HEADER = (
    "change in p angle (rad)", "change in roll (rad)", "mod rate (Hz)",
    "temporal occ (perc)", "time (sec)", "interaction id", "VeDBA (g)",
    "2ND TAG change in p angle (rad)", "2ND TAG change in roll (rad)",
    "2ND TAG VeDBA (g)",
)
COLUMNS = "ABCDEFGHIJ"
MOTION = "ABGHIJ"
METHODS = ("hold", "history", "recent", "earlier", "mirror")
CONTROLS = ("hold", "history", "earlier", "mirror")
RUNS = "BCD"
SHIFTS = (-1, 0, 1)
ISSUES = range(7, 13)


def text_rows(path):
    source = path.read_bytes()
    if len(source) != 54657 or sha256(source).hexdigest() != DIGEST:
        raise ValueError("Use the original pinned workbook")
    with ZipFile(BytesIO(source)) as archive:
        strings = [
            "".join(item.itertext())
            for item in XML.fromstring(archive.read("xl/sharedStrings.xml")).findall("{*}si")
        ]
        sheet = XML.fromstring(archive.read("xl/worksheets/sheet1.xml"))
    for row in sheet.iterfind(".//{*}row"):
        cells = {}
        for cell in row.findall("{*}c"):
            column = cell.attrib["r"].rstrip("0123456789")
            if column not in COLUMNS or column in cells:
                raise ValueError("Invalid worksheet cell")
            value = cell.findtext("{*}v", "")
            cells[column] = strings[int(value)] if value and cell.get("t") == "s" else value
        yield cells


def encounters(path):
    rows = iter(text_rows(path))
    if next(rows) != dict(zip(COLUMNS, HEADER)):
        raise ValueError("Unexpected worksheet header")
    groups = []
    clock = None
    seen = set()
    for raw in rows:
        cells = {}
        for column, value in raw.items():
            if value.strip().casefold() in {"", "na", "n/a", "#n/a", "nan"}:
                continue
            value = Decimal(value)
            if value.is_finite():
                cells[column] = Fraction(value)
        if not cells:
            continue
        stamp = cells["E"]
        if stamp in seen:
            raise ValueError("Duplicate time")
        if clock is None or abs(stamp - clock - 2) > Fraction(1, 1000):
            groups.append([])
        groups[-1].append(cells)
        clock = stamp
        seen.add(stamp)
    labels = [{row["F"] for row in group if "F" in row} for group in groups]
    if len(labels) != 4 or any(len(label) != 1 for label in labels) or len(set.union(*labels)) != 4:
        raise ValueError("Expected four uniquely labelled continuous encounters")
    coverage = [
        (len(group), sum(set("ABG") <= row.keys() for row in group),
         sum(set(MOTION) <= row.keys() for row in group))
        for group in groups
    ]
    if coverage != [(127, 127, 0), (109, 109, 109), (85, 85, 85), (286, 286, 286)]:
        raise ValueError("Coverage differs from T-4052")
    return dict(zip("ABCD", groups))


def forecasts(focal, partner, issue, shift):
    def p(bin_index):
        return partner[bin_index + shift]

    def change(bin_index):
        return p(bin_index) - p(bin_index - 1)

    hold = focal[issue]
    own = (2 * hold + focal[issue - 1] + focal[issue - 2]) / 4
    history = own + change(issue - 1) / 4
    recent = history + (change(issue) - change(issue - 1)) / 4
    earlier = history + (change(issue - 4) - change(issue - 5)) / 4
    mirror = history + (p(issue + 2) - 2 * p(issue + 3) + p(issue + 4)) / 4
    return dict(zip(METHODS, (max(Fraction(0), v) for v in (hold, history, recent, earlier, mirror))))


def synthetic():
    flat = [Fraction(1)] * 20
    issue = 9
    if set(forecasts(flat, flat, issue, 0).values()) != {1}:
        raise AssertionError("Constant trace must tie")
    focal = flat.copy()
    partner = flat.copy()
    focal[issue + 1] = 2
    partner[issue] = 5
    before = forecasts(focal, partner, issue, 0)
    if before["recent"] != focal[issue + 1] or any(before[name] != 1 for name in CONTROLS):
        raise AssertionError("Recent-only trace must separate")
    focal[issue + 1] = 4
    partner[issue + 2] = 11
    after = forecasts(focal, partner, issue, 0)
    if any(before[name] != after[name] for name in METHODS if name != "mirror"):
        raise AssertionError("Operational forecasts use future data")
    if before["mirror"] == after["mirror"]:
        raise AssertionError("Future edit must change the mirror")
    print("synthetic constant tie, recent lead, and future-edit checks pass")


def score(groups):
    cases = []
    coverage = {}
    for name, rows in groups.items():
        full, tail = divmod(len(rows), 20)
        available = complete = 0
        for index in range(full):
            block = rows[index * 20:(index + 1) * 20]
            available += sum(
                all({"A", "H"} <= block[j].keys() for j in range(t - 2, t + 1))
                for t in ISSUES
            )
            if name == "A" or not all(set(MOTION) <= row.keys() for row in block):
                continue
            complete += 1
            focal = [row["A"] for row in block]
            partner = [row["H"] for row in block]
            for t in ISSUES:
                target = focal[t + 1]
                for shift in SHIFTS:
                    prediction = forecasts(focal, partner, t, shift)
                    errors = {method: abs(value - target) for method, value in prediction.items()}
                    cases.append({
                        "key": [name, index, t, shift], "target": target,
                        "predictions": prediction, "errors": errors,
                        "ties": [method for method in CONTROLS if errors[method] == errors["recent"]],
                        "misses": [method for method in CONTROLS if errors[method] < errors["recent"]],
                    })
        coverage[name] = {
            "rows": len(rows), "full_blocks": full, "tail": tail, "complete_blocks": complete,
            "available": available, "offline_lost": available - complete * len(ISSUES),
            "scored": complete * len(ISSUES),
        }
    return cases, coverage


def mean(items):
    items = list(items)
    return {method: sum(item[method] for item in items) / len(items) for method in METHODS}


def gains(losses):
    return {method: losses[method] - losses["recent"] for method in CONTROLS}


def passes(losses):
    return all(value > 0 for value in gains(losses).values())


def summarize(cases, coverage):
    blocks = defaultdict(list)
    for case in cases:
        name, block, _, shift = case["key"]
        blocks[shift, name, block].append(case["errors"])
    block_scores = {key: mean(items) for key, items in blocks.items()}
    by_shift = {}
    enough = all(coverage[name]["complete_blocks"] >= 2 for name in RUNS)
    guard = {"coverage": enough, "encounter_shift": enough, "drop_block_nominal": enough}
    if not enough:
        return by_shift, guard, "insufficient support"
    for shift in SHIFTS:
        by_run = {name: {block: losses for (s, run, block), losses in block_scores.items()
                        if s == shift and run == name} for name in RUNS}
        run_means = {name: mean(items.values()) for name, items in by_run.items()}
        dropped_runs = {name: mean(v for key, v in run_means.items() if key != name) for name in RUNS}
        dropped_blocks = {}
        for name, items in by_run.items():
            for block in items:
                remaining = mean(v for key, v in items.items() if key != block)
                overall = mean({**run_means, name: remaining}.values())
                dropped_blocks[f"{name}/{block}"] = {"run": remaining, "overall": overall}
        by_shift[str(shift)] = {
            "runs": run_means, "overall": mean(run_means.values()),
            "drop_run": dropped_runs, "drop_block": dropped_blocks,
        }
        guard["encounter_shift"] &= all(passes(losses) for losses in run_means.values())
        if shift == 0:
            guard["drop_block_nominal"] &= all(
                passes(item["run"]) and passes(item["overall"]) for item in dropped_blocks.values()
            )
    return by_shift, guard, "passes fixed benchmark" if all(guard.values()) else "fails fixed benchmark"


def rounded(value):
    with localcontext() as ctx:
        ctx.prec = 30
        return f"{Decimal(value.numerator) / Decimal(value.denominator):.6f}"


def print_report(report):
    coverage = report["coverage"]
    print("coverage run rows full_blocks tail complete_blocks available offline_lost scored")
    for name, counts in coverage.items():
        print(name, *counts.values())
    print("loss radians shift run hold history recent earlier mirror")
    for shift, results in report["by_shift"].items():
        for name, losses in {**results["runs"], "equal-run": results["overall"]}.items():
            print(shift, name, *(rounded(losses[method]) for method in METHODS))
        for label, losses in results["drop_run"].items():
            print(shift, "drop-run", label, *(rounded(losses[method]) for method in METHODS))
        for method in CONTROLS:
            differences = [gains(item["overall"])[method] for item in results["drop_block"].values()]
            print(shift, "drop-block gain range", method, rounded(min(differences)), rounded(max(differences)))
    print("guards", *(f"{key}={value}" for key, value in report["guard"].items()))
    print("verdict", report["verdict"])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("workbook", type=Path, nargs="?")
    parser.add_argument("--cases", type=Path)
    parser.add_argument("--synthetic-only", action="store_true")
    args = parser.parse_args()
    synthetic()
    if args.synthetic_only:
        return
    if args.workbook is None:
        parser.error("workbook path required")
    cases, coverage = score(encounters(args.workbook))
    by_shift, guard, verdict = summarize(cases, coverage)
    report = {"coverage": coverage, "cases": cases, "by_shift": by_shift, "guard": guard, "verdict": verdict}
    print_report(report)
    if args.cases:
        args.cases.write_text(json.dumps(report, default=str, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
