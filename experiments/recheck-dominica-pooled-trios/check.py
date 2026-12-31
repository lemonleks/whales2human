"""Independently enumerate named trios and verify pair and count witnesses."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from datetime import date
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, groupby
from math import isfinite
from pathlib import Path
from re import fullmatch, match
from xml.etree import ElementTree
from zipfile import ZipFile

DIGEST = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"
CATEGORIES = ("direct", "timing", "cross_covered", "cross_uncovered")


def workbook(path):
    payload = path.read_bytes()
    assert sha256(payload).hexdigest() == DIGEST
    with ZipFile(path) as archive:
        def tree(member):
            xml = archive.read(member)
            return ElementTree.fromstring(xml)

        book = tree("xl/workbook.xml")
        props = book.find("{*}workbookPr")
        assert props is None or props.get("date1904") not in {"true", "1"}
        assert book.find("{*}sheets/{*}sheet").get("name") == "Pix"
        shared = ["".join(t.text or "" for t in si.findall(".//{*}t"))
                  for si in tree("xl/sharedStrings.xml")]
        headers = None
        wanted = {"DateTime", "Organization", "Encounter", "Cluster", "IDN", "Class", "Adults", "Part"}
        for row in tree("xl/worksheets/sheet1.xml").findall("{*}sheetData/{*}row"):
            cells = {}
            for cell in row.findall("{*}c"):
                column = cell.get("r").rstrip("0123456789")
                if headers is not None and column not in headers:
                    continue
                value = cell.findtext("{*}v", "")
                if cell.get("t") == "s":
                    value = shared[int(value)]
                elif cell.get("t") == "inlineStr":
                    value = "".join(t.text or "" for t in cell.findall(".//{*}t"))
                cells[column] = value.strip()
            if headers is None:
                headers = {column: value for column, value in cells.items() if value in wanted}
                assert set(headers.values()) == wanted
            else:
                yield {name: cells.get(column, "") for column, name in headers.items()}


def number(value):
    if not fullmatch(r"[0-9]+(?:\.0+)?", value):
        return 0
    return int(value.partition(".")[0])


def make_episodes(records):
    invalid = {"2009-03-18", "2016-04-10"} | {f"2010-02-{n:02d}" for n in range(3, 12)}
    classes = defaultdict(list)
    photo_records = []
    for row in records:
        try:
            value = float(row["DateTime"])
        except ValueError:
            continue
        if not isfinite(value):
            continue
        day, second = divmod(round(86400 * value), 86400)
        day = date.fromordinal(date(1899, 12, 30).toordinal() + day)
        stamp = day.isoformat()
        org = row["Organization"].upper()
        if not 2005 <= day.year <= 2016 or org not in {"DAL", "AU"}:
            continue
        if stamp in invalid or stamp.startswith(("2015-02-", "2015-03-")):
            continue
        name = number(row["IDN"])
        if name == 9999 or row["Part"].upper() in {"NOPIC", "BLANK", ""}:
            name = 0
        if name:
            classes[day.year, name].append(row["Class"].upper()[:1])
        event = number(row["Encounter"])
        cluster = row["Cluster"]
        if not event or not cluster:
            continue
        side = (stamp == "2010-03-05" and 201026028 <= number(cluster) <= 201026036
                and second >= 37320)
        adult_count = match("[0-9]+", row["Adults"])
        enough = adult_count is not None and int(adult_count[0]) >= 3
        photo_records.append(((day, org, event), (cluster, side), second, name, enough))
    adults = {key for key, labels in classes.items()
              if max(labels.count("C"), labels.count("M")) * 2 <= len(labels)}
    result = defaultdict(list)
    for (key, _), cluster_rows in groupby(sorted(photo_records), key=lambda row: row[:2]):
        current = None
        prev = None
        for _, _, second, name, enough in cluster_rows:
            if prev is None or second > prev + 900:
                current = defaultdict(set)
                result[key].append(current)
            if name and (key[0].year, name) in adults:
                current[name].add(second)
            if enough:
                current[0].add(second)
            prev = second
    return {key: [{name: sorted(seconds) for name, seconds in episode.items()}
                  for episode in episodes] for key, episodes in result.items()}


def fits(span, *series):
    # The earliest mark of any successful witness occurs in one input series.
    for times in series:
        for begin in times:
            options = [bisect_left(other, begin) for other in series]
            if all(n < len(other) and other[n] <= begin + span
                   for n, other in zip(options, series)):
                return True
    return False


def enumerate_trios(groups, span):
    output = []
    for key, episodes in sorted(groups.items()):
        for trio in combinations(sorted(set().union(*episodes) - {0}), 3):
            opportunity = []
            for a, b in combinations(trio, 2):
                witnesses = [episode for episode in episodes
                             if a in episode and b in episode and fits(span, episode[a], episode[b])]
                if not witnesses:
                    break
                opportunity.append(any(0 in episode and fits(span, episode[0], episode[a], episode[b])
                                       for episode in witnesses))
            if len(opportunity) != 3:
                continue
            together = [episode for episode in episodes if all(a in episode for a in trio)]
            if any(fits(span, *(episode[a] for a in trio)) for episode in together):
                label = "direct"
            elif together:
                label = "timing"
            else:
                label = "cross_covered" if any(opportunity) else "cross_uncovered"
            output.append((key, trio, label, sum(opportunity)))
    return output


def fixtures():
    key = date(2011, 1, 1), "DAL", 1
    first = [{1: [0], 2: [5], 0: [3]}, {1: [10], 3: [15]}, {2: [20], 3: [25]}]
    others = [[{1: [0], 2: [5], 3: [15]}], [{1: [0, 2200], 2: [600], 3: [1600]}],
              [{1: [0], 2: [5]}, *first[1:]]]
    for episodes, expected in zip([first, *others], ("cross_covered", "direct", "timing", "cross_uncovered")):
        actual = enumerate_trios({key: episodes}, 1200)
        assert [case[2] for case in actual] == [expected]
    print("independent fixtures: 4/4")


def summarize(cases, span):
    counts = Counter(case[2] for case in cases)
    date_sizes = Counter(key[0] for key, _, _, _ in cases)
    weighted = {label: Fraction() for label in CATEGORIES}
    for key, _, label, _ in cases:
        weighted[label] += Fraction(1, len(date_sizes) * date_sizes[key[0]])
    print(f"independent {span} s: cliques={len(cases)} dates={len(date_sizes)} "
          f"labels={[counts[label] for label in CATEGORIES]} "
          f"cross_covered={float(weighted['cross_covered']):.6f}")
    return date_sizes


def compare(path, cases, date_sizes):
    with path.open(encoding="utf-8", newline="") as stream:
        observed = {(row["date"], row["organization"], int(row["encounter"]), row["sorted_ids"]):
                    (row["label"], int(row["count_covered_edges"]), Fraction(row["equal_date_weight"]))
                    for row in csv.DictReader(stream)}
    expected = {(str(key[0]), key[1], key[2], str(trio)):
                (label, coverage, Fraction(1, len(date_sizes) * date_sizes[key[0]]))
                for key, trio, label, coverage in cases}
    assert observed == expected, "Independent case membership, classification, coverage or weight differs"
    print(f"exact case reconciliation: {len(expected)}/{len(expected)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--compare-cases", type=Path)
    args = parser.parse_args()
    fixtures()
    groups = make_episodes(workbook(args.workbook))
    primary = enumerate_trios(groups, 1200)
    sizes = summarize(primary, 1200)
    summarize(enumerate_trios(groups, 1040), 1040)
    if args.compare_cases:
        compare(args.compare_cases, primary, sizes)


if __name__ == "__main__":
    main()
