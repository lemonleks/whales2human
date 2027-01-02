"""T-338 sensitivity to S01/S19A coda segmentation on shared dates."""
import argparse
import csv
import hashlib
import math
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from itertools import combinations, pairwise
from pathlib import Path

NS = 10**9
MS = NS // 1000
S01_SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
S19_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
HIST_SHA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
TAGS = {"106a": 30655, "114b": 23390, "119b": 31620,
        "061b": 26830, "078a": 35600, "085a": 34260, "090b": 32485}
DAYS = {x[:3] for x in TAGS}


@dataclass(frozen=True)
class Call:
    row: int
    tag: str
    rec: str
    focal: bool
    times: tuple[int, ...]
    blocked: bool = False

    @property
    def gaps(self):
        return tuple(y-x for x, y in pairwise(self.times))


@dataclass(frozen=True)
class Trial:
    day: str
    rec: str
    p: Call
    a: Call
    b: Call


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def nsec(value):
    return round(float(value) * NS)


def read_calls(path, source):
    calls = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for rownum, r in enumerate(csv.DictReader(stream), 2):
            if source == "s01":
                rec = r["REC"]
                tag = rec[2:6]
                n = int(r["nClicks"])
                onset = r["TsTo"]
                focal = r["Whale"] == "1"
            else:
                tag = r["Tag"][2:]
                rec = r["REC"]
                n = int(float(r["nClicks"]))
                onset = r["TsTo"]
                focal = float(r["Focal"] or 0) == 1
            if tag[:3] not in DAYS:
                continue
            times = [nsec(onset)]
            for i in range(1, n):
                value = r.get(f"ICI{i}", "")
                if not value:
                    break
                gap = nsec(value)
                if gap <= 0:
                    break
                times.append(times[-1] + gap)
            calls.append(Call(rownum, tag, rec, focal, tuple(times)))
    return calls


def historical_center(path):
    days = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for r in csv.DictReader(stream):
            if int(r["Date"][-4:]) not in range(2005, 2013) or r["nClicks"] != "5":
                continue
            gaps = tuple(nsec(r[f"ICI{i}"]) for i in range(1, 5))
            if form(gaps) != "split":
                continue
            days[r["Date"]].append(shape(gaps))
    if not days:
        raise ValueError("no historical S01 split fives")
    return tuple(sum(sum(v[i] for v in vals) / len(vals) for vals in days.values()) /
                 len(days) for i in range(3)), len(days)


def is_split(g):
    return len(g) >= 4 and min(g[:2]) > max(g[2:4]) and 5*sum(g[:2]) >= 7*sum(g[2:4])


def is_regular(g):
    return (len(g) >= 4 and 360*MS <= sum(g[:4]) <= 600*MS and
            2*max(g[:4]) <= 3*min(g[:4]))


def form(g):
    if len(g) < 4 or min(g[:4]) < 15*MS or sum(g[:4]) > 2*NS:
        return "invalid"
    if is_split(g):
        return "split"
    if is_regular(g):
        return "regular"
    return "other"


def shape(g):
    total = sum(g[:4])
    if len(g) < 4 or total <= 0:
        raise ValueError("shape requires four positive gaps")
    return tuple(100 * sum(g[:i]) / total for i in (1, 2, 3))


def close(a, b, tol):
    return len(a) == len(b) and all(abs(x-y) <= tol for x, y in zip(a, b))


def filter_credits(s01, s19):
    """Mirror T-338's unique S19A prefix check for S01 calls."""
    s19_by_tag = defaultdict(list)
    for c in s19:
        s19_by_tag[c.tag].append(c)
    checked = []
    for c in s01:
        matches = [p for p in s19_by_tag[c.tag]
                   if p.focal == c.focal and abs(p.times[0]-c.times[0]) <= MS
                   and close(c.gaps[:4], p.gaps[:4], MS)]
        checked.append(Call(c.row, c.tag, c.rec, c.focal, c.times,
                            c.blocked or len(matches) != 1))
    return checked


def block_duplicate_credits(calls):
    blocked = set()
    by_day_len = defaultdict(list)
    for c in calls:
        if c.focal and len(c.times) >= 5:
            by_day_len[(c.tag[:3], len(c.times))].append(c)
    for pool in by_day_len.values():
        for a, b in combinations(pool, 2):
            if a.tag != b.tag and close(a.gaps, b.gaps, 2*MS):
                blocked.update((a.row, b.row))
    return [Call(c.row, c.tag, c.rec, c.focal, c.times,
                 c.blocked or c.row in blocked) for c in calls]


