"""Post hoc checks of caller_deep_stay.py, added after the second independent review.

Not in the plan. The verdict stays the one caller_deep_stay.py --held prints.

    python3 -I experiments/caller_deep_stay_review.py DIALOGUES.csv RETAG.csv S06_DIR experiments/w02-later.sha256

It imports the frozen scorer (caller_deep_stay.py, which imports caller_dive.py)
for this study's codas and excursions, and #876's merged scorer (w02_later.py)
for the trips #876 printed. Prints S19A line numbers, S01 dialogue row numbers
and derived values only.

1. #876 overlap. #876 printed, for the first eligible call of each excursion,
   the time from its fifth click to the next surface visit (--later on the
   dialogue tags, --a1 on sw103a). For each held-out excursion here, is its
   closing surface visit one of those?
2. Rules the plan text does not fix:
   a. clusters: the scorer starts an excursion at the last 5 s window start
      before the coda; the plan says "the interval between surface-visit starts";
   b. the weighting used to standardize the columns (the scorer weights each
      coda by 1/codas in its excursion; the plan does not say);
   c. development tags without a release flag in DEV_FLAGS.
3. Whales and callers: the S19A Name of each tag, and the median pulse
   interval (IPI) of the five largest held-out costs against the sw103a wearer.
4. Posture (added 25 December 2026): the rival refitted without the two columns
   that use S06 pitch (pitch, hspeed), since pitch drifts within dives on some
   tags (discoveries/drifting-posture.md upstream, #2647). Depth is not affected.
"""
import csv
import math
import os
import sys
from collections import defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import caller_dive as cd  # noqa: E402
import caller_deep_stay as ds  # noqa: E402
import w02_later as wl  # noqa: E402

CUE = "log_dur"  # the frozen development choice (caller-deep-stay-plan.md, dated notes)
COSTS = [3133, 3135, 3141, 3144, 3145]  # the five largest held-out costs (sw103a)


def study(retag, s06, known):
    rows, meta = cd.load_rows(retag)
    tags = cd.DEV_TAGS + cd.HELD_TAGS
    excluded = cd.cross_duplicates(rows, meta, tags)
    ev, recs = {}, {}
    for tag in tags:
        recs[tag] = cd.load_tag(s06, tag, known)
        ev[tag] = ds.events(tag, rows[tag], recs[tag], excluded | cd.conflicts(rows[tag]), defaultdict(int))
    return ev, recs, meta


def fit(ev, cols, weighted_std=True, lam=1.0):
    """ds.fit, with the column standardization either weighted (as the scorer) or not."""
    w = cd.exc_weights(ev)
    X, mu, sd = cd.design(ev, cols, w=w if weighted_std else None)
    y = np.array([e["y"] for e in ev])
    P = np.eye(X.shape[1]) * lam
    P[0, 0] = 0.0
    b = np.linalg.solve(X.T @ (w[:, None] * X) + P, X.T @ (w * y))
    return {"b": b, "mu": mu, "sd": sd, "cols": cols}


def boot(excs, d, cl):
    """The scorer's cluster bootstrap (2000 draws, seed 0), for a given cluster map."""
    groups = defaultdict(list)
    for k in excs:
        groups[cl[k]].append(d[k])
    gl = list(groups.values())
    rng = np.random.default_rng(0)
    reps = []
    for _ in range(2000):
        pick = rng.integers(0, len(gl), len(gl))
        reps.append(np.mean([v for i in pick for v in gl[i]]))
    lo, hi = np.percentile(reps, [2.5, 97.5])
    return len(gl), lo, hi


def lodo(dev, meta, weighted_std, rival=ds.RIVAL):
    dates = sorted({meta[e["tag"]][0] for e in dev})
    out = {}
    for cue in ds.CUES:
        gains = []
        for dt in dates:
            tr = [e for e in dev if meta[e["tag"]][0] != dt]
            te = [e for e in dev if meta[e["tag"]][0] == dt]
            r, f = fit(tr, rival, weighted_std), fit(tr, rival + [cue], weighted_std)
            er, ef = ds.exc_gain(r, f, te)
            gains.append(float(np.mean([er[k] - ef[k] for k in er])))
        out[cue] = (float(np.mean(gains)), sum(g > 0 for g in gains), len(gains))
    return out


