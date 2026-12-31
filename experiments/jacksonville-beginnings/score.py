"""Score the votes of plan.md from the saved tables.

    python3 experiments/jacksonville-beginnings/score.py [RESULTS [RECORDER]]

RESULTS holds odd/ and even/ with beginnings, planted, near, beside and rhythm tables. Defaults to results/ and JAX2020-495."""
import csv, datetime, gzip, pathlib, sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
LIMIT, SPOT = 3.6, 5.0


def rows(p):
    return list(csv.DictReader(gzip.open(p, "rt")))


def week(n):
    return (datetime.date(int(n[:4]), int(n[4:6]), int(n[6:8])) - datetime.date(1970, 1, 1)).days // 7


def key(r):
    return r["recording"], round(float(r["begin"]), 2)


def num(X, k):
    return np.array([float(r[k]) if r[k] != "" else np.nan for r in X])


def found(X, spot=SPOT):
    return ((num(X, "score") >= LIMIT) & (num(X, "off") <= spot)).astype(float)


def corrected(f, t, c, n):
    with np.errstate(all="ignore"):
        b = c / n
        return (f / t - b) / (1 - b)


def main(folder, recorder):
    folder = pathlib.Path(folder)
    T = {k: [] for k in ("beginnings", "planted", "near", "beside", "rhythm")}
    for h in ("odd", "even"):
        for k in T:
            T[k] += [r | {"half": h} for r in rows(folder / h / f"{k}.csv.gz")]
    known = {key(r): r for r in rows(HERE.parent / "turn-to-starter/begin.csv.gz") if r["recorder"] == recorder}
    R = [r for r in T["beginnings"] if r["turned"] == "0"]
    at = {key(r): i for i, r in enumerate(R)}
    assert len(at) == len(R) == len(known) and set(at) == set(known), "beginnings differ from begin.csv.gz"
    K = [known[key(r)] for r in R]
    E = {key(r): r for r in T["beside"]}; E = [E[key(r)] for r in R]
    H = {key(r): r for r in T["rhythm"]}; H = [H[key(r)] for r in R]

    def tally(X, spot=SPOT):
        c, n = np.zeros(len(R)), np.zeros(len(R))
        i = np.array([at[key(r)] for r in X], int)
        np.add.at(c, i, found(X, spot)); np.add.at(n, i, 1)
        return c, n

    f = found(R)
    near = lambda d: [r for r in T["near"] if abs(int(r["degrees"])) in d]
    c, n = tally(near((12, 16)))
    side = [r for r in T["beginnings"] if r["turned"] != "0"]
    sc, sn = tally(side)
    loud, pace, before = num(K, "loud"), num(K, "pace"), num(K, "before60")
    listeners = num(K, "listeners")
    noisy = num(E, "noisy_s") >= 10
    rule = (loud >= 18) & (before == 0)
    W = np.array([week(r["recording"]) for r in R]); weeks = np.unique(W)
    wi = np.searchsorted(weeks, W)
    draws = np.random.default_rng(0).integers(len(weeks), size=(4000, len(weeks)))
    counts = np.stack([np.bincount(d, minlength=len(weeks)) for d in draws]).astype(float)

    def per_week(v, k):
        return np.bincount(wi[k], weights=v[k], minlength=len(weeks))

    def interval(cols, stat, k):
        S = np.stack([per_week(v, k) for v in cols])
        with np.errstate(all="ignore"):
            x = stat(*S.sum(1)); lo, hi = np.nanpercentile(stat(*(counts @ S.T).T), (2.5, 97.5))
        return x, lo, hi

    one = np.ones(len(R)); every = np.ones(len(R), bool)
    pc = lambda v: f"{100 * v[0]:.1f}% ({100 * v[1]:.1f} to {100 * v[2]:.1f})"
    share = lambda k, g=f: interval((g, one), lambda a, b: a / b, k)
    corr = lambda k, g=f, cc=c, nn=n: interval((g, one, cc, nn), corrected, k)

    P = T["planted"]
    level = {L: found([r for r in P if r["level"] == L]) for L in ("8.8", "5.8", "2.8", "")}
    hosts = len(level[""]); A, B = level["5.8"].mean(), level[""].mean()
    calibrated = hosts >= 100 and A >= .8 and B <= .1
    print(f"{recorder}: {len(R)} beginnings in {len({r['recording'] for r in R})} recordings, {len({r['recording'][:8] for r in R})} days, {len(weeks)} weeks")
    print(f"Calibration, {hosts} hosts: " + ", ".join(f"{L or 'nothing'} {int(v.sum())}/{len(v)} ({100 * v.mean():.1f}%)" for L, v in level.items()))
    print(f"Calibration {'holds' if calibrated else 'fails'}")

    x = corr(every)
    print(f"\nA faint train before: {int(f.sum())} of {len(R)}, {pc(share(every))}")
    print(f"12 and 16 degrees beside: {int(c.sum())} of {int(n.sum())}, {pc(interval((c, n), lambda a, b: a / b, every))}")
    print(f"Corrected share: {pc(x)}")
    v1 = "repeats" if x[0] >= .35 and x[1] >= .25 else "lower" if x[2] < .35 else "undecided"
    print(f"VOTE 1: {v1 if calibrated else 'search not calibrated here'}")

    r_s, o_s = f[rule].mean(), f[~rule].mean()
    gap = interval((f * rule, rule.astype(float), f * ~rule, (~rule).astype(float)), lambda a, b, c_, d: c_ / d - a / b, every)
    print(f"\nRule of use: {int(f[rule].sum())} of {rule.sum()}, {pc(share(rule))}; others {int(f[~rule].sum())} of {(~rule).sum()}, {pc(share(~rule))}; difference {pc(gap)}")
    v2 = rule.sum() >= 50 and r_s < .35 and o_s - r_s >= .15 and r_s <= .6 * o_s
    print(f"VOTE 2: {('carries over' if v2 else 'does not carry over') if calibrated else 'search not calibrated here'}")

    print("\nWithout a vote")
    for d in (12, 16, 20, 30):
        a, b = tally(near((d,))); print(f"  {d} degrees beside: {int(a.sum())} of {int(b.sum())}, {100 * a.sum() / b.sum():.1f}%")
    print(f"  turned 45 to 315 degrees: {int(sc.sum())} of {int(sn.sum())}, {100 * sc.sum() / sn.sum():.1f}%; corrected with these {pc(corr(every, f, sc, sn))}")
    for spot in (3.0, 8.0):
        g = found(R, spot); a, b = tally(side, spot)
        print(f"  within {spot:.0f} degrees: {pc(share(every, g))}; corrected with turned {pc(corr(every, g, a, b))}")

    s, o, l = num(H, "rhythm"), num(H, "swapped"), num(H, "later")
    ok = ~np.isnan(s) & ~np.isnan(o)
    s0, o0, l0 = np.where(ok, s, 0), np.where(ok, o, 0), np.nan_to_num(l)
    cols = (f, one, s0 * f, o0 * f, ok * f, l0, (~np.isnan(l)).astype(float))
    same = lambda F, N, S, O, M, L, Q: (S / M - O / M) / (L / Q - O / M)
    print(f"  same whale by rhythm: {pc(interval(cols, same, every))}, read in {int((ok & (f > 0)).sum())} of {int(f.sum())}; score {s[ok & (f > 0)].mean():+.2f}, moved {o[ok & (f > 0)].mean():+.2f}, cut {np.nanmean(l):+.2f}")
    print(f"  raw share times same whale: {pc(interval(cols, lambda F, N, *z: F / N * same(F, N, *z), every))}")

    heard = ((num(E, "planted_score") >= LIMIT) & (num(E, "planted_off") <= SPOT)).astype(float)
    print(f"  a train planted in that minute and direction is found in {int(heard.sum())} of {len(R)}, {100 * heard.mean():.1f}%")
    sperm = np.array([r["kind"] == "sperm" for r in K])
    blank = np.array([r["kind"] == "" for r in K])
    halves = np.array([r["half"] for r in R])
    month = np.array([r["recording"][:6] for r in R])
    size = np.bincount(wi); top = weeks[size.argmax()]
    extra = folder / "around-mean.csv"
    groups = [("not after a noise", ~noisy), ("after a noise", noisy), ("with a listener", listeners > 0), ("without a listener", listeners == 0),
              ("days of kind sperm", sperm), ("without days of empty kind", ~blank), ("pace under 1.2 s", pace < 1.2), ("odd weeks", halves == "odd"), ("even weeks", halves == "even"),
              (f"without the largest week ({size.max()} beginnings)", W != top),
              ("without July and August 2019", (month != "201907") & (month != "201908")) if recorder == "BLE2018-384" else ("without July and August 2020", (month != "202007") & (month != "202008"))]
    if extra.exists():
        m = {key(r): int(r["clicks_before"]) for r in csv.DictReader(open(extra))}
        groups.insert(6, ("at most 3 clicks round the mean direction", np.array([m[key(r)] <= 3 for r in R])))
    for name, k in groups:
        if k.any(): print(f"  {name}, {k.sum()}: raw {100 * f[k].mean():.1f}%, corrected {pc(corr(k))}")
    for mo in np.unique(month):
        k = month == mo; print(f"  month {mo}, {k.sum()}: raw {100 * f[k].mean():.1f}%, corrected {100 * corrected(f[k].sum(), k.sum(), c[k].sum(), n[k].sum()):.1f}%")
    wk = [corrected(f[W == w].sum(), (W == w).sum(), c[W == w].sum(), n[W == w].sum()) for w in weeks]
    print(f"  each week once: mean corrected share {100 * np.nanmean(wk):.1f}% over {np.isfinite(wk).sum()} weeks")
    for a, z in ((0, 14), (14, 16), (16, 18), (18, 22), (22, 99)):
        k = (loud >= a) & (loud < z)
        if k.any(): print(f"  loudness {a} to {z} dB, {k.sum()}: raw {pc(share(k))}, beside {100 * c[k].sum() / n[k].sum():.1f}%")


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0] if a else HERE / "results", a[1] if len(a) > 1 else "JAX2020-495")
