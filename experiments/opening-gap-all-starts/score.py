#!/usr/bin/env python3
"""At click two: how long does the coda still run? Every coda that got there. See plan.md.

  python3 -I score.py --self-test
  python3 -I score.py --data-dir DIR        writes results.json beside this file

DIR holds S01/ S02/ S03/ S782M/ S19A/. Standard library only.

Note of 1 January 2027, settled while coding and before any run on the data: plan.md says both that 0 means
no gap and that a click under 1 ms after the one before is not a click. In S01 and S19A a 0 that stands before
a further gap is therefore a click entered twice and is added up; only a 0 with nothing after it is unused.
"""
import argparse, csv, datetime, hashlib, json, math, random, re, statistics, tempfile
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FILES = {
    "S01": ("S01/DominicaCodas.csv", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
    "S02": ("S02/pacific_coda_data.csv", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
    "S03": ("S03/codasp.galapagos.20260423.csv", "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"),
    "S782M": ("S782M/data_MedSpermWhales_AnalysedCodas.csv", "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"),
    "S19A": ("S19A/dswp-2014-2016-retagged-maor-2025.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"),
}
GROUPS = ("S02_FP", "S02_PALI", "S02_PO", "S02_REG", "S02_RI", "S02_SH", "S02_SI",
          "S782M_BAL", "S782M_HEL", "S01_EC1", "S01_EC2", "S03_GAL2023")
CATALOGUES = ("S01", "S02", "S03", "S782M")
COARSE = frozenset("""1992-06-24 1992-09-11 1992-09-12 1992-09-14 1992-10-02 1992-10-03 1992-10-04 1992-10-22
1993-01-11 1993-02-04 1993-02-26 1993-02-27 1993-03-28 1993-04-13 1993-04-15 1993-04-16 1993-04-23 1993-04-24
1993-04-26 1993-04-27 1993-04-28""".split())
HEBREW = dict(zip("ינואר פברואר מרץ אפריל מאי יוני יולי אוגוסט ספטמבר אוקטובר נובמבר דצמבר".split(), range(1, 13)))
FLOOR, TWICE, SLACK, TAG_OFF = 0.015, 0.001, 0.010, 30625.0
DRAWS, SEED = 2000, 20270101
BINS = ("2", "3", "4-10", "above 10", "unclear")


def number(text):
    try:
        v = float((text or "").strip())
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def day(source, r):
    """The date as year-month-day, or None."""
    try:
        if source == "S782M":
            y, m, d = (number(r.get(k)) for k in ("year", "month", "day"))
            return datetime.date(int(y), int(m), int(d)).isoformat() if y and m and d else None
        text = (r.get("date" if source in ("S02", "S03") else "Date") or "").strip()
        if source == "S19A":
            for name, month in HEBREW.items():
                text = text.replace(name, str(month))
        pattern = {"S02": r"(\d{4})-(\d\d)-(\d\d)", "S03": r"(\d{4})(\d\d)(\d\d)"}.get(source, r"(\d\d?)[/-](\d\d?)[/-](\d{4})")
        match = re.fullmatch(pattern, text)
        if not match:
            return None
        a, b, c = map(int, match.groups())
        date = datetime.date(a, b, c) if source in ("S02", "S03") else datetime.date(c, b, a)
    except ValueError:
        return None
    if source == "S02":
        year = number(r.get("year"))
        if year is not None and year != date.year:
            return None
    return date.isoformat()


def group_of(source, r):
    if source == "S02":
        clan = (r.get("clan_name") or "").strip()
        return "S02_" + clan if "S02_" + clan in GROUPS else None
    if source == "S782M":
        loc = (r.get("loc") or "").strip().upper()
        return "S782M_" + loc if "S782M_" + loc in GROUPS else None
    if source == "S01":
        clan = (r.get("Clan") or "").strip()
        return "S01_" + clan if "S01_" + clan in GROUPS else None
    if source == "S03":
        return "S03_GAL2023"
    focal = number(r.get("Focal"))
    return "S19A_FOCAL" if focal == 1 else None


def lists():
    """The published lists of rows to leave out."""
    def read(path):
        with open(ROOT / path, newline="", encoding="utf-8-sig") as f:
            return list(csv.DictReader(f))
    pairs = read("tools/coda-pairs.csv")
    second = {t: {int(p["click_twice"] or 0) or max(int(p["line"]), int(p["other_line"])) for p in pairs if p["table"] == t}
              for t in ("DominicaCodas", "S19A")}
    repeats = {("HEL" if p["region"] == "HEL" else "BAL", p["second"]) for p in read("experiments/mediterranean-repeats/repeats.csv")}
    joined = {int(p["line"]) for p in read("experiments/s19a-rows/rows.csv") if len(p["clicks"].split()) > 1}
    shared = {int(p[k]) for p in read("tools/shared-clicks.csv") if p["table"] == "S19A" for k in ("line", "other_line")}
    return {"S01": second["DominicaCodas"], "S19A": second["S19A"], "S782M": repeats, "joined": joined, "shared": shared}


def load(source, path, skip, run="main"):
    """Rows that are in, with their target, and a count of every row by what became of it."""
    rows, seen, tally = [], set(), Counter()
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        columns = sorted((int(c[3:]), c) for c in reader.fieldnames if re.fullmatch(r"ICI\d+", c))
        for line, r in enumerate(reader, 2):
            tally["rows"] += 1

            def out(why):
                tally[why] += 1

            group = group_of(source, r)
            if group is None:
                out("other group"); continue
            if source == "S782M" and run != "all_contam" and (r.get("codacontam") or "").strip().lower() != "clean":
                out("not clean"); continue
            date = day(source, r)
            if date is None:
                out("no date"); continue
            if source == "S02" and run != "keep_coarse" and date in COARSE:
                out("coarse day"); continue
            if source == "S782M" and (group[6:], (r.get("codanum") or "").strip()) in skip["S782M"]:
                out("marked twice"); continue
            if source in ("S01", "S19A") and line in skip[source]:
                out("second tag"); continue
            if source == "S19A":
                end = number(r.get("TsTo"))
                if (r.get("Tag") or "").strip().lower() == "sw106a" and (end is None or end >= TAG_OFF):
                    out("after tag off"); continue
                if line in skip["joined"]:
                    out("joined codas"); continue
                if run == "no_shared" and line in skip["shared"]:
                    out("shared click"); continue
            cells = [number(r.get(c)) for _, c in columns]
            gaps = [v for v in cells if v]
            length = number(r.get({"S02": "duration", "S782M": "duration", "S03": "codadur"}.get(source, "Duration")))
            count = len(gaps) + 1 if source == "S03" else number(r.get("nclicks" if source in ("S02", "S782M") else "nClicks"))
            if source in ("S02", "S782M", "S03") and run != "keep_repeats":
                key = (date, group, count, tuple(round(v, 6) for v in gaps), None if length is None else round(length, 6))
                if key in seen:
                    out("exact repeat"); continue
                seen.add(key)
            first, used = 0.0, 0
            for i, v in enumerate(cells):
                # In S01 and S19A a zero before a further gap is a click entered twice, not an unused column.
                if not v and not (source in ("S01", "S19A") and any(cells[i + 1:])):
                    break
                first, used = first + (v or 0.0), used + 1
                if source not in ("S01", "S19A") or first >= TWICE:
                    break
            if not used or (source in ("S01", "S19A") and first < TWICE):
                out("no second click"); continue
            if first < FLOOR:
                out("first gap under 15 ms"); continue
            if length is None or length <= 0 or length < first - SLACK:
                out("no usable length"); continue
            total, free = sum(gaps), len(gaps) < len(columns)
            disagree = total > length + SLACK or (free and abs(total - length) > SLACK)
            if run == "consistent" and disagree:
                out("disagrees"); continue
            tally["in"] += 1
            # Everything below the target is for the description after scoring only.
            if count is None or count != int(count) or disagree or (free and len(gaps) != count - 1):
                ending = "unclear"
            else:
                ending = "2" if count == 2 else "3" if count == 3 else "4-10" if 4 <= count <= 10 else "above 10" if count > 10 else "unclear"
            rows.append({"group": group, "date": date, "g": first, "R": max(0.0, length - first), "ending": ending})
    return rows, dict(tally)


def forecasts(rows, logarithm=False):
    """Leave one date out. Adds mean, gap and tempo forecasts to every row of one group."""
    dates = defaultdict(list)
    for r in rows:
        dates[r["date"]].append(r)
    x = math.log if logarithm else float
    # per date, each with weight one: mean of x, R, x*x, x*R, g
    sums = {d: [statistics.fmean(v) for v in zip(*[(x(r["g"]), r["R"], x(r["g"]) ** 2, x(r["g"]) * r["R"], r["g"]) for r in rs])]
            for d, rs in dates.items()}
    total = [sum(v) for v in zip(*sums.values())]
    n = len(sums) - 1
    if n < 1:
        return {}
    for d, rs in dates.items():
        mx, my, mxx, mxy, mg = [(t - s) / n for t, s in zip(total, sums[d])]
        var = mxx - mx * mx
        b = (mxy - mx * my) / var if var > 1e-12 else 0.0
        for r in rs:
            r["mean"] = my
            r["gap"] = max(0.0, my + b * (x(r["g"]) - mx))
            r["tempo"] = my / mg * r["g"]
    return dates


def date_losses(dates, power):
    return {d: tuple(statistics.fmean(abs(r["R"] - r[m]) ** power for r in rs) for m in ("mean", "gap", "tempo"))
            for d, rs in dates.items()}


def quantile(values, p):
    values = sorted(values)
    at = p * (len(values) - 1)
    low = int(at)
    high = min(low + 1, len(values) - 1)
    return values[low] + (values[high] - values[low]) * (at - low)


def summary(clusters):
    """clusters: {key: [(mean, gap, tempo) of each group-date]}. Point values and 95% intervals."""
    keys = sorted(clusters)
    packed = [[len(clusters[k])] + [sum(v) for v in zip(*clusters[k])] for k in keys]

    def measure(picked):
        n, mean, gap, tempo = (sum(v) for v in zip(*picked))
        return {"skill": 1 - gap / mean, "skill_against_tempo": 1 - gap / tempo,
                "tempo_minus_gap": (tempo - gap) / n, "mean_loss": mean / n, "gap_loss": gap / n, "tempo_loss": tempo / n}

    out = measure(packed)
    rng = random.Random(SEED)
    draws = [measure([packed[rng.randrange(len(packed))] for _ in packed]) for _ in range(DRAWS)]
    for name in ("skill", "skill_against_tempo", "tempo_minus_gap"):
        out[name + "_95"] = [quantile([d[name] for d in draws], p) for p in (0.025, 0.975)]
    return out


def score(rows, groups=GROUPS, logarithm=False):
    by_group, results = defaultdict(list), {}
    for r in rows:
        by_group[r["group"]].append(r)
    losses = {}
    for group in groups:
        dates = forecasts(by_group[group], logarithm)
        if not dates:
            continue
        losses[group] = {p: date_losses(dates, p) for p in (2, 1)}
        results[group] = {"rows": len(by_group[group]), "dates": len(dates),
                          "ending_at_click_two": sum(r["ending"] == "2" for r in by_group[group])}
        for p, name in ((2, "squared"), (1, "absolute")):
            results[group][name] = summary({d: [v] for d, v in losses[group][p].items()})

    def pooled(p, without=None):
        clusters = defaultdict(list)
        for group in losses:
            catalogue = group.split("_")[0]
            if catalogue != without:
                for d, v in losses[group][p].items():
                    clusters[catalogue, d].append(v)
        return summary(clusters) if clusters else None

    out = {"groups": results, "pooled": {"squared": pooled(2), "absolute": pooled(1)},
           "without_catalogue": {c: pooled(2, c) for c in sorted({g.split("_")[0] for g in losses})} if len(losses) > 1 else {}}
    return out


def verdict(result):
    skills = [g["squared"]["skill"] for g in result["groups"].values()]
    pooled = result["pooled"]["squared"]
    checks = {"pooled_above_zero": pooled["skill"] > 0 and pooled["skill_95"][0] > 0,
              "nine_groups": sum(s > 0 for s in skills) >= 9,
              "median_002": statistics.median(skills) >= 0.02,
              "each_catalogue_out": all(v["skill"] > 0 for v in result["without_catalogue"].values())}
    word = "holds" if all(checks.values()) else "fails" if pooled["skill_95"][1] < 0 or sum(s > 0 for s in skills) <= 6 else "not shown"
    return {"word": word, "checks": checks, "groups_above_zero": sum(s > 0 for s in skills), "groups": len(skills),
            "median_skill": statistics.median(skills), "beats_tempo": pooled["tempo_minus_gap_95"][0] > 0}


def by_ending(rows):
    """Description after scoring: rows in, dates weighted as in the score, errors of the same forecasts."""
    out = {}
    for ending in BINS:
        dates = defaultdict(list)
        for r in rows:
            if r["ending"] == ending and "gap" in r:
                dates[r["group"], r["date"]].append(r)
        if not dates:
            continue
        entry = {"rows": sum(map(len, dates.values())), "group_dates": len(dates)}
        for power, name in ((2, "squared"), (1, "absolute")):
            values = date_losses(dates, power).values()
            entry[name] = dict(zip(("mean", "gap", "tempo"), (statistics.fmean(v) for v in zip(*values))))
        out[ending] = entry
    return out


def analyse(data, check_hash=True):
    skip = lists()
    for source, (name, digest) in FILES.items():
        if check_hash and hashlib.sha256((data / name).read_bytes()).hexdigest() != digest:
            raise SystemExit(f"{source}: this is another version of the file")

    def read(run):
        rows, tallies = [], {}
        for source, (name, _) in FILES.items():
            got, tallies[source] = load(source, data / name, skip, run)
            rows += got
        return rows, tallies

    rows, tallies = read("main")
    main_result = score(rows)
    focal = score(rows, ("S19A_FOCAL",))
    result = {"rows": tallies, **main_result, "verdict": verdict(main_result),
              "S19A_FOCAL": focal["groups"].get("S19A_FOCAL"),
              "by_final_count": by_ending([r for r in rows if r["group"] in GROUPS]),
              "sensitivity": {}}
    for run in ("ln_g", "consistent", "keep_repeats", "keep_coarse", "all_contam", "no_shared"):
        other, _ = (rows, None) if run == "ln_g" else read(run)
        other = [dict(r) for r in other]
        if run == "no_shared":
            result["sensitivity"][run] = score(other, ("S19A_FOCAL",))["groups"].get("S19A_FOCAL")
            continue
        s = score(other, logarithm=run == "ln_g")
        result["sensitivity"][run] = {"rows": sum(g["rows"] for g in s["groups"].values()), "pooled": s["pooled"], "verdict": verdict(s)}
    return result


def invented(data):
    """Small made-up tables with the headers of the real ones."""
    rng = random.Random(1)
    gaps = ["ICI%d" % i for i in range(1, 10)]

    def coda():
        tempo, n = rng.choice((0.1, 0.2, 0.4)), rng.choice((2, 3, 5, 12))
        v = [round(tempo * rng.uniform(0.9, 1.1), 4) for _ in range(n - 1)]
        return n, round(sum(v), 4), (v + [0] * 9)[:9]

    heads = {"S01": ["Clan", "Date", "nClicks", "Duration"], "S02": ["clan_name", "date", "nclicks", "duration"],
             "S03": ["date", "codadur"], "S782M": ["codacontam", "loc", "year", "month", "day", "nclicks", "duration", "codanum"],
             "S19A": ["Focal", "Tag", "TsTo", "Date", "nClicks", "Duration"]}
    for source, head in heads.items():
        path = data / FILES[source][0]
        path.parent.mkdir(parents=True)
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(head + gaps)
            for i in range(6000 if source == "S02" else 1500):
                n, length, v = coda()
                d = i % 10 + 1
                row = {"Clan": "EC1", "clan_name": ("FP", "PALI", "PO", "REG", "RI", "SH", "SI")[i // 10 % 7],
                       "Date": f"{d}/03/2015", "date": f"2000-03-{d:02d}" if source == "S02" else f"202303{d:02d}",
                       "codacontam": "clean", "loc": ("BAL", "HEL")[i // 10 % 2], "year": 2010, "month": 3, "day": d,
                       "Focal": 1, "Tag": "x", "TsTo": 1, "nClicks": n, "nclicks": n, "codanum": 100000 + i,
                       "Duration": length, "duration": length, "codadur": length}
                w.writerow([row[k] for k in head] + v)


def self_test():
    empty = {"S01": set(), "S19A": set(), "S782M": {("BAL", "7")}, "joined": set(), "shared": set()}
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "t.csv"
        head = "Clan,Date,nClicks,Duration,ICI1,ICI2,ICI3\n"
        path.write_text(head + "EC1,1/2/2015,2,0.3,0.3,0,0\n"          # ends at click two: in, R = 0
                        "EC1,1-2-2015,3,0.5,0.0001,0.2,0\n"            # doubled click: first gap 0.2001
                        "EC1,1/2/2015,1,0,0,0,0\n"                     # never reached click two
                        "EC1,1/2/2015,3,0.31,0.01,0.3,0\n"             # under 15 ms
                        "EC1,1/2/2015,3,0.1,0.3,0.1,0\n"               # length shorter than the first gap
                        "EC1,1/2/2015,30,9,0.3,0.3,0.3\n"              # longer than the gap columns: in
                        "XX,1/2/2015,3,0.5,0.2,0.3,0\n"
                        "EC1,1/2/2015,3,0.4,0,0.4,0\n", encoding="utf-8")            # doubled click entered as 0
        rows, tally = load("S01", path, empty)
        assert [r["ending"] for r in rows] == ["2", "unclear", "above 10", "unclear"], rows
        assert rows[0]["R"] == 0 and abs(rows[1]["g"] - 0.2001) < 1e-9 and abs(rows[2]["R"] - 8.7) < 1e-9 and rows[3]["g"] == 0.4 and rows[3]["R"] == 0
        assert tally["no second click"] == 1 and tally["first gap under 15 ms"] == 1
        assert tally["no usable length"] == 1 and tally["other group"] == 1
        path.write_text("clan_name,date,year,nclicks,duration,ICI1\n" + "REG,2000-01-01,2000,2,0.2,0.2\n" * 2 +
                        "REG,1993-04-28,1993,2,0.2,0.2\nREG,1992,1992,2,0.2,0.2\nREG,2000-01-01,2001,2,0.2,0.2\n", encoding="utf-8")
        _, tally = load("S02", path, empty)
        assert (tally["in"], tally["exact repeat"], tally["coarse day"], tally["no date"]) == (1, 1, 1, 2), tally
        path.write_text("codacontam,loc,year,month,day,nclicks,duration,codanum,ICI1\nclean,BAL,2010,1,1,2,0.2,7,0.2\n", encoding="utf-8")
        assert load("S782M", path, empty)[1]["marked twice"] == 1
        data = Path(tmp) / "data"
        invented(data)
        result = analyse(data, check_hash=False)
        assert result["verdict"]["word"] == "holds" and result["verdict"]["groups"] == 11, result["verdict"]  # no EC2 invented
        assert result["by_final_count"]["2"]["squared"]["mean"] > 0
    rows = [{"group": "S01_EC1", "date": d, "g": g, "R": 2 * g + 1, "ending": "3"} for d in "abc" for g in (0.1, 0.2, 0.5)]
    forecasts(rows)
    assert all(abs(r["gap"] - r["R"]) < 1e-9 for r in rows)
    assert quantile([0, 1, 2, 3], 0.5) == 1.5
    print("SELF-TEST PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    if not args.data_dir:
        parser.error("give --data-dir or --self-test")
    result = analyse(args.data_dir)
    (HERE / "results.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    v, p = result["verdict"], result["pooled"]["squared"]
    print(f"{v['word']}: pooled skill {p['skill']:+.4f} {p['skill_95']}, {v['groups_above_zero']}/{v['groups']} groups, "
          f"median {v['median_skill']:+.4f}, beats tempo: {v['beats_tempo']}")


if __name__ == "__main__":
    main()
