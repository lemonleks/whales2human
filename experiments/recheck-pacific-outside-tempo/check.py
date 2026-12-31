"""Independent S02 replay using positional CSV fields and chord distances."""
from argparse import ArgumentParser
from collections import defaultdict
import csv
from datetime import date
from hashlib import sha256
import json
from math import asin, cos, dist, fsum, isclose, log, radians, sin
from pathlib import Path
from random import Random

SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
SKIP = {
    "1992-06-24", "1992-09-11", "1992-09-12", "1992-09-14", "1992-10-02",
    "1992-10-03", "1992-10-04", "1992-10-22", "1993-01-11", "1993-02-04",
    "1993-02-26", "1993-02-27", "1993-03-28", "1993-04-13", "1993-04-15",
    "1993-04-16", "1993-04-23", "1993-04-24", "1993-04-26", "1993-04-27",
    "1993-04-28",
}
EMPTY = ("", "NA", "NaN", "#N/A")
ALLOWED_CLANS = ("FP", "PALI", "PO", "REG", "RI", "SH", "SI")


def midpoint(values):
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[middle]
    return (ordered[middle - 1] + ordered[middle]) / 2


def avg(values):
    material = list(values)
    return fsum(material) / len(material)


def unit_vector(latitude, longitude):
    a, b = radians(latitude), radians(longitude)
    return cos(a) * cos(b), cos(a) * sin(b), sin(a)


def source(path, repeats):
    tally = dict.fromkeys(("input", "date", "coarse_date", "labels", "position", "click_count",
                           "intervals", "repeat", "retained", "singleton_cells", "eligible_cells"), 0)
    calls = defaultdict(list)
    known_marks = set()
    yearly = defaultdict(set)
    keys = set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        header = next(reader)
        assert header[:12] == ["clan_name", "within_clan_correlation", "coda_type", "grpvar",
                               "loc", "year", "date", "latitude", "longitude", "coda_number",
                               "nclicks", "duration"]
        assert header[12:] == [f"ICI{i}" for i in range(1, 31)]
        for line, record in enumerate(reader, 2):
            tally["input"] += 1
            clan, _, form, group, area, year, day, lat, lon, number, n, _ = map(str.strip, record[:12])
            try:
                actual_date = date(*map(int, day.split("-")))
                if actual_date.isoformat() != day or actual_date.year != int(year):
                    raise ValueError
            except (TypeError, ValueError):
                tally["date"] += 1
                continue
            assert (day, group, number) not in keys
            keys.add((day, group, number))
            if group not in EMPTY:
                yearly[actual_date.year].add(group)
            if day in SKIP:
                tally["coarse_date"] += 1
                continue
            if clan not in ALLOWED_CLANS or any(value in EMPTY for value in (group, area, form)):
                tally["labels"] += 1
                continue
            try:
                y, x = float(lat), float(lon)
                if not abs(y) <= 90 or not abs(x) <= 180:
                    raise ValueError
            except ValueError:
                tally["position"] += 1
                continue
            try:
                count = int(n)
                if count < 3 or count > 10:
                    raise ValueError
            except ValueError:
                tally["click_count"] += 1
                continue
            try:
                gaps = tuple(float(value) for value in record[12:11 + count])
                tail = [float(v) for raw in record[11 + count:] if (v := raw.strip()) not in EMPTY]
                if len(gaps) != count - 1 or not all(0 < val < float("inf") for val in gaps) or any(tail):
                    raise ValueError
            except ValueError:
                tally["intervals"] += 1
                continue
            if not repeats and (day, gaps) in known_marks:
                tally["repeat"] += 1
                continue
            known_marks.add((day, gaps))
            tally["retained"] += 1
            calls[day, area, clan, count, form].append((line, number, group, y, x, log(avg(gaps))))

    cells = {}
    for key, members in sorted(calls.items()):
        if len(members) < 2:
            tally["singleton_cells"] += 1
            continue
        lines, numbers, groups, lats, lons, tempos = zip(*members)
        anchor = lons[0]
        center = (midpoint(lats), (anchor + midpoint((x - anchor + 180) % 360 - 180 for x in lons) + 180) % 360 - 180)
        cells[key] = (date.fromisoformat(key[0]), lines, numbers, set(groups), unit_vector(*center), midpoint(tempos))
    tally["eligible_cells"] = len(cells)
    return cells, yearly, tally


def chord_metres(point, other):
    return round(12_742_000 * asin(min(1, dist(point, other) / 2)))


