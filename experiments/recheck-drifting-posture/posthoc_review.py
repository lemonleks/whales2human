"""POST HOC, written on 26 December 2026 after an independent review of this branch and after all other outputs were seen.
Decides nothing. It checks what the review questioned: 091a dive 2, the first window of B3, thin parts of dives, what the
filter r2 >= 0.80 hides, 133a dive 6 and 106b dive 4, the dives cut by the off time, the block clock of the 12.5 Hz tags,
later off times and wider ranges for few tags. recheck.py is imported unchanged, so this is no second implementation.

  python3 -I experiments/recheck-drifting-posture/posthoc_review.py --data D/S06 --out experiments/recheck-drifting-posture/posthoc_review.txt
"""
import argparse
import csv
import sys
from pathlib import Path

import numpy as np
from scipy.stats import norm, t as student

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recheck as rc  # noqa: E402

B3 = [("sw16_133a", 6), ("sw14_106b", 3), ("sw14_114b", 6), ("sw15_061b", 2), ("sw15_061b", 3), ("sw15_061b", 5), ("sw15_061c", 4),
      ("sw15_090a", 6), ("sw15_090a", 7), ("sw15_091a", 2), ("sw15_100a", 2), ("sw16_103a", 1), ("sw16_103a", 5)]
OUT = []


def say(s=""):
    OUT.append(s)
    print(s, flush=True)


def good_of(r, idx):
    return idx[r["good"][idx]]


def whole(r, idx, g=None):
    g = r["g"] if g is None else g
    k = good_of(r, idx)
    return rc.readable(g[k], r["v"][k])


def turn(r, idx):
    c = rc.unit(r["R"][idx][:, 0, :])
    return float(np.degrees(np.arccos(np.clip(c @ c.T, -1, 1).min())))