def screen(p, a, b, marks):
    now = b.times[0]
    if p is None or now-p.times[0] > 16*NS or p.times[-1] >= now:
        return "no prior"
    if a is None or now-a.times[0] > 8*NS:
        return "no cue"
    if len(a.times) < 5 or not p.times[0] < a.times[4] <= now-100*MS:
        return "timing"
    if form(a.gaps) == form(p.gaps) == "split":
        kind = "split"
    elif is_regular(a.gaps) and is_regular(p.gaps):
        kind = "regular"
    else:
        return "other histories"
    if form(b.gaps) == "invalid":
        return kind + " no target"
    if b.tag in TAGS and b.times[4] >= (TAGS[b.tag]-30)*NS:
        return kind + " release"
    if any(c.blocked for c in (p, a, b)):
        return kind + " credit"
    for c in (p, a, b):
        if any(abs(t-u) <= 2*MS and row != c.row
               for t in c.times[:5] for u, row in marks):
            return kind + " clash"
    if close(a.gaps[:4], p.gaps[:4], 2*MS) or close(a.gaps[:4], b.gaps[:4], 2*MS):
        return kind + " copy risk"
    return kind


def select(calls):
    data = defaultdict(list)
    for c in calls:
        if c.tag not in TAGS:
            continue
        data[(c.tag[:3], c.rec)].append(c)
    counts, trials = Counter(), []
    for (day, rec), rows in sorted(data.items()):
        rows.sort(key=lambda c: (c.times[0], c.row))
        marks = [(t, c.row) for c in rows for t in c.times]
        p = a = None
        for b in rows:
            if not b.focal:
                a = b
                continue
            status = screen(p, a, b, marks)
            counts[(day, status)] += 1
            if status == "split":
                trials.append(Trial(day, rec, p, a, b))
            p = b
    # T-338's greedy disjoint triples, ordered by recording then B onset.
    kept, used = [], set()
    for t in trials:
        keys = {(t.rec, c.row) for c in (t.p, t.a, t.b)}
        if keys.isdisjoint(used):
            kept.append(t)
            used.update(keys)
    return trials, kept, counts


def errors(trials, center):
    by_day = defaultdict(list)
    case_rows = []
    for t in trials:
        p, a, b = map(lambda c: shape(c.gaps), (t.p, t.a, t.b))
        local = tuple((x+y)/2 for x, y in zip(p, center))
        copy = tuple((x+y)/2 for x, y in zip(p, a))
        costs = [sum((x-y)**2 for x, y in zip(pred, b))/3
                 for pred in (p, local, copy)]
        by_day[t.day].append(costs)
        case_rows.append((t, costs))
    if not by_day:
        return [math.nan]*3, {}, case_rows
    scores = {d: tuple(sum(row[i] for row in rows)/len(rows) for i in range(3))
              for d, rows in by_day.items()}
    mean = tuple(sum(row[i] for row in scores.values())/len(scores) for i in range(3))
    return mean, scores, case_rows


def event_map(left, right):
    """Map each native row's first-five marks to the other table's call rows."""
    index = defaultdict(list)
    by_key = {}
    for c in right:
        by_key[(c.tag, c.rec, c.focal, c.row)] = c
        for mark in c.times:
            index[(c.tag, c.rec, c.focal)].append((mark, c.row))
    maps, status = {}, Counter()
    for c in left:
        if len(c.times) < 5:
            continue
        owner_rows, owner_times, bad = [], [], False
        for mark in c.times[:5]:
            found = [(u, row) for u, row in index[(c.tag, c.rec, c.focal)]
                     if abs(mark-u) <= MS]
            if len(found) != 1:
                bad = True
                break
            owner_rows.append(found[0][1])
            owner_times.append(found[0][0])
        if bad or len(owner_rows) != 5 or any(x >= y for x, y in pairwise(owner_times)):
            status["ambiguous_or_missing"] += 1
            continue
        status["mapped"] += 1
        if len(set(owner_rows)) == 1:
            other = by_key[(c.tag, c.rec, c.focal, owner_rows[0])]
            if abs(other.times[0]-owner_times[0]) <= MS:
                status["stable_one_row"] += 1
                maps[(c.tag, c.rec, c.focal, c.row)] = owner_rows[0]
            else:
                status["fused_start"] += 1
                maps[(c.tag, c.rec, c.focal, c.row)] = ("fused", owner_rows[0])
        else:
            status["split_across_rows"] += 1
            maps[(c.tag, c.rec, c.focal, c.row)] = ("split", *owner_rows)
    return maps, status


