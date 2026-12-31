"""Score the frozen clean-beginning depth plan.

    python3 -I experiments/clean-beginning-depth/score.py
"""
import csv
import gzip
import hashlib
import math
import random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MARKS = ROOT / "experiments/turn-to-starter/results/marks.csv"
MINUTES = ROOT / "experiments/whale-minutes/minutes/BLE2018-384.csv.gz"
RECORDINGS = ROOT / "experiments/whale-minutes/recordings/BLE2018-384.csv.gz"
DAYS = ROOT / "experiments/whale-minutes/days.csv"
EXPECTED = {
    MARKS: "917958a3abb405f23b1df9bd96ca31a0e399636f89ddbced0296a758a053c9f9",
    MINUTES: "26b0f7f7fc9313a13c64df06d035a1c19152fd0970b50c1595fc77197136e377",
    RECORDINGS: "ed3d5357ed38a9100313ec22dde3f39a7c0fd5d3424cb21f1b5c4998a5c9052a",
    DAYS: "9a61e5c85bd87e064be5030c5e51b713e939624bb27d5ac643f7237a7854d308",
}
SEED = 20261229
BOOT = 20000
SHIFTS = 2000
HERE = Path(__file__).resolve().parent


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def angle(a, b):
    return abs((a - b + 180) % 360 - 180)


def finite_depth(row):
    if row is None:
        return None
    try:
        depth = float(row["depth"])
    except (TypeError, ValueError):
        return None
    if math.isfinite(depth):
        return depth
    return None


def load():
    for path, digest in EXPECTED.items():
        got = sha256(path)
        if got != digest:
            raise SystemExit(f"checksum mismatch {path.name}: {got}")
    days = {}
    with open(DAYS, newline="") as f:
        for row in csv.DictReader(f):
            if row["recorder"] == "BLE2018-384":
                days[row["day"]] = row["kind"]
    fits = {}
    with gzip.open(RECORDINGS, "rt", newline="") as f:
        for row in csv.DictReader(f):
            fits[row["recording"]] = row["fit"]
    minutes = defaultdict(dict)
    with gzip.open(MINUTES, "rt", newline="") as f:
        for row in csv.DictReader(f):
            minutes[row["recording"]][(int(row["whale"]), int(row["minute"]))] = row
    marks = list(csv.DictReader(open(MARKS, newline="")))
    return days, fits, minutes, marks


def arm_of(row):
    if row["after_noise"] != "no":
        return None
    try:
        loud = float(row["loud"])
    except ValueError:
        return None
    if loud < 18:
        return None
    if row["faint_train_before"] == "yes":
        return "faint"
    if (
        row["faint_train_before"] == "no"
        and row["clicks_60_to_120"] != ""
        and float(row["clicks_before"]) <= 3
        and float(row["clicks_60_to_120"]) <= 3
    ):
        return "clean"
    return None


def beginner_whale(table, minute, bearing):
    best = None
    for whale in {w for w, m in table if m == minute}:
        row = table.get((whale, minute))
        if row is None or row["bearing"] == "":
            continue
        gap = angle(float(row["bearing"]), bearing)
        if gap <= 6 and (best is None or gap < best[0]):
            best = (gap, whale)
    return None if best is None else best[1]


def recording_ok(recording, days, fits):
    day = recording[:8]
    if days.get(day) == "other":
        return False
    fit = fits.get(recording, "")
    try:
        return fit != "" and float(fit) >= 70
    except ValueError:
        return False


