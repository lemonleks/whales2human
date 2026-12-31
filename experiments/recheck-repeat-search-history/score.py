"""Replay T-368 with the recipient's earlier regular-click history."""
import argparse
import csv
import gzip
import hashlib
import io
import math
import runpy
import subprocess
from collections import Counter, defaultdict
from dataclasses import replace
from itertools import groupby, product
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
ROOT = Path(__file__).resolve().parents[2]
PARENT_FILES = ("repeat-eligibility/score.py", "buzz-direction/score.py", "buzz-key/reference.csv")
SOUND = "dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz"
SOUND_SHA = "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d"
ROSTER_SHA = "cab85a0f1ffbef5c60f4f590ec3af4a5283105777df430b2f1badd8386cba58f"
EPS = 1e-10
HISTORY = 180_000
MINUTE = 60_000


def blob(path):
    return subprocess.check_output(["git", "show", f"{BASE}:experiments/{path}"], cwd=ROOT)


def parent(directory):
    for name in PARENT_FILES:
        dest = Path(directory) / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        content = blob(name)
        if name == PARENT_FILES[0]:
            # UTC tenths exceed the native 32-bit int in NumPy 1.x on Windows.
            old = b"t = np.rint(ticks).astype(int)"
            assert content.count(old) == 1
            content = content.replace(old, b"t = np.rint(ticks).astype(np.int64)")
        dest.write_bytes(content)
    return runpy.run_path(str(Path(directory) / PARENT_FILES[0]))


def number(text):
    try:
        return float(text)
    except ValueError:
        return math.nan


