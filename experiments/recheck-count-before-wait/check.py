"""Compare two ending estimates on the frozen T-4240 opportunities.

Input reconstruction and guard functions adapted from #5064 by
@ivan-magda with OpenAI Codex (experiments/unfinished-count/score.py).
"""
import argparse
import csv
import hashlib
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from math import log2
from pathlib import Path
from statistics import mean

DATES = {
    "106": ("2014-04-16", "ab", "a", 30625),
    "114": ("2014-04-24", "ab", "b", 23360),
    "119": ("2014-04-29", "ab", "a", 33440),
    "061": ("2015-03-02", "b", "b", 26800),
    "078": ("2015-03-19", "abc", "a", 35570),
    "085": ("2015-03-26", "a", "a", 34230),
    "090": ("2015-03-31", "ab", "b", 32455),
}
TAGS = {"sw" + key + letter for key, (_, letters, _, _) in DATES.items() for letter in letters}
CLASSES = range(3, 9)
REASONS = ["tag", "stop", "link", "repair", "intervals", "acoustic", "keep"]


def read(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Input changed: {path.name}")
    return csv.DictReader(data.decode("utf-8-sig").splitlines())


def clip(k):
    return min(8, max(3, k))


@dataclass(frozen=True)
class Row:
    line: int
    tag: str
    rec: str
    focal: bool
    n: int
    times: tuple

    @property
    def day(self):
        return self.tag[2:5]


def load(folder):
    names = defaultdict(set)
    suspect = set()
    for i, r in enumerate(read(folder / "sperm-whale-dialogues.csv",
            "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"), 2):
        if r["REC"].startswith("sw061b"):
            names[D(r["TsTo"])].add(r["REC"])
            if i in (52, 129):
                suspect.add(D(r["TsTo"]))
    assert len(suspect) == 2
    rows = []
    for i, r in enumerate(read(folder / "retag.csv",
            "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"), 2):
        if r["Tag"] not in TAGS:
            continue
        assert r["Focal"] in ("0.0", "1.0")
        rec, t, n = r["REC"], D(r["TsTo"]), int(D(r["nClicks"]))
        if rec == "sw061b00":
            (rec,) = names[t]
        times = [t]
        for j in range(1, min(n, 41)):
            gap = D(r[f"ICI{j}"] or "0")
            if gap <= 0:
                break
            times.append(times[-1] + gap)
        rows.append(Row(i, r["Tag"], rec, r["Focal"] == "1.0", n, tuple(times)))

    links = read(Path("tools/coda-pairs.csv"),
                 "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
    linked = {int(r[k]) for r in links if r["table"] == "S19A" for k in ("line", "other_line")}
    repairs = {int(r["line"]) for r in read(folder / "rows.csv",
               "cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494")}
    # Retrospective row flags. Never use these to select an earlier cue.
    bad = {901, 902, 903, 904}
    bad.update(r.line for r in rows if r.tag == "sw061b" and r.times[0] in suspect)
    marks = sorted((r.tag, t, r.focal, r.line) for r in rows for t in r.times)
    for j, (tag, t, focal, line) in enumerate(marks):
        k = j - 1
        while k >= 0 and marks[k][0] == tag and marks[k][1] >= t - D(".001"):
            if marks[k][2] != focal:
                bad.update([line, marks[k][3]])
            k -= 1
    flags = {}
    for r in rows:
        _, _, single, stop = DATES[r.day]
        gaps = [b - a for a, b in zip(r.times, r.times[1:])]
        flags[r.line] = [r.tag[-1] != single, r.times[-1] >= stop, r.line in linked,
                         r.line in repairs, len(r.times) != r.n or any(g < D(".015") for g in gaps),
                         r.line in bad, True].index(True)
    return rows, flags


def visible(t, past, others):
    """Only earlier marks, even if a series continues through the cutoff."""
    history = [clip(bisect_left(ts, t)) for ts in past if t - 60 <= ts[0] < t]
    left = past[-1][bisect_left(past[-1], t) - 1]
    latest = max(((ts[k-1], line, k) for line, ts in others
                  if (k := bisect_left(ts, t)) and ts[k-1] > left), default=None)
    return history, left, latest


@dataclass(frozen=True)
class Trial:
    q: Row
    previous: int
    classes: tuple
    cue: int
    k: int
    wait: D
    recent: bool
    flag: int


def trials(rows, flags, cases):
    sections = defaultdict(list)
    for r in rows:
        sections[r.tag, r.rec].append(r)
    flow = Counter()
    result = []
    for section in sections.values():
        section.sort(key=lambda r: (r.times[0], r.line))
        own = [r for r in section if r.focal]
        others = [(r.line, r.times) for r in section if not r.focal]
        flow["only A" if not own else "first B"] += 1
        if cases and own:
            print("excluded", own[0].tag, own[0].line, "first B")
        for i in range(1, len(own)):
            q, p = own[i], own[i-1]
            t = q.times[0]
            assert p.times[0] < t
            past = [r.times for r in own[:i]]
            hist, left, cue = visible(t, past, others)
            if t - left > 30:
                if cases:
                    print("excluded", q.tag, q.line, "long gap after", p.line)
                flow["long gap"] += 1
                continue
            assert hist
            # Erase later marks and put an extra mark exactly at the cutoff.
            def edit(ts):
                return tuple(s for s in ts if s < t) + (t,)
            changed = visible(t, [edit(ts) for ts in past],
                              [(line, edit(ts)) for line, ts in others])
            assert changed == (hist, left, cue)
            u, a, k = cue or (t, 0, 0)
            used = [q.line, p.line] + [r.line for r in own[:i] if r.times[0] >= t - 60]
            if a:
                used.append(a)
            flag = min(flags[line] for line in used)
            flow[REASONS[flag]] += 1
            result.append(Trial(q, p.line, tuple(hist), a, k, t-u,
                                bool(a) and t-u <= u-left, flag))
    print("Sections", len(sections), "flow", dict(flow))

    return result


def posterior(donors, k, age):
    """The count arm uses age zero; reconstructed gaps are positive."""
    counts = Counter(clip(row.n) for row in donors if row.n == k or
                     (row.n > k and row.times[k] - row.times[k - 1] >= age))
    size = sum(counts.values())
    if size == 0:
        counts[clip(k)] = 1
    return tuple(counts[c] / max(1, size) for c in CLASSES), size


@dataclass(frozen=True)
class Score:
    trial: Trial
    count: float
    age: float
    five: float
    wrong: float
    count_brier: float
    age_brier: float
    count_donors: int
    age_donors: int
    movable: bool

    @property
    def delta(self):
        return self.age - self.count


def score(trials, donors, labels, dates):
    output = []
    for day in dates:
        training = [row for row in donors if row.day in dates and row.day != day]
        if not training:
            raise ValueError(f"No training donors for {DATES[day][0]}")
        batch = [trial for trial in trials if trial.q.day == day]
        cells = defaultdict(list)
        estimates = {}
        for trial in batch:
            if trial.cue:
                cells[trial.q.tag, trial.q.rec, trial.k, trial.classes[-1], trial.recent].append(trial)
                for wait in (D(0), trial.wait):
                    key = trial.k, wait
                    if key not in estimates:
                        estimates[key] = posterior(training, *key)
        for trial in batch:
            if not trial.cue:
                output.append(Score(trial, 0, 0, 0, 0, 0, 0, 0, 0, False))
                continue
            target = clip(trial.q.n)
            base = ((trial.classes[-1] == target)
                    + (1 + trial.classes.count(target)) / (6 + len(trial.classes))) / 2
            target_index = target - CLASSES.start
            cue_class = labels[trial.cue]

            def gain(probability):
                return log2(.9 + .1 * probability / base)

            def brier(distribution):
                return sum((value - (label == cue_class)) ** 2
                           for label, value in zip(CLASSES, distribution))

            count, count_size = estimates[trial.k, D(0)]
            age, age_size = estimates[trial.k, trial.wait]
            cell = cells[trial.q.tag, trial.q.rec, trial.k, trial.classes[-1], trial.recent]
            alternate_ages = [other.wait for other in cell if other.q.line != trial.q.line]
            alternate_scores = [gain(estimates[trial.k, wait][0][target_index]) for wait in alternate_ages]
            age_gain = gain(age[target_index])
            output.append(Score(trial, gain(count[target_index]), age_gain, gain(target == 5),
                                mean(alternate_scores) if alternate_scores else age_gain,
                                brier(count), brier(age), count_size, age_size,
                                any(wait != trial.wait for wait in alternate_ages)))
    return output


def by_date(scores):
    groups = defaultdict(list)
    for row in scores:
        groups[row.trial.q.day].append(row)
    return groups


def equal_date(scores, value):
    return mean(mean(map(value, group)) for group in by_date(scores).values())


def report(label, scored, case_output):
    cued = [row for row in scored if row.trial.cue]
    movable = [row for row in cued if row.movable]
    print(f"{label}: {len(scored)} returns, {len(cued)} cued")
    print("Date returns cues | count age five (bits vs B) | age-count bits")
    groups = by_date(scored)
    for key, (date, *_rest) in DATES.items():
        rows = [row for row in groups[key] if row.trial.cue]
        if not rows:
            print(date, "unsupported")
            continue
        print(date, len(groups[key]), len(rows),
              *(f"{mean(getattr(row, name) for row in rows):+.8f}"
                for name in ("count", "age", "five", "delta")))
    for panel, rows in (("Cued", cued), ("All", scored)):
        scores = [equal_date(rows, lambda row: getattr(row, key))
                  for key in ("count", "age", "five", "delta")]
        print(panel, "bits vs B: count {:+.8f} age {:+.8f} five {:+.8f}; age-count {:+.8f}".format(*scores))
    print("A-ending Brier: count {:.8f} age {:.8f}".format(
        equal_date(cued, lambda row: row.count_brier), equal_date(cued, lambda row: row.age_brier)))
    print("Age minus wrong age (all cues)", f"{equal_date(cued, lambda row: row.age - row.wrong):+.8f}")
    print("Distinct wrong ages:", len(movable), "cues on", len(by_date(movable)), "dates")
    if movable:
        print("Age minus wrong age (movable)", f"{equal_date(movable, lambda row: row.age - row.wrong):+.8f}")
    print("Pairing wins losses ties", sum(row.delta > 0 for row in cued),
          sum(row.delta < 0 for row in cued), sum(row.delta == 0 for row in cued))
    print("Fallback count age:", sum(not row.count_donors for row in cued),
          sum(not row.age_donors for row in cued))
    print("Donors removed by wait:", sum(row.age_donors < row.count_donors for row in cued))
    if case_output:
        for row in cued:
            q = row.trial
            print("case", label, q.q.tag, q.q.line, q.previous, q.cue, q.k, q.wait, q.classes[-1],
                  clip(q.q.n), REASONS[q.flag], row.count_donors, row.age_donors, int(row.movable),
                  *(f"{value:.12f}" for value in (row.count, row.age, row.five, row.wrong,
                                                row.count_brier, row.age_brier)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--cases", action="store_true")
    args = parser.parse_args()
    rows, flags = load(args.folder)
    labels = {row.line: clip(row.n) for row in rows}
    all_trials = trials(rows, flags, args.cases)
    donors = [row for row in rows if not row.focal and row.n == len(row.times)]
    keep = REASONS.index("keep")
    clean_trials = [trial for trial in all_trials if trial.flag == keep]
    clean_donors = [row for row in donors if flags[row.line] == keep]
    for batch, expected in ((all_trials, (991, 547)), (clean_trials, (311, 169))):
        observed = len(batch), sum(bool(row.cue) for row in batch)
        if observed != expected:
            raise ValueError(f"#5064 anchor changed: {observed} vs {expected}")
    print("Row count / training donors:", len(rows), len(donors), "guarded donors", len(clean_donors))
    if args.cases:
        for trial in all_trials:
            if trial.flag != keep:
                print("guard-excluded", trial.q.tag, trial.q.line, REASONS[trial.flag])
    report("Inclusive", score(all_trials, donors, labels, list(DATES)), args.cases)
    report("Guarded", score(clean_trials, clean_donors, labels, list(DATES)), args.cases)
    print("Omissions (refit, age-count bits)")
    for omit in DATES:
        scored = score(all_trials, donors, labels, [day for day in DATES if day != omit])
        cued = [row for row in scored if row.trial.cue]
        print(DATES[omit][0], f"{equal_date(cued, lambda row: row.delta):+.8f}")


if __name__ == "__main__":
    main()
