"""Recount T-2038 rule 2 on published detections. No audio or third-party packages."""
import csv
import hashlib
import math
import random
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PINS = ROOT / "slow-answers/prefix/inputs.sha256"
EPOCH = datetime(1970, 1, 1)


def load():
    pins = {Path(p).name: h for h, p in map(str.split, PINS.read_text().splitlines())
            if "/slow-listeners/" in p}
    files, bouts = {}, defaultdict(list)
    for year in (2022, 2024):
        for kind in ("recordings", "bouts"):
            path = ROOT / "slow-listeners" / f"{year}-{kind}.csv"
            if hashlib.sha256(path.read_bytes()).hexdigest() != pins[path.name]:
                raise ValueError(f"input changed: {path.name}")
            with path.open(newline="") as stream:
                for row in csv.DictReader(stream):
                    key = row.pop("recording")
                    if not all(math.isfinite(float(x)) for x in row.values()):
                        raise ValueError(key)
                    if kind == "recordings":
                        if key in files:
                            raise ValueError(f"duplicate: {key}")
                        stamp = re.search(r"\d{8}T\d{6}", key).group()
                        t = datetime.strptime(stamp, "%Y%m%dT%H%M%S")
                        minute = (t - EPOCH) // timedelta(minutes=1)
                        files[key] = (year, t.date(), minute, int(row["whales"]))
                    else:
                        if key not in files or files[key][0] != year:
                            raise ValueError(f"unmatched: {key}")
                        bouts[key].append((float(row["begin"]), float(row["bearing"])))
    return files, bouts


def apart(a, b):
    return abs((b - a + 180) % 360 - 180) > 15


def classify(start, others):
    if start in others:
        return "tie"
    if max(others) < start:
        return "earlier"
    return "later" if min(others) > start else "both"


def count(files, bouts):
    # One row of sufficient statistics for each occupied file.
    for key in sorted(bouts):
        year, day, minute, company = files[key]
        week = minute // 10080
        near = [k for k, (_, _, t, _) in files.items() if 15 <= abs(t - minute) <= 45]
        if any(files[k][0] != year for k in near):
            raise ValueError("cross-deployment neighbor")
        equal = [k for k in near if files[k][3] == company]
        hits = Counter()
        for start, angle in bouts[key]:
            other = [t for t, a in bouts[key] if apart(angle, a)]
            if other:
                hits[classify(start, other)] += 1
        n, h = len(bouts[key]), sum(hits.values())
        row = Counter(files=1, positive=int(h > 0), partial=int(0 < h < n),
                      bouts=n, votes=h, **hits)
        row["cross_week"] = n * sum(files[k][2] // 10080 != week for k in near)
        for group, neighbors in (("all", near), ("equal", equal)):
            size = len(neighbors)
            if not size:
                continue
            successes = sum(any(apart(a, b) for _, b in bouts.get(k, ()))
                            for _, a in bouts[key] for k in neighbors)
            row[group + "_files"] = 1
            row[group + "_same"] = h / n
            row[group + "_near"] = successes / (size * n)
            if group == "all":
                row.update(pairs=n * size, matches=successes, paired=n,
                           paired_hits=h, paired_near=successes / size)
        yield key, year, day, week, row


def scores(s):
    same = s["votes"] / s["bouts"]
    near = s["matches"] / s["pairs"]
    file_rate = s["positive"] / s["files"]
    result = dict(bout=same, pooled=near, any_pair=file_rate, change=file_rate - same,
                  diff=same - near, margin=same - 1.5 * near,
                  paired_same=s["paired_hits"] / s["paired"],
                  paired_near=s["paired_near"] / s["paired"])
    for g in ("all", "equal"):
        a = s[g + "_same"] / s[g + "_files"]
        b = s[g + "_near"] / s[g + "_files"]
        result.update({g + "_same": a, g + "_near": b,
                       g + "_diff": a - b, g + "_margin": a - 1.5 * b})
    return result


def percentile(ordered, p):
    index = p * (len(ordered) - 1)
    j = int(index)
    return ordered[j] + (ordered[j + 1] - ordered[j]) * (index - j)


def intervals(weeks):
    ordered = [weeks[w] for w in sorted(weeks)]
    if len(weeks) < 12:
        raise ValueError("too few occupied weeks")
    # Draw anchor weeks, retaining each anchor's original control set.
    keys = sorted(set().union(*ordered))
    vectors = [tuple(w[k] for k in keys) for w in ordered]

    def calculate(blocks):
        return scores(dict(zip(keys, map(sum, zip(*blocks)))))

    rng = random.Random(2038)
    draws = [calculate(rng.choices(vectors, k=len(weeks))) for _ in range(10000)]
    omitted = [calculate(vectors[:i] + vectors[i+1:]) for i in range(len(weeks))]
    print("rates  estimate  week_p025  week_p975  omit_min  omit_max")
    for field, value in calculate(vectors).items():
        sample = sorted(d[field] for d in draws)
        low, high = (percentile(sample, p) for p in (0.025, 0.975))
        leave = [d[field] for d in omitted]
        print(field, *(f"{v:.6f}" for v in (value, low, high, min(leave), max(leave))))
        if field in ("margin", "all_margin"):
            print("  below 1.5 x nearby" if high < 0 else "  bound open")


def main():
    files, bouts = load()
    days, weeks, seasons = (defaultdict(Counter) for _ in range(3))
    total, distribution = Counter(), Counter()
    example = None
    for key, year, day, week, row in count(files, bouts):
        if row["earlier"] and example is None:
            example = key
        distribution[row["votes"]] += 1
        for s in (total, days[day], weeks[week], seasons[year]):
            s.update(row)
    for year, s in sorted(seasons.items()):
        dates = [d for y, d, _, _ in files.values() if y == year]
        print(year, "listed files", len(dates), min(dates), max(dates))
        print("  occupied, positive, bouts, votes, matches, pairs:",
              *(s[k] for k in ("files", "positive", "bouts", "votes", "matches", "pairs")))
        print(" ", " ".join(f"{k}={v:.6f}" for k, v in scores(s).items()))
    print("files", len(files), "occupied dates", len(days), "weeks", len(weeks))
    print("positive files", total["positive"], "of", total["files"],
          "dates with pairs", sum(s["positive"] > 0 for s in days.values()),
          "partially positive files", total["partial"])
    print("weeks with equal-company controls", sum(s["equal_files"] > 0 for s in weeks.values()))
    print("votes per file", sorted(distribution.items()))
    print("earlier-only example (start seconds, bearing degrees)", example, sorted(bouts.get(example, [])))
    print("earlier later both tie", *(total[k] for k in ("earlier", "later", "both", "tie")))
    print("pooled votes/bouts", total["votes"], total["bouts"],
          "matches/pairs", total["matches"], total["pairs"], "cross-week", total["cross_week"])
    print("paired bouts", total["paired"], "without neighbors", total["bouts"]-total["paired"])
    print("files with any neighbor", total["all_files"], "equal company", total["equal_files"])
    r = scores(total)
    print("published rounding matches:", [round(r[k], 3) for k in ("bout", "pooled", "diff")]
          == [0.132, 0.143, -0.012])
    intervals(weeks)
    fields = "files positive bouts votes matches pairs earlier later both tie".split()
    print("date", *fields)
    for day, s in sorted(days.items()):
        print(day, *(s[k] for k in fields))


if __name__ == "__main__":
    main()
