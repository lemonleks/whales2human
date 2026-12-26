#!/usr/bin/env python3
"""Make a date-only sidecar for focal-coarticulation-metadata.csv.

Python 3.11+, no packages or network needed. Give the script the vowel CSV
(S58B) and the retagged coda CSV (S19A). It leaves both inputs untouched and
writes one row per vowel pair, in input order, to a new CSV. It compares all
six dates per pair; the output contains only coda IDs and ISO calendar dates.

On the pinned files linked from the offer, expect 310/1097 changed rows on
7 tags, including 137/352 on sw061b. This checks calendar joins, not clocks.
"""

import argparse
import csv
import re
from collections import Counter
from datetime import date, datetime, time, timedelta
from pathlib import Path

FIELDS = ("tagondt", "codadt", "codaenddt")
MONTH = {"מרץ": "03", "מאי": "05"}


def tag_date(raw):
    if not re.fullmatch(r"[0-9]{2}-(?:[0-9]{2}|מרץ|מאי)-[0-9]{4}", raw):
        raise ValueError(f"unknown S19A date format: {raw!r}")
    day, month, year = raw.split("-")
    return date(int(year), int(MONTH.get(month, month)), int(day))


def compare(pair, prefix, ref):
    old = [datetime.fromisoformat(pair[prefix + field]) for field in FIELDS]
    # S19A has no tag-on clock time for some codas; use the vowel file's clock
    # time to get the rollover in those cases, never its calendar date.
    tag_time = ref["TagOnTime"]
    tag_on = datetime.combine(tag_date(ref["Date"]), time.fromisoformat(tag_time) if tag_time else old[0].time())
    start = float(ref["TsTo"])
    expected = (tag_on, tag_on + timedelta(seconds=start),
                tag_on + timedelta(seconds=start + float(ref["Duration"])))
    old_tag, new_tag = old[0].date(), tag_on.date()
    if old_tag != new_tag and (old_tag.year, old_tag.day, old_tag.month) != (new_tag.year, new_tag.month, new_tag.day):
        raise ValueError(f"{prefix}tagondt differs by more than a day/month swap: {old_tag} vs {new_tag}")
    for field, a, b in zip(FIELDS, old, expected):
        if a.tzinfo is not None or b.tzinfo is not None:
            raise ValueError(f"{prefix + field} has a timezone; expected the source files' naive clocks")
        if abs(a - datetime.combine(a.date(), b.time())) > timedelta(milliseconds=1):
            raise ValueError(f"{prefix + field} time disagrees with joined tag by more than 1 ms")
        if a.date() not in (b.date(), old_tag + (b.date() - new_tag)):
            raise ValueError(f"{prefix + field} date is inconsistent with tag-on and elapsed time: {a.date()} vs {b.date()}")
    return [(a.date(), b.date()) for a, b in zip(old, expected)]


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("vowels", type=Path, help="S58B focal-coarticulation-metadata.csv")
    parser.add_argument("retagged", type=Path, help="S19A dswp-2014-2016-retagged-maor-2025.csv")
    parser.add_argument("output", type=Path, help="new date-only CSV path (must not exist)")
    args = parser.parse_args()

    try:
        with args.vowels.open(encoding="utf-8-sig", newline="") as file:
            pairs = list(csv.DictReader(file))
        if not pairs:
            raise ValueError("no vowel pairs")
        ids = {row[key] for row in pairs for key in ("prevcodanum", "codanum")}
        if not all(key.isascii() and key.isdecimal() for key in ids):
            raise ValueError("vowel coda IDs must be nonempty ASCII integers")

        refs, duplicates = {}, set()
        with args.retagged.open(encoding="utf-8-sig", newline="") as file:
            for row in csv.DictReader(file):
                key = row["codaNUM2018"]
                if key in ids:
                    if key in refs:
                        duplicates.add(key)
                    refs[key] = row
        missing = ids - refs.keys()
        if missing or duplicates:
            raise ValueError(f"missing S19A IDs: {sorted(missing)}; non-unique S19A IDs: {sorted(duplicates)}")

        rows, totals, changed = [], Counter(), Counter()
        missing_clock = 0
        for i, pair in enumerate(pairs, 1):
            prev, cur = pair["prevcodanum"], pair["codanum"]
            tag = refs[cur]["Tag"]
            try:
                if not tag or refs[prev]["Tag"] != tag:
                    raise ValueError("the two IDs do not identify the same tag")
                dates = compare(pair, "prev", refs[prev]) + compare(pair, "", refs[cur])
            except (ValueError, KeyError) as error:
                raise ValueError(f"vowel pair {i} (coda IDs {prev}, {cur}): {error}") from error
            missing_clock += sum(not refs[key]["TagOnTime"] for key in (prev, cur))
            totals[tag] += 1
            changed[tag] += any(old != new for old, new in dates)
            rows.append([prev, cur, *(day for pair_dates in dates for day in pair_dates)])

        with args.output.open("x", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["prevcodanum", "codanum", *(f"{prefix}{field}_{version}_date"
                            for prefix in ("prev", "") for field in FIELDS for version in ("old", "new"))])
            writer.writerows(rows)
    except (OSError, ValueError, KeyError, csv.Error) as error:
        parser.exit(1, f"Could not write date sidecar: {error}\n")

    print(f"Changed {changed.total()}/{len(pairs)} rows on {sum(n > 0 for n in changed.values())} tags; "
          f"{len(ids)} matched IDs, 0 missing or non-unique.")
    for tag in sorted(totals):
        print(f"  {tag}: {changed[tag]}/{totals[tag]} changed")
    print(f"S19A tag-on clock time missing for {missing_clock}/{2 * len(pairs)} coda references; "
          "used the vowel file's time of day for rollover only.")


if __name__ == "__main__":
    main()
