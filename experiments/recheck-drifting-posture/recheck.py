"""Independent re-check of T-2647 (drifting posture), written from experiments/recheck-drifting-posture/plan.md.

Does not import or read the programs of experiments/nose-axis. Uses tools/s06.py only to mend depth faults and cut the end.

  python3 -I experiments/recheck-drifting-posture/recheck.py --data D/S06 --out experiments/recheck-drifting-posture/results.txt
"""
import argparse
import csv
import sys
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfiltfilt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import s06  # noqa: E402

BLOCK_S = 5.0
RULE_TAGS = {"sw15_061b", "sw15_061c", "sw16_115b", "sw16_134a"}
MIRRORED = {"sw14_106b", "sw14_114b"}
LINE_T2647 = {"side": 0.34, "up": 0.40, "beat": 0.52}


def unit(x):
    return x / np.linalg.norm(x, axis=-1, keepdims=True)


def angle(u, v):
    return np.degrees(np.arccos(np.clip(np.sum(unit(u) * unit(v), axis=-1), -1, 1)))


def wrap(a):
    return (a + 180.0) % 360.0 - 180.0


def kabsch(a1, a2, b1, b2):
    """rotation R per block with R a ~ b for the two vector pairs (rows). Returns (n,3,3)."""
    H = a1[:, :, None] * b1[:, None, :] + a2[:, :, None] * b2[:, None, :]
    U, _, Vt = np.linalg.svd(H)
    d = np.sign(np.linalg.det(np.einsum("nij,njk->nik", np.transpose(Vt, (0, 2, 1)), np.transpose(U, (0, 2, 1)))))
    D = np.zeros_like(H)
    D[:, 0, 0] = 1
    D[:, 1, 1] = 1
    D[:, 2, 2] = d
    return np.einsum("nji,njk,nlk->nil", Vt, D, U)


def rodrigues(axis, ang):
    """rotation matrices (n,3,3) about unit axis (3,) by angles ang (n,) in radians"""
    k = unit(np.asarray(axis, float))
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    s, c = np.sin(ang)[:, None, None], np.cos(ang)[:, None, None]
    return np.eye(3)[None] + s * K[None] + (1 - c) * (K @ K)[None]


def load(path, deploy):
    tag = s06.tag_of(path)
    m = s06.loadmat(str(path), repair=("faults", "end"))
    fs = float(np.ravel(m["fs"])[0])
    n = round(BLOCK_S * fs)
    p = np.ravel(m["p"]).astype(float)
    N = len(p) // n
    def blk(x):
        x = np.asarray(x, float)[: N * n]
        return x.reshape(N, n, -1).mean(axis=1) if x.ndim == 2 else x.reshape(N, n).mean(axis=1)
    d = blk(p)
    A, Aw, M, Mw = (blk(m[k]) for k in ("A", "Aw", "M", "Mw"))
    ok = np.isfinite(d) & np.all(np.isfinite(np.hstack([A, Aw, M, Mw])), axis=1)
    v = np.full(N, np.nan)
    v[1:-1] = -(d[2:] - d[:-2]) / (2 * BLOCK_S)
    v[1:-1][~(ok[2:] & ok[:-2])] = np.nan
    t0 = np.arange(N) * BLOCK_S
    on, off = deploy[tag]
    onwhale = (t0 >= on) & (t0 + BLOCK_S <= off)
    good = ok & np.isfinite(v) & onwhale
    R = np.full((N, 3, 3), np.nan)
    gi = np.where(ok)[0]
    R[gi] = kabsch(unit(A[gi]), unit(M[gi]), unit(Aw[gi]), unit(Mw[gi]))
    g = np.full((N, 3), np.nan)
    g[ok] = unit(A[ok])
    kres = float(np.median(np.concatenate([angle(np.einsum("nij,nj->ni", R[gi], unit(A[gi])), Aw[gi]),
                                           angle(np.einsum("nij,nj->ni", R[gi], unit(M[gi])), Mw[gi])])))
    # band-passed accelerometer for B2, full record
    Araw = np.asarray(m["A"], float)[: N * n]
    miss = ~np.all(np.isfinite(Araw), axis=1)
    sos = butter(4, [0.12, 0.35], btype="band", fs=fs, output="sos")
    Ab = sosfiltfilt(sos, np.where(miss[:, None], 0.0, Araw), axis=0)
    Ab[miss] = np.nan
    psamp = p[: N * n]
    return dict(tag=tag, fs=fs, n=n, N=N, kres=kres, d=d, v=v, g=g, R=R, ok=ok, good=good, onwhale=onwhale, t0=t0, Ab=Ab, psamp=psamp)


