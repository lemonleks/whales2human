"""Independent recount of the clean-beginning depth plan.

Does not import score.py.

    python3 -I experiments/clean-beginning-depth/recount.py
"""
import csv
import gzip
import hashlib
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
FILES = {
    ROOT / "experiments/turn-to-starter/results/marks.csv":
        "917958a3abb405f23b1df9bd96ca31a0e399636f89ddbced0296a758a053c9f9",
    ROOT / "experiments/whale-minutes/minutes/BLE2018-384.csv.gz":
        "26b0f7f7fc9313a13c64df06d035a1c19152fd0970b50c1595fc77197136e377",
    ROOT / "experiments/whale-minutes/recordings/BLE2018-384.csv.gz":
        "ed3d5357ed38a9100313ec22dde3f39a7c0fd5d3424cb21f1b5c4998a5c9052a",
    ROOT / "experiments/whale-minutes/days.csv":
        "9a61e5c85bd87e064be5030c5e51b713e939624bb27d5ac643f7237a7854d308",
}


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def circ(a, b):
    d = abs(a - b) % 360.0
    return d if d <= 180.0 else 360.0 - d


def depth_of(row):
    if row is None:
        return None
    text = row.get("depth", "")
    if text == "":
        return None
    try:
        value = float(text)
    except ValueError:
        return None
    return value if math.isfinite(value) else None


def load_tables():
    for path, expected in FILES.items():
        got = digest(path)
        if got != expected:
            raise SystemExit(f"hash {path.name} {got}")
    day_kind = {}
    with open(ROOT / "experiments/whale-minutes/days.csv", newline="") as handle:
        for row in csv.DictReader(handle):
            if row["recorder"] == "BLE2018-384":
                day_kind[row["day"]] = row["kind"]
    fit = {}
    with gzip.open(ROOT / "experiments/whale-minutes/recordings/BLE2018-384.csv.gz", "rt") as handle:
        for row in csv.DictReader(handle):
            fit[row["recording"]] = row["fit"]
    minutes = {}
    with gzip.open(ROOT / "experiments/whale-minutes/minutes/BLE2018-384.csv.gz", "rt") as handle:
        for row in csv.DictReader(handle):
            minutes.setdefault(row["recording"], {})[(int(row["whale"]), int(row["minute"]))] = row
    marks = list(csv.DictReader(open(ROOT / "experiments/turn-to-starter/results/marks.csv")))
    return day_kind, fit, minutes, marks


def which_arm(row):
    if row["after_noise"] != "no":
        return None
    loud = float(row["loud"])
    if loud < 18:
        return None
    if row["faint_train_before"] == "yes":
        return "faint"
    if row["faint_train_before"] != "no" or row["clicks_60_to_120"] == "":
        return None
    if float(row["clicks_before"]) <= 3 and float(row["clicks_60_to_120"]) <= 3:
        return "clean"
    return None


def nearest(table, minute, bearing):
    chosen = None
    whales = sorted({whale for whale, m in table if m == minute})
    for whale in whales:
        row = table[(whale, minute)]
        if row["bearing"] == "":
            continue
        gap = circ(float(row["bearing"]), bearing)
        if gap <= 6 and (chosen is None or gap < chosen[0] or (gap == chosen[0] and whale < chosen[1])):
            chosen = (gap, whale)
    return None if chosen is None else chosen[1]


