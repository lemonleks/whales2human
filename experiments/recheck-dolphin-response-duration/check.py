"""Independently rebuild response bounds using weighted survival areas."""
from collections import defaultdict
from fractions import Fraction as F
from hashlib import file_digest
from itertools import pairwise, product
from pathlib import Path
from xml.dom.minidom import parseString
from zipfile import ZipFile
import re
import runpy
import sys

PIN = "f5f1451094315f0519454965832c8535d3676bf40f776fcb998fbc7641a0fb85"
RETENTIONS = (F(1), F(9, 10), F(3, 4), F(1, 2))


def rows(path):
    with path.open("rb") as source:
        if file_digest(source, "sha256").hexdigest() != PIN:
            raise ValueError("Wrong workbook")
    with ZipFile(path) as source:
        shared = parseString(source.read("xl/sharedStrings.xml"))
        strings = ["".join(t.firstChild.nodeValue for t in s.getElementsByTagName("t") if t.firstChild)
                   for s in shared.getElementsByTagName("si")]
        sheet = parseString(source.read("xl/worksheets/sheet1.xml"))
    trials = []
    for row in sheet.getElementsByTagName("row"):
        if row.getAttribute("r") == "1":
            continue
        data = {}
        for cell in row.getElementsByTagName("c"):
            col = cell.getAttribute("r").rstrip("0123456789")
            if col not in {"A", "D", "E", "F", "G", "I", "L", "P"}:
                continue
            values = cell.getElementsByTagName("v")
            if values:
                v = values[0].firstChild.nodeValue
                data[col] = (strings[int(v)] if cell.getAttribute("t") == "s" else v).strip()
        trial = data["A"]
        roster = tuple(sorted(data["D"].upper().split()))
        visible = None if data.get("I", "NA").upper() in {"NA", ""} else int(data["I"])
        duration = None if data.get("L", "NA").upper() in {"NA", ""} else min(F(data["L"]), 60)
        trials.append((trial, roster, data["F"], int(data["G"]), data["P"] == "second",
                       trial == "PB33" or bool(re.search(r"\bfemale\b", data["E"], re.I)),
                       visible, duration))
    assert {t[0] for t in trials} == {f"PB{i}" for i in range(1, 41)} and len(trials) == 40
    return trials


def survival(values, total):
    """Return integrated interval widths and mass above the interval."""
    cuts = sorted(set(values) | {F(0), F(60)})
    return [(right - left, F(sum(v >= right for v in values), total))
            for left, right in pairwise(cuts)]


def tail(steps, mass, prevalence, upper):
    if upper:
        return sum(width * min(above, mass) for width, above in steps)
    return sum(width * max(F(0), mass - prevalence + above) for width, above in steps)


def audit(table):
    overlap = {name: arms for name, arms in table.items() if all(arms)}
    if not overlap:
        return None
    missing = [row for arms in overlap.values() for group in arms for row in group if row[6] is None]
    fills = product((0, 1), repeat=len(missing))
    limits = {r: [[], []] for r in RETENTIONS}
    common_masses = []
    equal = []
    undefined = 0
    for fill in fills:
        flags = dict(zip((row[0] for row in missing), fill))
        areas = []
        knots = {F(0), F(1)}
        common = F(0)
        for ally, mate in overlap.values():
            observed = [[trial for trial in arm if flags.get(trial[0], trial[6])] for arm in (ally, mate)]
            p, q = [F(len(visible), len(arm)) for visible, arm in zip(observed, (ally, mate))]
            mass = min(p, q)
            common += mass
            if not mass:
                continue
            steps = []
            for records, arm, prevalence in zip(observed, (ally, mate), (p, q)):
                curve = []
                for maximize in (False, True):
                    vals = [t[7] if t[7] is not None else F(60 * maximize) for t in records]
                    integral = survival(vals, len(arm))
                    curve.append(integral)
                    for _, above in integral:
                        threshold = above if maximize else prevalence - above
                        if 0 < threshold < mass:
                            knots.add(threshold / mass)
                steps.append(curve)
            areas.append((mass, p, q, steps[0], steps[1]))
        common_masses.append(common / len(overlap))
        if not common:
            undefined += 1
            continue

        def numerators(retention):
            lower = upper = F(0)
            for m, p, q, ally, mate in areas:
                attained = retention * m
                lower += tail(mate[0], attained, q, False) - tail(ally[1], attained, p, True)
                upper += tail(mate[1], attained, q, True) - tail(ally[0], attained, p, False)
            return lower, upper

        for r in RETENTIONS:
            lo, hi = numerators(r)
            limits[r][0].append(lo / (r * common))
            limits[r][1].append(hi / (r * common))
        candidates = set(knots)
        for left, right in pairwise(sorted(knots)):
            for a, b in zip(numerators(left), numerators(right)):
                if a * b < 0:
                    candidates.add((b * left - a * right) / (b - a))
        # The feasible interval is closed within each linear segment, so its greatest
        # positive member is a knot or one of the interior roots.
        equal.extend(r for r in candidates if r > 0 and numerators(r)[0] <= 0 <= numerators(r)[1])
    return (len(overlap), [sum(len(arms[i]) for arms in overlap.values()) for i in (0, 1)],
            {r: [min(lo, default=None), max(hi, default=None)] for r, (lo, hi) in limits.items()},
            [min(common_masses), max(common_masses)], max(equal, default=None), undefined)