def trips_876(dialogues, retag, s06, known):
    """#876's trips, selected by its own merged code (w02_later.py --later and --a1)."""
    dates = wl.tag_dates(retag)
    calls = wl.load_calls(dialogues, set(wl.LATER_TAGS))
    deps = {t: wl.load_depth(s06, t, False) for t in wl.LATER_TAGS}
    later, _ = wl.events(calls, deps, wl.LATER_TAGS, dates,
                         wl.duplicates(calls, wl.LATER_TAGS, dates) | wl.conflicts(calls))
    c103 = wl.load_s19a_calls(retag, "sw103a")
    d103 = {"sw103a": wl.load_depth(s06, "sw103a", False)}
    a1, _ = wl.events(c103, d103, ["sw103a"], dates, wl.conflicts(c103))
    out = []
    for src, evs, cs, dp in (("--later dialogue row", later, calls, deps), ("--a1 S19A line", a1, c103, d103)):
        for r in dp.values():
            if known.get(r["file"]) != r["sha"]:
                raise SystemExit(f"{r['file']}: checksum not verified")
        byrow = {c["row"]: c for v in cs.values() for c in v}
        for e in evs:
            c, fs = byrow[e["dialogue_row"]], dp[e["tag"]]["fs"]
            fifth = math.floor(fs * (c["t"] + e["span"]))
            out.append({"src": src, "tag": e["tag"], "row": e["dialogue_row"], "ret": e["return_min"],
                        "visit": fifth / fs + e["return_min"] * 60})
    return out


def names_and_ipi(retag):
    name, ipi, focal = {}, {}, defaultdict(list)
    with open(retag, newline="", encoding="utf-8-sig") as fh:
        for line, r in enumerate(csv.DictReader(fh), start=2):
            name.setdefault(r["Tag"], r["Name"])
            if r["Tag"] != "sw103a":
                continue
            vals = [float(r[k]) for k in r if k.startswith("IPI") and r[k] not in ("", "nan", "NaN")]
            vals = [v for v in vals if v > 0]
            m = float(np.median(vals)) if vals else math.nan
            ipi[line] = m
            if r["Focal"] not in ("", "nan", "NaN") and float(r["Focal"]) == 1 and vals:
                focal["sw103a"].append(m)
    return name, ipi, focal["sw103a"]