def main():
    day_kind, fit, minutes, marks = load_tables()
    cases = []
    beginnings = {"clean": 0, "faint": 0}
    for mark in marks:
        arm = which_arm(mark)
        if arm is None:
            continue
        rec = mark["recording"]
        day = rec[:8]
        if day_kind.get(day) == "other":
            continue
        recording_fit = fit.get(rec, "")
        if recording_fit == "" or float(recording_fit) < 70:
            continue
        beginnings[arm] += 1
        table = minutes.get(rec, {})
        begin = float(mark["begin"])
        minute = int(math.floor(begin / 60.0))
        bearing = float(mark["bearing"])
        beginner = nearest(table, minute - 1, bearing)
        if beginner is None:
            beginner = nearest(table, minute, bearing)
        if beginner is None:
            continue
        begin_row = table.get((beginner, minute - 1), table.get((beginner, minute)))
        begin_bearing = float(begin_row["bearing"])
        whales = sorted({whale for whale, m in table if m in (minute - 1, minute, minute + 1)})
        for whale in whales:
            if whale == beginner:
                continue
            before = table.get((whale, minute - 1))
            after = table.get((whale, minute + 1))
            if before is None or before.get("bearing", "") == "":
                continue
            if circ(float(before["bearing"]), bearing) < 15:
                continue
            if circ(float(before["bearing"]), begin_bearing) <= 6:
                continue
            d0 = depth_of(before)
            d1 = depth_of(after)
            if d0 is None or d1 is None:
                continue
            change = abs(d1 - d0)
            earlier = depth_of(table.get((whale, minute - 2)))
            excess = None if earlier is None else change - abs(d0 - earlier)
            cases.append(
                {
                    "arm": arm,
                    "day": day,
                    "change": change,
                    "excess": excess,
                    "recording": rec,
                    "begin": mark["begin"],
                    "whale": whale,
                }
            )

    def arm_cases(name, key):
        return [c for c in cases if c["arm"] == name and c[key] is not None]

    def means(rows, key):
        grouped = {}
        for row in rows:
            grouped.setdefault(row["day"], []).append(row[key])
        return {day: sum(vals) / float(len(vals)) for day, vals in grouped.items()}

    clean_ex = arm_cases("clean", "excess")
    faint_ex = arm_cases("faint", "excess")
    clean_m = means(clean_ex, "excess")
    faint_m = means(faint_ex, "excess")
    paired = sorted(set(clean_m) & set(faint_m))
    if paired:
        diffs = [clean_m[d] - faint_m[d] for d in paired]
        primary = sum(diffs) / float(len(diffs))
    else:
        diffs = []
        primary = None

    rng = random.Random(20261229)
    boots = []
    if paired:
        for _ in range(20000):
            sample = [paired[rng.randrange(len(paired))] for _i in paired]
            boots.append(sum(clean_m[d] - faint_m[d] for d in sample) / float(len(sample)))
        boots.sort()
        lo = boots[int(round(0.025 * (len(boots) - 1)))]
        hi = boots[int(round(0.975 * (len(boots) - 1)))]
    else:
        lo = hi = None

    shift_rng = random.Random(20261229)
    hits = 0
    if primary is not None:
        by_day = {}
        for row in clean_ex + faint_ex:
            by_day.setdefault(row["day"], []).append(row)
        for _ in range(2000):
            cmeans = {}
            fmeans = {}
            for day in paired:
                rows = by_day[day]
                labels = [r["arm"] for r in rows]
                shift_rng.shuffle(labels)
                cvals = [r["excess"] for lab, r in zip(labels, rows) if lab == "clean"]
                fvals = [r["excess"] for lab, r in zip(labels, rows) if lab == "faint"]
                if cvals and fvals:
                    cmeans[day] = sum(cvals) / float(len(cvals))
                    fmeans[day] = sum(fvals) / float(len(fvals))
            days = sorted(set(cmeans) & set(fmeans))
            if not days:
                continue
            value = sum(cmeans[d] - fmeans[d] for d in days) / float(len(days))
            if value >= primary:
                hits += 1
        p_shift = hits / 2000.0
    else:
        p_shift = None

    floor_ok = len(clean_ex) >= 20 and len(faint_ex) >= 20 and len(paired) >= 6
    if not floor_ok:
        verdict = "inconclusive"
    elif primary is None or primary <= 0:
        verdict = "failed"
    elif lo is None or lo <= 0:
        verdict = "inconclusive"
    else:
        verdict = "supported"

    # Hand case: first clean excess case in recording order, printed for the page.
    hand = None
    for row in cases:
        if row["arm"] == "clean" and row["excess"] is not None:
            hand = row
            break

    lines = [
        f"clean beginnings after screen {beginnings['clean']}",
        f"faint beginnings after screen {beginnings['faint']}",
        f"clean listener cases {sum(1 for c in cases if c['arm']=='clean')}",
        f"faint listener cases {sum(1 for c in cases if c['arm']=='faint')}",
        f"clean excess cases {len(clean_ex)}",
        f"faint excess cases {len(faint_ex)}",
        f"paired days {len(paired)}",
        f"primary contrast {primary}",
        f"bootstrap {lo} {hi}",
        f"shift p {p_shift}",
        f"floor {'met' if floor_ok else 'missed'}",
        f"VERDICT {verdict}",
    ]
    if hand is not None:
        lines.append(
            "hand {recording} begin {begin} whale {whale} change {change:.6f} excess {excess:.6f}".format(
                **hand
            )
        )
    text = "\n".join(lines) + "\n"
    (HERE / "recount.txt").write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()
