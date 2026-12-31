"""Recount the scores of tools/table-traps from results.csv. Standard library only, Python 3.9 or later.

    python3 -I tools/table-traps/check.py               scores and planned conditions
    python3 -I tools/table-traps/check.py --data DIR    also the right answers to the 96 new questions, from the source tables,
                                                        and the scores with half a unit of tolerance

DIR holds S02/pacific_coda_data.csv, S03/codasp.galapagos.20260423.csv and S05/Haifa_annotations.csv."""
import argparse
import csv
import hashlib
import re
from datetime import date
from math import comb, log
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARMS = ["no_rules", "run_1", "run_2", "run_3", "advice_only", "earlier_rules", "human_note"]
FILES = {
    "S02/pacific_coda_data.csv": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "S03/codasp.galapagos.20260423.csv": "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
    "S05/Haifa_annotations.csv": "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7",
}
NTH = {w: i for i, w in enumerate("first second third fourth fifth sixth seventh eighth".split(), 1)}
# How far an answer may be from the unrounded right number; other kinds must be exact. The exam compared with the
# rounded number and allowed 1 ms or .11. Rounding adds up to .5 ms, hence 1.51 here. See plan.md, "Scoring".
MARGIN = dict(gavg=1.51, gmax=1.51, hclicks=.11, group=.11)
HALF = dict(gavg=.501, gmax=.501, hclicks=.0501, group=.0501)  # half a unit of the last digit asked for


def number(cell):
    try:
        return float(cell)
    except ValueError:
        return 0.0


def gaps(row, n):
    return [number(row[f"ICI{i}"]) for i in range(1, n + 1)]