def main():
    dialogues, retag, s06 = sys.argv[1:4]
    known = cd.known_hashes(sys.argv[4] if len(sys.argv) > 4 else None)
    ev, recs, meta = study(retag, s06, known)
    dev = [e for t in cd.DEV_TAGS for e in ev[t]]
    held = [e for t in cd.HELD_TAGS for e in ev[t]]
    rival, full = fit(dev, ds.RIVAL), fit(dev, ds.RIVAL + [CUE])
    er, ef = ds.exc_gain(rival, full, held)
    excs = sorted(er)
    d = {k: er[k] - ef[k] for k in excs}
    n_codas = defaultdict(int)
    end = {}
    for e in held:
        n_codas[e["exc"]] += 1
        end[e["exc"]] = e["span_hi"]
    print("post hoc after the second independent review; the verdict is caller_deep_stay.py --held")
    print(f"check: held-out {len(held)} codas, {len(excs)} excursions, gain "
          f"{np.mean(list(d.values())):+.5f} (planned run: 128, 18, -0.01402)")

    print("\n1. #876 overlap (excursion = tag and the start of its closing surface visit, s)")
    trips = trips_876(dialogues, retag, s06, known)
    used = set()
    hit = []
    for k in excs:
        m = [i for i, t in enumerate(trips) if t["tag"] == k[0] and abs(t["visit"] - end[k]) <= 6]
        if m:
            t = trips[m[0]]
            used.add(m[0])
            hit.append(k)
            print(f"  {k[0]} closing visit {end[k]:.0f} s, {n_codas[k]} codas, gain {d[k]:+.5f}: "
                  f"#876 {t['src']} {t['row']}, printed return {t['ret']:.1f} min, "
                  f"visit differs by {t['visit'] - end[k]:+.1f} s")
        else:
            print(f"  {k[0]} closing visit {end[k]:.0f} s, {n_codas[k]} codas, gain {d[k]:+.5f}: not printed by #876")
    miss = [k for k in excs if k not in hit]
    print(f"  excursions whose closing visit #876 printed: {len(hit)}/{len(excs)} "
          f"({sum(n_codas[k] for k in hit)} of {len(held)} codas); gain over them "
          f"{np.mean([d[k] for k in hit]):+.5f}")
    print(f"  not printed: {len(miss)} ({', '.join(sorted({k[0] for k in miss}))}; "
          f"{sum(n_codas[k] for k in miss)} codas); gain over them {np.mean([d[k] for k in miss]):+.5f}")
    print("  #876 trips that close no excursion scored here: " +
          "; ".join(f"{t['tag']} {t['row']}" for i, t in enumerate(trips) if i not in used))

    print("\n2a. clusters for the bootstrap")
    n, lo, hi = boot(excs, d, cd.clusters(held, meta))
    print(f"  scorer (excursion from the last 5 s window start before the coda): {n} clusters, {lo:+.5f} .. {hi:+.5f}")
    lit = []
    for e in held:
        vs = recs[e["tag"]]["vstart"]
        starts = vs[np.r_[True, np.diff(vs) > 1]]  # first sample of each run of >= 5 s at <= 10 m
        j = e["exc"][1]
        lo_s = float(starts[starts <= vs[j - 1]][-1]) / recs[e["tag"]]["fs"] if j > 0 else 0.0
        lit.append(dict(e, span_lo=lo_s))
    n, lo, hi = boot(excs, d, cd.clusters(lit, meta))
    print(f"  plan text (interval between surface-visit starts): {n} clusters, {lo:+.5f} .. {hi:+.5f}")

    print("\n2b. weighting of the column standardization")
    for wstd, label in ((True, "excursion-weighted (scorer)"), (False, "unweighted")):
        lo_ = lodo(dev, meta, wstd)
        r, f = fit(dev, ds.RIVAL, wstd), fit(dev, ds.RIVAL + [CUE], wstd)
        a, b = ds.exc_gain(r, f, held)
        print(f"  {label}: development " + ", ".join(f"{c} {m:+.5f} ({p}/{n_})" for c, (m, p, n_) in lo_.items()) +
              f"; {CUE} coefficient {f['b'][-1]:+.3f}; held-out gain {np.mean([a[k] - b[k] for k in a]):+.5f}")

    print("\n2c. development tags without a release flag (window ends 60 s after the last sample deeper than 10 m)")
    nf = [t for t in cd.DEV_TAGS if t not in cd.DEV_FLAGS]
    sub = [e for e in dev if e["tag"] not in cd.DEV_FLAGS]
    print(f"  {', '.join(nf)}: {len(sub)} of {len(dev)} development codas, "
          f"{len({e['exc'] for e in sub})} of {len({e['exc'] for e in dev})} excursions")

    print("\n3. whales and callers (S19A Name, median IPI in ms)")
    name, ipi, foc = names_and_ipi(retag)
    for part, tl in (("development", cd.DEV_TAGS), ("held out", cd.HELD_TAGS)):
        print(f"  {part}: " + ", ".join(f"{t} {name.get(t, '?')}" for t in tl))
    both = sorted({name[t] for t in cd.DEV_TAGS} & {name[t] for t in cd.HELD_TAGS})
    print(f"  names in both splits: {', '.join(both)}; sw103a is {name['sw103a']}")
    print(f"  sw103a wearer codas (Focal 1) with IPI: {len(foc)}, median of medians {np.median(foc):.2f} ms "
          f"(10th-90th percentile {np.percentile(foc, 10):.2f}-{np.percentile(foc, 90):.2f})")
    print("  largest held-out costs: " + ", ".join(f"line {ln} {ipi[ln]:.2f} ms" for ln in COSTS))

    print("\n4. posture: rival without the pitch columns (pitch, hspeed)")
    nop = [c for c in ds.RIVAL if c not in ("pitch", "hspeed")]
    lo_ = lodo(dev, meta, True, nop)
    best = max(ds.CUES, key=lambda c: (lo_[c][0], -ds.CUES.index(c)))
    print("  development " + ", ".join(f"{c} {m:+.5f} ({p}/{n_})" for c, (m, p, n_) in lo_.items()) +
          f"; chosen {best}")
    for cue in dict.fromkeys([CUE, best]):
        r, f = fit(dev, nop), fit(dev, nop + [cue])
        a, b = ds.exc_gain(r, f, held)
        dd = {k: a[k] - b[k] for k in a}
        n, lo, hi = boot(sorted(dd), dd, cd.clusters(held, meta))
        print(f"  {cue}: rival {np.mean(list(a.values())):.5f}, with cue {np.mean(list(b.values())):.5f}, "
              f"gain {np.mean(list(dd.values())):+.5f}, {n} clusters {lo:+.5f} .. {hi:+.5f}")


if __name__ == "__main__":
    main()
