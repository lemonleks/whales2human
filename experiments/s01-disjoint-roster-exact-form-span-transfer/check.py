import csv
import io
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction
from hashlib import sha256
from math import fsum, isclose, log
from pathlib import Path

PIN = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"


def load(path):
    data = Path(path).read_bytes()
    assert sha256(data).hexdigest() == PIN
    rows = [(int(r["codaNUM2018"]), r) for r in csv.DictReader(
        io.StringIO(data.decode("utf-8-sig")))]
    assert len({key for key, _ in rows}) == len(rows)
    rows = [(key, r) for key, r in rows if 1 <= key <= 4930]
    gaps = {}
    rounded = {}
    for key, r in rows:
        if Fraction(r["nClicks"]) != 5:
            continue
        try:
            gaps[key] = tuple(Fraction(r["ICI" + str(i)]) for i in (1, 2, 3, 4))
        except ValueError:
            continue
        rounded[key] = tuple(round(gap * 10**7) for gap in gaps[key])
    multiplicity = Counter(rounded.values())
    lookup = defaultdict(list)
    rosters = defaultdict(set)
    unnamed = set()
    for key, r in rows:
        u = r["Unit"].strip()
        if u not in "A D F J N R T U V".split() or r["Clan"].strip() != "EC1":
            continue
        u = "F+U" if u in ("F", "U") else u
        try:
            d, m, y = map(int, re.split("[-/]", r["Date"].strip()))
            t = date(y, m, d).toordinal()
        except ValueError:
            continue
        if y not in range(2005, 2013):
            continue
        tokens = re.findall(r"\b[0-9]{4}\b", r["IDN"])
        rosters[t, u].update(set(tokens) - {"0000"})
        named = re.fullmatch(r"[0-9]{4}", r["IDN"].strip()) and r["IDN"].strip() != "0000"
        if Fraction(r["nClicks"]) == 5 and not named:
            unnamed.add((t, u))
        form = r["CodaType"].strip().upper()
        if (named and key in gaps and multiplicity[rounded[key]] == 1
                and min(gaps[key]) > Fraction(15, 1000)
                and form in ("1+1+3", "2+3", "5R1", "5R2", "5R3")):
            lookup[form].append((t, u, key, sum(gaps[key])))
    days = sorted({t for t, _ in rosters})
    breaks = [t for previous, t in zip(days, days[1:]) if t - previous > 3]
    blocks = {t: sum(t >= start for start in breaks) for t in days}
    labels = {i: date.fromordinal(min(t for t in days if blocks[t] == i)).isoformat()
              for i in set(blocks.values())}
    return lookup, rosters, unnamed, blocks, labels


def choose(lookup, rosters, unnamed, blocks, strict):
    cases = []
    for form, rows in lookup.items():
        library = defaultdict(list)
        for day, unit, key, span in rows:
            if not strict or (day, unit) not in unnamed:
                library[day, unit].append((key, span))
        donors = {panel for panel, calls in library.items() if len(calls) >= 5}
        for (day, unit), target in library.items():
            if len(target) < 3:
                continue
            past = {(t, u) for t, u in donors if 4 <= day - t <= 1825
                    and blocks[t] != blocks[day] and not rosters[t, u] & rosters[day, unit]}
            combinations = [
                ((-s, abs(r - s), abs(len(library[s, unit]) - len(library[r, u])), -r, u),
                 (s, unit), (r, u))
                for s, v in past if v == unit
                for r, u in past if u != unit and abs(r - s) <= 90
            ]
            if not combinations:
                continue
            _, same, rival = min(combinations)
            medians = []
            for donor in (same, rival):
                five = sorted(library[donor],
                              key=lambda c: (sha256(b"w2h-span-v1|" + str(c[0]).encode()).digest(),
                                             c[0]))[:5]
                medians.append(sorted(span for _, span in five)[2])
            cases.append((day, unit, form, same[0], rival[0],
                          [(abs(log(span / medians[0])), abs(log(span / medians[1])))
                           for _, span in target]))
    return cases


def losses(matches, blocks):
    if not matches:
        return None
    panel_counts = Counter((m[0], m[1]) for m in matches)
    day_counts = Counter(t for t, _ in panel_counts)
    block_counts = Counter(blocks[t] for t in day_counts)
    return tuple(
        fsum(fsum(pair[i] for pair in scores) / (len(scores) * panel_counts[t, u]
             * day_counts[t] * block_counts[blocks[t]] * len(block_counts))
             for t, u, _, _, _, scores in matches)
        for i in (0, 1)
    )


def verify(observed, expected):
    if observed is None or expected is None:
        assert observed is expected
    else:
        assert isclose(observed[0], expected["same"], abs_tol=1e-12)
        assert isclose(observed[1], expected["other"], abs_tol=1e-12)
        assert isclose(observed[1] - observed[0], expected["gain"], abs_tol=1e-12)


def main():
    lookup, rosters, unnamed, blocks, labels = load(sys.argv[1])
    reference = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")) if len(sys.argv) == 3 else None
    for name in ("native", "strict"):
        matches = choose(lookup, rosters, unnamed, blocks, name == "strict")
        dates = {m[0] for m in matches}
        units = {m[1] for m in matches}
        used = {blocks[m[k]] for m in matches for k in (0, 3, 4)}
        measures = losses(matches, blocks)
        measurements = "no matched loss" if measures is None else (
            f"same={measures[0]:.6f} other={measures[1]:.6f} gain={measures[1]-measures[0]:+.6f}")
        totals = dict(panels=len(matches), calls=sum(len(m[5]) for m in matches), dates=len(dates),
                      chains=len({blocks[t] for t in dates}), units=len(units))
        if reference:
            expected = reference[name]
            assert all(expected[k] == v for k, v in totals.items())
            verify(measures, expected["losses"])
            assert set(expected["chain_drops"]) == {labels[b] for b in used}
            assert set(expected["unit_drops"]) == units
            for b in used:
                verify(losses([m for m in matches if all(blocks[m[k]] != b for k in (0, 3, 4))],
                              blocks), expected["chain_drops"][labels[b]])
            for u in units:
                verify(losses([m for m in matches if m[1] != u], blocks), expected["unit_drops"][u])
        print(f"{name}: " + " ".join(f"{k}={v}" for k, v in totals.items()) + " " + measurements)
    if reference:
        print("independent count, loss and omission check matched")


if __name__ == "__main__":
    main()
