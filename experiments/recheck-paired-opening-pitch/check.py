"""Independently rebuild primary paired cases and compare the published arithmetic."""
import argparse
import ast
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from hashlib import file_digest
from itertools import groupby, product
import json
import math
from pathlib import Path
from statistics import mean, median
import subprocess
import sys
import tempfile

import numpy as np
from scipy.io import loadmat


ROOT = Path(__file__).resolve().parents[2]
BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
LATER = "d54b9e8e33d73790ac58f35e8a3a958ce19efc8e"
PICKS = (
    ("119", "sw119a", "sw119b", "-1870.161", "sw14_119b",
     "782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e"),
    ("078", "sw078c", "sw078a", "2466.838", "sw15_078a",
     "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c"),
    ("090/091", "sw090a", "sw090b", "-1449.715", "sw15_090b",
     "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8"),
)
R = Fraction
HALF = R(1, 2)


def verify_digest(path, expected):
    with path.open("rb") as source:
        assert file_digest(source, "sha256").hexdigest() == expected


def blob(pin, path):
    return subprocess.run(["git", "show", pin + ":" + path], check=True, cwd=ROOT,
                          stdout=subprocess.PIPE).stdout.decode("utf-8")


def raw_codas(path):
    verify_digest(path, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    codas = defaultdict(list)
    with path.open(newline="", encoding="utf-8-sig") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            try:
                start = R(row["TsTo"])
                n = R(row["nClicks"])
                if n.denominator != 1 or not 3 <= n <= 41:
                    continue
                gaps = tuple(R(row["ICI" + str(i)]) for i in range(1, int(n)))
            except (ValueError, ZeroDivisionError):
                continue
            if min(gaps) > 0:
                try:
                    focal = R(row["Focal"])
                    whale = R(row["Whale"])
                except (ValueError, ZeroDivisionError):
                    focal, whale = None, None
                role = 1 if (focal, whale) == (1, 1) else 0 if focal == 0 and whale > 1 else None
                codas[row["Tag"]].append(dict(
                    idx=line, start=start, end=start + sum(gaps), gaps=gaps, role=role,
                    slow=gaps[1] > gaps[0], third=start + sum(gaps[:2])
                ))
    return codas


def fingerprint(left, right):
    x, y = left["gaps"], right["gaps"]
    return len(x) == len(y) and max(map(abs, (a - b for a, b in zip(x, y)))) <= R(1, 500)


def independent_links(left, right, offset, skipped):
    bad = {int(row["line"]) for row in csv.DictReader(
        blob(LATER, "experiments/s19a-rows/rows.csv").splitlines()
    )}
    shared = set()
    for row in csv.DictReader(blob(BASE, "tools/shared-clicks.csv").splitlines()):
        if row["table"] == "S19A":
            for line_key, click_key in [("line", "click"), ("other_line", "other_click")]:
                if int(row[click_key]) in (1, 2, 3):
                    shared.add(int(row[line_key]))
    links = []
    for a, b in product(left, right):
        diffs = [b[k] - a[k] - offset for k in ("start", "end")]
        if min(diffs) >= -HALF and max(diffs) <= HALF and fingerprint(a, b):
            links.append((a, b))
    deg_a = Counter(a["idx"] for a, b in links)
    deg_b = Counter(b["idx"] for a, b in links)
    return sorted([
        (a, b) for a, b in links
        if deg_a[a["idx"]] == deg_b[b["idx"]] == 1 and (a["role"], b["role"]) == (1, 0)
        and not any(r["role"] == 1 and fingerprint(a, r) for r in right)
        and (not skipped or a["end"] < 16346)
        and not ({a["idx"], b["idx"]} & (bad | shared))
        and a["slow"] == b["slow"]
    ], key=lambda p: (p[1]["start"], p[1]["idx"]))


def sample_time(index):
    return R(index, 10)


def ten_ticks(begin, end):
    return range(math.ceil(10 * begin), math.ceil(10 * end))


class Trace:
    def __init__(self, path, digest, tag):
        verify_digest(path, digest)
        file = loadmat(path, variable_names=["fs", "A", "p"])
        assert file["fs"].item() == 10
        self.raw = np.asarray(file["A"], float)
        self.pressure = np.asarray(file["p"], float).ravel().copy()
        tree = ast.parse(blob(BASE, "tools/s06.py"))
        faults = next(ast.literal_eval(node.value) for node in tree.body
                      if isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) == "FAULTS")
        for lo, hi in faults[tag]:
            for i in ten_ticks(max(0, R(str(lo)) - 1), R(str(hi)) + R("1.1")):
                self.pressure[i] = np.nan
        self.stays = [(R(row["from_s"]), R(row["to_s"]),
                       np.array([float(row["forward_" + label]) for label in "xyz"]))
                      for row in csv.DictReader(
                          blob(BASE, "experiments/nose-axis/stays.csv").splitlines()
                      ) if row["tag"] == tag]
        self.pitch_cache = {}

    def span(self, start, end):
        ticks = ten_ticks(start, end)
        low = ticks.start - 4
        if low < 0 or ticks.stop > len(self.raw):
            return None
        for i, (lo, hi, vector) in enumerate(self.stays):
            if not (lo <= sample_time(low) and sample_time(ticks.stop - 1) < hi):
                continue
            if not np.isfinite(self.pressure[low:ticks.stop]).all():
                return None
            angles = []
            for n in ticks:
                k = (i, n)
                if k not in self.pitch_cache:
                    v = self.raw[n - 4:n + 1].mean(axis=0)
                    norm = math.hypot(*v) * math.hypot(*vector)
                    self.pitch_cache[k] = (math.degrees(math.asin(max(-1, min(1, (v @ vector) / norm))))
                                           if math.isfinite(norm) and norm > 0 else math.nan)
                angles.append(self.pitch_cache[k])
            if all(map(math.isfinite, angles)):
                return i, ticks, angles
        return None

    def history(self, f):
        window = self.span(f - R("4.5"), f - HALF)
        if window is None:
            return None
        stay, ticks, angles = window
        values = dict(zip(ticks, angles))
        now = list(ten_ticks(f - R("1.5"), f - HALF))
        before = list(ten_ticks(f - R("2.5"), f - R("1.5")))
        level, depth = median(values[n] for n in now), median(self.pressure[now])
        return stay, (
            level, level - median(values[n] for n in before), max(angles) - min(angles),
            depth, depth - median(self.pressure[before])
        )

    def future(self, f, c, history):
        window = self.span(f - R("4.5"), c + 5)
        if window is None or window[0] != history[0]:
            return None
        _, ticks, angles = window
        return median(p for k, p in zip(ticks, angles) if sample_time(k) >= c + 3) - history[1][0]

    def forecast(self, f, c, history):
        matches = []
        for grid in range(math.ceil((f - 900) / 20) * 20, math.floor((f - 30) / 20) * 20 + 1, 20):
            old = self.history(R(grid))
            if old is None or old[0] != history[0]:
                continue
            features = history[1]
            if abs(old[1][3] - features[3]) > max(25, features[3] / 5):
                continue
            outcome = self.future(R(grid), grid + c - f, old)
            if outcome is None:
                continue
            distance = sum(((v - cur) / scale) ** 2
                           for v, cur, scale in zip(old[1], features, [15, 2, 5, 25, .5]))
            matches.append((distance, -grid, outcome))
        if len(matches) < 5:
            return None
        selected = sorted(matches)[:7]
        return [(-old, y, distance) for distance, old, y in selected], median(p[2] for p in selected)

    def first_crossings(self, f, c, level):
        window = self.span(f - R("2.5"), c + 5)
        if window is None:
            return None
        _, ticks, angles = window
        result = []
        for below, samples in groupby(zip(ticks, angles), key=lambda pair: pair[1] <= level - 3):
            if below:
                run = [n for n, _ in samples]
                if len(run) >= 10 and sample_time(run[-1]) >= f - HALF:
                    result.append(run)
        return result


