"""Deep own coda -> log time until the caller next reaches <=10 m.
Scorer for experiments/caller-deep-stay-plan.md.

    python3 -I experiments/caller_deep_stay.py RETAG.csv S06_DIR [EXTRA_SHA256_LIST] --dev
    python3 -I experiments/caller_deep_stay.py RETAG.csv S06_DIR [EXTRA_SHA256_LIST] --held

--dev  chooses the cue by leave-one-development-date-out and prints the
       frozen models. No held-out outcome is read.
--held repeats the choice, then scores the held-out tags once.
Depth processing, windows and exclusions come unchanged from caller_dive.py (#1937).
Prints S19A line numbers (header = line 1) and derived values only.
"""
import math
import os
import sys
from collections import defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import caller_dive as cd  # noqa: E402

DEEP = 100.0
RIVAL = ["depth", "vz", "pitch", "hspeed", "log_elapsed", "maxdepth"]
CUES = ["fast", "log_dur", "nclicks"]  # A, B, C in the plan; ties go to A


def events(tag, rows, rec, excluded, log):
    fs, depth, pitch, end, near, vstart = (rec[k] for k in
                                           ("fs", "depth", "pitch", "end", "near", "vstart"))
    out = []
    for c in rows:
        if not c["wearer"] or c["n"] < 5:
            continue
        i0 = round(c["t"] * fs)
        if i0 >= end or not np.isfinite(depth[i0]) or depth[i0] <= DEEP:
            continue
        log["eligible (wearer, >=5 clicks, deeper than 100 m, in window)"] += 1
        if c["line"] in excluded:
            log["excluded: conflict or cross-tag double credit"] += 1
            continue
        i6, i1 = round((c["t"] - 6) * fs), round((c["t"] - 1) * fs)
        if i6 < 0 or not (np.isfinite(depth[i6]) and np.isfinite(depth[i1])):
            log["excluded: no depth 6 s before"] += 1
            continue
        exc = int(np.searchsorted(vstart, i0))
        if exc >= len(vstart):
            log["excluded: censored (no surface visit before window end)"] += 1
            continue
        R = (vstart[exc] - i0) / fs
        vz = (depth[i1] - depth[i6]) / 5
        th = float(np.nanmean(pitch[i6:i1 + 1]))
        h = min(4.0, abs(vz) * abs(math.cos(th)) / max(abs(math.sin(th)), math.sin(math.radians(20))))
        before = np.flatnonzero(near[:i0 + 1])
        last = int(before[-1]) if len(before) else 0
        elapsed = (i0 - last) / fs
        span5 = sum(c["ici"][:4])
        dur = sum(c["ici"])
        lo = vstart[exc - 1] / fs if exc > 0 else 0.0
        out.append({"tag": tag, "line": c["line"], "fast": int(span5 < 0.5),
                    "log_dur": math.log(dur), "nclicks": float(c["n"]),
                    "depth": float(depth[i0]), "vz": vz, "pitch": th, "hspeed": h,
                    "log_elapsed": math.log1p(elapsed),
                    "maxdepth": float(np.nanmax(depth[last:i0 + 1])),
                    "R": R, "y": math.log(R), "exc": (tag, exc),
                    "span_lo": lo, "span_hi": vstart[exc] / fs})
    return out


def fit(ev, cols, lam=1.0):
    w = cd.exc_weights(ev)
    X, mu, sd = cd.design(ev, cols, w=w)
    y = np.array([e["y"] for e in ev])
    P = np.eye(X.shape[1]) * lam
    P[0, 0] = 0.0
    b = np.linalg.solve(X.T @ (w[:, None] * X) + P, X.T @ (w * y))
    return {"b": b, "mu": mu, "sd": sd, "cols": cols}


def sqerr(m, ev):
    X, _, _ = cd.design(ev, m["cols"], m["mu"], m["sd"])
    return (np.array([e["y"] for e in ev]) - X @ m["b"]) ** 2


def exc_gain(r, f, ev):
    er, ef = cd.exc_mean(ev, sqerr(r, ev)), cd.exc_mean(ev, sqerr(f, ev))
    return er, ef