def windows(r, idx, least):
    """300 s windows moved by 60 s, as in B3: time, r2, nose, the file's nose, and both azimuths seen through C at mid-dive"""
    out, Rm = [], r["R"][idx[len(idx) // 2]]
    for s in range(0, len(idx) - 60 + 1, 12):
        w = good_of(r, idx[s:s + 60])
        nose, r2 = rc.fit_nose(r["g"][w], r["v"][w])
        if nose is None or not np.isfinite(r2) or r2 < least:
            continue
        mid = idx[s + 30]
        f = rc.unit(r["R"][mid][0])
        out.append(dict(t=float(r["t0"][mid]), r2=r2, nose=nose, file=f, az=float(rc.az(Rm @ nose)), az_file=float(rc.az(Rm @ f))))
    return out


def clipped(r):
    """dives by rule 2 of T-2647: the part of the dive between on_whale_s and off_whale_s, at least 100 blocks"""
    deep, out = np.r_[False, r["ok"] & (r["d"] > 10), False], []
    e = np.flatnonzero(np.diff(deep.astype(int)))
    for a, b in zip(e[::2], e[1::2]):
        k = np.arange(a, b)
        if (b - a) * rc.BLOCK_S > 300 and np.nanmax(r["d"][k]) > 200:
            k = k[r["onwhale"][k]]
            if len(k) >= 100:
                out.append(k)
    return out


def rows_of(R, k, tags, dives=rc.dives):
    rows = []
    for t in tags:
        for i, idx in enumerate(dives(R[t]), 1):
            if whole(R[t], idx)[0]:
                a, b = rc.parts_of(idx, k)
                o = rc.seen_said(R[t], idx, k)
                r2 = [rc.fit_nose(R[t]["g"][good_of(R[t], p)], R[t]["v"][good_of(R[t], p)])[1] for p in (a, b)]
                o.update(tag=t, dive=i, start=float(R[t]["t0"][idx[0]]), r2=r2)
                rows.append(o)
    return rows


def slope(rows, key="side"):
    e, c, n, m = rc.slope_ci(rows, "seen_" + key, "said_" + key)
    return "%+.3f (%+.3f to %+.3f), %d dives, %d tags" % (e, c[0], c[1], n, m)


def wide(rows, key="side", draws=20000, seed=2647):
    """the expanded percentile range of Hesterberg 2015 with the recipe of experiments/few-days (#2775)"""
    rows = [x for x in rows if "seen_" + key in x]
    tags = sorted({x["tag"] for x in rows})
    n, by = len(tags), {t: [(x["seen_" + key], x["said_" + key]) for x in rows if x["tag"] == t] for t in tags}
    tail = norm.cdf(-(n / (n - 1)) ** .5 * student.ppf(.975, n - 1))
    rng, bs = np.random.default_rng(seed), []
    for _ in range(draws):
        bs.append(rc.wmedian_slope(*zip(*[p for t in rng.choice(tags, n) for p in by[t]])))
    bs = np.array(bs)[np.isfinite(bs)]
    return "%+.3f to %+.3f with %d tags" % (*np.quantile(bs, [tail, 1 - tail]), n)


def real_clock(r, on, off):
    """a copy with true block times: round(5 fs) samples last 4.96 s at 12.5 Hz, where recheck.py counts 5 s"""
    q, sec = dict(r), r["n"] / r["fs"]
    q["t0"] = np.arange(r["N"]) * sec
    q["v"] = r["v"] * rc.BLOCK_S / sec
    q["onwhale"] = (q["t0"] >= on) & (q["t0"] + sec <= off)
    q["good"] = q["ok"] & np.isfinite(q["v"]) & q["onwhale"]
    return q


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    deploy = {row["tag"]: (float(row["on_whale_s"]), float(row["off_whale_s"]))
              for row in csv.DictReader(open(rc.ROOT / "experiments/behaviour-labels/deployments.csv"))}
    R = {rc.s06.tag_of(f): rc.load(f, deploy) for f in sorted(Path(a.data).glob("sw*prh*.mat"))}
    drift = [t for t, r in R.items() if any(turn(r, i) >= 5 for i in rc.dives(r))]
    still, used = [t for t in R if t not in drift], [t for t in drift if t not in rc.MIRRORED]
    say("POST HOC after review. %d files, %d drifting, %d used in R0" % (len(R), len(drift), len(used)))

    half, third = rows_of(R, 2, used), rows_of(R, 3, used)
    say()
    say("1. sw15_091a dive 2")
    for lab, rows in (("halves", half), ("thirds", third)):
        x = next(x for x in rows if x["tag"] == "sw15_091a" and x["dive"] == 2)
        say("  %s: seen %+.2f, said %+.2f, r2 of the two parts %.2f and %.2f" % (lab, x["seen_side"], x["said_side"], *x["r2"]))
    r = R["sw15_091a"]
    dl = rc.dives(r)
    others = rc.unit(np.mean([whole(r, dl[i])[1] for i in range(2, 8)], axis=0))
    w = windows(r, dl[1], .6)
    say("  the nose of dives 3 to 8 (mean) as the reference; whole-dive nose of dive 2 lies %.1f deg from it" % rc.angle(whole(r, dl[1])[1], others))
    say("   t_mid    r2  window to that nose  file to that nose  window to file  azimuth window  azimuth file")
    for x in w:
        say("  %6.0f  %4.2f  %19.1f  %17.1f  %14.1f  %14.1f  %12.1f" % (
            x["t"], x["r2"], rc.angle(x["nose"], others), rc.angle(x["file"], others), rc.angle(x["nose"], x["file"]), x["az"], x["az_file"]))
    d = np.array([rc.angle(x["nose"], others) for x in w])
    q = np.array([x["r2"] for x in w])
    say("  window to that nose: median %.1f, largest %.1f; windows with r2 >= 0.95 (%d of %d): median %.1f, largest %.1f" % (
        np.median(d), d.max(), (q >= .95).sum(), len(q), np.median(d[q >= .95]), d[q >= .95].max()))

    say()
    say("2. B3 label with another window as the reference (planned: the first window with r2 >= 0.6)")
    say("  tag        dive  r2 of planned reference  label  same label under the first eight used windows")
    for t, k in B3:
        r = R[t]
        idx = rc.dives(r)[k - 1]
        w = windows(r, idx, .6)
        t0, t1 = r["t0"][idx[0]], r["t0"][idx[-1]] + rc.BLOCK_S
        last = [x for x in w if x["t"] >= t0 + 2 * (t1 - t0) / 3]
        to_file = np.median([rc.angle(x["nose"], x["file"]) for x in last])
        lab = [bool(to_file < np.median([rc.angle(x["nose"], ref["nose"]) for x in last])) for ref in w[:8]]
        say("  %s %5d  %23.2f  %s  %d of %d%s" % (t, k, w[0]["r2"], "nearer the file " if lab[0] else "nearer the first", sum(x == lab[0] for x in lab), len(lab),
            "  (nearer the file under %s)" % ", ".join("%.0f s" % x["t"] for x, y in zip(w, lab) if y) if any(lab) else ""))

    say()
    say("3. How far does the nose turn through a dive in windows? Middle azimuth of the last third of the windows minus the first third")
    say("   Readable dives with at least nine windows; the files that do not drift are the measure")
    for least in (.8, .95):
        got = []
        for t, r in R.items():
            for k, idx in enumerate(rc.dives(r), 1):
                if not whole(r, idx)[0]:
                    continue
                w = windows(r, idx, least)
                n = len(w) // 3
                if len(w) >= 9:
                    f = lambda key: float(rc.wrap(np.median([x[key] for x in w[-n:]]) - np.median([x[key] for x in w[:n]])))
                    got.append((t, k, f("az"), f("az_file")))
        base = np.abs([x[2] for x in got if x[0] in still])
        say("  windows with r2 >= %.2f: %d dives on %d files without drift, turn median %.1f, 95th percentile %.1f, largest %.1f" % (
            least, len(base), len({x[0] for x in got if x[0] in still}), np.median(base), np.percentile(base, 95), base.max()))
        mine = [x for x in got if x[0] in drift and abs(x[3]) >= 8]
        for x in mine:
            say("    %s dive %d: nose %+.1f, file %+.1f; %d of %d dives without drift turn at least as far" % (*x, int((base >= abs(x[2])).sum()), len(base)))
        say("    these %d dives: nose turns the way of the file in %d, median nose/file %.2f" % (
            len(mine), sum(x[2] * x[3] > 0 for x in mine), np.median([x[2] / x[3] for x in mine])))

    say()
    say("4. How far is one window from the nose of its dive? Files without drift, readable dives")
    e = [(x["r2"], float(rc.angle(x["nose"], whole(R[t], idx)[1]))) for t in still for idx in rc.dives(R[t]) if whole(R[t], idx)[0] for x in windows(R[t], idx, .6)]
    for lo, hi in ((.6, .8), (.8, .95), (.95, 1.01)):
        z = np.array([x[1] for x in e if lo <= x[0] < hi])
        say("  r2 %.2f to %.2f: %4d windows, median %.1f, 90th percentile %.1f, over 20 deg %d, over 40 deg %d" % (
            lo, min(hi, 1), len(z), np.median(z), np.percentile(z, 90), (z > 20).sum(), (z > 40).sum()))

    say()
    say("5. Thirds with a poorly fitted part (r2 < 0.60)")
    for x in third:
        if min(x["r2"]) < .6:
            say("  %s dive %d: said %+.1f, seen %+.1f, r2 %.2f and %.2f" % (x["tag"], x["dive"], x["said_side"], x["seen_side"], *x["r2"]))
    fit = [x for x in third if min(x["r2"]) >= .6]
    say("  B1a, both parts r2 >= 0.60: %s" % slope(fit))
    say("  B1b, both parts r2 >= 0.60: %s" % slope([x for x in fit if x["tag"] not in rc.RULE_TAGS]))
    say("  smallest r2 of a half in R0: %.2f" % min(min(x["r2"]) for x in half))

    say()
    say("6. What would a real slide do to the filter (r2 >= 0.80, pieces within 10 deg)?")
    rows, lost = [], 0
    for t in used:
        r = R[t]
        for idx in rc.dives(r):
            if not whole(r, idx)[0]:
                continue
            C, mid = np.transpose(r["R"][idx], (0, 2, 1)), r["R"][idx[len(idx) // 2]]
            g = r["g"].copy()
            g[idx] = np.einsum("nij,jk,nk->ni", C, mid, r["g"][idx])
            lost += not whole(r, idx, g)[0]
            o = rc.seen_said(r, idx, 2, g=g)
            o.update(tag=t)
            rows.append(o)
    say("  the %d dives of R0, made to slide exactly as their files say: %d no longer readable, side slope %s" % (len(rows), lost, slope(rows)))
    rng = np.random.default_rng(3)
    for lo, hi in ((15, 30), (30, 60), (60, 90), (90, 180)):
        n = lost = 0
        for t in still:
            r = R[t]
            for idx in rc.dives(r):
                if not whole(r, idx)[0]:
                    continue
                for _ in range(4):
                    psi = rng.uniform(lo, hi) * rng.choice([-1, 1])
                    g = r["g"].copy()
                    Q = rc.rodrigues(r["R"][idx[len(idx) // 2]][2], np.radians(psi) * np.linspace(0, 1, len(idx)))
                    g[idx] = np.einsum("nij,nj->ni", Q, g[idx])
                    n += 1
                    lost += not whole(r, idx, g)[0]
        say("  real slides of %d to %d deg planted in the files without drift: %d of %d dives no longer readable" % (lo, hi, lost, n))

    say()
    say("7. The two dives in which the file turns by about 180 deg, against the dives around them (parts on the whale)")
    for t, k in (("sw16_133a", 6), ("sw14_106b", 4)):
        r, dl = R[t], clipped(R[t])
        N = {i: whole(r, idx) for i, idx in enumerate(dl, 1)}
        ok, _, r2 = N[k]
        say("  %s dive %d, from %.0f s, file turns %.0f deg: r2 %.2f, readable %s" % (t, k, r["t0"][dl[k - 1][0]], turn(r, dl[k - 1]), r2, ok))
        say("    nose of each other dive against the last one before it: " + ", ".join(
            "%d: %.1f%s" % (i, rc.angle(N[i][1], N[k - 1][1]), "" if N[i][0] else " (not readable)") for i in N if i != k))
    r, dl = R["sw16_133a"], clipped(R["sw16_133a"])
    o = rc.unit(np.mean([whole(r, dl[i])[1] for i in (0, 1, 2, 3, 4, 6)], axis=0))
    say("    133a dive 6, windows after 18,700 s, against the mean nose of the six other dives: " + ", ".join(
        "%.0f s %.1f (r2 %.2f)" % (x["t"], rc.angle(x["nose"], o), x["r2"]) for x in windows(r, dl[5], .6) if x["t"] > 18700))

    say()
    say("8. Dives cut by off_whale_s, the block clock, and later off times (R0, halves)")
    say("  as scored: %s" % slope(half))
    C = {t: real_clock(R[t], *deploy[t]) for t in R}
    say("  true block times (12.5 Hz: %s): %s" % (", ".join(t for t in R if R[t]["fs"] == 12.5), slope(rows_of(C, 2, used))))
    more = rows_of(C, 2, used, clipped)
    say("  and the part of a dive before off_whale_s kept, as in rule 2 of T-2647: %s" % slope(more))
    say("    added: " + ", ".join("%s from %.0f s said %+.1f seen %+.1f" % (x["tag"], x["start"], x["said_side"], x["seen_side"]) for x in more
                                 if (x["tag"], round(x["start"])) not in {(y["tag"], round(y["start"])) for y in rows_of(C, 2, used)}))
    say("  off times later by 1 to 288 s (the range of #2572), tried on every tag of R0, each second, true block times:")
    later = {}
    for t in used:
        on, off = deploy[t]
        n = [len(rc.dives(real_clock(R[t], on, off + s))) for s in range(289)]
        gain = [s for s in range(289) if n[s] != n[0]]
        if gain:
            later[t] = real_clock(R[t], on, off + 288)
        say("    %s: %s" % (t, "one more dive from %d s later on" % gain[0] if gain and n[-1] == n[0] + 1 else "same dives" if not gain else "changes %s" % sorted(set(n))))
    for ts in [[t] for t in later] + [list(later)]:
        say("    R0 with %s later: %s" % (" and ".join(ts), slope(rows_of({**C, **{t: later[t] for t in ts}}, 2, used))))

    say()
    say("9. Wider ranges for few tags (recipe of #2775), side slope unless named")
    norule = lambda rows: [x for x in rows if x["tag"] not in rc.RULE_TAGS]
    say("  R0 halves %s" % wide(half))
    say("  B1a thirds %s" % wide(third))
    say("  B1b halves %s" % wide(norule(half)))
    say("  B1b thirds %s; both parts r2 >= 0.60 %s" % (wide(norule(third)), wide(norule(fit))))
    say("  B2 accelerometer beats, halves %s; thirds %s" % (wide(half, "beat"), wide(third, "beat")))
    Path(a.out).write_text("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()
