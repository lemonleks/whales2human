"""Frozen S2648R paired ascent comparison. Run from the worktree."""

import argparse
import csv
import gzip
import hashlib
import io
import json
import math
import random
import subprocess
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
MINUTE = 60_000
HORIZON = 120_000
GROUPS = {
    "2005-07-18": (("sw05_199a", "sw05_199b"),
                   ("sw05_199b", "sw05_199c"), ("sw05_199c", "sw05_199a")),
    "2017-07-01": (("sw17_182a", "sw17_182b"), ("sw17_182b", "sw17_182a")),
    "2017-07-05": (("sw17_186a", "sw17_186b"), ("sw17_186b", "sw17_186a")),
    "2019-09-01": (("sw19_244a", "sw19_245a"), ("sw19_245a", "sw19_244a")),
    "2019-09-12": (("sw19_255b", "sw19_255c"), ("sw19_255c", "sw19_255b")),
    "2019-09-16": (("sw19_259a", "sw19_259b"), ("sw19_259b", "sw19_259a")),
}
TAGS = {tag for pairs in GROUPS.values() for pair in pairs for tag in pair}
MINUTES = (
    "experiments/tagged-course/norway/headings.csv.gz",
    "40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b",
)
MARKS = (
    "experiments/dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz",
    "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d",
)
# Raw coordinates of the six signed steps and the B search age.
SQUARES = (1, 2, 3, 6, 7, 8, 25)


def records(spec):
    path, digest = spec
    local = Path(path)
    data = local.read_bytes() if local.is_file() else subprocess.check_output(
        ["git", "show", f"{BASE}:{path}"]
    )
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Digest mismatch: {path}")
    return enumerate(csv.DictReader(io.StringIO(gzip.decompress(data).decode("utf-8"))), 1)


@dataclass(frozen=True)
class Minute:
    depth: float
    baseline: bool
    sonar: bool
    row: int


@dataclass(frozen=True)
class Mark:
    start: int
    end: int
    rows: tuple


class Track:
    def __init__(self, minutes, marks):
        self.minutes = minutes
        self.times = sorted(minutes)
        self.sonar = [time for time in self.times if minutes[time].sonar]
        self.marks = marks
        self.starts = {label: [run.start for run in runs] for label, runs in marks.items()}

    def overlapping(self, lo, hi):
        index = bisect_right(self.times, lo) - 1
        end = bisect_left(self.times, hi)
        keys = self.times[max(index, 0):end]
        if (not keys or keys[0] > lo or keys[-1] + MINUTE < hi
                or any(b - a != MINUTE for a, b in zip(keys, keys[1:]))):
            return None
        return [self.minutes[key] for key in keys]

    def history(self, end, deep):
        keys = [end - i * MINUTE for i in (4, 3, 2, 1)]
        rows = [self.minutes.get(key) for key in keys]
        if any(r is None or not r.baseline or r.sonar or not math.isfinite(r.depth)
               or (deep and r.depth < 100) for r in rows):
            return None
        return [r.depth for r in rows], [r.row for r in rows]

    def marked(self, label, lo, hi):
        times = self.starts[label]
        i = max(0, bisect_right(times, lo) - 1)
        j = bisect_left(times, hi)
        return [m for m in self.marks[label][i:j] if m.end >= lo]


