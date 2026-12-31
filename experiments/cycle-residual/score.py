"""T-4475 and #5141. Use the forecast error already observed on earlier cycles."""
from collections import defaultdict
from datetime import datetime
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace
import runpy
import sys


def source():
    src = Path(__file__).resolve().parents[1]/"past-cycle"/"score.py"
    if sha256(src.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != (
            "f819ce908e46db36ceb0019551116029e2fbd589d58ef4852e9edcae286634f5"):
        raise ValueError("Need the original #5141 scorer")
    return SimpleNamespace(**runpy.run_path(str(src)))


def mean(seq):
    seq = list(seq)
    return sum(seq, F())/len(seq)


def daily(rows, fn):
    groups = defaultdict(list)
    for r in rows:
        groups[r.day].append(fn(r))
    return mean(mean(x) for x in groups.values())


def weight(rows):
    q = daily(rows, lambda e: e.h**2)
    if not q:
        return F()
    return min(F(1), max(F(), daily(rows, lambda e: e.r*e.h)/q))


def earlier(profiles, links, excluded):
    """One target, one mean of earlier residuals, same excluded dates throughout."""
    for e, p in profiles.items():
        out = tuple(sorted(excluded[p.date]-{p.date}))
        r = p.residual(out)
        if r is None:
            continue
        cycles, copies = [], []
        for before, group in links[e]:
            if not before:
                continue
            matched = [(x, u.obs) for u in group if (x := u.residual(out)) is not None]
            if matched:
                cycles.append(mean(x for x, _ in matched))
                copies.append(mean(y for _, y in matched))
        yield SimpleNamespace(day=p.date, tag=e.tag, minute=e.a, r=r, b=p.obs-r,
                              m=mean(copies) if copies else p.obs-r,
                              h=mean(cycles) if cycles else F(), count=len(cycles))


def folds(profiles, links, days, drop=None, mode="day"):
    """All cross-day forecasts exclude the test group, omitted day and own group."""
    dates = [datetime.strptime(d, "%y_%j").date() for d in days]
    blocks = []
    for j in range(len(days)):
        if mode != "neighbours" or not j or (dates[j]-dates[j-1]).days > 1:
            group = set()
        group.add(j)
        blocks.append(group)
    rows = []
    no_fit = no_base = 0
    removed = set() if drop is None else {drop} if type(drop) is int else set(drop)
    for hold in sorted({p.date for p in profiles.values()}-removed):
        forbidden = blocks[hold].copy()
        if mode == "years":
            forbidden |= {d for d, date in enumerate(dates) if date.year >= dates[hold].year}
        forbidden |= removed
        excluded = [forbidden | block for block in blocks]
        candidates = list(earlier(profiles, links, excluded))
        training = [v for v in candidates if v.day not in forbidden]
        tested = [v for v in candidates if v.day == hold]
        no_base += sum(p.date == hold for p in profiles.values())-len(tested)
        if len({v.day for v in training}) < 8:
            no_fit += len(tested)
            continue
        delta = daily(training, lambda i: i.r)
        fraction = weight(training)
        recal = daily(training, lambda i: i.r-fraction*i.h)
        for i in tested:
            i.c = delta if i.count else F()
            i.recal = recal if i.count else F()
            i.f = fraction
            rows.append(i)
    return rows, no_base, no_fit


def scores(rows):
    chosen = [e for e in rows if e.count]
    w = weight(rows)
    def loss(update):
        return daily(rows, lambda e: (e.r-update(e))**2)
    b = loss(lambda e: 0)
    c = loss(lambda e: e.c)
    best = loss(lambda e: w*e.h)
    full = loss(lambda e: e.h)
    trained = loss(lambda e: e.f*e.h)
    a0, a1 = b-c, full-loss(lambda e: e.h+e.c)
    contrast = daily(chosen, lambda e: 2*e.c*(e.r-e.h))
    return SimpleNamespace(
        days=len({e.day for e in rows}), used=len(chosen),
        supported=len({e.day for e in chosen}), contrast=contrast,
        b=b, c=c, full=full, opt=w, best=best, d=best-c, a0=a0, a1=a1,
        trained=trained, trained_gain=trained-loss(lambda e: e.f*e.h+e.c),
        recal_gain=trained-loss(lambda e: e.f*e.h+e.recal))


def fmt(*series):
    return " ".join(f"{float(z):+.9f}" for z in series)


def digest(trace, drop, rows):
    """Fingerprint exact predictions without publishing a list of events."""
    for r in sorted(rows, key=lambda x: (x.day, x.tag, x.minute)):
        fields = (drop, r.day, r.tag, r.minute, r.count, r.b, r.r,
                  r.c, r.h, r.m, r.f, r.recal)
        trace.update((" ".join(map(str, fields))+"\n").encode("ascii"))


def describe(label, result):
    rows, no_base, no_fit = result
    v = scores(rows)
    print(label, "n days adjusted supported-days no-baseline no-training",
          len(rows), v.days, v.used, v.supported, no_base, no_fit)
    print("tags supported / with earlier, previous cycle count across targets",
          len({r.tag for r in rows}), len({r.tag for r in rows if r.count}),
          sum(r.count for r in rows))
    print("baseline offset full-transfer optimal-fraction optimal-loss D",
          fmt(v.b, v.c, v.full, v.opt, v.best, v.d))
    cross = v.a0/(v.a0-v.a1) if v.a0 != v.a1 else None
    print("paired A0 A1 crossing", fmt(v.contrast, v.a0, v.a1),
          fmt(cross) if cross is not None and 0 <= cross <= 1 else "-")
    print("trained loss, adding offset, adding recalibrated offset (gains)",
          fmt(v.trained, v.trained_gain, v.recal_gain))
    print("trained weight min/max", fmt(min(r.f for r in rows), max(r.f for r in rows)))
    return v


def synthetic():
    a = [SimpleNamespace(day=0, h=F(1, 2), r=F(1, 2), c=F(1, 2), count=1,
                         recal=F(), f=F())]
    assert scores(a).d == 0 and scores(a).a1 < 0
    a[0].h = F(-1, 2)
    assert scores(a).d == F(1, 4) and scores(a).a1 > 0
    a[0].h, a[0].c = F(1), F(1, 4)
    assert scores(a).opt == F(1, 2) and scores(a).d < 0


def build(tracks, p, outcome):
    events, controls = p.model.roster(tracks)
    assert (len(tracks), len(events), sum(map(len, controls))) == (41, 29, 32853)
    assert {tr.day for tr in tracks} == set(range(len(p.DAYS)))
    profiles = {e: p.model.profile(tracks, controls, e, "trend", outcome) for e in events}
    return profiles, p.comparisons(tracks, controls, events, outcome), p.DAYS


def main(path):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    synthetic()
    p = source()
    tracks = list(p.load(path))
    data = build(tracks, p, p.model.FUTURE)
    mainfit = folds(*data)
    rows = mainfit[0]
    s = scores(rows)
    assert (len(rows), s.days, s.used, s.supported) == (28, 14, 15, 11)
    assert f"{float(s.a0):.6f} {float(s.contrast):.6f}" == "0.018138 0.028292"
    print("41 tags, 33 deployment days, 29 eligible onsets, 32853 eligible controls")
    describe("future", mainfit)
    print("day n adjusted offset-gain D-at-global-weight full-transfer-addition trained-gain")
    for day in sorted({i.day for i in rows}):
        subset = [i for i in rows if i.day == day]
        def mse(f):
            return mean((e.r-f(e))**2 for e in subset)
        loss = mse(lambda e: e.c)
        print(p.DAYS[day], len(subset), sum(bool(e.count) for e in subset),
              fmt(mse(lambda e: 0)-loss, mse(lambda e: s.opt*e.h)-loss,
                  mse(lambda e: e.h)-mse(lambda e: e.h+e.c),
                  mse(lambda e: e.f*e.h)-mse(lambda e: e.f*e.h+e.c)))
    print("drop n adjusted days-with-earlier optimal-fraction D A1 trained-gain")
    checks = []
    trace = sha256()
    digest(trace, -1, rows)
    for day in range(len(p.DAYS)):
        kept, _, _ = folds(*data, drop=day)
        digest(trace, day, kept)
        sub = scores(kept)
        checks.append(sub)
        print(p.DAYS[day], len(kept), sub.used, sub.supported,
              fmt(sub.opt, sub.d, sub.a1, sub.trained_gain))
    outcome = ("unresolved" if min(r.supported for r in checks+[s]) < 8 else
               "failed" if s.d <= 0 else
               "held" if min(r.d for r in checks) > 0 else "depends on day")
    print("decision", outcome)
    for attr in ("d", "a1", "trained_gain", "recal_gain"):
        x = [getattr(r, attr) for r in checks]
        print("omissions", attr, "positive", sum(i > 0 for i in x), fmt(min(x), max(x)))
    mirror = folds(*build(tracks, p, p.model.PAST))
    digest(trace, -2, mirror[0])
    print("future + omissions + earlier exact trace", trace.hexdigest())
    describe("earlier", mirror)
    for mode in ("years", "neighbours"):
        describe(mode, folds(*data, mode=mode))


if __name__ == "__main__":
    main(sys.argv[1])