def trial_key(t, mapping, source_is_s01):
    mapped = []
    for c in (t.p, t.a, t.b):
        key = (c.tag, c.rec, c.focal, c.row)
        if source_is_s01:
            if key not in mapping or isinstance(mapping[key], tuple):
                return None
            mapped.append(c.row)
        else:
            if key not in mapping or isinstance(mapping[key], tuple):
                return None
            mapped.append(mapping[key])
    return (t.day, t.rec, tuple(mapped))


def matched_trials(left_trials, right_trials, lmap, rmap):
    right_index = {}
    for t in right_trials:
        key = trial_key(t, rmap, False)
        if key is not None:
            right_index.setdefault(key, []).append(t)
    pairs = []
    unmatched_boundary = unmatched_other = ambiguous = 0
    for t in left_trials:
        key = trial_key(t, lmap, True)
        if key is None:
            if any((c.tag, c.rec, c.focal, c.row) in lmap and
                   isinstance(lmap[(c.tag, c.rec, c.focal, c.row)], tuple)
                   for c in (t.p, t.a, t.b)):
                unmatched_boundary += 1
            else:
                ambiguous += 1
            continue
        found = right_index.get(key, [])
        if len(found) == 1:
            pairs.append((t, found[0]))
        elif len(found) > 1:
            ambiguous += 1
        else:
            unmatched_other += 1
    return pairs, Counter(paired=len(pairs), boundary_unpaired=unmatched_boundary,
                          other_unpaired=unmatched_other, ambiguous=ambiguous)


def start_candidates(left, right):
    by_role = defaultdict(list)
    for call in right:
        if len(call.times) >= 5:
            by_role[call.tag, call.focal].append(call)
    candidates = {}
    for call in left:
        if len(call.times) < 5:
            continue
        matches = [other.row for other in by_role[call.tag, call.focal]
                   if abs(call.times[0]-other.times[0]) <= MS
                   and close(call.gaps[:4], other.gaps[:4], MS)]
        if len(matches) == 1:
            candidates[call.row] = matches[0]
    return candidates


def trial_rows(trial):
    return tuple(call.row for call in (trial.p, trial.a, trial.b))


def start_pairs(trials01, trials19, mutual):
    index = defaultdict(list)
    for trial in trials19:
        index[trial_rows(trial)].append(trial)
    result = []
    for trial in trials01:
        candidates = index.get(tuple(mutual.get(row) for row in trial_rows(trial)), [])
        if len(candidates) == 1:
            result.append((trial, candidates[0]))
    return result


def review_counts(s01, s19, s19_raw, trials01, trials19, mapping, center, details):
    # Reproduce the reviewer's pairing on the originally selected S19A cohort.
    # Only this historical replay restores the old truncation before selection.
    legacy_input = [replace(call, times=call.times[:5]) for call in s19_raw]
    _, legacy_trials, _ = select(block_duplicate_credits(legacy_input))
    forward = start_candidates(s01, s19)
    backward = start_candidates(s19, s01)
    mutual = {row: other for row, other in forward.items() if backward.get(other) == row}
    fused = {(tag, rec, row): owner[1] for (tag, rec, _, row), owner in mapping.items()
             if isinstance(owner, tuple) and owner[0] == "fused"}
    scored01 = {row for trial in trials01 for row in trial_rows(trial)}
    scored19 = {row for trial in trials19 for row in trial_rows(trial)}
    windows = {row for _, _, row in fused}
    owners = set(fused.values())
    print("fused-S01-rows/S19A-owners-scored", len(windows & scored01), len(owners & scored19))
    native_rows = {trial_rows(trial) for trial in trials19}
    legacy_rows = {trial_rows(trial) for trial in legacy_trials}
    for rows in sorted(legacy_rows - native_rows):
        print("S19A-triad-removed-with-full-marks", *rows)
    for rows in sorted(native_rows - legacy_rows):
        print("S19A-triad-added-with-full-marks", *rows)
    for label, sample in (("historical-prefix", legacy_trials), ("full-marks", trials19)):
        pairs = start_pairs(trials01, sample, mutual)
        print("onset-gap-pairing", label, "S01 S19A paired", len(trials01), len(sample), len(pairs))
        for side, items in (("S01", [a for a, _ in pairs]), ("S19A", [b for _, b in pairs])):
            report(f"onset-gap-{label}-{side}", items, center)
        if details:
            for left, right in pairs:
                if left.rec != right.rec:
                    print("rec-label-difference", label, left.rec, right.rec, *trial_rows(left), *trial_rows(right))
    if details:
        for (tag, rec, row), other in sorted(fused.items()):
            print("S01-fused-window", tag, rec, row, other)