def load():
    counts = Counter()
    minutes = defaultdict(dict)
    marks = defaultdict(lambda: defaultdict(list))
    for number, row in records(MINUTES):
        tag = row["tag"]
        if tag not in TAGS:
            continue
        time = round(datetime.fromisoformat(row["start_utc"] + "+00:00").timestamp() * 1000)
        if time in minutes[tag] or row["sonar"] not in ("yes", "no"):
            raise ValueError(f"Ambiguous minute: {tag}, row {number}")
        minutes[tag][time] = Minute(float(row["least_depth_m"] or "nan"),
                                    row["session"] == "Baseline", row["sonar"] == "yes", number)
    for number, row in records(MARKS):
        tag = row["ind"]
        if tag not in TAGS:
            continue
        label = row["label"]
        try:
            start, duration = (round(float(row[key]) * 1000) for key in ("GMTtime", "duration"))
        except (ValueError, OverflowError):
            counts["nonfinite_mark"] += 1
            continue
        if duration <= 0:
            counts["nonpositive_mark"] += 1
            continue
        marks[tag][label].append(Mark(start, start + duration, (number,)))
    tracks = {}
    for tag in sorted(TAGS):
        labels = {}
        for label in ("RC", "BUZZ"):
            merged = []
            for mark in sorted(marks[tag][label], key=lambda m: (m.start, m.end, m.rows)):
                if merged and mark.start <= merged[-1].end:
                    prior = merged.pop()
                    merged.append(Mark(prior.start, max(prior.end, mark.end), prior.rows + mark.rows))
                    counts["merge_mark"] += 1
                else:
                    merged.append(mark)
            labels[label] = merged
        tracks[tag] = Track(minutes[tag], labels)
    return tracks, dict(counts)


def steps(depths):
    return [new - old for old, new in zip(depths, depths[1:])]


def onset(depths):
    prior, first, last = steps(depths)
    return int(prior > -30 and first <= -30 and last <= -30)


def acoustic(track, cutoff):
    lo = cutoff - 480_000
    buzzes = track.marked("BUZZ", lo, cutoff)
    recent = [m.start for m in buzzes if m.start >= lo]
    reset = max([lo] + [min(cutoff, m.end) for m in buzzes])
    trains = track.marked("RC", lo, cutoff)

    def occupancy(start):
        return sum(max(0, min(cutoff, m.end) - max(start, m.start)) for m in trains) / 1000

    return [sum(start >= cutoff - 120_000 for start in recent), len(recent), int(bool(recent)),
            (cutoff - max([lo] + recent)) / 1000, occupancy(lo), occupancy(reset)]


def history_features(source, target, a_history, b_history, a_end, t, shift, rc):
    a_steps, b_steps = steps(a_history), steps(b_history)
    offset = a_history[-1] - b_history[-1]
    utc_angle = math.tau * (a_end % 86_400_000) / 86_400_000
    return [
        a_history[-1], *a_steps, sum(map(abs, a_steps)) / 3,
        b_history[-1], *b_steps, sum(map(abs, b_steps)) / 3,
        offset, abs(offset), (t - a_end - shift) / 1000,
        *acoustic(source, a_end), *acoustic(target, t),
        (t - rc.start) / 1000, math.sin(utc_angle), math.cos(utc_angle),
        int(max(a_steps[-2:]) <= -30),
    ]


def label(target, t, rc):
    future = bisect_left(target.starts["BUZZ"], t)
    if rc.end >= t + HORIZON:
        return "continues", None
    if future < len(target.marks["BUZZ"]):
        buzz = target.marks["BUZZ"][future]
        if buzz.start < t + HORIZON:
            if abs(buzz.start - rc.end) <= 1000:
                return "pursuit", buzz
            return "other_buzz", buzz
    return "other_end", None