def read(folder):
    out = []
    for name, sha in FILES.items():
        raw = (Path(folder) / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != sha:
            raise SystemExit(f"{name}: not the version we used")
        out.append(list(csv.DictReader(raw.decode("utf-8-sig").splitlines())))
    pacific, galapagos, birth = out
    # three rows of S05 have a zero between gaps, so their click count is unclear: left out, as in the exam
    birth = [r for r in birth if all(g > 0 for g in gaps(r, 39)[:sum(g > 0 for g in gaps(r, 39))])]
    return pacific, galapagos, birth


def right(kind, q, pacific, galapagos, birth):
    if kind in ("days", "gavg", "gmax", "least"):
        a, b = re.findall(r"\b2023\d{4}\b", q)
        rows = [r for r in galapagos if a <= r["date"] <= b]
        if kind == "days":
            longer = float(re.search(r"than ([\d.]+) sec", q)[1])
            days = [date(int(d[:4]), int(d[4:6]), int(d[6:])) for d in (r["date"] for r in rows if number(r["codadur"]) > longer)]
            return (max(days) - min(days)).days
        if kind == "least":
            n = int(re.search(r"least (\d+)", q)[1])
            return sum(sum(g > 0 for g in gaps(r, 25)) + 1 >= n for r in rows)
        column = f"ICI{NTH[re.search(r'(\w+) interval', q)[1]]}"
        found = [g for g in (number(r[column]) for r in rows) if g > 0]
        return 1000 * (max(found) if kind == "gmax" else sum(found) / len(found))
    if kind == "whales":  # our mistaken reading: SegmentWhale does not name a whale
        names = set(re.findall(r"CETI[\w-]+", q))
        return len({(r["Recording"], r["SegmentWhale"]) for r in birth if r["Recording"] in names})
    if kind == "hclicks":
        name, minutes = re.search(r"recording (\S+) that .* first (\d+) min", q).groups()
        found = [1 + sum(g > 0 for g in gaps(r, 39)) for r in birth if r["Recording"] == name and float(r["TfS"]) <= 60 * int(minutes)]
        return sum(found) / len(found)
    if kind == "grtypes":
        group, longer = re.search(r"number (\d+) among its codas longer than ([\d.]+) sec", q).groups()
        return len({r["coda_type"] for r in pacific if r["grpvar"] == group and number(r["duration"]) > float(longer)} - {"#N/A"})
    clan, a, b = re.search(r"clan (\w+) from (\d+) to (\d+)", q).groups()  # group
    rows = [r for r in pacific if r["clan_name"] == clan and int(a) <= int(r["year"]) <= int(b)]
    return len(rows) / len({r["grpvar"] for r in rows})


def duel(rows, a, b):
    """Answers that a repairs and breaks against b, and the one-sided exact p"""
    won = sum(r[a + "_ok"] > r[b + "_ok"] for r in rows)
    lost = sum(r[a + "_ok"] < r[b + "_ok"] for r in rows)
    n = won + lost
    return won, lost, sum(comb(n, k) for k in range(won, n + 1)) / 2 ** n


def counts(rows, run, rules):
    new, other = ([r for r in rows if r["set"] == s] for s in ("new", "other"))
    clear = lambda d: d[0] - d[1] >= 10 and d[2] <= .05
    kinds = 0
    for kind in {r["kind"] for r in new}:
        d = duel([r for r in new if r["kind"] == kind], run, "no_rules")
        kinds += d[0] - d[1] >= 3
    safe = duel(other, run, "no_rules")
    return rules >= 2 and clear(duel(new, run, "no_rules")) and kinds >= 2 and safe[0] - safe[1] >= -5 and clear(duel(new, run, "advice_only"))


def passes(rule):
    """The two checks of plan.md, "The learning loop", steps 3 and 4, from the counts in rules.csv"""
    n = {k: int(rule[k]) for k in ("attempt", "repaired", "broken", "others_repaired", "others_broken")}
    helped = n["repaired"] * log(1.6) + n["broken"] * log(.4) >= log(20) + log(n["attempt"])
    return helped and n["others_broken"] - n["others_repaired"] <= 1


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--data")
    folder = p.parse_args().data
    with open(HERE / "results.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    with open(HERE / "rules.csv", encoding="utf-8", newline="") as f:
        rules = list(csv.DictReader(f))
    kept = {a: sum(r["run"] == a and passes(r) for r in rules) for a in ARMS if a.startswith("run_")}
    fair = [r for r in rows if r["kind"] != "whales"]
    print(f"{'':26}" + "".join(f"{a:>15}" for a in ARMS))
    parts = [("new, without whales", [r for r in fair if r["set"] == "new"])]
    parts += [(s, [r for r in rows if r["set"] == s]) for s in ("new", "earlier", "other")]
    parts += [("  " + k, [r for r in rows if r["kind"] == k]) for k in dict.fromkeys(r["kind"] for r in rows if r["set"] == "new")]
    for name, part in parts:
        print(f"{name:20}{len(part):6}" + "".join(f"{sum(int(r[a + '_ok']) for r in part):15}" for a in ARMS))
    print(f"{len(rules)} rules listed, {sum(map(passes, rules))} meet the checks for keeping: " + ", ".join(f"{a} {n}" for a, n in kept.items()))
    for name, part in (("as planned", rows), ("without whales", fair)):
        new = [r for r in part if r["set"] == "new"]
        for run, number_kept in kept.items():
            won, lost, _ = duel(new, run, "no_rules")
            print(f"{name}: {run} repairs {won}, breaks {lost}, {'counts' if counts(part, run, number_kept) else 'does not count'}")
    if folder:
        tables = read(folder)
        new = [r for r in rows if r["set"] == "new"]
        wrong = marks = 0
        for r in new:
            t = right(r["kind"], r["question"], *tables)
            wrong += abs(t - float(r["right"])) > (.501 if r["kind"] in ("gavg", "gmax") else .0501 if r["kind"] in ("hclicks", "group") else 1e-9)
            for a in ARMS:
                ok = r[a] != "" and abs(float(r[a]) - t) <= MARGIN.get(r["kind"], 1e-6)
                marks += ok != (r[a + "_ok"] == "1")
        for r in rows:  # the same answers, marked with half a unit of tolerance
            if r["set"] == "new":
                t = right(r["kind"], r["question"], *tables)
                r.update({a + "_ok": int(r[a] != "" and abs(float(r[a]) - t) <= HALF.get(r["kind"], 1e-6)) for a in ARMS})
        for name, part in (("half a unit, as planned", rows), ("half a unit, without whales", fair)):
            new_part = [r for r in part if r["set"] == "new"]
            print(f"{name}, {len(new_part)}: " + ", ".join(f"{a} {sum(r[a + '_ok'] for r in new_part)}" for a in ARMS))
            for run, number_kept in kept.items():
                won, lost, _ = duel(new_part, run, "no_rules")
                print(f"  {run} repairs {won}, breaks {lost}, {'counts' if counts(part, run, number_kept) else 'does not count'}")
        print(f"{len(new)} right answers recomputed, {wrong} differ; {len(new) * len(ARMS)} marks recomputed, {marks} differ")


if __name__ == "__main__":
    main()