def table(trials, key):
    grouped = defaultdict(lambda: ([], []))
    for trial in trials:
        grouped[key(trial)][int(trial[4])].append(trial)
    return grouped


def screens(trials):
    roster = lambda trial: trial[1]
    unresolved = [trial[:6] + (None, None) if trial[0] in {"PB17", "PB37"} else trial for trial in trials]
    exact = table(trials, roster)
    cases = {
        "primary": exact,
        "pooled": table(trials, lambda trial: "*"),
        "alliance": table(trials, lambda trial: trial[2]),
        "first": table([t for t in trials if t[3] == 1], roster),
        "roster-order": table(trials, lambda trial: (trial[1], trial[3])),
        "no-ambiguous": table([t for t in trials if t[0] not in {"PB17", "PB37"}], roster),
        "no-female": table([t for t in trials if not t[5]], roster),
        "singleton": table([t for t in trials if len(t[1]) == 1 and t[0] not in {"PB17", "PB37"}], roster),
        "unresolved-PB17-PB37": table(unresolved, roster),
    }
    for name, arms in exact.items():
        if all(arms):
            cases["drop-" + "+".join(name)] = {k: a for k, a in exact.items() if k != name}
    for team in ("KS", "PD", "RR"):
        cases["drop-" + team] = {k: a for k, a in exact.items() if (a[0] or a[1])[0][2] != team}
    return cases


def projected(result):
    if result is None:
        return None
    return tuple(result[k] for k in ("count", "n", "bounds", "mass", "equal", "undefined"))


def planted(module):
    make = module["Trial"]
    for durations, expected in [((10, 40), (F(0), F(30), F(1))),
                                ((20, 40), (F(10), F(30), None))]:
        ids = ("a", "b", "c", "d")
        values = (F(10), None, F(durations[0]), F(durations[1]))
        flags = (1, 0, 1, 1)
        fake = [(id_, ("X",), "KS", 1, index >= 2, False, flags[index], values[index])
                for index, id_ in enumerate(ids)]
        standard = [make(t[0], "Y", *t[1:]) for t in fake]
        other = audit(table(fake, lambda t: t[1]))
        scored = module["describe"](module["groups"](standard, lambda t: t.roster))
        assert other == projected(scored)
        assert (*other[2][F(1)], other[4]) == expected
    print("Synthetic composition-only and robust-duration controls agree")


def main():
    workbook = Path(sys.argv[1])
    module = runpy.run_path(str(Path(__file__).with_name("score.py")))
    planted(module)
    independent = screens(rows(workbook))
    production = module["views"](module["read"](workbook))
    assert independent.keys() == production.keys()
    for label, arms in independent.items():
        actual = audit(arms)
        expected = projected(module["describe"](production[label]))
        if actual != expected:
            raise AssertionError(f"{label}: independent check disagrees: {actual!r} vs {expected!r}")
    print(f"Independent workbook, coverage, bounds and equality check passed for {len(independent)} views")


if __name__ == "__main__":
    main()
