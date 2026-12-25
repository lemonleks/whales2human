"""The real score of part 1. Run only after gate.txt and notes.md are committed. Rules: ../plan.md and ../amendment.md.

    python score.py CLICK_DIR GEOMETRY.json --recorder AMAR705 --out PAIRS.csv [--sensitivities]

--sensitivities adds S0 (the constants as first planned) to S4 and S6 (twins of a longer train dropped). S5 (all recordings of ten station-days) is a
second call on another click directory with --days day,day,...
"""
import argparse, csv, json, pathlib
import numpy as np
import geometry as G, trains as T, verdict as V


class Case:
    """Trains, pairs, twins and stand-ins of one sample, before any product is formed."""

    def __init__(self, trains, apart=T.APART, block=T.BLOCK, seed=5):
        self.trains = trains
        self.rows, self.skipped = T.pairs_of(trains, apart, block)
        r = self.rows
        self.i, self.j, self.cos = r[:, 0].astype(int), r[:, 1].astype(int), r[:, 2]
        self.days = sorted({trains[k]["day"] for k in self.i}, key=lambda d: d.split(".")[1] + d.split(".")[0])
        num = {d: k for k, d in enumerate(self.days)}
        self.day = np.array([num[trains[k]["day"]] for k in self.i], int)
        lags = np.array([V.twin(trains[a]["t"], trains[b]["t"]) for a, b in zip(self.i, self.j)]).reshape(-1, 2)
        self.lags, self.twins = lags, (lags[:, 0] >= 0.5) & (lags[:, 1] < 0.2)
        every = {d: k for k, d in enumerate(sorted({t["day"] for t in trains}))}
        train_day = np.array([every[t["day"]] for t in trains])
        self.table, self.any = V.strangers(trains, r, True, block, apart), V.strangers(trains, r, False, block, apart)
        self.other = V.strangers(trains, V.swapped(r), True, block, apart)
        self.draws = V.Draws(self.table, self.day, train_day, seed)
        self.single = V.Draws(self.table, self.day, train_day, seed + 1, by_day=False)
        self.published = V.Draws(self.any, self.day, train_day, seed + 2, by_day=False)
        self.weights, self.cache = V.boot_weights(max(len(self.days), 1)), {}

    def tests(self, za, zb):
        return V.tests(self.cos, za, zb, self.day, len(self.days), self.twins, self.weights, self.cache)

    def chance(self, draws, table, za, zb, table_z):
        """Observed score on the pairs that have a stand-in, the drawn scores, and p."""
        u = draws.use
        if len(u) == 0:
            return np.nan, np.array([np.nan]), 1.0
        term = self.cos[u] * za[u] * zb[u]
        seen = float(V.ratio(term.sum(), np.abs(term).sum())); drawn = draws.scores(za, table[:, 2], table_z)
        return seen, drawn, V.p_of(seen, drawn)

    def against_days(self, za, zb, table_z, other_z):
        """The added test in its two forms, whole station-days redrawn."""
        return V.against_strangers(self.cos, za, zb, self.table, table_z, self.other, other_z, self.day, len(self.days), self.weights)


def pct(x):
    x = x[np.isfinite(x)]
    return "none" if not len(x) else f"mean {x.mean():+.3f}, 95% below {np.percentile(x, 95):+.3f}"