def sounds(names):
    data = blob(SOUND)
    assert hashlib.sha256(data).hexdigest() == SOUND_SHA
    rc, buzz, offsets, invalid = (defaultdict(list), defaultdict(set),
                                 defaultdict(list), defaultdict(Counter))
    with io.TextIOWrapper(gzip.GzipFile(fileobj=io.BytesIO(data)), encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            tag = row["ind"].removeprefix("sw19_")
            if row["ind"] != f"sw19_{tag}" or tag not in names:
                continue
            utc = number(row["GMTtime"])
            elapsed = number(row["sfromtot"])
            duration = number(row["duration"])
            if not math.isfinite(utc):
                invalid[tag]["start"] += 1
                continue
            start = round(utc * 1000)
            if math.isfinite(elapsed):
                offsets[tag].append(utc - elapsed)
            if row["label"] == "BUZZ":
                buzz[tag].add(start)
            elif row["label"] == "RC":
                size = round(duration * 1000) if math.isfinite(duration) else 0
                invalid[tag]["RC duration"] += size <= 0
                rc[tag].append((start, start + max(size, 0)))
    for tag in names:
        print("track", tag, "RC rows", len(rc[tag]), "BUZZ start ms", len(buzz[tag]),
              "UTC-minus-elapsed", times(offsets[tag]), "invalid", dict(invalid[tag]))
    return rc, buzz


def times(values):
    return (f"{min(values):.6f}", f"{max(values):.6f}") if values else "missing"


def history(rc, cutoff):
    low = cutoff - HISTORY
    prefix = [(left, right) for left, right in rc if left < cutoff]
    starts = {left for left, _ in prefix if left >= low}
    age = cutoff - max(starts, default=low)
    covered = 0
    end = low
    for left, right in sorted(prefix):
        stop = min(cutoff, right)
        if stop > end and right > left:
            covered += stop - max(end, left)
            end = stop
    return len(starts), age / 1000, covered / 1000


def recoded(parent_module, tags, counts):
    pairs = parent_module["PAIRS"]
    screens = parent_module["screen"]
    controls = parent_module["controls"]
    samples, variants = {}, {}
    for pair, (left, right) in pairs.items():
        samples[pair], variants[pair] = [], []
        for a, b in ((left, right), (right, left)):
            tally = Counter()
            rows, gates = screens(a, b, tags, tally)
            counts.update(tally)
            variants[pair].extend(controls(rows, tags[a].mark, gates, counts, False))
            samples[pair].extend(rows)
    return samples, variants


def fit_losses(method, train, rows):
    x = np.array([r.x for r in rows])
    y = np.array([r.y for r in rows])
    logit = method["forecast"](train, rows, "both", "y")
    q = method["logistic"](method["forecast"](train, rows, "both", "x"))
    return np.column_stack((method["loss"](y, logit),
                            method["loss"](y, logit + method["BETA"] * (x - q))))


def summary(train, rotated, method, search=None):
    first = np.cumsum([0] + [len(variants) for _, variants in rotated])
    rows = [row for _, variants in rotated for row in variants]
    if search is not None:
        train = [replace(row, both=(*row.both, *search[row.ra, row.rb])) for row in train]
        rows = [replace(row, both=(*row.both, *search[row.ra, row.rb])) for row in rows]
    losses = fit_losses(method, train, rows)
    offsets = first[:-1]
    obs = losses[offsets]
    avg = np.add.reduceat(losses, offsets, axis=0) / np.diff(first)[:, None]
    obs_gain = obs[:, 0] - obs[:, 1]
    moved_gain = avg[:, 0] - avg[:, 1]
    return np.column_stack((obs, obs_gain, moved_gain, obs_gain - moved_gain))


def line(data):
    return " ".join(f"{item:+.9f}" for item in data)


def panel(name, parent_module, tags, rc, buzz, detail, shift=0, cutoff_mode="s"):
    tags = tags.copy()
    shifts = {tag: 0 for tag in tags}
    for _, right in parent_module["PAIRS"].values():
        tags[right] = replace(tags[right], t=tags[right].t + 10 * shift)
        shifts[right] = 1000 * shift
    rc = {tag: [(left + shifts[tag], right + shifts[tag]) for left, right in rc[tag]]
          for tag in tags}
    buzz = {tag: {start + shifts[tag] for start in buzz[tag]} for tag in tags}
    bounds = {tag: sorted(buzz[tag] | {left for left, _ in rc[tag]}) for tag in tags}
    lookup = {tag: dict(zip(map(int, values.row), map(int, values.t * 100)))
              for tag, values in tags.items()}
    counts = Counter()
    samples, variants = recoded(parent_module, tags, counts)
    print("panel", name, "cutoff", cutoff_mode, "right shift", shift)
    print("screen and control", dict(sorted(counts.items())))
    actual = [r for rows in samples.values() for r in rows]
    keys = {(r.ra, r.rb) for r in actual}
    roster = hashlib.sha256("".join(f"{a},{b}\n" for a, b in sorted(keys)).encode()).hexdigest()
    main = name == "repaired" and shift == 0 and cutoff_mode == "s"
    if main:
        assert (len(actual), sum(r.y for r in actual), len(keys), roster) == (392, 60, 392, ROSTER_SHA)
        assert [counts[k] for k in ("runs", "mixed", "rejected")] == [113, 52, 46]
    print("roster", len(actual), sum(r.y for r in actual), roster)
    search, classes, span_supported = {}, {}, {}
    disagreement = Counter()
    for row in actual:
        key = row.ra, row.rb
        s, t = lookup[row.a][row.ra], lookup[row.b][row.rb]
        c = s if cutoff_mode == "s" else t
        for role, where, tag, flag in (("A", s, row.a, row.x), ("B", t, row.b, row.y)):
            disagreement[role, tag] += any(where <= start < where + MINUTE for start in buzz[tag]) != flag
        features = history(rc[row.b], c)
        masked = [(left, min(right, c)) for left, right in rc[row.b] if left < c]
        assert features == history(masked + [(c, c + MINUTE)], c)
        search[key] = features
        limits = bounds[row.b]
        span_supported[key] = bool(limits and limits[0] <= c - HISTORY and limits[-1] >= c)
        span_at_s = bool(limits and limits[0] <= s - HISTORY and limits[-1] >= s)
        margins = [min(s - left, right - s) for left, right in rc[row.b] if left < s < right]
        kind = "pre-existing RC" if margins else "other with span" if span_at_s else "outside span"
        classes[key] = (kind, max(margins, default=0) / 1000)
    print("event mismatches", dict(sorted(disagreement.items())))

    says = defaultdict(list)
    estimates = []
    unsupported = []
    details = {}
    for pair, test in samples.items():
        support = {search[r.ra, r.rb] for r in test if span_supported[r.ra, r.rb]}
        if len({r.x for r in test}) < 2 or not any(r.y for r in test) or len(support) < 2:
            unsupported.append(pair)
        train = [r for group, rows in samples.items() if group != pair for r in rows]
        raw = summary(train, variants[pair], parent_module["P"])
        plus = summary(train, variants[pair], parent_module["P"], search)
        estimates.append(np.column_stack((raw, plus)))
        print("fold", pair, f"{sum(r.y for r in test)}/{len(test)}",
              "C F G moved D", line(raw.mean(axis=0)), "C+ F+ G+ moved+ D+", line(plus.mean(axis=0)))
        for row, before, after in zip(test, raw, plus):
            key = row.ra, row.rb
            kind, margin = classes[key]
            says[pair, kind, row.x].append((row.y, *after))
            details[key] = (kind, row.x, row.y)
            if detail:
                print("case", name, cutoff_mode, shift, pair, row.a, row.ra, row.b, row.rb,
                      row.x, row.y, kind, f"{margin:.3f}", search[key], line(before), line(after),
                      file=detail)
    for (pair, kind, flag), group in sorted(says.items()):
        print("class", pair, kind, "cue", flag, f"{sum(row[0] for row in group)}/{len(group)}",
              "C+ F+ G+", line(np.mean(group, axis=0)[1:4]))
    means = np.array([est.mean(axis=0) for est in estimates])
    aggregate = means.mean(axis=0)
    total = np.concatenate(estimates).mean(axis=0)
    removals = [(means.sum(axis=0) - group) / 3 for group in means]
    boot = [means[list(draw)][:, [7, 9]].mean(axis=0) for draw in product(range(4), repeat=4)]
    lower, upper = np.quantile(boot, [0.025, .975], axis=0)
    print("equal pairs C F G moved D", line(aggregate[:5]))
    print("equal pairs C+ F+ G+ moved+ D+", line(aggregate[5:]))
    print("minute-weighted C+ F+ G+ moved+ D+", line(total[5:]))
    print("descriptive 95% G+, D+", line(lower), line(upper))
    for pair, without in zip(samples, removals):
        print("omit", pair, "G+ D+", line(without[[7, 9]]))
    more_than_one = aggregate[7] >= .01 * aggregate[5] - EPS
    robust_259 = removals[3][7] > EPS
    beats_timing = (means[:, 9] > EPS).sum() >= 3 and all(a[9] > EPS for a in removals)
    if main:
        assert np.allclose(aggregate[[0, 1, 2, 3]],
                           [.3798494882, .3746918595, .005157629, .001925182], atol=1e-8, rtol=0)
    print("gates percent", int(more_than_one), "omit259", int(robust_259),
          "rotations", int(beats_timing), "unsupported", unsupported)
    print("verdict", "UNRESOLVED" if unsupported else
          "RETAINS" if more_than_one and robust_259 and beats_timing else "FAILS")
    return details


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archive", type=Path)
    cli.add_argument("--details", type=Path)
    parsed = cli.parse_args()
    with TemporaryDirectory() as workspace:
        p = parent(workspace)
        original, repaired, excluded = p["read"](parsed.archive)
        rc, buzz = sounds(repaired.keys())
        detail = parsed.details.open("w", encoding="utf-8") if parsed.details else None
        try:
            nominal = panel("repaired", p, repaired, rc, buzz, detail)
            for name, tags, shift, edge in [
                ("original", original, 0, "s"), ("excluded", excluded, 0, "s"),
                ("repaired", repaired, 0, "t"),
                *(("repaired", repaired, d, "s") for d in (-15, -1, 1, 15)),
            ]:
                other = panel(name, p, tags, rc, buzz, detail, shift, edge)
                overlap = nominal.keys() & other.keys()
                print("churn", name, edge, shift, "lost/gained/cue/chronology",
                      len(nominal.keys() - overlap), len(other.keys() - overlap),
                      sum(nominal[k][1] != other[k][1] for k in overlap),
                      sum(nominal[k][0] != other[k][0] for k in overlap))
        finally:
            if detail:
                detail.close()


if __name__ == "__main__":
    main()