def report(label, trials, center):
    mean, days, _ = errors(trials, center)
    wins_copy_repeat = sum(c[0] > c[2] for _, c in errors(trials, center)[2])
    wins_copy_local = sum(c[1] > c[2] for _, c in errors(trials, center)[2])
    print(label, "n", len(trials), "days", len(days),
          "repeat local copy", " ".join(f"{x:.6f}" for x in mean),
          "copy-wins-v-repeat", wins_copy_repeat,
          "copy-wins-v-local", wins_copy_local)
    for day, values in sorted(days.items()):
        print("date", label, day, "n", sum(t.day == day for t in trials),
              "repeat local copy", " ".join(f"{x:.6f}" for x in values))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    s01_path = args.root / "S01" / "sperm-whale-dialogues.csv"
    hist_path = args.root / "S01" / "DominicaCodas.csv"
    s19_path = args.root / "dswp-2014-2016-retagged-maor-2025.csv"
    for path, expected in ((s01_path, S01_SHA), (hist_path, HIST_SHA), (s19_path, S19_SHA)):
        got = sha(path)
        if got != expected:
            raise SystemExit(f"wrong input SHA for {path.name}: {got}")
    center, hist_days = historical_center(hist_path)
    print("historical-center", hist_days, "dates", " ".join(f"{x:.6f}" for x in center))
    s01_all, s19_all = read_calls(s01_path, "s01"), read_calls(s19_path, "s19")
    s19_raw = s19_all
    s01_all = block_duplicate_credits(filter_credits(s01_all, s19_all))
    s19_all = block_duplicate_credits(s19_all)
    s01 = [c for c in s01_all if c.tag in TAGS]
    s19 = [c for c in s19_all if c.tag in TAGS]
    all01, trials01, screen01 = select(s01)
    all19, trials19, screen19 = select(s19)
    print("raw-split-opportunities", len(all01), len(all19))
    print("screen-categories-s01", dict(screen01))
    print("screen-categories-s19a", dict(screen19))
    report("S01", trials01, center)
    report("S19A", trials19, center)
    map01, mapstat01 = event_map(s01, s19)
    map19, mapstat19 = event_map(s19, s01)
    pairs, paircounts = matched_trials(trials01, trials19, map01, map19)
    reverse_pairs, reverse_counts = matched_trials(trials19, trials01, map19, map01)
    print("event-map-S01-to-S19A", dict(mapstat01))
    print("event-map-S19A-to-S01", dict(mapstat19))
    print("trial-pairing-S01-to-S19A", dict(paircounts))
    print("trial-pairing-S19A-to-S01", dict(reverse_counts))
    if len(pairs) != len(reverse_pairs):
        raise SystemExit("directional paired trial counts disagree")
    p01, p19 = [t for t, _ in pairs], [t for _, t in pairs]
    report("paired-S01", p01, center)
    report("paired-S19A", p19, center)
    review_counts(s01, s19, s19_raw, trials01, trials19, map01, center, args.details)
    if args.details:
        for label, sample in (("all-S01", all01), ("disjoint-S01", trials01),
                              ("all-S19A", all19), ("disjoint-S19A", trials19)):
            for t in sample:
                print("trial", label, t.day, t.rec, t.p.row, t.a.row, t.b.row)
        for a, b in pairs:
            print("pair", a.day, a.rec, a.p.row, a.a.row, a.b.row,
                  b.p.row, b.a.row, b.b.row)


if __name__ == "__main__":
    main()