def cases_for(mark, table):
    begin = float(mark["begin"])
    m = int(begin // 60)
    bearing = float(mark["bearing"])
    whales = {w for w, minute in table if minute in (m - 1, m, m + 1)}
    beginner = beginner_whale(table, m - 1, bearing)
    if beginner is None:
        beginner = beginner_whale(table, m, bearing)
    if beginner is None:
        return [], "no beginner"
    begin_row = table.get((beginner, m - 1)) or table.get((beginner, m))
    begin_bearing = float(begin_row["bearing"])
    out = []
    lost = 0
    for whale in sorted(whales):
        if whale == beginner:
            continue
        before = table.get((whale, m - 1))
        after = table.get((whale, m + 1))
        if before is None or before["bearing"] == "":
            lost += 1
            continue
        gap = angle(float(before["bearing"]), bearing)
        if gap < 15:
            continue
        if angle(float(before["bearing"]), begin_bearing) <= 6:
            continue
        db = finite_depth(before)
        da = finite_depth(after)
        if db is None or da is None:
            lost += 1
            continue
        change = abs(da - db)
        earlier = table.get((whale, m - 2))
        de = finite_depth(earlier)
        excess = None if de is None else change - abs(db - de)
        signed = da - db
        out.append(
            {
                "whale": whale,
                "change": change,
                "excess": excess,
                "signed": signed,
                "gap": gap,
            }
        )
    return out, None if out else ("lost" if lost else "no listener")


def day_means(cases, key):
    by_day = defaultdict(list)
    for case in cases:
        if case[key] is None:
            continue
        by_day[case["day"]].append(case[key])
    return {day: sum(vals) / len(vals) for day, vals in by_day.items()}


def contrast(clean_means, faint_means):
    days = sorted(set(clean_means) & set(faint_means))
    if not days:
        return None, []
    diffs = [clean_means[d] - faint_means[d] for d in days]
    return sum(diffs) / len(diffs), list(zip(days, diffs))


def percentile(values, p):
    if not values:
        return None
    ordered = sorted(values)
    if len(ordered) == 1:
        return ordered[0]
    idx = (len(ordered) - 1) * p
    lo = int(math.floor(idx))
    hi = int(math.ceil(idx))
    if lo == hi:
        return ordered[lo]
    w = idx - lo
    return ordered[lo] * (1 - w) + ordered[hi] * w


def bootstrap(clean_means, faint_means, rng):
    days = sorted(set(clean_means) & set(faint_means))
    if not days:
        return None, None
    draws = []
    for _ in range(BOOT):
        sample = [days[rng.randrange(len(days))] for _ in days]
        diffs = [clean_means[d] - faint_means[d] for d in sample]
        draws.append(sum(diffs) / len(diffs))
    return percentile(draws, 0.025), percentile(draws, 0.975)


def shift_p(clean_cases, faint_cases, observed, rng, key="excess"):
    by_day = defaultdict(list)
    for case in clean_cases:
        if case[key] is not None:
            by_day[case["day"]].append(("clean", case[key]))
    for case in faint_cases:
        if case[key] is not None:
            by_day[case["day"]].append(("faint", case[key]))
    paired = [
        day
        for day, rows in by_day.items()
        if any(a == "clean" for a, _ in rows) and any(a == "faint" for a, _ in rows)
    ]
    if observed is None or not paired:
        return None
    hits = 0
    for _ in range(SHIFTS):
        clean_means = {}
        faint_means = {}
        for day in paired:
            rows = by_day[day]
            labels = [a for a, _ in rows]
            rng.shuffle(labels)
            clean_vals = [v for lab, (_, v) in zip(labels, rows) if lab == "clean"]
            faint_vals = [v for lab, (_, v) in zip(labels, rows) if lab == "faint"]
            if clean_vals and faint_vals:
                clean_means[day] = sum(clean_vals) / len(clean_vals)
                faint_means[day] = sum(faint_vals) / len(faint_vals)
        value, _ = contrast(clean_means, faint_means)
        if value is not None and value >= observed:
            hits += 1
    return hits / SHIFTS


def mean_or_none(values):
    return None if not values else sum(values) / len(values)


def main():
    days, fits, minutes, marks = load()
    funnel = defaultdict(int)
    collected = {"clean": [], "faint": []}
    raw_beginnings = {"clean": 0, "faint": 0}
    for mark in marks:
        arm = arm_of(mark)
        if arm is None:
            continue
        recording = mark["recording"]
        funnel[f"{arm}_arm"] += 1
        if not recording_ok(recording, days, fits):
            funnel[f"{arm}_screen"] += 1
            continue
        raw_beginnings[arm] += 1
        table = minutes.get(recording, {})
        found, reason = cases_for(mark, table)
        if reason:
            funnel[f"{arm}_{reason}"] += 1
            continue
        day = recording[:8]
        for case in found:
            case = dict(case)
            case["recording"] = recording
            case["begin"] = mark["begin"]
            case["day"] = day
            case["weeks"] = mark["weeks"]
            case["kind"] = days.get(day, "")
            case["arm"] = arm
            collected[arm].append(case)

    clean = collected["clean"]
    faint = collected["faint"]
    clean_ex = [c for c in clean if c["excess"] is not None]
    faint_ex = [c for c in faint if c["excess"] is not None]
    clean_means = day_means(clean, "excess")
    faint_means = day_means(faint, "excess")
    primary, paired = contrast(clean_means, faint_means)
    rng = random.Random(SEED)
    boot_lo, boot_hi = bootstrap(clean_means, faint_means, rng)
    spreads = [d for _, d in paired]
    spread_lo = percentile(spreads, 0.025)
    spread_hi = percentile(spreads, 0.975)
    shift_rng = random.Random(SEED)
    p_shift = shift_p(clean, faint, primary, shift_rng)

    floor_ok = len(clean_ex) >= 20 and len(faint_ex) >= 20 and len(paired) >= 6
    if not floor_ok:
        verdict = "inconclusive"
        reason = "floor missed"
    elif primary is None or primary <= 0:
        verdict = "failed"
        reason = "contrast at most 0"
    elif boot_lo is None or boot_lo <= 0:
        verdict = "inconclusive"
        reason = "interval includes 0"
    else:
        verdict = "supported"
        reason = "floor met, contrast above 0, interval above 0"

    raw_clean = day_means(clean, "change")
    raw_faint = day_means(faint, "change")
    raw_contrast, raw_paired = contrast(raw_clean, raw_faint)

    def subset(cases, pred):
        return [c for c in cases if pred(c)]

    checks = []
    checks.append(("raw absolute change", raw_contrast, len(raw_paired)))
    clean_only = mean_or_none([c["excess"] for c in clean_ex])
    faint_only = mean_or_none([c["excess"] for c in faint_ex])
    if paired:
        busiest = max(paired, key=lambda item: abs(item[1]))[0]
        c2 = {d: v for d, v in clean_means.items() if d != busiest}
        f2 = {d: v for d, v in faint_means.items() if d != busiest}
        no_busy, no_busy_days = contrast(c2, f2)
        checks.append((f"without busiest day {busiest}", no_busy, len(no_busy_days)))
    empty_clean = day_means(subset(clean, lambda c: c["kind"] != ""), "excess")
    empty_faint = day_means(subset(faint, lambda c: c["kind"] != ""), "excess")
    empty_c, empty_days = contrast(empty_clean, empty_faint)
    checks.append(("without empty kind", empty_c, len(empty_days)))
    for week in ("odd", "even"):
        wc = day_means(subset(clean, lambda c, w=week: c["weeks"] == w), "excess")
        wf = day_means(subset(faint, lambda c, w=week: c["weeks"] == w), "excess")
        wv, wd = contrast(wc, wf)
        checks.append((f"{week} weeks", wv, len(wd)))

    out_path = HERE / "cases.csv"
    fields = [
        "arm",
        "recording",
        "begin",
        "day",
        "weeks",
        "kind",
        "whale",
        "change",
        "excess",
        "signed",
        "gap",
    ]
    with open(out_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for arm in ("clean", "faint"):
            for case in collected[arm]:
                writer.writerow({k: case[k] for k in fields})

    lines = []
    lines.append(f"clean beginnings after screen {raw_beginnings['clean']}")
    lines.append(f"faint beginnings after screen {raw_beginnings['faint']}")
    lines.append(f"clean listener cases {len(clean)}")
    lines.append(f"faint listener cases {len(faint)}")
    lines.append(f"clean excess cases {len(clean_ex)}")
    lines.append(f"faint excess cases {len(faint_ex)}")
    lines.append(f"paired days {len(paired)}")
    lines.append(f"clean equal-day excess {mean_or_none(list(clean_means.values()))}")
    lines.append(f"faint equal-day excess {mean_or_none(list(faint_means.values()))}")
    lines.append(f"primary contrast {primary}")
    lines.append(f"bootstrap {boot_lo} {boot_hi}")
    lines.append(f"day spread {spread_lo} {spread_hi}")
    lines.append(f"shift p {p_shift}")
    lines.append(f"clean arm excess alone {clean_only}")
    lines.append(f"faint arm excess alone {faint_only}")
    for name, value, n in checks:
        lines.append(f"check {name}: {value} on {n} days")
    lines.append(f"floor {'met' if floor_ok else 'missed'}")
    lines.append(f"VERDICT {verdict}")
    lines.append(f"reason {reason}")
    text = "\n".join(lines) + "\n"
    (HERE / "output.txt").write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()
