#!/usr/bin/env python3
"""Independent metadata-only check of the frozen model's estimability."""
import csv
import hashlib
from collections import defaultdict
from datetime import datetime, timedelta
from itertools import combinations
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parent / "hawaii-codas-false-alarms-minutes.csv"
SHA = "669f8d732e035f68fb097efb376e1d388f9719bd5a37a0a86a296e51590cbf28"
LO, HI = datetime(2017, 11, 9, 0, 55), datetime(2017, 11, 9, 2, 55)


def main():
    assert hashlib.sha256(DATA.read_bytes()).hexdigest() == SHA
    rows = []
    excluded = 0
    with DATA.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            time = datetime.fromisoformat(r["unit"][:10]) + timedelta(seconds=float(r["start"]))
            if LO <= time <= HI:
                excluded += 1
                continue
            assert time.date().isoformat() == r["unit"][:10]
            rows.append((r["place"], r["unit"][:10], bool(r["other_species"]), time.hour // 6))

    places, dates = sorted({r[0] for r in rows}), sorted({r[1] for r in rows})
    # Independently build intercept + treatment-coded place/date, species flag,
    # and (for the full matrix) clock indicators, without reading alarm counts.
    base = [[1.0] + [float(r[0] == p) for p in places[1:]]
            + [float(r[1] == d) for d in dates[1:]] + [float(r[2])] for r in rows]
    full = [row + [float(r[3] == b) for b in (1, 2, 3)] for row, r in zip(base, rows)]
    r0 = int(np.linalg.matrix_rank(base))
    matrix = np.asarray(full)
    r1 = int(np.linalg.matrix_rank(matrix))
    print(f"rows={len(rows)} places={len(places)} dates={len(dates)}")
    print(f"base_rank={r0} full_rank={r1} clock_rank_increment={r1-r0}/3")
    assert (len(rows), len(places), len(dates), r0, r1) == (10473, 27, 37, 41, 43)
    cells = defaultdict(lambda: [0, 0, 0, 0])
    strata = defaultdict(int)
    for place, date, flag, bin_id in rows:
        cells[place, date][bin_id] += 1
        strata[place, date, int(flag), bin_id] += 1
    totals = tuple(sum(counts[i] for counts in cells.values()) for i in range(4))
    one_half = sum(not (sum(counts[:2]) and sum(counts[2:])) for counts in cells.values())
    dates_by_place = defaultdict(set)
    for place, date in cells:
        dates_by_place[place].add(date)
    split_places = sum(len(dates) > 1 for dates in dates_by_place.values())
    assert (excluded, totals, len(cells), one_half, split_places) == (
        97, (3825, 77, 852, 5719), 40, 40, 13
    )
    assert {key: counts for key, counts in cells.items() if counts[1]} == {
        ("4", "2017-09-03"): [360, 77, 0, 0],
    }

    # A contrast is estimable when its coefficient vector lies in the row space.
    estimable = []
    bin_basis = np.vstack((np.zeros(3), np.eye(3)))
    for early, late in combinations(range(4), 2):
        contrast = np.r_[np.zeros(matrix.shape[1] - 3), bin_basis[late] - bin_basis[early]]
        if np.linalg.matrix_rank(np.vstack((matrix, contrast))) == r1:
            estimable.append((early, late))
    assert estimable == [(0, 1), (2, 3)]
    print(f"utc_bin_minutes={totals} cells={len(cells)} one_half_day={one_half} "
          f"places_split_by_date={split_places}")
    print("06-12 coverage: place 4, 2017-09-03, 77 minutes vs 360 in 00-06")
    print("estimable_clock_pairs=06-12 vs 00-06; 18-24 vs 12-18")
    print(f"excluded={excluded} strata={len(strata)}")
    labels = ("00-06", "06-12", "12-18", "18-24")
    print("place,date,other_species_flag,utc_bin,minutes")
    for (place, date, flag, bin_id), count in sorted(strata.items()):
        print(f"{place},{date},{flag},{labels[bin_id]},{count}")
    print("PASS: frozen three-df clock test is not estimable; no alarm counts read")


if __name__ == "__main__":
    main()
