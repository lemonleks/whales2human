"""Frozen paired opening and pitch comparison on reusable tag records."""
import argparse
import ast
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import hashlib
import io
import json
from pathlib import Path
import random
import statistics
import subprocess

import numpy as np
from scipy.io import loadmat


ROOT = Path(__file__).resolve().parents[2]
BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
FAULT_PIN = "d54b9e8e33d73790ac58f35e8a3a958ce19efc8e"
RETAG = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
PAIRS = (
    ("119", "sw14_119a", "sw14_119b", "-1870.161",
     "782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e"),
    ("078", "sw15_078c", "sw15_078a", "2466.838",
     "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c"),
    ("090/091", "sw15_090a", "sw15_090b", "-1449.715",
     "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8"),
)
D = Decimal
HALF = D(".5")
TOL = D(".002")
SCALES = np.array([15, 2, 5, 25, .5])
MODELS = ("H", "Q", "constant", "always", "rotated")


def checked(path, digest):
    with path.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != digest:
            raise ValueError(f"Digest mismatch: {path.name}")
    return path


def git_text(revision, file):
    return subprocess.check_output(
        ["git", "show", f"{revision}:{file}"], cwd=ROOT, encoding="utf-8"
    )


def tagged_rows(revision, file):
    return csv.DictReader(io.StringIO(git_text(revision, file)))


def num(text):
    try:
        value = D(text)
        return value if value.is_finite() else None
    except InvalidOperation:
        return None


@dataclass(frozen=True)
class Mark:
    line: int
    start: Decimal
    gaps: tuple
    focal: Decimal | None
    whale: Decimal | None

    @property
    def own(self):
        return self.focal == 1 and self.whale == 1

    @property
    def outside(self):
        return self.focal == 0 and self.whale is not None and self.whale > 1

    @property
    def end(self):
        return self.start + sum(self.gaps)

    def opening(self):
        return self.start, self.start + self.gaps[0] + self.gaps[1], self.gaps[1] > self.gaps[0]


def read_marks(path):
    rows = defaultdict(list)
    with checked(path, RETAG).open(encoding="utf-8-sig", newline="") as source:
        for line, row in enumerate(csv.DictReader(source), 2):
            count = num(row["nClicks"])
            start = num(row["TsTo"])
            if count is None or not 3 <= count <= 41 or count != int(count) or start is None:
                continue
            gaps = tuple(num(row[f"ICI{i}"]) for i in range(1, int(count)))
            if all(gap is not None and gap > 0 for gap in gaps):
                rows[row["Tag"]].append(Mark(
                    line, start, gaps, num(row["Focal"]), num(row["Whale"])
                ))
    return rows


def similar(a, b):
    return len(a.gaps) == len(b.gaps) and all(
        abs(x - y) <= TOL for x, y in zip(a.gaps, b.gaps)
    )


def quality_tables():
    repairs = {int(row["line"]) for row in tagged_rows(FAULT_PIN, "experiments/s19a-rows/rows.csv")}
    collisions = set()
    for row in tagged_rows(BASE, "tools/shared-clicks.csv"):
        if row["table"] != "S19A":
            continue
        for line, click in (("line", "click"), ("other_line", "other_click")):
            if int(row[click]) <= 3:
                collisions.add(int(row[line]))
    return repairs, collisions


def link(group, sender_tag, target_tag, offset, sender, target, quality):
    candidates = [
        (a, b) for a in sender for b in target
        if abs(b.start - a.start - offset) <= HALF
        and abs(b.end - a.end - offset) <= HALF and similar(a, b)
    ]
    a_counts = Counter(a.line for a, _ in candidates)
    b_counts = Counter(b.line for _, b in candidates)
    repairs, collisions = quality
    linked = []
    rejected = []
    assert any(a.own for a in sender) and any(b.own for b in target)
    for a, b in candidates:
        if a_counts[a.line] != 1 or b_counts[b.line] != 1:
            reason = "ambiguous"
        elif not a.own or not b.outside:
            reason = "role"
        elif any(other.own and similar(a, other) for other in target):
            reason = "competing wearer"
        elif sender_tag == "sw15_078c" and a.end >= 16346:
            reason = "clock skip"
        elif a.line in repairs or b.line in repairs:
            reason = "repair list"
        elif a.line in collisions or b.line in collisions:
            reason = "click collision"
        elif a.opening()[2] != b.opening()[2]:
            reason = "gap order disagreement"
        else:
            reason = None
            f, c, flag = b.opening()
            prefix = Mark(b.line, b.start, b.gaps[:2], b.focal, b.whale)
            assert prefix.opening() == (f, c, flag)
            linked.append((a.line, b.line, f, c, flag))
        if reason:
            rejected.append((group, a.line, b.line, reason))
    return sorted(linked, key=lambda e: (e[2], e[1])), rejected