def dives(r):
    """rule 3: runs of consecutive blocks deeper than 10 m, > 300 s, reaching 200 m, all on the whale, >= 100 blocks"""
    deep = r["ok"] & (r["d"] > 10)
    out, i, N = [], 0, r["N"]
    while i < N:
        if not deep[i]:
            i += 1
            continue
        j = i
        while j < N and deep[j]:
            j += 1
        idx = np.arange(i, j)
        if (j - i) * BLOCK_S > 300 and np.nanmax(r["d"][idx]) > 200 and r["onwhale"][idx].all() and (j - i) >= 100:
            out.append(idx)
        i = j
    return out


def fit_nose(g, v):
    """rule 5. Returns (nose, r2) or (None, nan)"""
    keep = np.all(np.isfinite(g), axis=1) & np.isfinite(v)
    g, v = g[keep], v[keep]
    if len(v) < 10:
        return None, np.nan
    X = np.hstack([g, np.ones((len(v), 1))])
    use = np.ones(len(v), bool)
    for _ in range(20):
        coef, *_ = np.linalg.lstsq(X[use], v[use], rcond=None)
        res = v - X @ coef
        lim = max(0.05, 3 * 1.4826 * np.median(np.abs(res[use])))
        new = np.abs(res) <= lim
        if (new == use).all() or new.sum() < 10:
            break
        use = new
    res = v - X @ coef
    r2 = 1 - np.sum(res ** 2) / np.sum((v - v.mean()) ** 2)
    b = coef[:3]
    return b / np.linalg.norm(b), r2


