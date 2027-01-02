#!/usr/bin/env python3
"""Check run.py by another route. Shares no code with run.py or coarse.py.

  python3 -I check.py WORK OUT.csv

1. The copies: the coarse rows found again from the rule of plan.md with decimal arithmetic. `without` is S02 less exactly these rows,
   `loose` changes only them and by at most 6.25 ms, each sham leaves out whole days outside June 1992 to April 1993.
2. times.csv of each copy points at rows with the same coda number.
3. The CSV: every value again from the saved outputs, and every verdict and sign that moves.
4. How the studies' own check.py and verify.py ended on each copy.
"""
import csv, json, sys
from datetime import date
from decimal import Decimal
from pathlib import Path

FIRST, LAST = date(1992, 6, 1), date(1993, 4, 30)


def table(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def day(row):
    try:
        return date.fromisoformat(row["date"])
    except ValueError:
        return None


def gaps(row):
    return [Decimal(v) * 1000 for k, v in row.items() if k[:3] == "ICI" and v not in ("", "NA") and Decimal(v) > 0]


def is_coarse(row):
    d, g = day(row), gaps(row)
    return bool(d and FIRST <= d <= LAST and g and all(min(x % 5, 5 - x % 5) < Decimal("0.051") for x in g))


def check_tables(inputs):
    plain = table(inputs / "plain" / "pacific_coda_data.csv")
    coarse = [is_coarse(r) for r in plain]
    assert table(inputs / "without" / "pacific_coda_data.csv") == [r for r, c in zip(plain, coarse) if not c], "without"
    loose = table(inputs / "loose" / "pacific_coda_data.csv")
    assert len(loose) == len(plain), "loose: rows"
    for a, b, c in zip(plain, loose, coarse):
        if not c:
            assert a == b, "loose: a row that is not coarse differs"
        else:
            assert all(abs(x - y) <= Decimal("6.251") for x, y in zip(gaps(a), gaps(b))), "loose: a gap moved too far"
            assert all(a[k] == b[k] for k in a if k[:3] != "ICI" and k != "duration"), "loose: another column differs"
    print(f"copies: {sum(coarse)} of {len(plain)} rows coarse on {len({day(r) for r, c in zip(plain, coarse) if c})} days")
    for folder in sorted(inputs.glob("sham*")):
        have = table(folder / "pacific_coda_data.csv")
        days = {day(r) for r in have}
        gone = {day(r) for r in plain} - days
        assert have == [r for r in plain if day(r) not in gone], f"{folder.name}: not whole days"
        assert all(d and not FIRST <= d <= LAST for d in gone), f"{folder.name}: a day inside the window"
        print(f"  {folder.name}: {len(plain) - len(have)} rows of {len(gone)} other days out")
    old = table(inputs / "plain" / "times.csv")
    number = {(r["row"], r["coda_number"]) for r in old}
    for folder in sorted(inputs.iterdir()):
        have = table(folder / "pacific_coda_data.csv")
        for r in table(folder / "times.csv"):
            assert have[int(r["row"]) - 1]["coda_number"] == r["coda_number"], f"{folder.name}: times.csv points elsewhere"
    print(f"times.csv: every entry of every copy points at its coda number ({len(number)} in the published one)")


def leaves(x, at=""):
    if isinstance(x, (dict, list)):
        for k, v in (x.items() if isinstance(x, dict) else enumerate(x)):
            yield from leaves(v, f"{at}.{k}" if at else str(k))
    else:
        yield at, x


def decimal_number(text):
    try:
        return "." in text and float(text) == float(text)
    except ValueError:
        return False


def check_numbers(work, out):
    rows, cache, n, bad = table(out), {}, 0, []
    for r in rows:
        if not r["statistic"] or r["statistic"] == "printed text":
            continue
        for kind in ("plain", "without", "loose", "sham1", "sham2"):
            key = r["study"], kind
            if key not in cache:
                record = json.loads((work / "runs" / key[0] / f"{kind}.json").read_text())
                good = record["steps"][0]["code"] == 0 and "score.json" in record["files"]
                cache[key] = dict(leaves(json.loads(record["files"]["score.json"]))) if good else None
            if cache[key] is None:
                continue
            value = cache[key].get(r["statistic"], "")
            n += 1
            if r[kind] != ("" if value is None else str(value)):
                bad.append((*key, r["statistic"]))
        for kind in ("without", "loose"):
            a, b = r["plain"], r[kind]
            name = r["statistic"].split(".")[-1]
            if name.startswith("verdict"):
                assert (a != b) == (f"{kind}: verdict" in r["moves"]), (r["study"], kind, "verdict")
            elif not name.startswith("p") and not any(p.startswith("ci") for p in r["statistic"].split(".")) and decimal_number(a) and decimal_number(b):
                x, y = float(a), float(b)
                assert (x * y < 0 and max(abs(x), abs(y)) > 1e-4) == (f"{kind}: sign" in r["moves"]), (r["study"], r["statistic"], kind, "sign")
    assert not bad, f"{len(bad)} values differ, first {bad[:3]}"
    print(f"CSV: {n} values equal to the saved outputs, verdicts and signs agree")


def own_checks(work):
    for f in sorted(work.glob("runs/*/*.json")):
        record = json.loads(f.read_text())
        for s in record["steps"]:
            if Path(s["program"]).name in ("check.py", "verify.py", "recount.py") and s["code"] != 0 and not record["kind"].startswith("sham"):
                print(f"  own check did not pass: {record['study']} on {record['kind']}: exit {s['code']}, {(s['err'].strip().splitlines() or [''])[-1][:120]}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    work = Path(sys.argv[1])
    check_tables(work / "in")
    check_numbers(work, sys.argv[2])
    own_checks(work)
    print("CHECK PASS")
