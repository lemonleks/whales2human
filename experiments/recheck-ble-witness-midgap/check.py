"""Independently reconstruct coverage and votes from the pinned source rows."""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction
import gzip
import hashlib
from itertools import pairwise
from pathlib import Path
from statistics import median
from subprocess import check_output

PIN = "9d359f3acc23e6c5b003edc1489df3cf0dbfdd4c"
PLAN = Path(__file__).with_name("plan.md")
RULES = ("transfer", "early", "late", "reverse")
A, B = "BLE2018-384", "BLE2019-705"


def read_sources():
    sources = {}
    for line in PLAN.read_text(encoding="utf-8").splitlines():
        pieces = line.split("`")
        if not line.startswith("| `") or len(pieces) != 5 or len(pieces[3]) != 64:
            continue
        path, digest = pieces[1], pieces[3]
        blob = check_output(["git", "show", f"{PIN}:experiments/{path}"])
        if hashlib.sha256(blob).hexdigest() != digest:
            raise ValueError(path)
        body = gzip.decompress(blob) if path.endswith(".gz") else blob
        sources[Path(path).name] = list(csv.DictReader(body.decode("utf-8").splitlines()))
    assert len(sources) == 8
    return sources


def propellers(tables):
    powerful = {(row["recorder"], row["recording"], int(row["whale"]))
                for row in tables["beats.csv.gz"] if Fraction(row["power"]) >= 6}
    result = set()
    for recorder in (A, B):
        for row in tables[f"{recorder}.csv.gz"]:
            address = (recorder, row["recording"], int(row["whale"]))
            if address in powerful and row["uneven"] and Fraction(row["uneven"]) >= 8:
                result.add(address[:2])
    return result


def wide(p, a, r, h):
    relative = [(p-a)/h, (r-p)/h]
    return min(relative) >= Fraction(3, 5) and max(relative) <= Fraction(7, 5)


def recount(tables):
    date = {}
    bad = set()
    flags = propellers(tables)
    dates = defaultdict(set)
    for row in tables["views.csv"]:
        target = row["target"]
        date[target] = (row["panel"], row["date"])
        dates[row["panel"]].add(row["date"])
        stamps = [(name, row[col].split(".")[-2]) for name, col in ((A, "file_a"), (B, "file_b"))]
        if any(stamp in flags for stamp in stamps):
            bad.add(target)
    ref = {(r["target"], r["t4"]): int(r["reference"]) for r in tables["withheld.csv"] if r["reference"]}
    wave = defaultdict(dict)
    for row in tables["hits.csv"]:
        if row["method"] in RULES:
            wave[row["target"], row["t4"]][row["method"]] = row
    found = {}
    geometry = {}
    flow = {}
    daily = {panel: {day: [0]*5 for day in roster} for panel, roster in dates.items()}
    for p in tables["proposals.csv"]:
        k = p["target"], p["t4"]
        start, end = int(p["t4"]), ref.get(k)
        reason = "eligible"
        if k[0] in bad:
            reason = "propeller"
        elif not p["transfer"]:
            reason = "witness abstained"
        elif end is None:
            reason = "no reference"
        else:
            times = [int(p[f"t{i}"]) for i in range(5)]
            h = median(Fraction(y-x) for x, y in pairwise(times))
            w = (int(p["next_w"])-int(p["w4"])) / h
            g = (end-start) / h
            centers = [int(p[m]) for m in RULES[:3]]
            if not Fraction(4, 5) <= w <= Fraction(6, 5):
                reason = "witness outside cadence"
            elif not Fraction(8, 5) <= g <= Fraction(12, 5):
                reason = "gap outside doubled band"
            elif not all(wide(c+delta, start, end, h) for c in centers for delta in range(-64, 65)):
                reason = "unfair window"
            elif any(wave[k][m]["near"] == "1" for m in RULES[:3]):
                reason = "ordinary mark in window"
        flow[k] = reason
        if reason != "eligible":
            continue
        votes = []
        for method in RULES:
            mark = wave[k][method]
            delta = int(mark["delta"])
            votes.append(int(mark["hit"] == "1" and abs(delta) <= 64 and
                             wide(int(mark["center"])+delta, start, end, h)))
        found[k] = tuple(votes)
        geometry[k] = (end, int(2*h))
        panel, day = date[k[0]]
        for i, score in enumerate((1, *votes)):
            daily[panel][day][i] += score
    return flow, found, daily, geometry


def check_geometry(ledger, geometry):
    for row in ledger:
        if row["reason"] != "eligible":
            continue
        key = row["target"], row["anchor"]
        for field, expected in zip(("reference", "h2"), geometry[key]):
            if int(row[field]) != expected:
                raise ValueError(f"Ledger {field} differs from pinned inputs for {key}")


def tamper_test(ledger, geometry):
    for field, increment in (("reference", 256), ("h2", 1)):
        changed = [dict(row) for row in ledger]
        row = next(row for row in changed if row["reason"] == "eligible")
        row[field] = str(int(row[field]) + increment)
        try:
            check_geometry(changed, geometry)
        except ValueError as error:
            assert str(error).startswith(f"Ledger {field} differs from pinned inputs")
        else:
            raise AssertionError(f"Accepted tampered {field}")
    print("Tamper checks rejected changed reference and h2")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", type=Path, help="compare all keys and votes with the private primary ledger")
    parser.add_argument("--tamper-test", action="store_true", help="verify in-memory field changes are rejected")
    args = parser.parse_args()
    if args.tamper_test and args.ledger is None:
        parser.error("--tamper-test requires --ledger")
    flow, votes, days, geometry = recount(read_sources())
    for panel in ("R", "F"):
        active = [row for row in days[panel].values() if row[0]]
        totals = tuple(sum(row[i] for row in active) for i in range(5))
        print(f"Independent {panel}: {len(active)} active dates, n/transfer/early/late/reverse " + '/'.join(map(str, totals)))
        for day, vote in sorted(days[panel].items()):
            if vote[0]:
                print(panel, day, '/'.join(map(str, vote)))
    print(f"Independent histories {len(flow)}; eligible {len(votes)}; " + str(dict(sorted(Counter(flow.values()).items()))))
    if args.ledger is not None:
        with args.ledger.open(encoding="utf-8", newline="") as stream:
            ledger = list(csv.DictReader(stream))
        assert len(ledger) == len(flow)
        assert {(r["target"], r["anchor"]): r["reason"] for r in ledger} == flow
        recorded = {(r["target"], r["anchor"]): tuple(int(r[m]) for m in RULES)
                    for r in ledger if r["reason"] == "eligible"}
        assert recorded == votes
        assert all(r["weight"] == ("1" if r["reason"] == "eligible" else "") for r in ledger)
        check_geometry(ledger, geometry)
        print("Private ledger eligibility, four votes and weights agree")
        print(f"Pinned reference and h2 agree for {len(geometry)} eligible histories")
        if args.tamper_test:
            tamper_test(ledger, geometry)


if __name__ == "__main__":
    main()