def readable(g, v):
    nose, r2 = fit_nose(g, v)
    piece = (np.arange(len(v)) // 24) % 2
    n_even, _ = fit_nose(g[piece == 0], v[piece == 0])
    n_odd, _ = fit_nose(g[piece == 1], v[piece == 1])
    if nose is None or n_even is None or n_odd is None:
        return False, nose, r2
    return bool(r2 >= 0.80 and angle(n_even, n_odd) <= 10), nose, r2


def az(u):
    return np.degrees(np.arctan2(u[..., 1], u[..., 0]))


def el(u):
    return np.degrees(np.arctan2(u[..., 2], u[..., 0]))


def side_az(u):
    return np.degrees(np.arctan2(-u[..., 0], u[..., 1]))


def side_axis(Ab, depth):
    """B2: least-variance eigenvector of band-passed A in a part, below 20 m, 5% largest swings dropped"""
    keep = np.all(np.isfinite(Ab), axis=1) & np.isfinite(depth) & (depth > 20)
    X = Ab[keep]
    if len(X) < 300:
        return None, False
    mag = np.linalg.norm(X, axis=1)
    X = X[mag <= np.quantile(mag, 0.95)]
    w, V = np.linalg.eigh(np.cov(X.T))
    return V[:, 0], bool(w[1] >= 1.3 * w[0])


def parts_of(idx, k):
    """split dive block indices into halves (k=2: at middle block) or thirds (k=3, first and last)"""
    L = len(idx)
    if k == 2:
        h = L // 2
        return idx[:h], idx[h:]
    return idx[: L // 3], idx[L - L // 3:]


def seen_said(r, idx, k, g=None, R=None, Ab=None):
    """rule 7 for one dive. g, R, Ab may be planted versions. Returns dict or None"""
    g = r["g"] if g is None else g
    R = r["R"] if R is None else R
    Ab = r["Ab"] if Ab is None else Ab
    a, b = parts_of(idx, k)
    use_a, use_b = a[r["good"][a]], b[r["good"][b]]
    na, _ = fit_nose(g[use_a], r["v"][use_a])
    nb, _ = fit_nose(g[use_b], r["v"][use_b])
    if na is None or nb is None:
        return None
    Rm = R[idx[len(idx) // 2]]
    ua, ub = Rm @ na, Rm @ nb
    ca = unit(np.nanmean(R[a][:, 0, :], axis=0))  # first column of C = first row of R
    cb = unit(np.nanmean(R[b][:, 0, :], axis=0))
    wa, wb = Rm @ ca, Rm @ cb
    out = dict(seen_side=wrap(az(ub) - az(ua)), said_side=wrap(az(wb) - az(wa)),
               seen_up=wrap(el(ub) - el(ua)), said_up=wrap(el(wb) - el(wa)))
    # B2 side axis from accelerometer beats
    n = r["n"]
    sa = np.concatenate([np.arange(i * n, (i + 1) * n) for i in a])
    sb = np.concatenate([np.arange(i * n, (i + 1) * n) for i in b])
    ea, cla = side_axis(Ab[sa], r["psamp"][sa])
    eb, clb = side_axis(Ab[sb], r["psamp"][sb])
    if ea is not None and eb is not None and cla and clb:
        sa2 = unit(np.nanmean(R[a][:, 1, :], axis=0))
        sb2 = unit(np.nanmean(R[b][:, 1, :], axis=0))
        ea = ea if np.dot(ea, R[idx[len(idx) // 2]][1]) > 0 else -ea
        eb = eb if np.dot(eb, R[idx[len(idx) // 2]][1]) > 0 else -eb
        out.update(seen_beat=wrap(side_az(Rm @ eb) - side_az(Rm @ ea)), said_beat=wrap(side_az(Rm @ sb2) - side_az(Rm @ sa2)))
    return out


def wmedian_slope(seen, said):
    seen, said = np.asarray(seen, float), np.asarray(said, float)
    i, j = np.triu_indices(len(seen), 1)
    dx, dy = said[i] - said[j], seen[i] - seen[j]
    keep = np.abs(dx) >= 0.5
    if keep.sum() == 0:
        return np.nan
    s, w = dy[keep] / dx[keep], np.abs(dx[keep])
    o = np.argsort(s)
    cw = np.cumsum(w[o])
    return float(s[o][np.searchsorted(cw, cw[-1] / 2)])


def slope_ci(rows, seen_key, said_key, draws=5000, seed=2647):
    rows = [x for x in rows if np.isfinite(x.get(seen_key, np.nan)) and np.isfinite(x.get(said_key, np.nan))]
    if len(rows) < 3:
        return np.nan, (np.nan, np.nan), len(rows), 0
    tags = sorted({x["tag"] for x in rows})
    by = {t: [x for x in rows if x["tag"] == t] for t in tags}
    est = wmedian_slope([x[seen_key] for x in rows], [x[said_key] for x in rows])
    rng = np.random.default_rng(seed)
    bs = []
    for _ in range(draws):
        pick = rng.choice(tags, len(tags), replace=True)
        rr = [x for t in pick for x in by[t]]
        bs.append(wmedian_slope([x[seen_key] for x in rr], [x[said_key] for x in rr]))
    bs = np.array(bs)
    bs = bs[np.isfinite(bs)]
    return est, (float(np.quantile(bs, 0.025)), float(np.quantile(bs, 0.975))), len(rows), len(tags)


def plant(r, idx, psi_deg, real):
    """rule 9: a slide about the tag-frame dorsal axis (third column of C at mid-dive), growing linearly over the dive"""
    axis = r["R"][idx[len(idx) // 2]][2]
    frac = np.zeros(r["N"])
    frac[idx] = np.linspace(0, 1, len(idx))
    Q = rodrigues(axis, np.radians(psi_deg) * frac[idx])
    R = r["R"].copy()
    # C -> Q C  <=>  R = C^T -> C^T Q^T = R Q^T
    R[idx] = np.einsum("nij,nkj->nik", r["R"][idx], Q)
    g, Ab = r["g"], r["Ab"]
    if real:
        g = r["g"].copy()
        g[idx] = np.einsum("nij,nj->ni", Q, r["g"][idx])
        Ab = r["Ab"].copy()
        n = r["n"]
        for q, i in zip(Q, idx):
            Ab[i * n:(i + 1) * n] = Ab[i * n:(i + 1) * n] @ q.T
    return g, R, Ab


def verdict(ci, line):
    lo, hi = ci
    if not np.isfinite(lo):
        return "no estimate"
    if hi < line:
        return "sat still"
    if lo > line:
        return "slid as published"
    return "undecided"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--dives", default=None, help="per-dive csv")
    ap.add_argument("--plants", type=int, default=10)
    ap.add_argument("--off-end", action="store_true",
                    help="POST HOC (after review, open #2572): off time = the later of off_whale_s and the end repair of tools/s06.py")
    a = ap.parse_args()
    deploy = {row["tag"]: (float(row["on_whale_s"]), float(row["off_whale_s"]))
              for row in csv.DictReader(open(ROOT / "experiments/behaviour-labels/deployments.csv"))}
    if a.off_end:
        deploy = {t: (on, max(off, float(s06.END.get(t, off)))) for t, (on, off) in deploy.items()}
    files = sorted(Path(a.data).glob("sw*prh*.mat"))
    lines = []
    def say(s=""):
        lines.append(s)
        print(s, flush=True)
    say("Re-check of T-2647, recheck.py. Inputs: %d S06 files" % len(files))
    recs, dive_rows, b3 = {}, [], []
    drift_files = []
    for f in files:
        r = load(f, deploy)
        recs[r["tag"]] = r
        dl = dives(r)
        r["dives"] = []
        maxturn = 0.0
        for k, idx in enumerate(dl, 1):
            c1 = unit(r["R"][idx][:, 0, :])
            cos = np.clip(c1 @ c1.T, -1, 1)
            turn = float(np.degrees(np.arccos(cos.min())))
            maxturn = max(maxturn, turn)
            use = idx[r["good"][idx]]
            rd, nose, r2 = readable(r["g"][use], r["v"][use])
            r["dives"].append(dict(tag=r["tag"], dive=k, idx=idx, turn=turn, readable=rd, r2=r2,
                                   start_s=float(r["t0"][idx[0]]), end_s=float(r["t0"][idx[-1]] + BLOCK_S)))
        r["drifts"] = maxturn >= 5
        if r["drifts"]:
            drift_files.append(r["tag"])
        say("%s fs=%g turn fit miss %.3f deg, dives=%d readable=%d max turn of C in a dive %.1f deg %s" % (
            r["tag"], r["fs"], r["kres"], len(r["dives"]), sum(x["readable"] for x in r["dives"]), maxturn, "DRIFTS" if r["drifts"] else ""))
    say()
    say("Drifting files (rule 4): %d: %s" % (len(drift_files), " ".join(drift_files)))
    say("Dives on all files: %d, readable %d" % (sum(len(r["dives"]) for r in recs.values()),
                                                 sum(x["readable"] for r in recs.values() for x in r["dives"])))

    # seen/said on drifting files
    res = {2: [], 3: []}
    excluded = []
    for t in drift_files:
        r = recs[t]
        for x in r["dives"]:
            if not x["readable"]:
                continue
            for k in (2, 3):
                o = seen_said(r, x["idx"], k)
                if o is None:
                    excluded.append((t, x["dive"], k, "part fit failed"))
                    continue
                o.update(tag=t, dive=x["dive"], turn=x["turn"], start_s=x["start_s"], end_s=x["end_s"])
                if t in MIRRORED:
                    excluded.append((t, x["dive"], k, "mirrored sensor axis, said side %.1f" % o["said_side"]))
                    continue
                if abs(o["said_side"]) > 45:
                    excluded.append((t, x["dive"], k, "said side %.1f > 45" % o["said_side"]))
                    continue
                res[k].append(o)
    say("Readable dives on drifting files used (halves): %d on %d tags; (thirds): %d" % (
        len(res[2]), len({x["tag"] for x in res[2]}), len(res[3])))
    say("Excluded:")
    for e in excluded:
        say("  %s dive %d parts=%d: %s" % e)

    # planted calibration on non-drifting files
    rng = np.random.default_rng(9)
    plants = {(k, real): [] for k in (2, 3) for real in (True, False)}
    for t, r in recs.items():
        if r["drifts"]:
            continue
        for x in r["dives"]:
            if not x["readable"]:
                continue
            for _ in range(a.plants):
                psi = rng.uniform(-30, 30)
                for real in (True, False):
                    g, R, Ab = plant(r, x["idx"], psi, real)
                    for k in (2, 3):
                        o = seen_said(r, x["idx"], k, g=g, R=R, Ab=Ab)
                        if o is not None:
                            o.update(tag=t, dive=x["dive"])
                            plants[(k, real)].append(o)
    say()
    say("Planted slides (rule 9), %d plants per readable dive of non-drifting files" % a.plants)
    lines_mine = {}
    for k in (2, 3):
        for key in ("side", "up", "beat"):
            sr = wmedian_slope(*zip(*[(o["seen_" + key], o["said_" + key]) for o in plants[(k, True)] if "seen_" + key in o]))
            sf = wmedian_slope(*zip(*[(o["seen_" + key], o["said_" + key]) for o in plants[(k, False)] if "seen_" + key in o]))
            lines_mine[(k, key)] = (sr + sf) / 2
            nr = sum("seen_" + key in o for o in plants[(k, True)])
            say("  parts=%d %-4s real slide slope %.3f (n=%d), false slide %.3f, my line %.3f" % (k, key, sr, nr, sf, lines_mine[(k, key)]))

    def report(label, rows, k, key):
        est, ci, nd, nt = slope_ci(rows, "seen_" + key, "said_" + key)
        line = lines_mine[(k, key)]
        lt = LINE_T2647[key]
        v_mine, v_t = verdict(ci, line), verdict(ci, lt)
        say("  %-44s %-4s slope %+.3f (%+.3f to %+.3f), %d dives, %d tags | my line %.3f: %s | T-2647 line %.2f: %s" % (
            label, key, est, ci[0], ci[1], nd, nt, line, v_mine, lt, v_t))
        return est, ci, v_mine, v_t

    say()
    say("R0 reproduction (halves)")
    for key in ("side", "up", "beat"):
        report("all drifting, halves", res[2], 2, key)
    say()
    say("B1a thirds (first vs last)")
    for key in ("side", "up", "beat"):
        report("all drifting, thirds", res[3], 3, key)
    say()
    say("B1b without the four rule-setting tags of T-2647 (061b 061c 115b 134a)")
    for k in (2, 3):
        report("no rule tags, parts=%d" % k, [x for x in res[k] if x["tag"] not in RULE_TAGS], k, "side")
    say()
    say("Leave one date out (side, halves)")
    for dte in sorted({x["tag"][:8] for x in res[2]}):
        report("without %s" % dte, [x for x in res[2] if x["tag"][:8] != dte], 2, "side")
    say()
    say("Dives with |said side| >= 20 deg (halves): tag dive said seen")
    big = [x for x in res[2] if abs(x["said_side"]) >= 20]
    for x in big:
        say("  %s %d said %+.1f seen %+.1f" % (x["tag"], x["dive"], x["said_side"], x["seen_side"]))
    say("  seen within 1/3 of said of zero (|seen| < |said|/3) in %d of %d" % (sum(abs(x["seen_side"]) < abs(x["said_side"]) / 3 for x in big), len(big)))

    # B3: sliding windows
    say()
    say("B3 sliding windows (300 s, step 60 s, r2 >= 0.6): angle of window nose to first window nose, and to the file's nose")
    targets = []
    if "sw16_133a" in recs:
        r = recs["sw16_133a"]
        x = max(r["dives"], key=lambda z: z["turn"])
        targets.append((r, x, True))
    for t in drift_files:
        r = recs[t]
        for x in r["dives"]:
            if x["readable"] and x["turn"] >= 20 and not (t == "sw16_133a" and x is targets[0][1]):
                targets.append((r, x, False))
    b3_summary = []
    for r, x, main_case in targets:
        idx = x["idx"]
        wins = []
        for s in range(0, len(idx) - 60 + 1, 12):
            w = idx[s:s + 60]
            w = w[r["good"][w]]
            nose, r2 = fit_nose(r["g"][w], r["v"][w])
            if nose is None or not np.isfinite(r2) or r2 < 0.6:
                continue
            mid = idx[s + 30]
            filenose = unit(r["R"][mid][0])
            wins.append((float(r["t0"][mid]), nose, filenose))
        if len(wins) < 3:
            say("  %s dive %d (%.0f-%.0f s, turn %.0f): too few windows (%d)" % (r["tag"], x["dive"], x["start_s"], x["end_s"], x["turn"], len(wins)))
            continue
        n0 = wins[0][1]
        to_first = np.array([angle(w[1], n0) for w in wins])
        to_file = np.array([angle(w[1], w[2]) for w in wins])
        file_move = np.array([angle(w[2], wins[0][2]) for w in wins])
        last = np.array([w[0] for w in wins]) >= x["start_s"] + 2 * (x["end_s"] - x["start_s"]) / 3
        if last.sum() == 0:
            last = np.zeros(len(wins), bool)
            last[-1] = True
        breaks = bool(np.median(to_file[last]) < np.median(to_first[last]))
        supports = bool(np.all(to_first[last] <= 20) and np.all(file_move[last] > 90))
        b3_summary.append((r["tag"], x["dive"], x["turn"], breaks))
        say("  %s dive %d (%.0f-%.0f s), file turn in dive %.0f deg, %d windows; last third: to first window median %.1f (max %.1f), "
            "to file nose median %.1f, file nose moved median %.1f -> %s" % (
                r["tag"], x["dive"], x["start_s"], x["end_s"], x["turn"], len(wins), np.median(to_first[last]), to_first[last].max(),
                np.median(to_file[last]), np.median(file_move[last]),
                "BREAKS" if breaks else ("SUPPORTS (planned B3 test)" if supports and main_case else "nearer first window")))
        if main_case:
            for (tt, _, _), a1, a2, a3 in zip(wins, to_first, to_file, file_move):
                say("     t=%7.0f  to first %6.1f  to file %6.1f  file moved %6.1f" % (tt, a1, a2, a3))
    say("  dives where window noses follow the file in the last third: %d of %d" % (sum(b for *_, b in b3_summary), len(b3_summary)))

    Path(a.out).write_text("\n".join(lines) + "\n")
    if a.dives:
        with open(a.dives, "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["tag", "dive", "start_s", "end_s", "turn_of_C_deg", "said_side_halves", "seen_side_halves", "said_up", "seen_up",
                        "said_beat", "seen_beat", "said_side_thirds", "seen_side_thirds"])
            th = {(x["tag"], x["dive"]): x for x in res[3]}
            for x in res[2]:
                y = th.get((x["tag"], x["dive"]), {})
                w.writerow([x["tag"], x["dive"], "%.0f" % x["start_s"], "%.0f" % x["end_s"], "%.2f" % x["turn"],
                            "%.2f" % x["said_side"], "%.2f" % x["seen_side"], "%.2f" % x["said_up"], "%.2f" % x["seen_up"],
                            "%.2f" % x.get("said_beat", np.nan), "%.2f" % x.get("seen_beat", np.nan),
                            "%.2f" % y.get("said_side", np.nan), "%.2f" % y.get("seen_side", np.nan)])


if __name__ == "__main__":
    main()