def report(case, full=True):
    r = case.rows
    if not len(r):
        print("  no pairs"); return None
    za, zb = V.clip(r[:, 3], r[:, 4]), V.clip(r[:, 5], r[:, 6])
    g = case.tests(za, zb); n = len(case.days)
    seen, drawn, p = case.chance(case.draws, case.table, za, zb, V.clip(case.table[:, 3], case.table[:, 4]))
    forms = case.against_days(za, zb, V.clip(case.table[:, 3], case.table[:, 4]), V.clip(case.other[:, 3], case.other[:, 4]))
    share = float(case.twins.mean()); a = V.verdict_a(g); b, five = V.verdict_b(g, p, forms[0][2], forms[1][2], share)
    print(f"  S {g['S']:+.3f} ({g['ci'][0]:+.3f} to {g['ci'][1]:+.3f}); {len(r)} pairs, {n} station-days")
    print(f"  A, does the measurement come back from separate code: {a.upper()}" + (" (undecided if compare.py finds too few trains)" if full else ""))
    print(f"  B, do whales of one recording beat strangers of the same hour: {b.upper()} (five conditions of 'stands': {five})")
    if full:
        print(f"  README row, if this is the main sample: {V.row(a, b)}")
    print(f"  strangers of the same hour: p {p:.4f}, score of these {len(case.draws.use)} pairs {seen:+.3f}, strangers {pct(drawn)}")
    for name, (gap, ci, p_day) in zip(("all pairs", "same pairs only"), forms):
        print(f"  S minus strangers, whole days redrawn, {name}: {gap:+.3f} ({ci[0]:+.3f} to {ci[1]:+.3f}), p_day {p_day:.4f} (must be below {V.DAY_CUT})")
    print(f"  {len(np.union1d(case.table[:, 0], case.other[:, 0]))} pairs with a stranger for one of the two")
    if not full:
        return g
    for name in ("same", "opposite"):
        a, b = g[name + "_sums"]; ci = V.interval(a, b, case.weights)
        print(f"  plain product, {name} side: {g[name]:+.3f} ({ci[0]:+.3f} to {ci[1]:+.3f}), {int((b > 0).sum())} station-days")
    print(f"  twins flagged: {int(case.twins.sum())} ({share:.1%}); S without them {g['S_no_twins']:+.3f} ({g['ci_no_twins'][0]:+.3f} to {g['ci_no_twins'][1]:+.3f})")
    print(f"  halves in time: {g['halves'][0]:+.3f}, {g['halves'][1]:+.3f}")
    print(f"  without the two heaviest days (no vote in A) {[case.days[k] for k in g['heavy']]}: {g['S_no_two']:+.3f} ({g['ci_no_two'][0]:+.3f} to {g['ci_no_two'][1]:+.3f})")
    top, low = g["top"], g["low"]; h = int(low.argmax())
    print(f"  without the heaviest: {float(V.ratio(top.sum() - top[h], low.sum() - low[h])):+.3f}")
    out = V.ratio(top.sum() - top, low.sum() - low)
    print(f"  leave one station-day out: {np.nanmin(out):+.3f} to {np.nanmax(out):+.3f}")
    seen1, drawn1, p1 = case.chance(case.single, case.table, za, zb, V.clip(case.table[:, 3], case.table[:, 4]))
    seen2, drawn2, p2 = case.chance(case.published, case.any, za, zb, V.clip(case.any[:, 3], case.any[:, 4]))
    print(f"  same hour, each pair drawing alone: p {p1:.4f}, {pct(drawn1)}")
    print(f"  published scheme, any other day at any hour: p {p2:.4f}, score of these {len(case.published.use)} pairs {seen2:+.3f}, strangers {pct(drawn2)}")
    when = np.array([np.datetime64(f"{d[-8:-4]}-{d[-4:-2]}-{d[-2:]}") for d in case.days]).astype(int)
    rec = [d.split(".")[0] for d in case.days]; order = sorted(range(n), key=lambda k: (rec[k], when[k])); run = np.zeros(n, int)
    for a, b in zip(order, order[1:]):
        run[b] = run[a] + (rec[a] != rec[b] or when[b] - when[a] > 1)
    m = run.max() + 1; ci = V.interval(np.bincount(run, top, m), np.bincount(run, low, m), V.boot_weights(m, 3))
    print(f"  consecutive dates joined: {m} encounters ({ci[0]:+.3f} to {ci[1]:+.3f})")
    print("  station-day, share of the weight, own score:", "; ".join(f"{d} {b / low.sum():.1%} {float(V.ratio(a, b)):+.2f}" for d, a, b in zip(case.days, top, low)))
    slope, el = np.abs(np.r_[r[:, 3], r[:, 5]]) * 60, np.array([t["el"] for t in case.trains])[np.r_[case.i, case.j]]
    tilt = np.median(slope) / np.tan(np.radians(max(np.median(np.abs(el)), 1.0)))
    print(f"  median drift {np.median(slope):.3f} degrees a minute, median elevation {np.median(el):.1f}: a tilt would have to change by {tilt:.2f} degrees a minute")
    span = np.array([t["t"][-1] - t["t"][0] for t in case.trains])[np.r_[case.i, case.j]]
    print(f"  that is {tilt * np.median(span) / 60:.1f} degrees in a median train of {np.median(span):.0f} s")
    return g


