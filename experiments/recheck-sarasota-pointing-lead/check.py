"""Independently re-read cached cells and match the exact private score report."""
import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import itertools
import json
from pathlib import Path
from xml.dom import minidom
import zipfile

NAMES = ("hold", "history", "recent", "earlier", "mirror")
RIVALS = ("hold", "history", "earlier", "mirror")


def load(path):
    if path.stat().st_size != 54657 or hashlib.sha256(path.read_bytes()).hexdigest() != (
        "0168ccd1aefaeb639f349be4db977dc1b4322ef0dc93e7b3e86efcb92a59fbf9"
    ):
        raise ValueError("Unrecognized original workbook")
    with zipfile.ZipFile(path) as book:
        shared = minidom.parseString(book.read("xl/sharedStrings.xml"))
        sheet = minidom.parseString(book.read("xl/worksheets/sheet1.xml"))
    strings = [
        "".join(node.firstChild.data for node in item.getElementsByTagName("t") if node.firstChild)
        for item in shared.getElementsByTagName("si")
    ]

    def as_value(cell):
        values = cell.getElementsByTagName("v")
        raw = values[0].firstChild.data if values and values[0].firstChild else ""
        if raw and cell.getAttribute("t") == "s":
            return strings[int(raw)]
        return raw

    def positions(row):
        columns = [None] * 10
        marked = set()
        for cell in row.getElementsByTagName("c"):
            letter = cell.getAttribute("r").rstrip("0123456789")
            if len(letter) != 1 or letter not in "ABCDEFGHIJ" or letter in marked:
                raise ValueError("Unexpected or repeated column")
            marked.add(letter)
            columns[ord(letter) - ord("A")] = as_value(cell)
        return columns

    def number(raw):
        if raw is None or raw.strip().lower() in (
            "", "na", "n/a", "#n/a", "nan", "inf", "-inf", "+inf", "infinity", "-infinity", "+infinity"
        ):
            return None
        return Fraction(raw)

    raw_rows = iter(sheet.getElementsByTagName("row"))
    if positions(next(raw_rows)) != [
        "change in p angle (rad)", "change in roll (rad)", "mod rate (Hz)", "temporal occ (perc)",
        "time (sec)", "interaction id", "VeDBA (g)", "2ND TAG change in p angle (rad)",
        "2ND TAG change in roll (rad)", "2ND TAG VeDBA (g)",
    ]:
        raise ValueError("Header differs from original")
    data = [[number(value) for value in positions(row)] for row in raw_rows]
    data = [row for row in data if any(value is not None for value in row)]
    clocks = [row[4] for row in data]
    if None in clocks or len(set(clocks)) != len(data):
        raise ValueError("Absent or repeated clock")
    endpoints = [0] + [
        index for index, (a, b) in enumerate(itertools.pairwise(clocks), start=1)
        if abs(b - a - 2) > Fraction("0.001")
    ] + [len(data)]
    runs = [data[start:end] for start, end in itertools.pairwise(endpoints)]
    labels = [{row[5] for row in run if row[5] is not None} for run in runs]
    if len(runs) != 4 or any(len(group) != 1 for group in labels) or len(set.union(*labels)) != 4:
        raise ValueError("Expected four separate interactions")
    return runs


def complete(row, columns=(0, 1, 6, 7, 8, 9)):
    return all(row[column] is not None for column in columns)