def matched(cells, yearly, strict):
    form_index = defaultdict(list)
    for key in cells:
        form_index[key[3:]].append(key)
    for key, target in cells.items():
        day, _, _, _, point, observed = target
        pools = defaultdict(dict)
        for candidate in form_index[key[3:]]:
            seen_day, seen_lines, _, groups, donor_point, _ = cells[candidate]
            if candidate[1] == key[1] or seen_day.year >= day.year or (day - seen_day).days <= 30:
                continue
            if groups.isdisjoint(yearly[day.year]):
                pools[seen_day.year][candidate] = (chord_metres(point, donor_point), len(seen_lines))
        for year, pool in sorted(pools.items()):
            possible = []
            vip = sorted([donor for donor in pool if donor[2] == key[2]], key=lambda donor: pool[donor][0])
            outsiders = [donor for donor in pool if donor[2] != key[2]]
            for clan_key in vip:
                clan_distance, clan_n = pool[clan_key]
                if strict and clan_distance != pool[vip[0]][0]:
                    break
                for geo_key in outsiders:
                    geo_distance, geo_n = pool[geo_key]
                    if clan_distance - geo_distance < 50_000 or clan_distance - geo_distance < clan_distance / 10:
                        continue
                    geo_data, clan_data = cells[geo_key], cells[clan_key]
                    delta = abs((geo_data[0] - clan_data[0]).days)
                    if delta <= 30 and clan_n / 2 <= geo_n <= 2 * clan_n and geo_data[3].isdisjoint(clan_data[3]):
                        possible.append((clan_distance, delta, abs(geo_n - clan_n), geo_distance, clan_key, geo_key))
            if possible:
                clan_distance, _, _, geo_distance, clan_key, geo_key = sorted(possible)[0]
                near, far = cells[geo_key][-1], cells[clan_key][-1]
                losses = abs(near - observed), abs(far - observed), abs((near + far) / 2 - observed)
                yield (key, year), (geo_key, clan_key, geo_distance, clan_distance, losses)


def recount(records):
    # Compute stratum weights directly as the product of the four denominators.
    year_days = defaultdict(set)
    date_cells = defaultdict(set)
    cell_donors = defaultdict(set)
    for target, donor_year in records:
        day = target[0]
        year_days[day[:4]].add(day)
        date_cells[day].add(target)
        cell_donors[target].add(donor_year)
    result = []
    for index in range(3):
        result.append(fsum(
            row[4][index] / (len(year_days) * len(year_days[key[0][:4]])
                             * len(date_cells[key[0]]) * len(cell_donors[key]))
            for (key, _), row in records.items()))
    return result if records else None


def compare(expected, observed):
    if expected is None:
        assert observed is None
        return
    assert len(expected) == len(observed)
    for a, b in zip(expected, observed):
        assert isclose(a, b, abs_tol=1e-12, rel_tol=0), (a, b)


def check(panel, records, cells):
    from_audit = {(tuple(row["target"]["key"]), row["donor_year"]): row for row in panel["cases"]}
    assert len(from_audit) == len(panel["cases"])
    assert from_audit.keys() == records.keys()
    for match, (geo, clan, gm, cm, errors) in records.items():
        aud = from_audit[match]
        for arm, cell_id in (("target", match[0]), ("geo", geo), ("clan", clan)):
            day, lines, numbers, groups, point, tempo = cells[cell_id]
            assert tuple(aud[arm]["key"]) == cell_id
            assert tuple(aud[arm]["lines"]) == lines
            assert tuple(aud[arm]["numbers"]) == numbers
            assert set(aud[arm]["groups"]) == groups
            compare([aud[arm]["tempo"]], [tempo])
        assert aud["distance_metres"] == [gm, cm]
        compare(aud["errors"], errors)
        compare([aud["gain"]], [errors[1] - errors[0]])

    summary = panel["summary"]
    overall = recount(records)
    compare(overall, summary["overall_errors"])
    for day, observed in summary["date_errors"].items():
        compare(recount({key: row for key, row in records.items() if key[0][0] == day}), observed)
    years = {}
    for year, observed in summary["year_errors"].items():
        errors = recount({key: row for key, row in records.items() if key[0][0][:4] == year})
        compare(errors, observed)
        years[year] = errors[1] - errors[0]
    if years:
        rng = Random(1298)
        pool = sorted(years)
        draws = sorted(avg(years[pool[rng.randrange(len(pool))]] for _ in pool)
                       for _ in range(10_000))
        compare([draws[249], draws[9749]], summary["interval"])
    remove = {
        "target_date": lambda key: key[0][0],
        "target_year": lambda key: key[0][0][:4],
        "target_area": lambda key: key[0][1],
        "donor_year": lambda key: str(key[1]),
    }
    for option, values in summary["omissions"].items():
        axis, value = option.split(":", 1)
        remaining = {key: row for key, row in records.items() if remove[axis](key) != value}
        errors = recount(remaining)
        compare(errors, values["overall_errors"])
        assert values["counts"]["strata"] == len(remaining)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", type=Path)
    parser.add_argument("audit", type=Path)
    args = parser.parse_args()
    if sha256(args.csv_path.read_bytes()).hexdigest() != SHA:
        parser.error("A verified S02 v2 CSV is required")
    audit = json.loads(args.audit.read_text(encoding="utf-8"))
    for mode, repeats, strict in (("primary", False, False), ("retain_repeats", True, False),
                                  ("unrestricted_nearest_clan", False, True)):
        cells, yearly, tally = source(args.csv_path, repeats)
        records = dict(matched(cells, yearly, strict))
        assert audit[mode]["screen"] == tally
        check(audit[mode], records, cells)
        print(f"INDEPENDENT_CHECK_PASS {mode}: {len(records)} strata and all reported omissions")


if __name__ == "__main__":
    main()
