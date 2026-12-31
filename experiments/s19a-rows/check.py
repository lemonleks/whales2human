"""Prints the counts of README.md from the tables of this folder: rows.csv, programs.csv, commands.csv and sentences.csv.

  python3 -I experiments/s19a-rows/check.py"""
import collections, csv, sys
from pathlib import Path


def rows(name):
    with open(Path(__file__).with_name(name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main():
    if len(sys.argv) > 1:
        sys.exit(__doc__)
    count, faults = collections.Counter, rows("rows.csv")
    twice, joined = {r["line"] for r in faults if r["twice"] != "0"}, {r["line"] for r in faults if " " in r["clicks"]}
    print(f"rows: {len(faults)}, a click twice in {len(twice)}, codas joined in {len(joined)}, both in {len(twice & joined)}")
    programs = rows("programs.csv")
    print(f"programs: {len(programs)}, in the groups of the plan {sum(r['group'] not in ('another route', 'no such command') for r in programs)}")
    for result, n in count(r["result"] for r in programs).most_common():
        print(f"  {n:5} {result}")
    opened = [r for r in programs if r["result"] in ("another output", "the same output", "stops on a repaired table")]
    print(f"open the table and end: {len(opened)}, a result with the codas cut apart: {sum(bool(r['both'] or r['exact']) and (r['both'] + r['exact']).strip('*') not in ('stops', 'slow') for r in opened)}")
    print("past their own checks only:", sum("*" in r["clicks"] + r["both"] + r["exact"] and not {r["clicks"], r["both"], r["exact"]} & {"other", "same"} for r in opened))
    commands = rows("commands.csv")
    print(f"commands: {len(commands)} of {len({c['program'] for c in commands})} programs,", ", ".join(f"{n} {k}" for k, n in count(c["how"] for c in commands).most_common()))
    entries = rows("sentences.csv")
    print(f"sentences.csv: {len(entries)} places on {len({r['page'] for r in entries})} pages,", ", ".join(f"{n} {k}" for k, n in count(r["kind"] for r in entries).most_common()))
    print("rows without a column on the table without the changed rows:", sum(not r["without"] for r in entries))


if __name__ == "__main__":
    main()