def without_twins(trains):
    """S6: drop a train that is flagged as the twin of a longer train less than 4 degrees away (a surface echo)."""
    by, gone = {}, set(); long = [x["t"][-1] - x["t"][0] for x in trains]
    for k, x in enumerate(trains):
        by.setdefault(x["name"], []).append(k)
    for members in by.values():
        order = sorted(members, key=lambda k: (-long[k], k))
        for q, k in enumerate(order):
            for j in order[:q]:                              # every longer train of the recording
                x, y = trains[k], trains[j]; lo, hi = max(x["t"][0], y["t"][0]), min(x["t"][-1], y["t"][-1])
                if hi - lo < T.TOGETHER or abs(float(T.wrap(T.at(x, (lo + hi) / 2) - T.at(y, (lo + hi) / 2)))) >= 4:
                    continue
                index, control = V.twin(x["t"], y["t"])
                if index >= 0.5 and control < 0.2:
                    gone.add(k); break
    return [x for k, x in enumerate(trains) if k not in gone]


def sample(clicks, geometry, recorders, only=None, how=None, drop_twins=False, **case):
    trains = []
    for r, geo in zip(recorders, geometry):
        A = np.array(json.loads(pathlib.Path(geo).read_text())["A"])
        trains += T.collect(G.read(clicks, r), A, only, **(how or {}))[0]
    if drop_twins:
        many = len(trains); trains = without_twins(trains)
        print(f"  {many - len(trains)} of {many} trains dropped as twins of a longer train")
    return Case(trains, **case)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("clicks"); p.add_argument("geometry", help="one file per recorder, separated by commas")
    p.add_argument("--recorder", required=True, help="one or more, separated by commas")
    p.add_argument("--days", help="only these dates, 20200626,20200706"); p.add_argument("--out", help="table of pairs")
    p.add_argument("--sensitivities", action="store_true")
    a = p.parse_args()
    where = (a.clicks, a.geometry.split(","), a.recorder.split(","), set(a.days.split(",")) if a.days else None)
    main = sample(*where)
    print("MAIN", a.recorder, a.days or "all listed dates"); report(main)
    if a.out:
        with open(a.out, "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow("recording station_day begin end cosine drift_1 error_1 drift_2 error_2 azimuth_1 azimuth_2 twin_index twin_control".split())
            for r, d, lag in zip(main.rows, main.day, main.lags):
                x, y = main.trains[int(r[0])], main.trains[int(r[1])]; m = (r[7] + r[8]) / 2
                w.writerow([x["name"], main.days[d], *(f"{v:.1f}" for v in r[7:9]), f"{r[2]:.4f}", *(f"{v * 60:.6f}" for v in r[3:7]),
                            f"{T.at(x, m) % 360:.1f}", f"{T.at(y, m) % 360:.1f}", f"{lag[0]:.3f}", f"{lag[1]:.3f}"])
    if a.sensitivities:
        for name, how, case in (("S0 constants of the plan as first written", T.PLANNED, {}), ("S1 threshold 11 dB", dict(db=11.0), {}), ("S1 threshold 17 dB", dict(db=17.0), {}),
                                ("S2 gate 3 degrees", dict(gate=3.0), {}), ("S2 gate 6 degrees", dict(gate=6.0), {}),
                                ("S3 pairs 20 degrees apart", {}, dict(apart=20.0)),
                                ("S4 blocks of 20 s", {}, dict(block=20.0)), ("S4 blocks of 60 s", {}, dict(block=60.0)),
                                ("S6 twins of a longer train under 4 degrees away dropped", {}, dict(drop_twins=True))):
            print(name); report(sample(*where, how=how, **case), full=False)
