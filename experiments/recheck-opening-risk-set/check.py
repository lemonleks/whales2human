"""Independent reverse-event recount and Newton fit for the common panel."""
import argparse
from collections import Counter, defaultdict
from dataclasses import replace
from fractions import Fraction
from itertools import groupby
from math import exp
from pathlib import Path
from statistics import mean
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


def independent_rosters(catalogue):
    panels = {key: {} for key in ("F", "V")}
    checked = set()
    offsets = (Fraction(3, 4), Fraction(1, 10), Fraction(19, 4))
    for tag, calls in catalogue.items():
        grouped = defaultdict(list)
        for call in calls:
            grouped[call.onset].append(call)
        following = []
        for onset, block in reversed(sorted(grouped.items())):
            if len(block) == 1:
                anchor = block[0]
                role = anchor.role
                window_lo, window_hi = onset - 30, onset + offsets[-1]
                clock_ok = ((tag != "sw14_106a" or window_hi < 30625)
                            and (tag != "sw15_091a" or not window_lo <= 6432 <= window_hi))
                if role > 1 and all(anchor.group) and not anchor.disputed and clock_ok:
                    back = [c for c in calls if window_lo <= c.onset < onset]
                    active = any(
                        (not c.complete or c.clicks[-1] >= onset) and c.onset >= onset - 3
                        for c in back
                    )
                    prefix = sorted((c for c in back if c.group == anchor.group),
                                    key=lambda c: c.onset)
                    invalid = any(
                        c.disputed or not c.complete or len(c.gaps) < 2
                        or any(gap < Fraction(15, 1000) for gap in c.gaps)
                        or len(grouped[c.onset]) != 1 or c.role not in (1, role)
                        or c.clicks[-1] >= onset for c in prefix
                    )
                    previous = [c for c in prefix if c.role == role]
                    if not active and not invalid and previous and sum(c.role == 1 for c in prefix) >= 2:
                        checked.add(anchor.line)
                        if (len(anchor.gaps) >= 2 and len(following) == 1
                                and all(g >= Fraction(15, 1000) for g in anchor.gaps[:2])):
                            target = following[0]
                            if (target.onset <= window_hi and not target.disputed
                                    and target.group == anchor.group and target.role in (1, role)):
                                settle = anchor.clicks[2] + offsets[1]
                                decisions = {"F": onset + offsets[0], "V": settle}
                                for key, start in decisions.items():
                                    if not settle <= start < target.onset:
                                        continue
                                    conflict = False
                                    for call in (anchor, previous[-1]):
                                        for c in calls:
                                            if call.line == c.line or c.onset > start:
                                                continue
                                            conflict |= any(abs(t - mark) <= Fraction(1, 500)
                                                            for t in call.clicks[:3]
                                                            for mark in c.clicks if mark <= start)
                                            if conflict:
                                                break
                                        if conflict:
                                            break
                                    if not conflict:
                                        panels[key][anchor.line] = (target.line, int(target.role == 1))
            following = block
    return panels, checked


def independent_predictions(common, clock, model_size):
    output = {}
    for day, group in groupby(sorted(common, key=lambda row: row["date"]),
                              key=lambda row: row["date"]):
        test = list(group)
        train = [case for case in common if case["date"] != day]
        day_sizes = Counter(case["date"] for case in train)
        weights = [1 / (len(day_sizes) * day_sizes[case["date"]]) for case in train]
        raw = [case[clock]["x"][:model_size] for case in train]
        y = np.array([case[clock]["y"] for case in train])
        if len(set(y)) < 2:
            continue
        weighted_means = [sum(w * x for w, x in zip(weights, col)) for col in zip(*raw)]
        sd = [sum(w * (x - center) ** 2 for w, x in zip(weights, col)) ** .5
              for center, col in zip(weighted_means, zip(*raw))]
        sd = np.where(np.array(sd) <= 1e-12, 1.0, sd)
        z = np.array([[1, *((np.array(x) - weighted_means) / sd)] for x in raw])
        penalty = np.diag([0] + [1] * model_size)
        b = np.zeros(model_size + 1)
        for _ in range(100):
            p = np.array([1 / (1 + exp(-v)) if v >= 0 else exp(v) / (1 + exp(v))
                          for v in z @ b])
            g = sum(w * (p_i - y_i) * x for w, p_i, y_i, x in zip(weights, p, y, z)) + penalty @ b
            if max(abs(g)) <= 1e-10:
                break
            curvature = sum(w * p_i * (1 - p_i) * np.outer(x, x)
                            for w, p_i, x in zip(weights, p, z)) + penalty
            b -= np.linalg.solve(curvature, g)
        else:
            raise RuntimeError("Newton fit did not converge")
        for case in test:
            v = b @ np.r_[1.0, (np.array(case[clock]["x"][:model_size]) - weighted_means) / sd]
            output[case["anchor"]] = 1 / (1 + exp(-v)) if v >= 0 else exp(v) / (1 + exp(v))
    return output


