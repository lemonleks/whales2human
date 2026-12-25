"""Reply or silence. Method in plan.md. Python 3.11+, standard library only.

reply.py TABLE [--out DIR]   score the frozen rule once
reply.py TABLE --power       planted effects with invented outcomes, no real outcome used
"""

import argparse
import csv
import random
import sys
from dataclasses import dataclass
from heapq import nsmallest
from math import log
from pathlib import Path
from statistics import mean, median

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "coda-boundary"))
import score as s

SEC = s.SEC
HORIZON = 5 * SEC
NEAR = 32
MIN_DATE = 10
PANELS = (("development", s.DEV), ("later", s.LATER))


@dataclass(frozen=True)
class Case:
    a: s.Call
    base: tuple
    y: int
    quick: int
    slow: int
    busy: int

    @property
    def tag(self):
        return self.a.tag


def usable(c):
    """Rule 1 for a call of another role."""
    return c.role > 1 and s.complete(c)


def build(calls, history=60):
    """Cases in table order, and the count removed by each rule."""
    bad = s.disputes(calls)
    cases, dropped = [], dict.fromkeys(
        ("gaps", "tied start", "wearer overlaps", "no recent wearer start", "coverage",
         "release", "disputed credit"), 0)
    for rec, seq in s.group(calls, lambda c: c.rec).items():
        tag = rec[2:6]
        if tag not in s.DEV + s.LATER:
            continue
        last = max(c.start for c in seq)
        wearer = [c for c in seq if c.role == 1]
        for a in seq:
            if a.role == 1:
                continue
            past = [c for c in wearer if a.start - history * SEC <= c.start < a.start]
            after = [c for c in wearer if a.end < c.start <= a.end + HORIZON]
            if not s.complete(a):
                why = "gaps"
            elif any(c is not a and abs(c.start - a.start) <= s.TOL for c in seq):
                why = "tied start"
            elif any(c.start <= a.end and c.end >= a.start for c in wearer):
                why = "wearer overlaps"
            elif not past:
                why = "no recent wearer start"
            elif a.end + HORIZON > last:
                why = "coverage"
            elif tag in s.RELEASE and a.end + HORIZON >= (s.RELEASE[tag] - 30) * SEC:
                why = "release"
            elif any(c.row in bad for c in past + after):
                why = "disputed credit"
            else:
                why = None
            if why:
                dropped[why] += 1
                continue
            since = (a.end - max(c.start for c in wearer if c.start < a.start)) / SEC
            busy = int(any(c.role > 1 and c is not a and c.start <= a.end <= c.end for c in seq))
            base = (log(1 + since),
                    sum(a.end - 30 * SEC <= c.start < a.start for c in wearer),
                    sum(c.role > 1 and c is not a and a.end - 30 * SEC <= c.start <= a.end
                        for c in seq),
                    log(sum(a.gaps) / SEC), log(a.gaps[0] / SEC), log(a.gaps[1] / SEC),
                    log(a.clicks), busy)
            gaps = [c.start - a.end for c in after]
            cases.append(Case(a, base, int(bool(gaps)),
                              int(any(SEC // 4 < g <= 2 * SEC for g in gaps)),
                              int(any(g > 2 * SEC for g in gaps)), busy))
    return cases, dropped


class Expect:
    """Expected log duration from the 32 nearest reference openings on given dates."""

    def __init__(self, calls):
        self.pool = [(log(c.gaps[0]), log(c.gaps[1]), log(sum(c.gaps) / SEC), c.row)
                     for c in calls if usable(c) and c.tag in s.DEV + s.LATER]
        self.tag = {c.row: c.tag for c in calls}
        self.memo = {}

    def length(self, a, dates):
        key = (a.row, dates)
        if key not in self.memo:
            x, y = log(a.gaps[0]), log(a.gaps[1])
            near = nsmallest(NEAR, ((round((p[0] - x) ** 2 + (p[1] - y) ** 2, 12), p[3], p[2])
                                    for p in self.pool if self.tag[p[3]] in dates))
            self.memo[key] = mean(n[2] for n in near)
        return self.memo[key]

    def signed(self, a, scored):
        """Departure from expectation. Reference dates exclude the scored date, the case's
        own date and every date of either wearer."""
        dates = tuple(t for t in s.training(scored) if t in s.training(a.tag))
        return log(sum(a.gaps) / SEC) - self.length(a, dates)


def surprise(expect):
    return lambda c, scored: abs(expect.signed(c.a, scored))


def signed(expect):
    return lambda c, scored: expect.signed(c.a, scored)


def run(cases, cue, outcome=lambda c: c.y, shift=True):
    """Held-out squared error with and without the cue, one row per case."""
    out = []
    for tag in sorted({c.tag for c in cases}, key=(s.DEV + s.LATER).index):
        train = [c for c in cases if c.tag in s.training(tag)]
        y = [outcome(c) for c in train]
        base, _ = s.ridge([c.base for c in train], y)
        full, _ = s.ridge([c.base + (cue(c, tag),) for c in train], y)
        test = [c for c in cases if c.tag == tag]
        for block in s.group(test, lambda c: c.a.rec).values():
            values = [cue(c, tag) for c in block]
            for i, c in enumerate(block):
                t = outcome(c)
                moved = None
                if shift and len(set(values)) > 1:
                    moved = mean((full(c.base + (v,)) - t) ** 2
                                 for j, v in enumerate(values) if j != i)
                out.append(dict(tag=tag, row=c.a.row, y=t, cue=values[i], pred=base(c.base),
                                base=(base(c.base) - t) ** 2,
                                full=(full(c.base + (values[i],)) - t) ** 2, shift=moved))
    return out


def slope(cases, cue, outcome=lambda c: c.y):
    dev = [c for c in cases if c.tag in s.DEV]
    return s.ridge([c.base + (cue(c, c.tag),) for c in dev], [outcome(c) for c in dev])[1]


def by_date(rows):
    return s.group(rows, lambda r: r["tag"])


def gains(rows):
    dates = by_date(rows)
    big = [b for b in dates.values() if len(b) >= MIN_DATE]

    def pct(blocks):
        base = mean(mean(r["base"] for r in b) for b in blocks)
        return 100 * (1 - mean(mean(r["full"] for r in b) for b in blocks) / base) if base else 0.0
    return dict(primary=pct(big) if big else 0.0, all_dates=pct(dates.values()),
                per_case=pct([rows]), dates=len(big),
                positive=sum(mean(r["base"] - r["full"] for r in b) > 0 for b in big))


def supported(rows):
    return (len(rows) >= 60 and sum(len(b) >= MIN_DATE for b in by_date(rows).values()) >= 3
            and min(sum(r["y"] == v for r in rows) for v in (0, 1)) >= 10)


def beats_shift(rows):
    moved = [r for r in rows if r["shift"] is not None]
    if not moved:
        return None
    blocks = by_date(moved).values()
    return (mean(mean(r["full"] for r in b) for b in blocks),
            mean(mean(r["shift"] for r in b) for b in blocks), len(moved))


def link(rows, tries=999, seed=20261225):
    """Amendment A. Inside each date the cue is replaced by its rank, scaled from 0 to 1
    (ties share the mean rank). The statistic is the mean over all cases of
    (outcome minus baseline forecast, centred in its date) times (rank minus one half).
    The ranks are then permuted inside each date. Returns the statistic and the one-sided
    share of permutations at or below it, since the prediction is negative."""
    blocks = []
    for b in by_date(rows).values():
        if len(b) < 2:
            continue
        order = sorted(r["cue"] for r in b)
        spot = {v: (order.index(v) + len(order) - order[::-1].index(v) - 1) / 2 / (len(b) - 1)
                for v in set(order)}
        centre = mean(r["y"] - r["pred"] for r in b)
        blocks.append(([r["y"] - r["pred"] - centre for r in b], [spot[r["cue"]] - 0.5 for r in b]))
    n = sum(len(res) for res, _ in blocks)
    if not n:
        return 0.0, 1.0

    def stat(pairs):
        return sum(e * v for res, cue in pairs for e, v in zip(res, cue)) / n
    real, rng, hits = stat(blocks), random.Random(seed), 0
    for _ in range(tries):
        hits += stat([(res, rng.sample(cue, len(cue))) for res, cue in blocks]) <= real + 1e-15
    return real, (hits + 1) / (tries + 1)


def amended(rows, tries=999):
    """Amendment A verdict: development link, its sign without sw061b, and the later sign."""
    dev = link([r for r in rows if r["tag"] in s.DEV], tries)
    rest = link([r for r in rows if r["tag"] in s.DEV and r["tag"] != "061b"], 1)
    later = link([r for r in rows if r["tag"] in s.LATER], tries)
    if dev[1] > 0.05:
        return "FAIL", dev, later, rest
    return ("PASS" if later[0] < 0 and rest[0] < 0 else "INCONCLUSIVE"), dev, later, rest


def decide(rows, b):
    """PASS, FAIL or INCONCLUSIVE from all scored rows and the development slope."""
    parts = [[r for r in rows if r["tag"] in tags] for _, tags in PANELS]
    ok = [supported(p) for p in parts]
    g = [gains(p) for p in parts]
    sh = [beats_shift(p) for p in parts]
    passed = all(ok) and b < 0 and all(
        x["primary"] >= 2 and 2 * x["positive"] > x["dates"] and h and h[0] < h[1]
        for x, h in zip(g, sh))
    failed = any(o and x["primary"] <= 0 for o, x in zip(ok, g)) or (ok[0] and b >= 0)
    return "PASS" if passed else "FAIL" if failed else "INCONCLUSIVE"


def show(title, rows):
    g = gains(rows)
    print(f"\n{title}: cases {len(rows)}, dates {len(by_date(rows))} ({g['dates']} with at "
          f"least {MIN_DATE}), wearer started {sum(r['y'] for r in rows)}, "
          f"supported {supported(rows)}")
    print("date n started base full")
    for tag, b in by_date(rows).items():
        print(f"{tag} {len(b)} {sum(r['y'] for r in b)} {mean(r['base'] for r in b):.5f} "
              f"{mean(r['full'] for r in b):.5f}")
    print(f"gain: dates of {MIN_DATE}+ {g['primary']:+.3f}%  all dates {g['all_dates']:+.3f}%  "
          f"per case {g['per_case']:+.3f}%  positive dates {g['positive']}/{g['dates']}")
    h = beats_shift(rows)
    if h:
        print(f"shift control, {h[2]} movable cases: actual {h[0]:.6f} shifted {h[1]:.6f}")


def report(name, cases, cue, outcome=lambda c: c.y):
    rows = run(cases, cue, outcome)
    for title, tags in PANELS:
        show(f"{name} · {title}", [r for r in rows if r["tag"] in tags])
    b = slope(cases, cue, outcome)
    print(f"slope on all development cases {b:+.6f}")
    verdict, dev, later, rest = amended(rows, 9999)
    print(f"link between the baseline's misses and the cue rank: development {dev[0]:+.6f}, "
          f"one-sided p {dev[1]:.4f}; development without sw061b {rest[0]:+.6f}; "
          f"later {later[0]:+.6f}, one-sided p {later[1]:.4f}")
    print("rule as first frozen:", decide(rows, b))
    return rows, verdict


def side(name, cases, cue, outcome=lambda c: c.y):
    rows = run(cases, cue, outcome, shift=False)
    text = []
    for title, tags in PANELS:
        part = [r for r in rows if r["tag"] in tags]
        if part:
            g = gains(part)
            text.append(f"{title} {len(part)} cases, {sum(r['y'] for r in part)} started, "
                        f"gain {g['primary']:+.3f}% on {g['dates']} dates, "
                        f"per case {g['per_case']:+.3f}%")
    print(f"{name}: " + "; ".join(text))


def main_score(calls, out):
    cases, dropped = build(calls)
    expect = Expect(calls)
    print("removed by rule:", dropped)
    print("cases", len(cases), {t: sum(c.tag in tags for c in cases) for t, tags in PANELS},
          "another voice in progress", sum(c.busy for c in cases))
    cue = surprise(expect)
    print("\n===== ENDING SURPRISE (primary) =====")
    rows, verdict = report("surprise", cases, cue)
    print("VERDICT (amendment A)", verdict)
    print("\n===== SIGNED DEPARTURE (second cue, same rule with a positive or negative slope "
          "reported as found) =====")
    _, second = report("signed", cases, signed(expect))
    print("second cue, amendment A read as it stands (prediction negative):", second)
    print("\n===== SIDE VIEWS, PRIMARY CUE =====")
    side("start in (0.25, 2] s", cases, cue, lambda c: c.quick)
    side("start in (2, 5] s", cases, cue, lambda c: c.slow)
    side("no other voice in progress", [c for c in cases if not c.busy], cue)
    side("without sw061b", [c for c in cases if c.tag != "061b"], cue)
    wide, _ = build(calls, history=300)
    side("wearer start within 300 s", wide, cue)
    for title, tags in PANELS:
        part = [r for r in rows if r["tag"] in tags]
        lo = hi = lo_y = hi_y = 0
        for b in by_date(part).values():
            m = median(r["cue"] for r in b)
            for r in b:
                if r["cue"] <= m:
                    lo, lo_y = lo + 1, lo_y + r["y"]
                else:
                    hi, hi_y = hi + 1, hi_y + r["y"]
        print(f"{title}: wearer started after {lo_y}/{lo} less surprising endings and "
              f"{hi_y}/{hi} more surprising ones (split at each date's median)")
    if out:
        out.mkdir(parents=True, exist_ok=True)
        by_row = {c.a.row: c for c in cases}
        with (out / "cases.csv").open("w", newline="") as stream:
            w = csv.writer(stream)
            w.writerow(["line", "tag", "y", "quick", "slow", "busy", "surprise", "signed"]
                       + [f"x{i}" for i in range(8)])
            for r in rows:
                c = by_row[r["row"]]
                w.writerow([r["row"], r["tag"], c.y, c.quick, c.slow, c.busy,
                            f"{r['cue']:.9f}", f"{expect.signed(c.a, c.tag):.9f}"]
                           + [f"{v:.9f}" for v in c.base])


def main_power(calls, tries=200, seed=20261225):
    cases, _ = build(calls)
    cue = surprise(Expect(calls))
    mid = {t: median(cue(c, t) for c in b) for t, b in s.group(cases, lambda c: c.tag).items()}
    low = {c.a.row: cue(c, c.tag) <= mid[c.tag] for c in cases}
    rng = random.Random(seed)
    print("cases", len(cases), {t: sum(c.tag in tags for c in cases) for t, tags in PANELS})
    print("invented outcomes: chance 0.30 plus half the difference after a less surprising "
          "ending, minus half after a more surprising one")
    for d in (0.0, 0.05, 0.10, 0.20):
        tally = dict.fromkeys(("PASS", "FAIL", "INCONCLUSIVE"), 0)
        new = dict.fromkeys(("PASS", "FAIL", "INCONCLUSIVE"), 0)
        dev_pass = dev_fail = 0
        for _ in range(tries):
            fake = {r: int(rng.random() < 0.30 + (d / 2 if v else -d / 2))
                    for r, v in low.items()}
            outcome = lambda c: fake[c.a.row]
            rows, b = run(cases, cue, outcome), slope(cases, cue, outcome)
            tally[decide(rows, b)] += 1
            new[amended(rows)[0]] += 1
            dev = [r for r in rows if r["tag"] in s.DEV]
            g, h = gains(dev), beats_shift(dev)
            dev_pass += (supported(dev) and g["primary"] >= 2 and 2 * g["positive"] > g["dates"]
                         and b < 0 and bool(h) and h[0] < h[1])
            dev_fail += supported(dev) and (g["primary"] <= 0 or b >= 0)
        print(f"planted difference {d:.2f}: development pass conditions {dev_pass}/{tries}, "
              f"development fail conditions {dev_fail}/{tries}; whole rule {tally}; "
              f"amendment A {new}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    parser.add_argument("--power", action="store_true")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    calls = s.read(args.table)
    main_power(calls) if args.power else main_score(calls, args.out)


if __name__ == "__main__":
    main()
