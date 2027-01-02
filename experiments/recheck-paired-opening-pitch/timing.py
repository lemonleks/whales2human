"""Count native-clock opportunities for a ten-tick run without reading motion."""
import argparse
from dataclasses import dataclass
from fractions import Fraction
import json
from math import ceil
from pathlib import Path
from runpy import run_path


R = Fraction
WIDTHS = (R(0), R(1, 4), R(1, 2))


@dataclass(frozen=True)
class Opening:
    lines: tuple[int, int]
    first: Fraction
    third: Fraction
    slowing: bool


def candidates(retag):
    # Reuse the independent acoustic reconstruction, including the two
    # annotation exclusion lists. The scorer and movement reader are not run.
    check = run_path(str(Path(__file__).with_name("check.py")))
    marks = check["raw_codas"](retag)
    for _, a_tag, b_tag, offset, _, _ in check["PICKS"]:
        links = check["independent_links"](marks[a_tag], marks[b_tag], R(offset), a_tag == "sw078c")
        for a, b in links:
            yield Opening((a["idx"], b["idx"]), b["start"], b["third"], b["slow"])


def available_ticks(start, stop):
    """Native sample times in a left-closed, right-open window."""
    return max(0, ceil(10 * stop) - ceil(10 * start))


def count(openings, uncertainty):
    short_trials = [available_ticks(row.first - R(1, 2), row.third - uncertainty)
                    for row in openings]
    return {
        "short/third": sum(ticks >= 10 for ticks in short_trials),
        "short/third with prior tick": sum(ticks >= 11 for ticks in short_trials),
        # A run that can confirm here may extend continuously into the short
        # window. Before-third on this longer window is a counterfactual.
        "long/third": sum(available_ticks(row.first - R(5, 2), row.third - uncertainty) >= 10
                          for row in openings),
        "long/first": sum(available_ticks(row.first - R(5, 2), row.first - uncertainty) >= 10
                          for row in openings),
    }


def issued_set(case_file, openings):
    rows = json.loads(case_file.read_text(encoding="utf-8"))["cases"]
    by_lines = {(case["A"], case["B"]): case for case in rows}
    if len(rows) != len(by_lines) or by_lines.keys() != {opening.lines for opening in openings}:
        raise ValueError("Case file does not match the independent acoustic links")
    for opening in openings:
        case = by_lines[opening.lines]
        if (R(case["F"]), R(case["C"]), case["slow"]) != (
            opening.first, opening.third, opening.slowing
        ):
            raise ValueError("Case file and acoustic openings disagree")
    return {lines for lines, case in by_lines.items() if "H" in case}


def test():
    assert available_ticks(R(0), R(9, 10)) == 9  # Tenth tick equal to bound.
    assert available_ticks(R(0), R(901, 1000)) == 10
    assert available_ticks(R(1, 1000), R(901, 1000)) == 9
    row = Opening((1, 2), R(2), R(591, 200), True)
    result = count([row], R(1, 2))
    assert list(result.values()) == [1, 0, 1, 1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    parser.add_argument("--cases", type=Path, help="Read issue membership from the private scorer output.")
    args = parser.parse_args()
    test()
    openings = list(candidates(args.retag))
    slowing = [row for row in openings if row.slowing]
    panels = {"linked": openings, "linked slowing": slowing}
    if args.cases:
        issued = issued_set(args.cases, openings)
        panels["issued"] = [row for row in openings if row.lines in issued]
        panels["issued slowing"] = [row for row in slowing if row.lines in issued]
    print("Uncertainty widths (seconds): 0, 0.25, 0.5")
    for name, rows in panels.items():
        tallies = [count(rows, width) for width in WIDTHS]
        for column in tallies[0]:
            values = "/".join(str(tally[column]) for tally in tallies)
            print(f"{name} ({len(rows)}) {column}: {values}")
    native = count(slowing, R(1, 2))
    optimal = sum(row.first - R(1, 2) + R(9, 10) < row.third - R(1, 2)
                  for row in slowing)
    optimal_prior = sum(row.first + R(1, 2) < row.third - R(1, 2) for row in slowing)
    print(f"Linked slowing at 0.5 s: native {native['short/third']},"
          f" any phase {optimal}, any phase with prior tick {optimal_prior}")


if __name__ == "__main__":
    main()
