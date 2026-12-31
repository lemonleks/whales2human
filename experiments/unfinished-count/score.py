"""T-4240 follow-up. Run from the repository root with Python 3.12."""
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
    for i, r in enumerate(read(folder / "dialogues.csv",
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


def frequencies(values):
    counts = Counter(values)
    return tuple(counts[c] / len(values) for c in CLASSES)


def completion(train, k, wait):
    # A training row with exactly k clicks remains consistent at any wait.
    final = [clip(r.n) for r in train if r.n == k or
             (r.n > k and r.times[k] - r.times[k-1] >= wait)]
    return frequencies(final or [clip(k)]), len(final)


def evaluate(sample, donors, labels, days, cases=False, brief=False):
    scores, counts, losses = [], Counter(), []
    ungated = []
    for day in days:
        train = [r for r in donors if r.day in days and r.day != day]
        assert train
        ordinary = frequencies([clip(r.n) for r in train])
        tests = [x for x in sample if x.q.day == day]
        if not tests:
            print(DATES[day][0], "unsupported")
            continue
        groups, forecasts = defaultdict(list), {}
        for x in tests:
            if x.cue:
                a, size = completion(train, x.k, x.wait)
                cell = x.q.tag, x.q.rec, x.classes[-1], x.recent
                forecasts[x] = a, size, cell
                groups[cell].append(a)
        estimates, ungated_day = [], []
        hits = Counter()
        for x in tests:
            y = clip(x.q.n)
            p = ((x.classes[-1] == y) + (1+x.classes.count(y))/(6+len(x.classes))) / 2

            def gain(prob):
                return log2(.9 + .1 * prob / p)

            hits["return"] += 1
            g = [0.] * 6
            size = 0
            # Post hoc diagnostic only. Apply the five boost even without A.
            hits["five with cue" if x.cue else "five without cue"] += y == 5
            ungated_day.append(gain(y == 5))
            if x.cue:
                hits["cue"] += 1
                hits["hit"] += clip(x.k) == y
                a, size, cell = forecasts[x]
                hits["fallback"] += not size
                hits["movable"] += len(set(groups[cell])) > 1
                truth = labels[x.cue]
                if x.recent:
                    hits["recent"] += 1
                    hits["recent_hit"] += clip(x.k) == y
                    hits["revealed_hit"] += truth == y
                    losses.append([sum((v - (c == truth))**2 for c, v in zip(CLASSES, dist))
                                   for dist in (frequencies([clip(x.k)]), ordinary, a)])
                # Every position sees every distribution once over all shifts.
                j = y - 3
                g = [gain(clip(x.k) == y), gain(ordinary[j]), gain(a[j]), gain(y == 5),
                     mean(gain(v[j]) for v in groups[cell]), gain(truth == y)]
                hits["higher" if g[2] > g[3] else "lower" if g[2] < g[3] else "tie"] += 1
            if cases:
                print("case", x.q.tag, x.previous, x.cue, x.q.line, x.classes[-1],
                      x.k, labels.get(x.cue), y, int(x.recent), REASONS[x.flag],
                      size, f"{p:.7f}", *(f"{v:.7f}" for v in g))
            estimates.append(g)
        score = list(map(mean, zip(*estimates)))
        counts.update(hits)
        scores.append(score)
        ungated.append(mean(ungated_day))
        if not brief:
            keys = ("return", "cue", "hit", "recent", "movable")
            print(DATES[day][0], len(train), *(hits[key] for key in keys),
                  *(f"{s:+.7f}" for s in score))
    avg = list(map(mean, zip(*scores)))
    if brief:
        print("Equal dates", *(f"{s:+.7f}" for s in avg))
        return avg, counts
    print("Total", dict(counts))
    print("Post hoc five on all, added by uncued", f"{mean(ungated):+.7f}", f"{mean(ungated)-avg[3]:+.7f}")
    print("Equal dates", *(f"{s:+.7f}" for s in avg))
    brier = list(map(mean, zip(*losses)))
    print("Recent A Brier (visible ordinary completion)", *(f"{v:.7f}" for v in brier))
    return avg, counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--cases", action="store_true")
    args = parser.parse_args()
    rows, flags = load(args.folder)
    labels = {r.line: clip(r.n) for r in rows}
    donors = [r for r in rows if not r.focal and len(r.times) == r.n]
    print("Rows, B, complete A", len(rows), sum(r.focal for r in rows), len(donors))
    sample = trials(rows, flags, args.cases)
    print("Date donors returns cues hits recent movable | visible ordinary completion five shifted revealed")
    if args.cases:
        print("case tag P A Q Pclass k Afinal Qfinal recent guard matches p | six gains as above")
    scores, counts = evaluate(sample, donors, labels, list(DATES), args.cases)
    keys = ("return", "cue", "hit", "recent", "recent_hit")
    assert [counts[k] for k in keys] == [991, 547, 196, 339, 63]
    assert round(scores[0], 6) == -.017202
    assert counts["revealed_hit"] == 218
    for omit in DATES:
        print("Remove", DATES[omit][0], "and refit", end="  ")
        evaluate(sample, donors, labels, [day for day in DATES if day != omit], brief=True)
    print("Guarded")
    evaluate([x for x in sample if REASONS[x.flag] == "keep"],
             [r for r in donors if REASONS[flags[r.line]] == "keep"], labels, list(DATES), args.cases)


if __name__ == "__main__":
    main()