def choose_cue(dev, meta):
    dates = sorted({meta[e["tag"]][0] for e in dev})
    means = {}
    print("\nDEVELOPMENT leave-one-date-out (chooses the cue)")
    for cue in CUES:
        gains = []
        for d in dates:
            tr = [e for e in dev if meta[e["tag"]][0] != d]
            te = [e for e in dev if meta[e["tag"]][0] == d]
            if not te:
                continue
            r, f = fit(tr, RIVAL), fit(tr, RIVAL + [cue])
            er, ef = exc_gain(r, f, te)
            gains.append(float(np.mean([er[k] - ef[k] for k in er])))
        means[cue] = float(np.mean(gains))
        print(f"  {cue}: date gains " + " ".join(f"{g:+.4f}" for g in gains) +
              f" | mean {means[cue]:+.5f}, positive {sum(g > 0 for g in gains)}/{len(gains)}")
    best = max(CUES, key=lambda c: (means[c], -CUES.index(c)))
    print(f"  chosen cue: {best}")
    return best


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    mode = [a for a in sys.argv[1:] if a.startswith("--")]
    known = cd.known_hashes(args[2] if len(args) > 2 else None)
    rows, meta = cd.load_rows(args[0])
    if "--corrected-clock" in mode:
        # Post hoc (added after the held-out result): same-date offsets from shared
        # clicks (T-1229), copied from caller_dive_review.py SHARED, replace TagOnTime
        # for the double-credit rule and the clusters.
        for tag, (ref, off) in {"sw078b": ("sw078a", 1224.22), "sw078c": ("sw078a", 2466.84),
                                "sw090b": ("sw090a", 1449.72)}.items():
            meta[tag] = [meta[tag][0], meta[ref][1] + off]
        print("post hoc: corrected same-date clock for 078a/b/c and 090a/b")
    tags = cd.DEV_TAGS + cd.HELD_TAGS
    excluded = cd.cross_duplicates(rows, meta, tags)
    log = defaultdict(int)
    ev = {}
    for tag in tags:
        rec = cd.load_tag(args[1], tag, known)
        tlog = defaultdict(int)
        ev[tag] = events(tag, rows[tag], rec, excluded | cd.conflicts(rows[tag]), tlog)
        for k, v in tlog.items():
            log[k] += v
        split = "dev " if tag in cd.DEV_TAGS else "held"
        print(f"{split} {meta[tag][0]} {tag} {rec['file']} eligible "
              f"{tlog['eligible (wearer, >=5 clicks, deeper than 100 m, in window)']} scored {len(ev[tag])} "
              f"excursions {len({e['exc'] for e in ev[tag]})} "
              f"censored {tlog['excluded: censored (no surface visit before window end)']}")
    for part, tl in (("dev", cd.DEV_TAGS), ("held", cd.HELD_TAGS)):
        print(f"funnel {part}: eligible {sum(len(ev[t]) for t in tl)} scored")
    print("funnel (all tags): " + "; ".join(f"{k} {v}" for k, v in log.items() if v))
    dev = [e for t in cd.DEV_TAGS for e in ev[t]]
    print(f"development: {len(dev)} codas, {len({e['exc'] for e in dev})} excursions")
    cue = choose_cue(dev, meta)
    rival, full = fit(dev, RIVAL), fit(dev, RIVAL + [cue])
    cd.show_model(rival, "frozen rival")
    cd.show_model(full, "frozen rival+cue")
    if "--dev" in mode:
        return
    held = [e for t in cd.HELD_TAGS for e in ev[t]]
    er, ef = exc_gain(rival, full, held)
    excs = sorted(er)
    gain = float(np.mean([er[k] - ef[k] for k in excs]))
    dates = sorted({meta[k[0]][0] for k in excs})
    yb = np.mean([e["y"] for e in dev])
    e0 = cd.exc_mean(held, [(e["y"] - yb) ** 2 for e in held])
    print(f"\nHELD-OUT (deciding): {len(held)} codas, {len(excs)} excursions, {len(dates)} dates")
    print(f"  excursion-mean squared error of ln R: intercept-only {np.mean(list(e0.values())):.5f}  "
          f"rival {np.mean([er[k] for k in excs]):.5f}  rival+{cue} {np.mean([ef[k] for k in excs]):.5f}  "
          f"gain {gain:+.5f}")
    per = {}
    for d in dates:
        ks = [k for k in excs if meta[k[0]][0] == d]
        per[d] = float(np.mean([er[k] - ef[k] for k in ks]))
        print(f"    {d}: {len(ks)} excursions, {sum(1 for e in held if meta[e['tag']][0] == d)} codas, "
              f"gain {per[d]:+.5f}")
    cl = cd.clusters(held, meta)
    groups = defaultdict(list)
    for k in excs:
        groups[cl[k]].append(er[k] - ef[k])
    gl = list(groups.values())
    rng = np.random.default_rng(0)
    reps = []
    for _ in range(2000):
        pick = rng.integers(0, len(gl), len(gl))
        reps.append(np.mean([v for i in pick for v in gl[i]]))
    lo, hi = np.percentile(reps, [2.5, 97.5])
    print(f"  clusters {len(gl)}; bootstrap 95% interval {lo:+.5f} .. {hi:+.5f}")
    npos = sum(v > 0 for v in per.values())
    c1, c2, c3 = gain > 0, lo > 0, npos > len(per) / 2
    print(f"  criteria: gain>0 {c1}, lower bound>0 {c2}, dates positive {npos}/{len(per)} {c3}")
    if not c1:
        v = "FAILED"
    elif len(dates) < 3 or len(excs) < 10:
        v = "INCONCLUSIVE (too few held-out dates or excursions)"
    elif c2 and c3:
        v = "HELD"
    else:
        v = "INCONCLUSIVE"
    print(f"  VERDICT: {v}")
    print("\nnot deciding:")
    ks = [k for k in excs if meta[k[0]][0] != "2015-04-01"]
    if ks:
        print(f"  without 2015-04-01: gain {np.mean([er[k] - ef[k] for k in ks]):+.5f} ({len(ks)} excursions)")
    # Post hoc after independent review: leave each held-out date out, and drop
    # the held-out tags of whales also tagged on a development date (S19A Name:
    # TBB = sw119b/sw091a/sw097a, JOCASTA = sw114b/sw133a).
    for d in dates:
        ks = [k for k in excs if meta[k[0]][0] != d]
        print(f"  post hoc, without {d}: gain {np.mean([er[k] - ef[k] for k in ks]):+.5f} "
              f"({len(ks)} excursions, dates positive {sum(per[x] > 0 for x in per if x != d)}/{len(per) - 1})")
    ks = [k for k in excs if k[0] not in ("sw091a", "sw097a", "sw133a")]
    print(f"  post hoc, whales not tagged on a development date: gain "
          f"{np.mean([er[k] - ef[k] for k in ks]):+.5f} ({len(ks)} excursions)")
    na = [e for e in held if e["vz"] >= -0.5]
    if na:
        a, b = exc_gain(rival, full, na)
        print(f"  codas not ascending (vz >= -0.5 m/s): {len(na)} codas, {len(a)} excursions, "
              f"gain {np.mean([a[k] - b[k] for k in a]):+.5f}")
    sr, sf = sqerr(rival, held), sqerr(full, held)
    order = np.argsort(sr - sf)
    print("  largest held-out costs (line tag depth vz cue R_s sqerr_rival sqerr_full):")
    for i in order[:5]:
        e = held[i]
        print(f"    {e['line']} {e['tag']} {e['depth']:.0f} {e['vz']:+.2f} {e[cue]:.3f} {e['R']:.0f} "
              f"{sr[i]:.3f} {sf[i]:.3f}")
    print("  largest held-out gains:")
    for i in order[::-1][:5]:
        e = held[i]
        print(f"    {e['line']} {e['tag']} {e['depth']:.0f} {e['vz']:+.2f} {e[cue]:.3f} {e['R']:.0f} "
              f"{sr[i]:.3f} {sf[i]:.3f}")


if __name__ == "__main__":
    main()