def recount(runs):
    cases = []
    coverage = {}
    for name, rows in zip("ABCD", runs):
        starts = range(0, len(rows) - 19, 20)
        complete_starts = [start for start in starts if all(map(complete, rows[start:start + 20]))]
        live = sum(
            all(complete(rows[point], (0, 7)) for point in (tick, tick - 1, tick - 2))
            for start in starts for tick in range(start + 7, start + 13)
        )
        coverage[name] = dict(
            rows=len(rows), full_blocks=len(starts), tail=len(rows) % 20,
            complete_blocks=len(complete_starts), available=live,
            offline_lost=live - 6 * len(complete_starts), scored=6 * len(complete_starts),
        )
        for start in complete_starts:
            for tick in range(start + 7, start + 13):
                y = rows[tick + 1][0]
                focal = [rows[tick - k][0] for k in (0, 1, 2)]
                for clock_shift in (-1, 0, 1):
                    pivot = tick + clock_shift
                    p = {j: rows[pivot + j][7] for j in range(-6, 5)}
                    own_weighted = 2 * focal[0] + focal[1] + focal[2]
                    prior = p[-1] - p[-2]
                    numerators = (
                        4 * focal[0], own_weighted + prior, own_weighted + p[0] - p[-1],
                        own_weighted + prior + p[-4] - 2 * p[-5] + p[-6],
                        own_weighted + prior + p[2] - 2 * p[3] + p[4],
                    )
                    forecasts = {key: max(Fraction(0), n / 4) for key, n in zip(NAMES, numerators)}
                    loss = {key: abs(prediction - y) for key, prediction in forecasts.items()}
                    cases.append(dict(
                        key=[name, start // 20, tick - start, clock_shift], target=y, predictions=forecasts,
                        errors=loss, ties=[key for key in RIVALS if loss[key] == loss["recent"]],
                        misses=[key for key in RIVALS if loss[key] < loss["recent"]],
                    ))
    known = [(len(run), sum(complete(row, (0, 1, 6)) for row in run), sum(map(complete, run))) for run in runs]
    if known != [(127, 127, 0), (109, 109, 109), (85, 85, 85), (286, 286, 286)]:
        raise ValueError("Mismatch against T-4052 coverage")
    return coverage, cases


def weighted(cases):
    """Each retained loss gets the inverse of its run, block and bin denominators."""
    bins = Counter((c["key"][0], c["key"][1]) for c in cases)
    blocks = Counter(run for run, _ in bins)
    totals = Counter()
    for row in cases:
        run, block = row["key"][:2]
        weight = Fraction(1, len(blocks) * blocks[run] * bins[run, block])
        for name, value in row["errors"].items():
            totals[name] += value * weight
    return dict(totals)


def summary(coverage, cases):
    checks = {key: min(coverage[n]["complete_blocks"] for n in "BCD") >= 2
              for key in ("coverage", "encounter_shift", "drop_block_nominal")}
    if not checks["coverage"]:
        return {}, checks, "insufficient support"
    by_shift = {}

    def recent_wins(loss):
        return loss["recent"] < min(loss[method] for method in RIVALS)

    for shift in (-1, 0, 1):
        rows = [case for case in cases if case["key"][3] == shift]
        by_run = {run: weighted([case for case in rows if case["key"][0] == run]) for run in "BCD"}
        drop_run = {run: weighted([case for case in rows if case["key"][0] != run]) for run in "BCD"}
        drop_block = {}
        pairs = sorted({tuple(case["key"][:2]) for case in rows})
        for run, block in pairs:
            retained = [case for case in rows if case["key"][:2] != [run, block]]
            drop_block[f"{run}/{block}"] = {
                "overall": weighted(retained),
                "run": weighted([case for case in retained if case["key"][0] == run]),
            }
        by_shift[str(shift)] = dict(runs=by_run, overall=weighted(rows), drop_run=drop_run, drop_block=drop_block)
        checks["encounter_shift"] &= all(map(recent_wins, by_run.values()))
        if shift == 0:
            checks["drop_block_nominal"] = all(
                recent_wins(item["overall"]) and recent_wins(item["run"]) for item in drop_block.values()
            )
    return by_shift, checks, "passes fixed benchmark" if all(checks.values()) else "fails fixed benchmark"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--against", type=Path)
    args = parser.parse_args()
    coverage, cases = recount(load(args.workbook))
    by_shift, guard, verdict = summary(coverage, cases)
    report = dict(coverage=coverage, cases=cases, by_shift=by_shift, guard=guard, verdict=verdict)
    if args.against:
        first = json.loads(args.against.read_text(encoding="utf-8"))
        second = json.loads(json.dumps(report, default=str))
        for key in second:
            if first[key] != second[key]:
                raise ValueError(f"Independent mismatch in {key}")
        print(f"independent exact match: {len(cases)} shifted cases, coverage, losses, deletions, and verdict")
    else:
        print(f"independent recount: {len(cases)} shifted cases, {verdict}")


if __name__ == "__main__":
    main()
