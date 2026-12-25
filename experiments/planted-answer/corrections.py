"""Counts asked for by the review of 25 December 2026, from the stored outputs.

  python3 -I corrections.py WORK WORK2          WORK: the runs of the plan. WORK2: the runs of the four pages of added.py

1. The main count for each plant by itself, without the two pages that got a wrong label, and with the four pages that were left out.
2. In how many planted tables does at least one test say yes by its full rule?
3. For each of the 22 tests: does its main number move with the answer, whatever its rule says? "moves" means that all five planted tables
   lie on one side of all five shams.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import added  # noqa: E402
import rules  # noqa: E402
from score import got, state, wilson  # noqa: E402

work, work2 = map(Path, sys.argv[1:3])
WRONG = {"current/coda-1095", "failed/dialogue-history"}      # they ask something else, see the page


def more(page, name):
    r = json.loads((work2 / "out" / page.replace("/", "_") / f"{name}.json").read_text())[0]
    return added.ADDED[page][0](r["out"])


runs = {}
for p, v in rules.PAGES.items():
    plain = got(work, p, "plain") if v[2] else None
    if v[1] == "this" and isinstance(plain, tuple) and not plain[0]:
        for s in ("0.3", "1"):
            runs[p, s] = [[got(work, p, f"{v[0]}-{s}-{n}{e}") for n in range(1, 6)] for e in ("", "-sham")]
main = [p for p, s in runs if s == "0.3" and all(isinstance(r, tuple) for x in runs[p, s] for r in x)]
for p in added.ADDED:
    for s in ("0.3", "1"):
        runs[p, s] = [[more(p, f"type-{s}-{n}{e}") for n in range(1, 6)] for e in ("", "-sham")]
kind = {p: rules.PAGES[p][0] for p in main} | {p: "type" for p in added.ADDED}

print("1. tests that see the answer by their full rule / by the main comparison alone")
for s in ("0.3", "1"):
    for name, pages in (("the 22 of the plan", main), ("answers in time", [p for p in main if kind[p] == "time"]), ("copied rhythm", [p for p in main if kind[p] == "type"]),
                        ("without two wrong labels", [p for p in main if p not in WRONG]), ("and with four left out", [p for p in main if p not in WRONG] + list(added.ADDED))):
        row = []
        for way in (0, 1):
            words = []
            for p in pages:
                x = runs[p, s]
                plain = got(work, p, "plain") if p in rules.PAGES else more(p, "plain")
                if not plain[way] and all(isinstance(r, tuple) for y in x for r in y):
                    words.append(state([r[way] for r in x[0]], [r[way] for r in x[1]], "this"))
            row.append(wilson(words.count("sees"), len(words)))
        print(f"   size {s:3} {name:26} {row[0]:24} / {row[1]}")

print("2. tables in which at least one test says yes by its full rule, of 5 planted and 5 sham tables")
for s in ("0.3", "1"):
    for k in ("time", "type"):
        for name, pages in (("of the 22", main), ("with the four", main + list(added.ADDED))):
            hits = [sum(any(isinstance(runs[p, s][e][n], tuple) and runs[p, s][e][n][0] for p in pages if kind[p] == k) for n in range(5)) for e in (0, 1)]
            if k == "type" or name == "of the 22":
                print(f"   size {s:3} {k} {name:14} planted {hits[0]}, sham {hits[1]}")

print("3. main number of each test, all planted tables on one side of all shams?   size 0.3 | size 1")
for p in main + list(added.ADDED):
    row = []
    for s in ("0.3", "1"):
        x, y = ([r[2] for r in z if isinstance(r, tuple)] for z in runs[p, s])
        row.append("stops" if len(x) < 5 or len(y) < 5 else "moves" if min(x) > max(y) or max(x) < min(y) else "-")
    print(f"   {p:28} {kind[p]:5}", " | ".join(row))
