"""Post hoc rerun of caller_deep_stay.py with returns censored outside documented wear.
Asked for in the review of #3254. The planned run, its scorer and the plan are unchanged.

    python3 -I experiments/caller_deep_stay_wear.py RETAG.csv S06_DIR [EXTRA_SHA256_LIST]

Wear times come from behaviour-labels/deployments.csv (seconds = sensor sample / rate).
A coda counts only if the tag was on the whale, and its return only if the first 5 s of
the surface visit end before the documented end of wear. Time since the surface counts only
from a surface sample on the whale. Everything else is imported from the planned scorer.
Prints S19A line numbers, tag names and derived values only.
"""
import copy
import csv
import math
import os
import sys
from collections import defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import caller_deep_stay as ds  # noqa: E402
import caller_deep_stay_review as rv  # noqa: E402
import caller_dive as cd  # noqa: E402

# Ends of wear in tools/s06.py (END), typed from it: second source for the same tags.
END2 = {"sw106a": 30625, "sw106b": 32120, "sw114b": 23360, "sw119a": 33440, "sw119b": 31580,
        "sw061b": 26800, "sw078a": 35570, "sw085a": 34230, "sw090b": 32480, "sw091a": 31520,
        "sw091b": 29540, "sw097a": 23060, "sw100b": 33920, "sw133a": 22280, "sw078c": 36143,
        "sw090a": 36851, "sw100a": 20510, "sw103a": 22118, "sw115b": 3220, "sw134a": 13510}
SHARED = {"sw078b": ("sw078a", 1224.22), "sw078c": ("sw078a", 2466.84), "sw090b": ("sw090a", 1449.72)}
SKIP = {"sw091a": 6432, "sw078c": 16346}  # sensor second at which the record skips time


def wear_table():
    w = {}
    with open(os.path.join(HERE, "behaviour-labels", "deployments.csv"), newline="") as fh:
        for r in csv.DictReader(fh):
            w["sw" + r["tag"].split("_")[1]] = (float(r["on_whale_s"]), float(r["off_whale_s"]))
    return w


def cut(rec, on, off):
    """The planned record, seen only from on to off (sensor seconds)."""
    fs, r = rec["fs"], dict(rec)
    r["end"] = min(rec["end"], int(off * fs))
    a, L5 = math.ceil(on * fs), round(5 * fs)
    r["near"] = rec["near"][:r["end"]].copy()
    r["near"][:a] = False
    v = rec["vstart"]
    r["vstart"] = v[(v >= a) & (v + L5 <= r["end"])]
    r["on"] = a
    return r


def build(rows, meta, recs, tags, wear, shift=None):
    """events() of the planned scorer on cut records; shift: seconds taken off coda times
    after the skip before looking up the sensors."""
    excluded = cd.cross_duplicates(rows, meta, tags)
    ev, log = {}, {}
    for t in tags:
        rr = rows[t]
        ex = excluded | cd.conflicts(rr)
        if shift and t in shift:
            rr = [dict(c, t=c["t"] - shift[t]) if c["t"] > SKIP[t] else c for c in rr]
        rec = recs[t]
        n = defaultdict(int)
        if wear:
            on, off = wear[t]
            rec = cut(rec, on, off)
            fs = rec["fs"]
            keep = []
            for c in rr:
                i = round(c["t"] * fs)
                deep = c["wearer"] and c["n"] >= 5 and i < recs[t]["end"] and recs[t]["depth"][i] > ds.DEEP
                if deep and c["line"] not in ex:
                    if i < rec["on"]:
                        n["before wear"] += 1
                        continue
                    if i >= rec["end"]:
                        n["after wear"] += 1
                        continue
                    if not rec["near"][:i + 1].any():
                        n["no surface on the whale before it"] += 1
                        continue
                keep.append(c)
            rr = keep
        ev[t] = ds.events(t, rr, rec, ex, n)
        n["censored"] = n["excluded: censored (no surface visit before window end)"]
        log[t] = n
    return ev, log