def order_rank(runs, first, third, guard):
    if runs is None:
        return ["unknown", False]
    before_first = any(sample_time(run[9]) < first - guard for run in runs)
    for run in runs:
        inside = [n for n in run if sample_time(n) >= first - HALF]
        if len(inside) < 10:
            continue
        if sample_time(inside[9]) < third - guard:
            return ["early third", before_first]
        if run[0] == inside[0] and sample_time(run[0] - 1) >= first - HALF:
            if sample_time(inside[0] - 5) > third + guard:
                return ["post third", before_first]
        return ["ambiguous", before_first]
    return ["no run", before_first]


def close(x, y):
    assert abs(x - y) < 1e-8, (x, y)


def audit(dataset, inputs):
    totals = Counter()
    audited = defaultdict(lambda: defaultdict(list))
    marks = raw_codas(inputs.retag)
    for group, atag, btag, offset, tag, digest in PICKS:
        links = independent_links(marks[atag], marks[btag], R(offset), atag == "sw078c")
        cases = [row for row in dataset["cases"] if row["group"] == group]
        assert [(a["idx"], b["idx"]) for a, b in links] == [(r["A"], r["B"]) for r in cases]
        totals["linked"] += len(links)
        trace = Trace(inputs.s06 / (tag + "prh10.mat"), digest, tag)
        eligible = []
        for (_, mark), row in zip(links, cases):
            f, c = mark["start"], mark["third"]
            history = trace.history(f)
            result = trace.forecast(f, c, history) if history is not None else None
            if result is None:
                assert "H" not in row
                continue
            analogs, forecast = result
            assert [a[0] for a in analogs] == [a[0] for a in row["analogs"]]
            for rebuilt, saved in zip(analogs, row["analogs"]):
                close(rebuilt[1], saved[1])
                close(rebuilt[2], saved[2])
            for x, y in zip(history[1], row["features"]):
                close(x, y)
            close(forecast, row["H"])
            y = trace.future(f, c, history)
            assert (y is None) == (row["Y"] is None)
            runs = trace.first_crossings(f, c, history[1][0])
            for delta, name in [(R(0), "0"), (R(1, 4), "0.25"), (HALF, "0.5")]:
                assert order_rank(runs, f, c, delta) == row["order"][name], (row["B"], name)
            eligible.append((mark, row, forecast, y))
        totals["issued"] += len(eligible)
        burst = 0
        for index, (mark, row, forecast, y) in enumerate(eligible):
            prior = eligible[index - 1][0]
            if index and mark["start"] - prior["start"] >= 10:
                burst += 1
            assert burst == row["burst"]
            if y is None:
                continue
            close(y, row["Y"])
            slow = mark["slow"]
            adjusted = forecast - (3 if slow else 0)
            close(adjusted, row["Q"])
            assert (slow and history_direction(row) and 0 < forecast < 3) == row["opposes"]
            totals["opposing"] += row["opposes"]
            totals["scored"] += 1
            totals["early first"] += row["order"]["0.5"][1]
            totals["early third"] += row["order"]["0.5"][0] == "early third"
            loss = tuple(abs(y - v) for v in (forecast, adjusted, 0, forecast - 3,
                                               forecast - 3 * prior["slow"]))
            for loss_value, stored in zip(loss, row["loss"].values()):
                close(loss_value, stored)
            audited[group][burst].append(loss)
    for model, expected in zip(["H", "Q", "constant", "always", "rotated"],
                               zip(*(group_losses(values) for values in audited.values()))):
        close(mean(expected), dataset["summary"]["errors"][model])
    for label in ("issued", "scored", "opposing"):
        assert dataset["summary"][label] == totals[label]
    return totals


def history_direction(row):
    return row["features"][1] > 0


def group_losses(bursts):
    return [mean(values) for values in zip(*(
        [mean(values) for values in zip(*cases)] for cases in bursts.values()
    ))]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    parser.add_argument("s06", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    if args.cases:
        counts = audit(json.loads(args.cases.read_text(encoding="utf-8")), args)
    else:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "cases.json"
            subprocess.run([sys.executable, "-I", "-X", "utf8", str(Path(__file__).with_name("score.py")),
                            str(args.retag), str(args.s06), "--cases", str(path)],
                           stdout=subprocess.DEVNULL, cwd=ROOT, check=True)
            counts = audit(json.loads(path.read_text(encoding="utf-8")), args)
    print(f"Independent recount agrees: {counts['linked']} linked, {counts['issued']} issued,"
          f" {counts['scored']} scored, {counts['opposing']} opposing,"
          f" {counts['early first']} early first, {counts['early third']} early third")


if __name__ == "__main__":
    main()