def synthetic():
    q = Fraction
    tag = "sw15_061b"
    group = ("example", "2")

    def call(line, role, onset, gaps=(q(".20"), q(".20"))):
        start = q(onset)
        marks = [start]
        for gap in gaps:
            marks.append(marks[-1] + gap)
        return score.Call(line, tag, group, start, role, 44 if role == 1 else 0,
                          gaps, tuple(marks), True, False)

    prefix = [call(2, 1, "-8"), call(3, 2, "-6"), call(4, 1, "-4")]
    def enumerate_anchor(anchor, onset, alternate=()):
        ending = call(6, 1, onset)
        rows, _ = score.enumerate_cases({tag: [*prefix, anchor, ending, *alternate]})
        return next(row for row in rows if row["anchor"] == 5)

    same = call(5, 2, "0", (q(".30"), q(".35")))
    equal = enumerate_anchor(same, "4.75")
    assert equal["F"] == equal["V"] and score.scored(equal, "F")
    edge = enumerate_anchor(same, ".750")
    assert not score.scored(edge, "F") and edge["F"]["end"] == "mark by decision"
    fast = call(5, 2, "0")
    split = enumerate_anchor(fast, ".75")
    assert score.scored(split, "V") and split["F"]["end"] == "mark by decision"
    slow = call(5, 2, "0", (q(".38"), q(".40")))
    pending = enumerate_anchor(slow, "1")
    assert pending["F"]["cue"] == "third pending" and len(pending["F"]["x"]) == 19
    changed = enumerate_anchor(replace(fast, clicks=(*fast.clicks, q(".81")),
                                        gaps=(*fast.gaps, q(".41"))),
                                "1.30", (call(7, 2, "3.0"),))
    original = enumerate_anchor(fast, "1.10")
    for clock in ("F", "V"):
        assert original[clock]["x"] == changed[clock]["x"]
    assert enumerate_anchor(fast, "4.75001")["F"]["end"] == "no mark by cap"


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input", type=Path, nargs="?")
    args = cli.parse_args()
    synthetic()
    print("CHECK_SYNTHETIC equal-clock, differing eligibility, unavailable cue, cutoff and mutation")
    if args.input is None:
        return
    catalogue, _ = score.catalogue(args.input)
    rosters, anchors = independent_rosters(catalogue)
    result, cases = score.analyze(args.input)
    rows = cases["rows"]
    assert anchors == {row["anchor"] for row in rows}
    shared = [row for row in rows if row["anchor"] in rosters["F"].keys() & rosters["V"].keys()]
    worst = 0.0
    for clock, endpoints in rosters.items():
        found = {row["anchor"]: (row["target"][0], row[clock]["y"])
                 for row in rows if score.scored(row, clock)}
        assert found == endpoints
        primary = cases["predictions"][clock + "_common"]
        errors = defaultdict(lambda: defaultdict(list))
        for model, size in score.MODELS.items():
            independent = independent_predictions(shared, clock, size)
            assert independent.keys() == primary.keys()
            for row in shared:
                anchor = row["anchor"]
                if anchor in independent:
                    p = independent[anchor]
                    worst = max(worst, abs(p - primary[anchor][model]))
                    errors[model][row["date"]].append((p - row[clock]["y"]) ** 2)
            for day, error in errors[model].items():
                published = result["scores"][clock + "_common"]["by_date"][day][model]
                assert abs(mean(error) - published) <= 2e-8
        date_gains = [mean(errors["G"][d]) - mean(errors["R"][d]) for d in errors["G"]]
        if date_gains:
            reported = result["scores"][clock + "_common"]["summary"]["G-R"]["mean"]
            assert abs(mean(date_gains) - reported) <= 2e-8
    assert worst <= 2e-8
    print(f"CHECK_ROSTERS prefix={len(anchors)} F={len(rosters['F'])} V={len(rosters['V'])} C={len(shared)}")
    print(f"CHECK_COMMON_MAX_PROBABILITY_DIFF {worst:.3g}")


if __name__ == "__main__":
    main()
