"""Bound copying over all visible outside rows, using #5064's pinned loader."""
import argparse
import runpy
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from math import fsum, log2
from pathlib import Path

parent = Path(__file__).resolve().parents[1] / "unfinished-count/score.py"
if sha256(parent.read_bytes()).hexdigest() != "4985088d0d00bee4245008ceeb3c8d703f37825c73a64da2ea3a90dd397145ed":
    raise ValueError("Use the #5064 reader at 25d66829f3")
source = runpy.run_path(str(parent))
clip, dates, reasons = (source[k] for k in ("clip", "DATES", "REASONS"))


def choices(streams, left, t):
    rows, prefixes = [], set()
    for line, times in streams:
        last = None
        for k, at in enumerate(times, 1):
            if at >= t:
                break
            if at > left:
                prefixes.add(clip(k))
                last = at, line, clip(k)
        if last:
            rows.append(last)
    return sorted(rows), prefixes


@dataclass
class Return:
    line: int
    day: str
    cell: tuple
    y: int
    p: float
    offers: frozenset
    number: int
    hits: tuple
    guard: str


def make_sample(folder, cases):
    rows, flags = source["load"](folder)
    index = {r.line: r for r in rows}
    outside = defaultdict(list)
    for r in rows:
        if not r.focal:
            outside[r.tag, r.rec].append((r.line, r.times))
    print("rows", len(rows), "B", sum(r.focal for r in rows))
    sample = []
    for x in source["trials"](rows, flags, cases):
        q = x.q
        t = q.times[0]
        left = max(s for s in index[x.previous].times if s < t)
        streams = outside[q.tag, q.rec]
        options, broad = choices(streams, left, t)
        censored = [(i, tuple(s for s in ts if s < t) + (t,)) for i, ts in streams]
        assert choices(censored, left, t) == (options, broad)
        assert (options[-1][1] if options else 0) == x.cue
        offers = frozenset(c for _, _, c in options)
        y = clip(q.n)
        last = x.classes[-1]
        p = ((y == last) + (1 + x.classes.count(y)) / (6 + len(x.classes))) / 2
        guard = reasons[min([x.flag] + [flags[i] for _, i, _ in options])]
        hits = (clip(x.k) == y, y in offers, y == 5, y in broad) if offers else ()
        cell = (q.tag, q.rec, last)
        sample.append(Return(q.line, q.day, cell, y, p, offers, len(options), hits, guard))
        if cases:
            print("case", q.tag, x.previous, q.line, last, y, f"{p:.12f}", guard,
                  ",".join(f"{i}={c}" for _, i, c in options) or "-",
                  "".join(str(int(h)) for h in hits) or "-")
    return sample


def optimize(terms):
    # Terms are (date-normalized mass, likelihood ratio minus one).
    def score(w):
        return fsum(m * log2(1 + w * a) for m, a in terms)

    if fsum(m * a for m, a in terms) <= 0:
        w = 0.
    elif all(a >= 0 for _, a in terms):
        w = 1.
    else:
        lo, hi = 0., 1.
        for _ in range(60):
            mid = (lo + hi) / 2
            if fsum(m * a / (1 + mid * a) for m, a in terms) > 0:
                lo = mid
            else:
                hi = mid
        w = (lo + hi) / 2
    return score(.1), w, score(w)


def summarize(label, sample):
    counts = Counter(x.day for x in sample)
    if not counts:
        print(label, "unsupported")
        return
    cues = [x for x in sample if x.offers]
    groups = defaultdict(list)
    for x in cues:
        groups[x.cell].append(x.offers)
    movable = 0
    shifts = []
    terms = [[] for _ in range(4)]
    for x in cues:
        mass = 1 / (len(counts) * counts[x.day])
        for seq, hit in zip(terms, x.hits):
            seq.append((mass, hit / x.p - 1))
        # Each set visits each position once over all shifts, including identity.
        g = groups[x.cell]
        movable += len(set(g)) > 1
        shifts.append(mass * fsum(log2(.9 + .1 * (x.y in s) / x.p) for s in g) / len(g))
    scores = [optimize(seq) for seq in terms]
    hits = [sum(x.hits[i] for x in cues) for i in range(4)]
    if label == "all":
        assert (len(sample), len(cues), hits[0], round(scores[0][0], 6)) == (991, 547, 196, -.017202)
    print(label, len(sample), len(cues), sum(x.number > 1 for x in cues), sum(len(x.offers) > 1 for x in cues),
          sum(x.y == x.cell[-1] for x in cues), *hits, movable, f"{fsum(shifts):+.8f}",
          *(" ".join(f"{v:.8f}" for v in triplet) for triplet in scores))


def skips(label, panel):
    # Post hoc only. The denominator still includes every skipped return.
    n = Counter(x.day for x in panel)
    cued = [x for x in panel if x.offers]
    misses = sorted((n[x.day], dates[x.day][0], x.line) for x in cued if not x.hits[1])

    def best(column, skip=0):
        removed = {line for _, _, line in misses[:skip]}
        return optimize([(1 / (len(n) * n[x.day]), x.hits[column] / x.p - 1)
                         for x in cued if x.line not in removed])[2]

    for name, target in [("threshold", .02), ("five", best(2))]:
        for k in range(len(misses) + 1):
            value = best(1, k)
            if value > target or (name == "threshold" and value == target):
                counts = dict(Counter(d for _, d, _ in misses[:k]))
                before = f"{best(1, k-1):.8f}" if k else "-"
                print("skips", label, name, k, before, f"{value:.8f}", counts)
                break
        else:
            print("skips", label, name, "unreachable", f"{value:.8f}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--cases", action="store_true")
    parser.add_argument("--skips", action="store_true")
    args = parser.parse_args()
    example, _ = choices([(1, (1, 2, 3, 4)), (2, (5, 6, 7))], 0, 7)
    assert [c for _, _, c in example] == [4, 3]
    for target, expected in [(4, (False, True)), (3, (True, True)), (5, (False, False))]:
        assert (example[-1][-1] == target, any(c == target for _, _, c in example)) == expected
    assert abs(optimize([(.5, 3), (.5, -1)])[1] - 1/3) < 1e-12
    sample = make_sample(args.folder, args.cases)
    print("all-offer guard", dict(Counter(x.guard for x in sample)))
    print("panel N cued multi distinct repeat latest any five relaxed movable shift10",
          "| gain10 weight gainBest for latest / any / five / relaxed")
    for label, panel in [("all", sample), ("guard", [x for x in sample if x.guard == "keep"])]:
        if args.skips:
            skips(label, panel)
            continue
        summarize(label, panel)
        for day in dates:
            summarize(dates[day][0], [x for x in panel if x.day == day])
            summarize("omit-" + day, [x for x in panel if x.day != day])


if __name__ == "__main__":
    main()