def fault_map():
    tree = ast.parse(git_text(BASE, "tools/s06.py"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "FAULTS" for target in node.targets
        ):
            return ast.literal_eval(node.value)
    raise RuntimeError("Missing pinned pressure fault table")


def tick(time):
    return int((D(10) * time).to_integral_value(rounding="ROUND_CEILING"))


class Sensor:
    def __init__(self, path, digest, tag):
        mat = loadmat(checked(path, digest), variable_names=("A", "p", "pitch", "fs"))
        if float(mat["fs"].item()) != 10:
            raise ValueError("Unexpected S06 rate")
        self.depth = mat["p"].ravel().astype(float)
        acc = np.asarray(mat["A"], dtype=float)
        recorded = np.degrees(mat["pitch"].ravel())
        if acc.shape != (len(self.depth), 3) or recorded.shape != self.depth.shape:
            raise ValueError("Incompatible recorded fields")
        self.pitch = np.full(len(acc), np.nan)
        self.recorded = np.full(len(acc), np.nan)
        self.stay = np.full(len(acc), -1, dtype=int)
        smooth = sum(acc[i:len(acc) - 4 + i] for i in range(5)) / 5
        norm = np.linalg.norm(smooth, axis=1)
        with np.errstate(invalid="ignore", divide="ignore"):
            unit = smooth / norm[:, None]
        self.recorded[4:] = sum(recorded[i:len(acc) - 4 + i] for i in range(5)) / 5
        for idx, row in enumerate(tagged_rows(BASE, "experiments/nose-axis/stays.csv")):
            if row["tag"] != tag:
                continue
            lo, hi = tick(D(row["from_s"])), tick(D(row["to_s"]))
            vec = np.array([float(row[f"forward_{key}"]) for key in "xyz"])
            start = max(lo + 4, 4)
            self.stay[lo:hi] = idx
            self.pitch[start:hi] = np.degrees(np.arcsin(np.clip(
                unit[start - 4:hi - 4] @ (vec / np.linalg.norm(vec)), -1, 1
            )))
        for lo, hi in fault_map().get(tag, []):
            start = max(0, tick(D(str(lo)) - 1))
            stop = tick(D(str(hi)) + 1) + 1
            self.depth[start:stop] = np.nan

    def span(self, pitch, lo, hi, stay=None):
        start, stop = tick(lo), tick(hi)
        if start < 4 or stop > len(pitch) or stop <= start:
            return None
        key = int(self.stay[start])
        if key < 0 or (stay is not None and key != stay):
            return None
        if not np.all(self.stay[start - 4:stop] == key):
            return None
        if not (np.isfinite(pitch[start:stop]).all() and np.isfinite(self.depth[start - 4:stop]).all()):
            return None
        return key

    def history(self, pitch, f):
        key = self.span(pitch, f - D("4.5"), f - HALF)
        if key is None:
            return None
        a, b, c, d = [tick(f - D(x)) for x in ("4.5", "2.5", "1.5", ".5")]
        level = np.median(pitch[c:d])
        depth = np.median(self.depth[c:d])
        return key, np.array([
            level, level - np.median(pitch[b:c]), np.ptp(pitch[a:d]),
            depth, depth - np.median(self.depth[b:c]),
        ])

    def target(self, pitch, f, c, stay, level):
        if self.span(pitch, f - D("4.5"), c + 5, stay) is None:
            return None
        return float(np.median(pitch[tick(c + 3):tick(c + 5)]) - level)

    def forecast(self, pitch, f, c):
        history = self.history(pitch, f)
        if history is None:
            return None, "no valid past sensors"
        stay, features = history
        neighbors = []
        lower = ((f - 900) / 20).__ceil__()
        upper = ((f - 30) / 20).__floor__()
        for index in range(lower, upper + 1):
            anchor = D(20 * index)
            past = self.history(pitch, anchor)
            if past is None or past[0] != stay:
                continue
            old = past[1]
            if abs(old[3] - features[3]) > max(25, .2 * features[3]):
                continue
            outcome = self.target(pitch, anchor, anchor + c - f, stay, old[0])
            if outcome is None:
                continue
            gap = float(np.sum(((old - features) / SCALES) ** 2))
            neighbors.append((gap, -int(anchor), outcome))
        if len(neighbors) < 5:
            return None, "fewer than five analogs"
        chosen = sorted(neighbors)[:7]
        assert all(D(-x[1]) + c - f + 5 < f for x in chosen)
        return dict(stay=stay, features=features.tolist(),
                    analogs=[[-a, y, distance] for distance, a, y in chosen],
                    H=statistics.median(x[2] for x in chosen)), None

    def crossings(self, pitch, f, c, stay, level):
        if self.span(pitch, f - D("2.5"), c + 5, stay) is None:
            return None
        outer, inner, stop = tick(f - D("2.5")), tick(f - HALF), tick(c + 5)
        mask = pitch[outer:stop] <= level - 3
        edges = np.flatnonzero(np.diff(np.r_[False, mask, False]))
        return [(int(outer + start), int(outer + end)) for start, end in zip(edges[::2], edges[1::2])
                if outer + end > inner and end - start >= 10]


def order(runs, f, c, width):
    if runs is None:
        return "unknown", False
    inner = tick(f - HALF)
    outer = tick(f - D("2.5"))
    early_first = any(
        D(start + 1) / 10 < f - width and D(start + 9) / 10 < f - width
        for start, end in runs
    )
    usable = [(start, end) for start, end in runs if end - max(start, inner) >= 10]
    if not usable:
        return "no run", early_first
    start, end = usable[0]
    t = D(max(start, inner)) / 10
    left = t - HALF
    right = t + D(".1")
    confirmed = t + D(".9")
    if right < c - width and confirmed < c - width:
        return "early third", early_first
    if start > inner and start > outer and left > c + width:
        return "post third", early_first
    return "ambiguous", early_first


def row_case(sensor, pitch, group, event, anchor_shift=0):
    a, b, f, c, flag = event
    f, c = f - anchor_shift, c - anchor_shift
    row = dict(group=group, A=a, B=b, F=str(f), C=str(c), slow=flag)
    prediction, reason = sensor.forecast(pitch, f, c)
    if prediction is None:
        return row | {"miss": reason}
    row.update(prediction)
    stay, level, history = row["stay"], row["features"][0], row["H"]
    row["Q"] = history - 3 * flag
    row["opposes"] = bool(flag and row["features"][1] > 0 and 0 < history < 3)
    row["Y"] = sensor.target(pitch, f, c, stay, level)
    row["miss"] = None if row["Y"] is not None else "no valid follow-up"
    row["runs"] = sensor.crossings(pitch, f, c, stay, level)
    row["order"] = {str(w): order(row["runs"], f, c, w)
                    for w in (D(0), D(".25"), HALF)}
    return row


def prepare(rows):
    issued = [row for row in rows if "H" in row]
    burst = 0
    for pos, row in enumerate(issued):
        if pos and D(row["F"]) - D(issued[pos - 1]["F"]) >= 10:
            burst += 1
        row["burst"] = burst
        row["rotated_slow"] = issued[pos - 1]["slow"]
        if row["Y"] is None:
            continue
        preds = row["H"], row["Q"], 0, row["H"] - 3, row["H"] - 3 * row["rotated_slow"]
        row["loss"] = dict(zip(MODELS, (abs(y - row["Y"]) for y in preds)))
    return rows


def groups(rows):
    result = defaultdict(lambda: defaultdict(list))
    for row in rows:
        if "loss" in row:
            result[row["group"]][row["burst"]].append(row)
    return result


def average(rows):
    cells = groups(rows)
    if not cells:
        return {}
    return {
        model: statistics.mean(statistics.mean(
            statistics.mean(row["loss"][model] for row in events) for events in bursts.values()
        ) for bursts in cells.values()) for model in MODELS
    }


def gain(scores):
    return scores["H"] - scores["Q"] if scores else None


def bootstrap(rows):
    cells = groups(rows)
    samples = [
        np.array([
            [statistics.mean(row["loss"][m] for row in burst) for m in ("H", "Q")]
            for burst in group.values()
        ])
        for group in cells.values()
    ]
    if not samples:
        return {}
    gen = random.Random(61)
    draws = []
    for _ in range(2000):
        estimates = [
            cell[gen.choices(range(len(cell)), k=len(cell))].mean(axis=0)
            for cell in samples
        ]
        h, q = np.mean(estimates, axis=0)
        draws.append((h, q, h - q))
    return dict(zip(("H", "Q", "gain"), np.quantile(draws, [.025, .975], axis=0).T.tolist()))


def key(row):
    return row["A"], row["B"]


def summary(main, alternate, earlier):
    scored = [row for row in main if "loss" in row]
    opposing = [row for row in scored if row["opposes"]]
    split = groups(scored)
    by_group = {group: average([row for row in scored if row["group"] == group]) for group in split}
    omit = {group: gain(average([row for row in scored if row["group"] != group])) for group in split}
    omit_burst = {
        f"{group}:{burst}": gain(average([row for row in scored
                                        if (row["group"], row["burst"]) != (group, burst)]))
        for group, bursts in split.items() for burst in bursts
    }
    earlier_good = {key(row) for row in earlier if "loss" in row}
    shared = {key(row) for row in scored} & earlier_good
    shared_now = [row for row in scored if key(row) in shared]
    shared_earlier = [row for row in earlier if key(row) in shared]
    alternative = {key(row) for row in alternate if "loss" in row}
    common = {key(row) for row in scored} & alternative
    alt_now = [row for row in scored if key(row) in common]
    alt_rows = [row for row in alternate if key(row) in common]
    complete_mixed = [group for group in split if
                      len([row for row in scored if row["group"] == group]) >= 5
                      and len({row["slow"] for row in scored if row["group"] == group}) == 2]
    supported = (len(scored) >= 20 and len(complete_mixed) >= 2 and len(opposing) >= 4
                 and len({row["group"] for row in opposing}) >= 2)
    overall, opposite, alt = average(scored), average(opposing), average(alt_rows)
    shared_gain, earlier_gain = gain(average(shared_now)), gain(average(shared_earlier))
    placebo_ok = len(shared) >= 10 and len(groups(shared_now)) >= 2
    wins = Counter("win" if row["loss"]["Q"] < row["loss"]["H"] else
                   "loss" if row["loss"]["Q"] > row["loss"]["H"] else "tie" for row in scored)
    verdict = "inconclusive"
    if supported:
        if gain(overall) <= 0 or gain(opposite) <= 0:
            verdict = "forecast defeated on this panel"
        elif (gain(overall) >= .5 and all(overall["Q"] < overall[m] for m in MODELS[2:])
              and placebo_ok and shared_gain > earlier_gain
              and all(value is not None and value > 0 for value in omit.values())
              and alt and gain(alt) > 0):
            verdict = "conditional candidate on this panel"
    return dict(issued=sum("H" in row for row in main), scored=len(scored),
                opposing=len(opposing), supporting_groups=complete_mixed, supported=supported,
                errors=overall, opposing_errors=opposite, group_errors=by_group,
                omit_group=omit, omit_burst=omit_burst, wins=dict(wins),
                bootstrap=bootstrap(scored), placebo=dict(n=len(shared), current=shared_gain,
                                                         earlier=earlier_gain, supported=placebo_ok),
                published_pitch=dict(n=len(common), primary=gain(average(alt_now)), gain=gain(alt)),
                verdict=verdict)


def number(item):
    return "unavailable" if item is None else f"{item:.6f}"


def self_check():
    assert abs((1 - 3) - (-2)) == 0 and 1 - 3 != 1
    assert 1 - 3 * False == 1
    assert order([(101, 120)], D(10), D("10.4"), HALF)[0] == "ambiguous"
    assert order([(85, 115)], D(10), D(12), HALF) == ("early third", True)
    assert order([(110, 125)], D(10), D("10.2"), HALF)[0] == "ambiguous"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    parser.add_argument("s06", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    self_check()
    marks = read_marks(args.retag)
    quality = quality_tables()
    all_rows, all_alt, all_earlier, exclusions = [], [], [], []
    for group, a, b, offset, digest in PAIRS:
        events, rejected = link(group, a, b, D(offset), marks['sw' + a[5:]], marks['sw' + b[5:]], quality)
        sensor = Sensor(args.s06 / f"{b}prh10.mat", digest, b)
        panel = prepare([row_case(sensor, sensor.pitch, group, event) for event in events])
        alt = prepare([row_case(sensor, sensor.recorded, group, event) for event in events])
        earlier = prepare([row_case(sensor, sensor.pitch, group, event, 30) for event in events])
        all_rows.extend(panel)
        all_alt.extend(alt)
        all_earlier.extend(earlier)
        exclusions.extend(rejected)
        completed = [row for row in panel if "loss" in row]
        order_counts = Counter(row["order"]["0.5"][0] for row in completed)
        print(f"{group}: {len(events)} linked, {sum('H' in row for row in panel)} issued,"
              f" {len(completed)} scored, {sum(row['opposes'] for row in completed)} opposing;"
              f" early first {sum(row['order']['0.5'][1] for row in completed)},"
              f" early third {order_counts['early third']}, post third {order_counts['post third']},"
              f" ambiguous {order_counts['ambiguous']}, no run {order_counts['no run']},"
              f" unknown {order_counts['unknown']}")
    result = summary(all_rows, all_alt, all_earlier)
    print(f"Panel: {result['scored']} scored, {result['opposing']} opposing; {result['verdict']}")
    print(f"History MAE {number(result['errors'].get('H'))}; cue MAE {number(result['errors'].get('Q'))};"
          f" gain {number(gain(result['errors']))}")
    print(json.dumps(result, ensure_ascii=False, allow_nan=False, sort_keys=True))
    if args.cases:
        args.cases.write_text(json.dumps(
            dict(cases=all_rows, published_pitch=all_alt, earlier=all_earlier,
                 link_rejections=exclusions, summary=result), ensure_ascii=False, allow_nan=False
        ) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