def cases(tracks, shift=0):
    eligible, rejected = [], []
    for date, pairs in GROUPS.items():
        for a, b in pairs:
            source, target = tracks[a], tracks[b]
            for t in target.times:
                key = [date, a, b, t]
                a_ix = bisect_right(source.times, t - shift - 20_000 - MINUTE) - 1
                if a_ix < 0:
                    rejected.append([*key, "no_completed_A"])
                    continue
                a_end = source.times[a_ix] + MINUTE
                if t - a_end - shift >= 80_000:
                    rejected.append([*key, "stale_A"])
                    continue
                a_hist, b_hist = source.history(a_end, True), target.history(t, True)
                if a_hist is None or b_hist is None:
                    rejected.append([*key, "past_depth_or_session"])
                    continue
                rci = bisect_left(target.starts["RC"], t) - 1
                rc = None if rci < 0 else target.marks["RC"][rci]
                if rc is None or rc.start + 15_000 > t or rc.end < t:
                    rejected.append([*key, "not_in_search"])
                    continue
                if any(run.end > rc.start for run in target.marked("BUZZ", rc.start, t)):
                    rejected.append([*key, "prior_B_buzz_during_search"])
                    continue
                ok = True
                for track, cutoff in ((source, t - shift), (target, t)):
                    long = track.overlapping(cutoff - 1_200_000, cutoff)
                    local = track.overlapping(cutoff - 620_000, cutoff + HORIZON)
                    if long is None or local is None:
                        reason = "minute_coverage"
                        ok = False
                        break
                    if any(row.sonar for row in long) or any(not row.baseline or row.sonar for row in local):
                        reason = "session_or_sonar"
                        ok = False
                        break
                if not ok:
                    rejected.append([*key, reason])
                    continue
                outcome, buzz = label(target, t, rc)
                a_depth, a_rows = a_hist
                b_depth, b_rows = b_hist
                stale = source.history(a_end - HORIZON, False)
                future = source.history(a_end + HORIZON, False)
                strict = (not source.sonar or t - shift + HORIZON <= source.sonar[0]) and (
                    not target.sonar or t + HORIZON <= target.sonar[0])
                eligible.append({
                    "key": key, "a_end": a_end + shift, "a_minute_rows": a_rows,
                    "b_minute_rows": b_rows, "a_depths": a_depth, "b_depths": b_depth,
                    "rc_start": rc.start, "rc_end": rc.end, "rc_rows": rc.rows,
                    "buzz_rows": None if buzz is None else buzz.rows,
                    "buzz_start": None if buzz is None else buzz.start,
                    "category": outcome, "y": int(outcome == "pursuit"), "cue": onset(a_depth),
                    "stale": None if stale is None else onset(stale[0]),
                    "future": None if future is None else onset(future[0]),
                    "strict": strict, "even": ((t - target.times[0]) // MINUTE) % 2 == 0,
                    "x": history_features(source, target, a_depth, b_depth, a_end, t, shift, rc),
                })
    return eligible, rejected


def weights(rows):
    keys = [(r["key"][0], *r["key"][1:3]) for r in rows]
    counts = Counter(keys)
    directions = Counter(key[0] for key in counts)
    return np.array([1 / (len(directions) * directions[key[0]] * counts[key]) for key in keys])


def fit(train, test, cue=None):
    tx, vx = (np.array([r["x"] for r in rows], dtype=float) for rows in (train, test))
    w = weights(train)
    y = np.array([r["y"] for r in train])
    if len(set(y)) != 2:
        return None

    def transform(x, z):
        center = w @ x
        sd = np.sqrt(w @ ((x - center) ** 2))
        constant = np.ptp(x, axis=0) == 0
        sd[constant] = 1
        xx, zz = (x - center) / sd, (z - center) / sd
        xx[:, constant], zz[:, constant] = 0, 0
        return xx, zz

    tx, vx = transform(tx, vx)
    sq, vq = transform(tx[:, SQUARES] ** 2, vx[:, SQUARES] ** 2)
    tx, vx = np.c_[np.ones(len(tx)), tx, sq], np.c_[np.ones(len(vx)), vx, vq]
    if cue:
        cc, cq = transform(*[np.array([[r[cue]] for r in rows], dtype=float)
                             for rows in (train, test)])
        tx, vx = np.c_[tx, cc], np.c_[vx, cq]

    def loss(beta):
        eta = tx @ beta
        penalty = np.r_[0, beta[1:]]
        return (w @ (np.logaddexp(0, eta) - eta * y) + .05 * (penalty @ penalty),
                tx.T @ (w * (expit(eta) - y)) + .1 * penalty)

    model = minimize(loss, np.zeros(tx.shape[1]), jac=True, method="BFGS",
                     options={"gtol": 1e-9, "maxiter": 1000})
    gradient = float(max(abs(model.jac)))
    if not math.isfinite(gradient) or gradient > 1e-7:
        return None
    return np.clip(expit(vx @ model.x), .01, .99), float(model.x[-1]) if cue else None, gradient


def fold_score(rows, model_names):
    result, bad = [], []
    groups = sorted({row["key"][0] for row in rows})
    for group in groups:
        tr = [row for row in rows if row["key"][0] != group]
        te = [row for row in rows if row["key"][0] == group]
        fits = [fit(tr, te, model) for model in model_names] if tr else []
        if not fits or any(model is None for model in fits):
            bad.append(group)
            continue
        w = weights(te)
        for i, (row, weight) in enumerate(zip(te, w)):
            result.append({"key": row["key"], "y": row["y"], "w": float(weight),
                           "p": [float(f[0][i]) for f in fits], "slopes": [f[1] for f in fits],
                           "gradients": [f[2] for f in fits]})
    return result, bad


def losses(rows):
    groups = sorted({r["key"][0] for r in rows})
    output = {}
    for group in groups:
        subset = [r for r in rows if r["key"][0] == group]
        y = np.array([r["y"] for r in subset])[:, None]
        p = np.array([r["p"] for r in subset])
        w = np.array([r["w"] for r in subset])
        output[group] = {
            "log": (-w @ (y * np.log(p) + (1 - y) * np.log1p(-p))).tolist(),
            "brier": (w @ ((y - p) ** 2)).tolist(), "slopes": subset[0]["slopes"],
        }
    if not groups:
        return {"groups": {}, "log": None, "brier": None, "gains": None}
    log = np.mean([v["log"] for v in output.values()], axis=0)
    return {"groups": output, "log": log.tolist(), "gains": (log[0] - log[1:]).tolist(),
            "brier": np.mean([v["brier"] for v in output.values()], axis=0).tolist()}


def interval(by_date):
    if not by_date:
        return None
    array = np.array([by_date[date]["log"] for date in sorted(by_date)])
    array = np.c_[array, array[:, 0] - array[:, 1]]
    rng = random.Random(20261231)
    n = len(array)
    means = [np.mean(array[[rng.randrange(n) for _ in range(n)]], axis=0)
             for _ in range(10_000)]
    return np.sort(means, axis=0)[[249, 9749]].T.tolist()


def support(cases_):
    return {
        day: {"n": len(sub), "cue": sum(r["cue"] for r in sub),
              "y": sum(r["y"] for r in sub),
              "cue_y": sum(r["cue"] * r["y"] for r in sub),
              "a_times": [len({(r["key"][1], r["a_end"]) for r in sub if r["cue"] == bit})
                          for bit in (0, 1)],
              "b_rc": len({(r["key"][2], r["rc_start"]) for r in sub}),
              "categories": dict(Counter(f'{r["cue"]}:{r["category"]}' for r in sub)),
              "directions": len({tuple(r["key"][1:3]) for r in sub}),
              "wearers": len({tag for r in sub for tag in r["key"][1:3]})}
        for day in GROUPS for sub in [[r for r in cases_ if r["key"][0] == day]]
    }


def run(tracks, parsed):
    primary, exclusions = cases(tracks)
    preds, bad = fold_score(primary, [None, "cue"])
    stats = losses(preds)
    stats["bootstrap"] = interval(stats["groups"])
    stats["unsupported_folds"] = bad
    stats["support"] = support(primary)
    stats["omit"] = {
        day: losses([r for r in preds if r["key"][0] != day])["gains"]
        for day in stats["groups"]
    }
    score_days = set(stats["groups"])
    scoring_rows = [r for r in primary if r["key"][0] in score_days]
    distinct = lambda y: len({(r["key"][2], r["rc_start"]) for r in scoring_rows
                              if r["cue"] and r["y"] == y})
    stats["onset_rc"] = [distinct(0), distinct(1)]
    top = min(GROUPS, key=lambda d: (-stats["support"][d]["n"], d))
    stats["largest"] = top
    variants = {}
    all_rows = {}
    for name in ("omit_largest", "omit_255", "strict", "disjoint", "clock_minus", "clock_plus",
                 "stale", "future"):
        variant_rejected = []
        names = [None, "cue"]
        if name in ("clock_minus", "clock_plus"):
            rows, variant_rejected = cases(tracks, -15_000 if name == "clock_minus" else 15_000)
        elif name in ("stale", "future"):
            rows = [r for r in primary if r[name] is not None]
            names.append(name)
        else:
            rows = [r for r in primary if {
                "omit_largest": r["key"][0] != top, "omit_255": r["key"][0] != "2019-09-12",
                "strict": r["strict"], "disjoint": r["even"]
            }[name]]
        predictions, unsupported = fold_score(rows, names)
        summary = losses(predictions)
        summary["unsupported_folds"] = unsupported
        summary["n"] = len(rows)
        summary["scored"] = len(predictions)
        summary["distinct_onset_times"] = len({(r["key"][1], r["a_end"]) for r in rows if r["cue"]})
        if name in ("clock_minus", "clock_plus"):
            original = {tuple(r["key"]): r for r in primary}
            shifted = {tuple(r["key"]): r for r in rows}
            common = original.keys() & shifted.keys()
            summary["case_changes"] = [len(original.keys() - common), len(shifted.keys() - common),
                                       sum(original[k]["cue"] != shifted[k]["cue"] for k in common)]
        if name in ("stale", "future"):
            summary["control_support"] = sum(
                all({r[cue] for r in rows if r["key"][0] == date} == {0, 1}
                    for cue in ("cue", name)) for date in summary["groups"]
            )
        variants[name] = summary
        all_rows[name] = {"eligible": rows, "rejected": variant_rejected, "predictions": predictions}
    floor = (len(score_days) >= 4 and
             sum(min(stats["support"][d]["a_times"]) >= 3 for d in score_days) >= 3
             and min(stats["onset_rc"]) >= 5)
    sensitivity = ("omit_largest", "omit_255", "clock_minus", "clock_plus")
    if not floor:
        verdict = "UNDER-SUPPORTED"
    elif not (stats["gains"][0] >= .005 and stats["bootstrap"][2][0] > 0
              and 2 * sum(v["slopes"][1] < 0 for v in stats["groups"].values()) > len(score_days)
              and all(v is not None and v[0] > 0 for v in stats["omit"].values())
              and all(variants[v]["gains"] is not None and variants[v]["gains"][0] > 0
                      for v in sensitivity)):
        verdict = "NOT SUPPORTED"
    elif not all(variants[v]["control_support"] >= 3 and
                 variants[v]["gains"][0] > max(0, variants[v]["gains"][1])
                 for v in ("stale", "future")):
        verdict = ("CONTROL UNDER-SUPPORTED"
                   if any(variants[v]["control_support"] < 3 for v in ("stale", "future"))
                   else "NOT SUPPORTED")
    else:
        verdict = "EXPLORATORY GAIN"
    stats["verdict"] = verdict
    stats["exclusions"] = dict(Counter(row[-1] for row in exclusions))
    stats["parsing"] = parsed
    stats["variants"] = variants
    return {"summary": stats, "primary": {"eligible": primary, "rejected": exclusions,
                                           "predictions": preds}, "variants": all_rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, required=True)
    args = parser.parse_args()
    data = run(*load())
    args.cases.write_text(json.dumps(data, allow_nan=False, separators=(",", ":")) + "\n", encoding="utf-8")
    summary = data["summary"]
    cases_ = data["primary"]["eligible"]
    print(f'primary cases={len(cases_)} cue={sum(r["cue"] for r in cases_)} '
          f'pursuit={sum(r["y"] for r in cases_)} dates={len(summary["groups"])}')
    if summary["log"] is not None:
        print("log rival={:.9f} ascent={:.9f} gain={:+.9f}".format(*summary["log"], summary["gains"][0]))
        print("gain interval [{:+.9f}, {:+.9f}]".format(*summary["bootstrap"][2]))
    for d, values in summary["support"].items():
        print(d, json.dumps(values, sort_keys=True))
    for name, values in summary["variants"].items():
        print(name, values["n"], values["scored"], values["gains"])
    print("distinct B RC on onset rows (nontransition, pursuit):", *summary["onset_rc"])
    print("VERDICT:", summary["verdict"])


if __name__ == "__main__":
    main()
