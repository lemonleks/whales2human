"""Recount primary pairs directly from the catalogue rows and native samples."""

from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from datetime import datetime
from itertools import combinations
import math
from pathlib import Path
import subprocess
import sys

from scipy.io import loadmat


def catalogue(path):
    records = defaultdict(list)
    with path.open(newline="", encoding="utf-8-sig") as source:
        for number, row in enumerate(csv.DictReader(source), 2):
            try:
                start = float(row["TsTo"])
                duration = float(row["Duration"])
            except ValueError:
                continue
            if math.isfinite(start + duration) and start >= 0 and duration > 0:
                records[row["Tag"]].append((start, start + duration, number, row["Focal"]))
    return {tag: sorted(rows) for tag, rows in records.items()}


class Native:
    def __init__(self, path):
        mat = loadmat(path, variable_names=["Aw", "p", "fs"])
        self.rate = float(mat["fs"].item())
        self.depth = mat["p"].ravel()
        self.accel = mat["Aw"]

    def depth_section(self, a, b):
        sample_times = range(max(0, math.floor(a * self.rate)), math.ceil(b * self.rate) + 1)
        return [float(self.depth[i]) for i in sample_times if a <= i / self.rate < b]

    def effort(self, a, b):
        first = max(0, math.floor(a * 5) - 1)
        last = math.ceil(b * 5) + 1
        native = [math.floor(k * self.rate / 5 + 0.5) for k in range(first, last + 1)]
        increments = [math.dist(self.accel[i], self.accel[j]) for i, j in zip(native, native[1:])
                      if j < len(self.depth) and a <= i / self.rate and j / self.rate < b]
        if not increments or not all(map(math.isfinite, increments)) or sum(increments) <= 0:
            return math.nan
        return math.log(math.fsum(increments) / len(increments))


def issued(rows, sensor):
    starts = [row[0] for row in rows]
    opportunities = []
    for t, _, line, role in rows:
        if role != "0.0":
            continue
        previous = bisect_left(starts, t)
        if not previous or bisect_right(starts, t + 1) - previous != 1:
            continue
        gap = t - max(row[1] for row in rows[:previous])
        if not 10 <= gap <= 180 or t < 17 or (len(sensor.depth) - 1) / sensor.rate < t + 34:
            continue
        depth = sensor.depth_section(t - 17, t - 1)
        if not depth or not all(math.isfinite(p) and p >= 2 for p in depth):
            continue
        old_depth = sensor.depth_section(t - 17, t - 16)
        far_depth = sensor.depth_section(t - 10, t - 9)
        p = math.fsum(far_depth) / len(far_depth)
        v = (p - math.fsum(old_depth) / len(old_depth)) / 7
        log_effort = sensor.effort(t - 17, t - 9)
        if not math.isfinite(log_effort):
            continue
        after = bisect_right(starts, t + 1)
        through = bisect_right(starts, t + 34)
        reply = any(row[3] == "1.0" for row in rows[after:through])
        opportunities.append((t, line, p, v, log_effort, math.log(gap), reply))
    return opportunities


def paired(opportunities):
    possible = []
    for a, b in combinations(sorted(opportunities), 2):
        if a[-1] == b[-1]:
            continue
        elapsed = b[0] - a[0]
        if not 51 <= elapsed <= 600:
            continue
        relative = [elapsed / 600]
        relative.extend(abs(a[index] - b[index]) / cap for index, cap in
                        enumerate((25, 0.5, math.log(2), math.log(2)), 2))
        if max(relative) <= 1:
            possible.append((sum(relative), a[0], b[0], a[1], b[1], a, b))
    used = set()
    for _, _, _, _, _, a, b in sorted(possible):
        if a[1] not in used and b[1] not in used:
            used.update((a[1], b[1]))
            yield (a, b) if a[-1] else (b, a)


def score_text(table, folder):
    script = Path(__file__).resolve().with_name("score.py")
    result = subprocess.run([sys.executable, "-I", "-X", "utf8", str(script), table, folder],
                            check=True, capture_output=True, encoding="utf-8")
    return result.stdout.splitlines()


def main(table, folder):
    output = score_text(table, folder)
    expected = {}
    for fields in (row.split() for row in output if row.startswith("pair ")):
        _, day, tag, reply, other, value, *_ = fields
        expected[day, tag, int(reply), int(other)] = float(value)
    inputs = catalogue(Path(table))
    counts = Counter()
    matches = {}
    post = defaultdict(list)
    manifest = Path(__file__).resolve().parent.parent / "translator" / "sensors.sha256"
    names = sorted(line.split()[1] for line in manifest.read_text(encoding="utf-8").splitlines())
    for name in names:
        path = Path(folder) / name
        tag = "sw" + path.name[5:9]
        day = datetime.strptime(path.name[2:4] + path.name[5:8], "%y%j").date().isoformat()
        sensor = Native(path)
        opportunities = issued(inputs[tag], sensor)
        counts["issued"] += len(opportunities)
        counts["reply"] += sum(op[-1] for op in opportunities)
        for reply, other in paired(opportunities):
            changes = []
            late = []
            for t, *_ in (reply, other):
                changes.append(sensor.effort(t - 5, t - 1) - sensor.effort(t - 9, t - 5))
                late.append(sensor.effort(t + 1, t + 33) - sensor.effort(t - 17, t - 1))
            matches[day, tag, reply[1], other[1]] = changes[0] - changes[1]
            if all(map(math.isfinite, late)):
                post[day].append((math.fsum(late) / 2, late[1]))
    totals = dict(field.split("=") for field in next(row for row in output if row.startswith("totals ")).split()[1:])
    for key in ("issued", "reply"):
        if counts[key] != int(totals[key]):
            raise AssertionError((key, counts[key], totals[key]))
    if matches.keys() != expected.keys():
        raise AssertionError((matches.keys() - expected.keys(), expected.keys() - matches.keys()))
    by_date = defaultdict(list)
    for key, result in matches.items():
        reciprocal = expected[key]
        if math.isnan(result) and math.isnan(reciprocal):
            continue
        if not math.isclose(result, reciprocal, rel_tol=0, abs_tol=1e-6):
            raise AssertionError((key, result, reciprocal))
        by_date[key[0]].append(result)
    summary = dict(field.split("=") for field in next(row for row in output if row.startswith("summary ")).split()[1:])
    if by_date:
        means = [math.fsum(values) / len(values) for values in by_date.values()]
        mean = math.fsum(means) / len(means)
        if not math.isclose(mean, float(summary["effect"]), rel_tol=0, abs_tol=1e-6):
            raise AssertionError((mean, summary["effect"]))
        print(f"Equal-date effort contrast {mean:+.9f} on {len(means)} dates.")
    if post:
        expected_post = dict(field.split("=") for field in next(row for row in output if row.startswith("post ")).split()[1:])
        if int(expected_post["dates"]) != len(post) or int(expected_post["complete"]) != sum(map(len, post.values())):
            raise AssertionError("Later complete-pair counts disagree")
        for field, column in (("all", 0), ("no_reply", 1)):
            means = [math.fsum(row[column] for row in rows) / len(rows) for rows in post.values()]
            observed = math.fsum(means) / len(means)
            if not math.isclose(observed, float(expected_post[field]), rel_tol=0, abs_tol=1e-6):
                raise AssertionError((field, observed, expected_post[field]))
    print(f"Independent native-sample recount agrees on {len(matches)} pairs, "
          f"{counts['issued']} opportunities and {counts['reply']} later starts.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: check.py S19A.csv S06_DIR")
    main(*sys.argv[1:])