def score(ev, meta, cue=None, quiet=False, drop=()):
    dev = [e for t in cd.DEV_TAGS for e in ev[t]]
    held = [e for t in cd.HELD_TAGS if t not in drop for e in ev[t]]
    if cue is None:
        if quiet:
            sys.stdout.flush()
            so, sys.stdout = sys.stdout, open(os.devnull, "w")
        try:
            cue = ds.choose_cue(dev, meta)
        finally:
            if quiet:
                sys.stdout.close()
                sys.stdout = so
    r, f = ds.fit(dev, ds.RIVAL), ds.fit(dev, ds.RIVAL + [cue])
    er, ef = ds.exc_gain(r, f, held)
    g = {k: er[k] - ef[k] for k in er}
    per = defaultdict(list)
    for k in sorted(g):
        per[meta[k[0]][0]].append(g[k])
    per = {d: float(np.mean(v)) for d, v in per.items()}
    cl, groups = cd.clusters(held, meta), defaultdict(list)
    for k in sorted(g):
        groups[cl[k]].append(g[k])
    gl, rng = list(groups.values()), np.random.default_rng(0)
    reps = [np.mean([v for i in rng.integers(0, len(gl), len(gl)) for v in gl[i]]) for _ in range(2000)]
    lo, hi = np.percentile(reps, [2.5, 97.5])
    gain, npos = float(np.mean(list(g.values()))), sum(v > 0 for v in per.values())
    if gain <= 0:
        verdict = "FAILED"
    elif len(per) < 3 or len(g) < 10:
        verdict = "INCONCLUSIVE (too few)"
    else:
        verdict = "HELD" if lo > 0 and npos > len(per) / 2 else "INCONCLUSIVE"
    return dict(dev=dev, held=held, cue=cue, r=r, f=f, g=g, er=er, ef=ef, per=per, ncl=len(gl), lo=lo, hi=hi,
                gain=gain, npos=npos, verdict=verdict)


def line(name, s):
    print(f"{name}: dev {len(s['dev'])}/{len({e['exc'] for e in s['dev']})}, held {len(s['held'])} codas "
          f"{len(s['g'])} excursions {len(s['per'])} dates {s['ncl']} clusters | cue {s['cue']} "
          f"{s['f']['b'][-1]:+.3f} | rival {np.mean(list(s['er'].values())):.5f} with cue "
          f"{np.mean(list(s['ef'].values())):.5f} gain {s['gain']:+.5f} ({s['lo']:+.5f} .. {s['hi']:+.5f}) "
          f"dates {s['npos']}/{len(s['per'])} {s['verdict']}")


