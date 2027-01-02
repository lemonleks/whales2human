#!/usr/bin/env python3
"""The main numbers of results.json by another route: its own reader, exact sums, its own fit. See plan.md.

  python3 -I check.py --self-test
  python3 -I check.py --data-dir DIR

Nothing is imported from score.py. Standard library only.
"""
import argparse, csv, datetime, json, math, re, statistics
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TABLES = {  # file, date columns, group column, allowed groups, length column
    "S01": ("S01/DominicaCodas.csv", "Date", "Clan", ("EC1", "EC2"), "Duration"),
    "S02": ("S02/pacific_coda_data.csv", "date", "clan_name", ("FP", "PALI", "PO", "REG", "RI", "SH", "SI"), "duration"),
    "S03": ("S03/codasp.galapagos.20260423.csv", "date", None, ("GAL2023",), "codadur"),
    "S782M": ("S782M/data_MedSpermWhales_AnalysedCodas.csv", None, "loc", ("BAL", "HEL"), "duration"),
}


def table(path):
    with open(ROOT / path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def iso(source, row):
    try:
        if source == "S782M":
            return str(datetime.date(*(int(float(row[k])) for k in ("year", "month", "day"))))
        text = row[TABLES[source][1]].strip()
        if source == "S01":
            d, m, y = map(int, text.replace("-", "/").split("/"))
        elif source == "S02":
            y, m, d = map(int, text.split("-")) if len(text) == 10 else (0, 0, 0)
            if (row.get("year") or "").strip() not in ("", "NA") and float(row["year"]) != y:
                return None
        else:
            if len(text) != 8:
                return None
            y, m, d = int(text[:4]), int(text[4:6]), int(text[6:])
        return str(datetime.date(y, m, d))
    except ValueError:
        return None


def read(data):
    """(group, date, first gap, time left) for every row that is in."""
    second = set()
    for p in table("tools/coda-pairs.csv"):
        if p["table"] == "DominicaCodas":
            second.add(int(p["click_twice"]) if p["click_twice"] not in ("", "0") else max(int(p["line"]), int(p["other_line"])))
    twice = {(p["region"] == "HEL", p["second"]) for p in table("experiments/mediterranean-repeats/repeats.csv")}
    plan = (HERE / "plan.md").read_text(encoding="utf-8")
    coarse = set(re.findall(r"\d{4}-\d\d-\d\d", plan.split("The 21 days:")[1].split("([T-3399]")[0]))
    assert len(coarse) == 21
    out = []
    for source, (name, _, column, allowed, length_column) in TABLES.items():
        seen = set()
        with open(data / name, newline="", encoding="utf-8-sig") as f:
            for line, row in enumerate(csv.DictReader(f), 2):
                label = (row[column] or "").strip() if column else "GAL2023"
                if source == "S782M":
                    label = label.upper()
                    if row["codacontam"].strip().lower() != "clean" or (label == "HEL", row["codanum"].strip()) in twice:
                        continue
                date = iso(source, row)
                if label not in allowed or date is None or (source == "S02" and date in coarse) or (source == "S01" and line in second):
                    continue
                gaps = []
                for k in sorted(int(c[3:]) for c in row if c and re.fullmatch(r"ICI\d+", c)):
                    try:
                        gaps.append(float(row[f"ICI{k}"]))
                    except ValueError:
                        gaps.append(0.0)
                try:
                    length = float(row[length_column])
                except ValueError:
                    length = math.nan
                if source != "S01":
                    count = row.get("nclicks")
                    if source == "S03":
                        count = sum(v != 0 for v in gaps) + 1
                    else:
                        try:
                            count = float(count)
                        except ValueError:
                            count = None
                    key = (date, label, count, tuple(round(v, 6) for v in gaps if v), round(length, 6) if math.isfinite(length) else None)
                    if key in seen:
                        continue
                    seen.add(key)
                first = 0.0
                for i, v in enumerate(gaps):
                    if v == 0 and not (source == "S01" and any(gaps[i + 1:])):
                        break
                    first += v
                    if source != "S01" or first >= 0.001:
                        break
                if first >= 0.015 and math.isfinite(length) and length > 0 and length >= first - 0.010:
                    out.append((f"{source}_{label}", date, first, max(0.0, length - first)))
    return out


def losses(rows):
    """For every group-date: mean squared error of mean, gap and tempo, fitted on the other dates."""
    dates = defaultdict(list)
    for group, date, g, left in rows:
        dates[group, date].append((F(g), F(left)))
    sums = {k: [sum(t) / len(v) for t in zip(*[(g, r, g * g, g * r) for g, r in v])] for k, v in dates.items()}
    totals, counts = defaultdict(lambda: [F(0)] * 4), defaultdict(int)
    for (group, _), s in sums.items():
        totals[group] = [a + b for a, b in zip(totals[group], s)]
        counts[group] += 1
    out = {}
    for (group, date), pairs in dates.items():
        n = counts[group] - 1
        if n < 1:
            continue
        g, r, gg, gr = (float((t - s) / n) for t, s in zip(totals[group], sums[group, date]))
        slope = (gr - g * r) / (gg - g * g) if gg - g * g > 1e-12 else 0.0
        errors = [((float(y) - r) ** 2, (float(y) - max(0.0, r + slope * (float(x) - g))) ** 2, (float(y) - r / g * float(x)) ** 2)
                  for x, y in pairs]
        out[group, date] = [statistics.fmean(e) for e in zip(*errors)]
    return out


def numbers(rows):
    per_date = losses(rows)
    total = lambda keys: [sum(per_date[k][i] for k in keys) for i in range(3)]
    groups = {}
    for group in sorted({k[0] for k in per_date}):
        mean, gap, _ = total([k for k in per_date if k[0] == group])
        groups[group] = 1 - gap / mean
    mean, gap, tempo = total(list(per_date))
    return {"rows": sum(1 for r in rows if any(k[0] == r[0] for k in per_date)), "groups": groups,
            "pooled_skill": 1 - gap / mean, "against_tempo": 1 - gap / tempo}


def self_test():
    rows = [("S01_EC1", d, g, 2 * g + 1) for d in "abc" for g in (0.1, 0.2, 0.5)]
    got = numbers(rows)
    assert got["rows"] == 9 and abs(got["pooled_skill"] - 1) < 1e-9
    assert iso("S01", {"Date": "2-3-2015"}) == "2015-03-02" and iso("S02", {"date": "1992"}) is None
    print("CHECK SELF-TEST PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    if not args.data_dir:
        parser.error("give --data-dir or --self-test")
    got = numbers(read(args.data_dir))
    want = json.loads((HERE / "results.json").read_text(encoding="utf-8"))
    pairs = [("rows", got["rows"], sum(g["rows"] for g in want["groups"].values())),
             ("pooled skill", got["pooled_skill"], want["pooled"]["squared"]["skill"]),
             ("against tempo", got["against_tempo"], want["pooled"]["squared"]["skill_against_tempo"])]
    pairs += [(g, got["groups"][g], v["squared"]["skill"]) for g, v in want["groups"].items()]
    bad = [p for p in pairs if abs(p[1] - p[2]) > 1e-9]
    for name, a, b in pairs:
        print(f"{name}: {a:.6f} against {b:.6f}")
    if bad or set(got["groups"]) != set(want["groups"]):
        raise SystemExit(f"CHECK FAILED: {len(bad)} numbers differ")
    print("CHECK PASS")


if __name__ == "__main__":
    main()
