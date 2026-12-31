"""Secondary tests specified in challenge.md. No vote on the planned comparison."""
from collections import Counter
from datetime import datetime
from fractions import Fraction as Q
import gzip
from itertools import combinations
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import source, build, folds, daily, fmt, scores, mean


def early(tracks, p, data, gap):
    """Remove candidates before matching, including later ones."""
    profiles, links, days = data
    _, controls = p.model.roster(tracks)
    before, matched, cache = {}, {}, {}
    for e in profiles:
        scope = controls.copy()
        scope[e.tag] = scope[e.tag][scope[e.tag] <= e.a-gap]
        before[e] = []
        matched[e] = []
        for _, group in p.model.cycles(tracks, scope, e, "trend", same=True):
            for m in group:
                if m not in cache:
                    cache[m] = p.model.profile(tracks, controls, m, "trend", p.model.FUTURE)
                assert m.a <= e.a-gap
            before[e].append((True, [cache[m] for m in group]))
            if profiles[e].residual() is not None:
                matched[e].extend(m for m in group if cache[m].residual() is not None)
        if gap == 54:
            assert before[e] == [(True, g) for prev, g in links[e] if prev]
    return (profiles, before, days), matched


def metadata(cols, marks, p, tracks, events, tags):
    """Post-score clock and attachment checks only. No changes to the roster."""
    shared, spans, margins, offsets, labels = {}, {}, [], [], []
    marked, crossing, missing = [], 0, 0
    blocks = {}
    dates = [datetime.strptime(label, "%y_%j").date() for label in p.DAYS]
    for j, dt in enumerate(dates):
        blocks[j] = j if j == 0 or (dt-dates[j-1]).days > 1 else blocks[j-1]
    for tag, key in enumerate(tags):
        day = tracks[tag].day
        ix = np.flatnonzero(cols["Deploy"] == key)
        u = cols["datetime"][ix]
        shared.setdefault(day, set()).update(map(int, u//86400))
        spans.setdefault(day, []).append((u[0], u[-1]+60))
        first = cols["sfromtot"][ix[0]]
        for i in ix:
            t = cols["sfromtot"][i]
            margins.append((t-cols["tagon"][i], cols["tagoff"][i]-t-60))
        valid = np.flatnonzero((marks["ind"] == key) & (marks["label"] == "CODA") &
                                ~np.isin(marks["label_orig"], ("clang", "trumpet")))
        for e in events:
            if e.tag != tag:
                continue
            start = marks["sfromtot"]-first
            selected = [j for j in valid if e.a+1 <= start[j]/60 < e.a+2]
            marked.append(len(selected))
            lead = min(selected, key=lambda j: start[j])
            missing += int(not np.isfinite(marks["duration"][lead]))
            crossing += int(start[lead]+marks["duration"][lead] > 60*(e.a+2))
            for j in selected:
                labels.append(str(marks["label_orig"][j]))
                offsets.append(marks["GMTtime"][j]-u[0]-start[j])
    print("descriptive checks, attachment margins at first and last edges s",
          fmt(*np.min(margins, axis=0)))
    print("target tags minutes marks multiple first-duration-missing first-crosses-issue",
          len({e.tag for e in events}), len(marked), sum(marked),
          sum(n > 1 for n in marked), missing, crossing)
    print("original mark categories", sorted(Counter(labels).items()))
    print("missing GMT / maximum discrepancy s", sum(~np.isfinite(offsets)),
          fmt(np.nanmax(np.abs(offsets))))
    pairs = [(i, j) for i, j in combinations(sorted(shared), 2) if shared[i] & shared[j]]
    print("deployment pairs sharing UTC dates", len(pairs), "across blocks",
          sum(blocks[i] != blocks[j] for i, j in pairs), "blocks", len(set(blocks.values())))
    for i, j in pairs:
        overlap = any(a < d and b > c for a, b in spans[i] for c, d in spans[j])
        print(p.DAYS[i], p.DAYS[j], "spans overlap", int(overlap), "same block", int(blocks[i] == blocks[j]))


def rawtime(path, tracks, p, events):
    # Source and reader hashes already checked during load.
    import table
    with gzip.open(path, "rb") as f:
        data = f.read()
    cols = table.frame(data, table.AT, ("Deploy", "sfromtot", "datetime", "tagon", "tagoff",
                                       "depth_first", "Session", "UPAS", "SON"))
    marks = table.frame(data, 527381899, ("ind", "sfromtot", "GMTtime", "duration",
                                         "label", "label_orig"))
    del data
    tags = sorted(set(cols["Deploy"])-{"sw19_255d"})
    assert len(tags) == len(tracks)
    metadata(cols, marks, p, tracks, events, tags)
    clocks = {}
    for tag, key in enumerate(tags):
        ix = np.flatnonzero(cols["Deploy"] == key)
        origin = cols["sfromtot"][ix[0]]
        elapsed = cols["sfromtot"][ix]-origin
        minutes = np.rint(elapsed/60).astype(int)
        assert np.array_equal(cols["depth_first"][ix], tracks[tag].p[minutes], equal_nan=True)
        assert p.DAYS[tracks[tag].day] == key[2:8]
        clocks[tag] = {k: (float(u), float(cols["datetime"][j]-cols["datetime"][ix[0]]),
                            str(cols["Session"][j]), str(cols["UPAS"][j]), float(cols["SON"][j]))
                       for j, k, u in zip(ix, minutes, elapsed)}
    return tags, clocks


def audit_time(matches, tracks, tags, clocks, focus, gap):
    """Calculate intervals between minute labels on the tag clock."""
    links, reuse = [], Counter()
    starts, ends = [], []
    for e, group in matches.items():
        if not group:
            continue
        a, tr, clock = e.a, tracks[e.tag], clocks[e.tag]
        call = min(60*s for s, _ in tr.events if a+1 <= s < a+2)
        end, issue = clock[a][0], clock[a+2][0]
        assert call < (a+2)*60
        for m in group:
            start, stop = clock[m.a+8][0], clock[m.a+20][0]
            assert stop < min(issue, call)
            reuse[m] += 1
            starts.append((m.tag, start))
            ends.append((m.tag, stop))
            shared = []
            for k in (60, 30, 3):
                lower = max(0, a-k)
                # The start may be in an earlier data gap.
                begin = clock[lower][0] if lower in clock else lower*60
                shared.append(max(0.0, min(stop, end)-max(start, begin)))
            overlap = [i for i in range(max(0, a-60), a)
                       if i in clock and start <= clock[i][0] < stop]
            ship = any(tr.ship[i] for i in overlap)
            check = [a, a+2, m.a+8, m.a+20, a-30, a-3, max(0, a-60)]
            drift = max(abs(clock[i][0]-60*i) for i in check if i in clock)
            utc = max(abs(clock[i][0]-clock[i][1]) for i in check if i in clock)
            links.append((issue-stop, call-stop, clock[a-30][0]-stop, clock[a-3][0]-stop,
                          *shared, ship, drift, utc))
        if gap == 54 and tr.day == focus:
            print("influential", tags[e.tag], "reference minute", a, "earlier matches", len(group))
            print("depth m, a-3 a-2 a-1 a a+1 a+2", *(f"{x:.2f}" for x in tr.p[a-3:a+3]))
            print("relative to issue s, first mark, last earlier endpoint",
                  fmt(call-issue, max(clock[m.a+20][0] for m in group)-issue))
            print("time since earlier reference minutes", *(a-m.a for m in group))
            print("prior ship history", int(tr.feature.exposed[a]))
            print("ship changes relative to issue s, Session UPAS SON-positive flag")
            for i in range(a, a+21):
                state = (clock[i][2], clock[i][3] or "-", int(clock[i][4] > 0))
                if i == a or state != previous:
                    print(f"{clock[i][0]-issue:.2f}", *state, int(tr.ship[i]))
                previous = state
    x = np.array(links)
    print("gap targets links unique reused peak multiplicity",
          gap, sum(bool(g) for g in matches.values()), len(links), len(reuse),
          sum(v > 1 for v in reuse.values()), max(reuse.values()))
    distinct = set(zip(starts, ends))
    n = sum(t1 == t2 and a < d and b > c for (t1, a), (_, b) in distinct
            for (t2, c), (_, d) in distinct if a < c)
    print("overlapping pairs of distinct earlier outcomes", n)
    print("earlier outcomes with new mark between their issue and endpoint",
          sum(any(m.a+2 <= s <= m.a+20 for s, _ in tracks[m.tag].events) for m in reuse))
    print("min seconds to issue / mark / 30m / 3m histories", fmt(*x[:, :4].min(axis=0)))
    for i, k in enumerate((60, 30, 3), 4):
        print("overlap history minutes / links / max seconds", k, int(sum(x[:, i] > 0)),
              fmt(max(x[:, i])))
    print("overlaps with ship flag", int(sum(x[:, 7])), "largest grid deviation s / UTC discrepancy s",
          fmt(*x[:, 8:].max(axis=0)))
    if gap == 80:
        assert not x[:, 4:7].any()


def compare(label, result, detail=False):
    rows, _, _ = result
    s = scores(rows)
    forecasts = dict(baseline=lambda i: i.b, offset=lambda i: i.b+i.c, copy=lambda i: i.m,
                     plus=lambda i: i.m+i.c, transfer=lambda i: i.b+i.h,
                     fitted=lambda i: i.b+i.f*i.h)
    def mse(row, rule, clip=False):
        v = forecasts[rule](row)
        if clip:
            v = max(Q(-1), min(Q(1), v))
        return (row.b+row.r-v)**2
    losses = {k: daily(rows, lambda i: mse(i, k)) for k in forecasts}
    clipped = {k: daily(rows, lambda i: mse(i, k, True)) for k in forecasts}
    assert (losses["offset"], losses["transfer"], losses["fitted"]) == (s.c, s.full, s.trained)
    out = dict(D=s.d, full=s.full-s.c, trained=s.trained-s.c, copy=losses["copy"]-s.c,
               copy_gain=losses["copy"]-losses["plus"], A1=s.a1, trained_gain=s.trained_gain)
    for rule in ("copy", "transfer", "fitted"):
        out["clip_"+rule] = clipped[rule]-clipped["offset"]
    out["clip_copy_gain"] = clipped["copy"]-clipped["plus"]
    if detail:
        print("\n", label, "n days changed earlier-days", len(rows), s.days, s.used, s.supported)
        print("rule MSE relative-to-offset outside clipped-MSE wins/ties/losses vs offset")
        for rule, v in losses.items():
            d = []
            for day in sorted({i.day for i in rows}):
                d.append(mean(mse(i, rule)-mse(i, "offset") for i in rows if i.day == day))
            print(rule, fmt(v, v-s.c), sum(abs(forecasts[rule](i)) > 1 for i in rows),
                  fmt(clipped[rule]),
                  sum(z < 0 for z in d), sum(z == 0 for z in d), sum(z > 0 for z in d))
        print("D optimal-lambda paired A0 A1 trained-gain recalibrated-gain copy-gain",
              fmt(s.d, s.opt, s.contrast, s.a0, s.a1, s.trained_gain,
                  s.recal_gain, out["copy_gain"]))
    return s.supported, out


def omissions(data, fixed):
    values = {}
    days = data[2]
    for j, day in enumerate(days):
        if j in fixed:
            continue
        fit = folds(*data, drop=fixed | {j})
        n, contrasts = compare(day, fit)
        values[day] = n, contrasts
    kept = {d: v for d, (n, v) in values.items() if n >= 8}
    print("excluded", *(days[j] for j in fixed), "additional omissions / eligible / minimum days",
          len(values), len(kept), min(n for n, _ in values.values()))
    print("difference negative zero positive min max additional-day-at-min at-max")
    for k in next(iter(kept.values())):
        v = {d: r[k] for d, r in kept.items()}
        print(k, sum(x < 0 for x in v.values()), sum(x == 0 for x in v.values()),
              sum(x > 0 for x in v.values()), fmt(min(v.values()), max(v.values())),
              min(v, key=v.get), max(v, key=v.get))


def timing_sensitivity(data, tracks, focus):
    """Exclude first marks still in progress at nominal issue, without reclassifying controls."""
    profiles, links, days = data
    excess = {}
    for e in profiles:
        _, end = min((s, t) for s, t in tracks[e.tag].events if e.a+1 <= s < e.a+2)
        if end > e.a+2:
            excess[e] = 60*(end-e.a-2)
    print("first annotations still open s", fmt(*sorted(excess.values())))
    clean = {e: p for e, p in profiles.items() if e not in excess}
    for drop in (None, focus):
        compare("completed first mark"+(" omit 17_186" if drop is not None else ""),
                folds(clean, links, days, drop=drop), True)


def main(path):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    p = source()
    tracks = list(p.load(path))
    data = build(tracks, p, p.model.FUTURE)
    tags, clocks = rawtime(path, tracks, p, data[0])
    focus = p.DAYS.index("17_186")
    for gap in (54, 80):
        pre, matched = early(tracks, p, data, gap)
        audit_time(matched, tracks, tags, clocks, focus, gap)
        result = folds(*pre)
        compare(f"gap {gap}", result, True)
        if gap == 54:
            target, = [r for r in result[0] if r.day == focus]
            s = scores(result[0])
            print("influential y b b+c b+h copy b+learned*h share-of-D",
                  fmt(target.b+target.r, target.b, target.b+target.c,
                      target.b+target.h, target.m, target.b+target.f*target.h,
                      ((target.r-s.opt*target.h)**2-(target.r-target.c)**2)/s.days/s.d))
            for fixed in (set(), {focus}):
                omissions(pre, fixed)
        compare(f"gap {gap} omit 17_186", folds(*pre, drop=focus), True)
    past = build(tracks, p, p.model.PAST)
    timing_sensitivity(data, tracks, focus)
    for mode in ("earlier", "years", "neighbours"):
        for removed in (None, focus):
            label = mode+(" omit 17_186" if removed is not None else "")
            fit = folds(*past, drop=removed) if mode == "earlier" else folds(
                *data, drop=removed, mode=mode)
            compare(label, fit, True)


if __name__ == "__main__":
    main(sys.argv[1])