def main():
    args = sys.argv[1:]
    known = cd.known_hashes(args[2] if len(args) > 2 else None)
    rows, meta = cd.load_rows(args[0])
    tags = cd.DEV_TAGS + cd.HELD_TAGS
    recs = {t: cd.load_tag(args[1], t, known) for t in tags}
    wear = wear_table()

    ev0, _ = build(rows, meta, recs, tags, None)
    s0 = score(ev0, meta, quiet=True)
    line("PLANNED (unchanged)", s0)

    ev1, log = build(rows, meta, recs, tags, wear)
    print("\nWhat documented wear removes (tag: on..off s, window end of the planned run; codas):")
    for t in tags:
        lost = sorted({e["line"] for e in ev0[t]} - {e["line"] for e in ev1[t]})
        moved = [e["line"] for e in ev1[t] for o in ev0[t] if o["line"] == e["line"]
                 and (abs(o["R"] - e["R"]) > 1e-9 or abs(o["log_elapsed"] - e["log_elapsed"]) > 1e-9
                      or abs(o["maxdepth"] - e["maxdepth"]) > 1e-9)]
        if not ev0[t] and not lost:
            continue
        why = ", ".join(f"{k} {log[t][k]}" for k in ("before wear", "after wear", "no surface on the whale before it",
                                                      "censored") if log[t][k])
        print(f"  {t}: {wear[t][0]:.0f}..{wear[t][1]:.0f}, planned end {recs[t]['end'] / recs[t]['fs']:.0f}; "
              f"{len(ev0[t])} -> {len(ev1[t])}" + (f"; {why}" if why else "") + (f"; inputs changed {len(moved)}" if moved else ""))
        for k in sorted({e["exc"] for e in ev0[t] if e["line"] in lost}):
            es = [e for e in ev0[t] if e["exc"] == k]
            gg = f", planned gain {s0['g'][k]:+.5f}" if k in s0["g"] else ""
            print(f"      excursion returning at {es[0]['span_hi']:.1f} s: lines "
                  f"{', '.join(str(e['line']) for e in es)}{gg}")

    print()
    print("Cue choice again on the censored development codas:", end="")
    s1 = score(ev1, meta)
    line("\nWEAR (deployments.csv)", s1)
    for d, v in s1["per"].items():
        ks = [k for k in s1["g"] if meta[k[0]][0] == d]
        print(f"    {d}: {len(ks)} excursions, {sum(meta[e['tag']][0] == d for e in s1['held'])} codas, gain {v:+.5f}")
    print("  leave one held-out date out: " + "; ".join(
        f"without {d} {np.mean([v for k, v in s1['g'].items() if meta[k[0]][0] != d]):+.5f}" for d in s1["per"]))
    print("  leave one excursion out: gain from {:+.5f} to {:+.5f}".format(
        *(f(np.mean([v for q, v in s1["g"].items() if q != k]) for k in s1["g"]) for f in (min, max))))

    print("\nOther readings:")
    keep = {e["line"] for e in s1["held"]}
    evh = {t: ([e for e in ev0[t] if e["line"] in keep] if t in cd.HELD_TAGS else ev0[t]) for t in tags}
    line("  planned model, censored held-out codas only", score(evh, meta, cue=s0["cue"]))
    e2, _ = build(rows, meta, recs, tags, {t: (wear[t][0], END2[t] if t in END2 else wear[t][1]) for t in tags})
    line("  ends of wear from tools/s06.py", score(e2, meta, quiet=True))
    m2 = copy.deepcopy(meta)
    for t, (ref, off) in SHARED.items():
        m2[t] = [m2[t][0], m2[ref][1] + off]
    e3, _ = build(rows, m2, recs, tags, wear)
    line("  shared-click clocks for 078 and 090", score(e3, m2, quiet=True))
    line("  without the repeat whales (sw091a, sw097a, sw133a)", score(ev1, meta, quiet=True, drop=("sw091a", "sw097a", "sw133a")))

    print("\nThe page's other checks, planned run and within wear (both post hoc):")
    r1 = {t: cut(recs[t], *wear[t]) for t in tags}
    for name, ev, s, rr in (("planned", ev0, s0, recs), ("within wear", ev1, s1, r1)):
        dev, held, excs = s["dev"], s["held"], sorted(s["g"])
        lit = []
        for e in held:
            vs = rr[e["tag"]]["vstart"]
            st = vs[np.r_[True, np.diff(vs) > 1]]
            j = e["exc"][1]
            lit.append(dict(e, span_lo=float(st[st <= vs[j - 1]][-1]) / rr[e["tag"]]["fs"] if j > 0 else 0.0))
        n, lo, hi = rv.boot(excs, s["g"], cd.clusters(lit, meta))
        print(f"  {name}: clusters as the plan words them {n}, {lo:+.5f} .. {hi:+.5f}")
        q = rv.lodo(dev, meta, False)
        r, f = rv.fit(dev, ds.RIVAL, False), rv.fit(dev, ds.RIVAL + [s["cue"]], False)
        a, b = ds.exc_gain(r, f, held)
        print(f"    unweighted standardization: best on development {max(q, key=lambda c: q[c][0])}, "
              f"gain {np.mean([a[k] - b[k] for k in a]):+.5f}")
        nop = [c for c in ds.RIVAL if c not in ("pitch", "hspeed")]
        q = rv.lodo(dev, meta, True, nop)
        a, b = ds.exc_gain(ds.fit(dev, nop), ds.fit(dev, nop + [s["cue"]]), held)
        g = {k: a[k] - b[k] for k in a}
        n, lo, hi = rv.boot(sorted(g), g, cd.clusters(held, meta))
        dd = defaultdict(list)
        for k in g:
            dd[meta[k[0]][0]].append(g[k])
        print(f"    without the pitch columns: best on development {max(q, key=lambda c: q[c][0])}, gain "
              f"{np.mean(list(g.values())):+.5f} ({lo:+.5f} .. {hi:+.5f}), dates {sum(np.mean(v) > 0 for v in dd.values())}/{len(dd)}")
        na = [e for e in held if e["vz"] >= -0.5]
        a, b = ds.exc_gain(s["r"], s["f"], na)
        print(f"    codas not ascending: {len(na)} codas, {len(a)} excursions, gain {np.mean([a[k] - b[k] for k in a]):+.5f}")
        for lab, ks in (("printed by #876 (all tags but sw133a)", [k for k in excs if k[0] != "sw133a"]),
                        ("not printed by #876 (sw133a)", [k for k in excs if k[0] == "sw133a"])):
            print(f"    {lab}: {len(ks)} excursions, gain {np.mean([s['g'][k] for k in ks]):+.5f}")

    print(f"\nLongest time from a scored coda to a return within wear {max(e['R'] for t in tags for e in ev1[t]):.0f} s; "
          f"longest stay between two visits {max(e['span_hi'] - e['span_lo'] for t in tags for e in ev1[t]):.0f} s")
    print("\nBounds for the censored held-out excursions (return any time from the end of wear to 90 min after the coda):")
    fixed, lohi = [s1["g"][k] for k in s1["g"]], []
    for k in sorted({e["exc"] for e in s0["held"]}):
        es = [e for e in s0["held"] if e["exc"] == k]
        if any(e["line"] in keep for e in es):  # excursion numbers differ between runs, lines do not
            continue
        gs = []
        for frac in np.linspace(0, 1, 201):
            q = []
            for e in es:
                t = e["span_hi"] - e["R"]
                a = max(wear[e["tag"]][1] - t, 1.0)
                q.append(dict(e, y=math.log(a + frac * max(5400 - a, 0))))
            gs.append(float(np.mean(ds.sqerr(s1["r"], q) - ds.sqerr(s1["f"], q))))
        lohi.append((min(gs), max(gs)))
        t = [e["span_hi"] - e["R"] for e in es]
        print(f"  {k[0]}: {len(es)} codas, {wear[k[0]][1] - max(t):.0f} to {wear[k[0]][1] - min(t):.0f} s before the end "
              f"of wear; gain {min(gs):+.5f} to {max(gs):+.5f}")
    if lohi:
        n = len(fixed) + len(lohi)
        print(f"  mean over {n} excursions with them: {(sum(fixed) + sum(a for a, _ in lohi)) / n:+.5f} to "
              f"{(sum(fixed) + sum(b for _, b in lohi)) / n:+.5f}")

    print("\nAnnotation time and sensor time (sw091a skips 11.23 s at sensor second 6,432; sw078c skips 9 to 17 s at 16,346):")
    for t in SKIP:
        es = ev1[t]
        tt = [e["span_hi"] - e["R"] for e in es]
        lasts = [x - math.expm1(e["log_elapsed"]) for x, e in zip(tt, es)]
        print(f"  {t}: {len(es)} scored codas, {sum(x > SKIP[t] for x in tt)} after the skip; first at {min(tt):.0f} s; "
              f"time to the return spans the skip for {sum(x <= SKIP[t] < e['span_hi'] for x, e in zip(tt, es))}, "
              f"time since the surface for {sum(a <= SKIP[t] < x for a, x in zip(lasts, tt))}")
    for name, sh in (("sw091a -11.23 s", {"sw091a": 11.23}), ("sw078c -9 s", {"sw078c": 9.0}), ("sw078c -17 s", {"sw078c": 17.0}),
                     ("sw091a -11.23 s and sw078c -17 s", {"sw091a": 11.23, "sw078c": 17.0})):
        e4, _ = build(rows, meta, recs, tags, wear, shift=sh)
        line(f"  if annotations counted the skipped time, {name}", score(e4, meta, quiet=True))
    e5 = copy.deepcopy(ev1)
    n5 = 0
    for e in e5["sw091a"]:
        t = e["span_hi"] - e["R"]
        ago = math.expm1(e["log_elapsed"])
        if t - ago <= SKIP["sw091a"] < t:
            e["log_elapsed"], n5 = math.log1p(ago + 11.23), n5 + 1
    line(f"  annotations on the sensor clock, 11.23 s added to the time since the surface of {n5} sw091a codas",
         score(e5, meta, quiet=True))
    m3 = copy.deepcopy(meta)
    m3["sw091a"][1] += 11.23
    line("  clusters with sw091a's clock 11.23 s later", score(ev1, m3, quiet=True))


if __name__ == "__main__":
    main()
