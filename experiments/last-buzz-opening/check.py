#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for experiments/last-buzz-opening/score.py.

ZERO shared code with score.py. ZERO NumPy / SciPy / pandas imports.
Re-reads all 5 pinned external files directly from disk, parses MATLAB v5 C_table_*.mat
files with struct + zlib, implements Newton-Raphson logistic regression and WLS score
residualization with pure-Python Gaussian elimination, and verifies exact counts and
< 1e-6 numerical agreement on expected, excess_pts, and u_sum against results.json.

Usage:
  python3 -I experiments/last-buzz-opening/check.py --data-dir DIR --results results.json
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import shlex
import statistics
import struct
import sys
import zipfile
import zlib
from collections import defaultdict
from pathlib import Path

EXPECTED = {
    "ListOfTagsUsed.txt": "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6",
    "clall.txt": "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
    "Data_Sheet_1.ZIP": "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5",
    "data_sheet_2.zip": "8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476",
    "data_sheet_3.zip": "dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4",
}
EXPECTED_BTAB = "23bf8dd42abd08d3535e000504d25b77a7b0f4cd8f226d878baa098356c44c57"
FMT_MAP = {1: "b", 2: "B", 3: "h", 4: "H", 5: "i", 6: "I", 7: "f", 9: "d", 12: "q", 13: "Q"}


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            b = f.read(65536)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


# ----------------------------------------------------------- linear algebra
def solve_linear(mat: list[list[float]], rhs: list[float]) -> list[float]:
    n = len(rhs)
    a = [row[:] + [rhs[i]] for i, row in enumerate(mat)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(a[r][col]))
        if abs(a[piv][col]) < 1e-18:
            raise ValueError(f"Singular matrix at col {col}")
        a[col], a[piv] = a[piv], a[col]
        dv = a[col][col]
        for j in range(col, n + 1):
            a[col][j] /= dv
        for r in range(n):
            if r == col:
                continue
            fac = a[r][col]
            if fac == 0.0:
                continue
            for j in range(col, n + 1):
                a[r][j] -= fac * a[col][j]
    return [a[i][n] for i in range(n)]


def sigm(x: float) -> float:
    if x > 35.0:
        x = 35.0
    elif x < -35.0:
        x = -35.0
    return 1.0 / (1.0 + math.exp(-x))


def fit_logistic_py(a: list[list[float]], y: list[float]) -> list[float]:
    n = len(y)
    m = len(a[0])
    ridge = 1e-6 * n
    b = [0.0] * m
    for _ in range(100):
        g = [ridge * b[j] for j in range(m)]
        h = [[ridge if i == j else 0.0 for j in range(m)] for i in range(m)]
        for i in range(n):
            ai = a[i]
            eta = sum(ai[j] * b[j] for j in range(m))
            p = sigm(eta)
            diff = p - y[i]
            w = p * (1.0 - p)
            for j in range(m):
                aj = ai[j]
                if aj == 0.0:
                    continue
                g[j] += aj * diff
                waj = w * aj
                hj = h[j]
                for k in range(j, m):
                    ak = ai[k]
                    if ak != 0.0:
                        hj[k] += waj * ak
        for j in range(m):
            for k in range(j):
                h[j][k] = h[k][j]
        step = solve_linear(h, g)
        mx = max(abs(s) for s in step)
        scale = (5.0 / mx) if mx > 5.0 else 1.0
        for j in range(m):
            b[j] -= step[j] * scale
        if mx < 1e-9:
            break
    else:
        raise RuntimeError("pure-python logistic did not converge")
    return b


def eligible(rows: list[dict], target_key: str, covs: list[str], feat: str, multi: bool = False) -> list[dict]:
    kept = []
    for r in rows:
        if multi and r["n_bd"] < 2:
            continue
        fv = r.get(feat)
        if fv is None or not math.isfinite(fv):
            continue
        if all((r.get(c) is not None and math.isfinite(r[c])) for c in covs):
            kept.append(r)
    while True:
        grp = defaultdict(list)
        for r in kept:
            grp[r["tag"]].append(r)
        ok_tags = set()
        for t, tr in grp.items():
            nt = sum(1 for r in tr if r[target_key])
            nn = len(tr) - nt
            nd = len({(r["tag"], r["dive"]) for r in tr})
            if nt >= 1 and nn >= 2 and nd >= 2:
                ok_tags.add(t)
        nxt = [r for r in kept if r["tag"] in ok_tags]
        if len(nxt) == len(kept):
            return nxt
        kept = nxt


def score_py(rows: list[dict], target_key: str, covs: list[str], feat: str, multi: bool = False) -> dict:
    sub = eligible(rows, target_key, covs, feat, multi=multi)
    if not sub:
        return {"n_rows": 0, "n_tags": 0, "n_target": 0, "status": "EMPTY"}
    fvals = [r[feat] for r in sub]
    med = statistics.median(fvals)
    y = [1.0 if v > med else 0.0 for v in fvals]
    tgt = [1.0 if r[target_key] else 0.0 for r in sub]
    ids = sorted({r["tag"] for r in sub})
    tidx = {t: i for i, t in enumerate(ids)}
    k_tags = len(ids)
    n = len(sub)
    p_cov = len(covs)
    means = [sum(r[c] for r in sub) / n for c in covs]
    stds = [math.sqrt(sum((r[c] - means[j]) ** 2 for r in sub) / n) for j, c in enumerate(covs)]
    a = []
    for r in sub:
        row = [0.0] * (k_tags + p_cov)
        row[tidx[r["tag"]]] = 1.0
        for j, c in enumerate(covs):
            row[k_tags + j] = (r[c] - means[j]) / stds[j] if stds[j] > 0.0 else 0.0
        a.append(row)

    b_full = fit_logistic_py(a, y)
    probs = [sigm(sum(a[i][j] * b_full[j] for j in range(k_tags + p_cov))) for i in range(n)]
    m = k_tags + p_cov
    h = [[1e-9 if i == j else 0.0 for j in range(m)] for i in range(m)]
    rhs = [0.0] * m
    for i in range(n):
        w = probs[i] * (1.0 - probs[i])
        ai = a[i]
        ti = tgt[i]
        for j in range(m):
            if ai[j] == 0.0:
                continue
            rhs[j] += w * ai[j] * ti
            waj = w * ai[j]
            for k in range(j, m):
                if ai[k] != 0.0:
                    h[j][k] += waj * ai[k]
    for j in range(m):
        for k in range(j):
            h[j][k] = h[k][j]
    gamma = solve_linear(h, rhs)
    u_sum = 0.0
    for i in range(n):
        pred_t = sum(a[i][j] * gamma[j] for j in range(m))
        u_sum += (tgt[i] - pred_t) * (y[i] - probs[i])

    a_non = [a[i] for i in range(n) if not sub[i][target_key]]
    y_non = [y[i] for i in range(n) if not sub[i][target_key]]
    b_non = fit_logistic_py(a_non, y_non)
    obs = 0.0
    exp = 0.0
    nt = 0
    for i in range(n):
        if sub[i][target_key]:
            nt += 1
            obs += y[i]
            exp += sigm(sum(a[i][j] * b_non[j] for j in range(m)))
    return {
        "status": "OK",
        "n_rows": n,
        "n_tags": k_tags,
        "n_dives": len({(r["tag"], r["dive"]) for r in sub}),
        "n_target": nt,
        "observed": obs,
        "expected": exp,
        "excess_pts": 100.0 * (obs - exp) / nt,
        "u_sum": u_sum,
    }


# ----------------------------------------------------------- feature helpers
def run_features(t: list[float], a: int, b: int) -> dict:
    gaps = [t[i + 1] - t[i] for i in range(a, b)]  # length b - a
    out = {
        "open_gap_cut": statistics.median(gaps[:5]),
        "dur_cut_s": t[b] - t[a],
        "open_gap_15": None,
        "ramp_15_s": None,
        "leadin_15_s": None,
        "dur_15_s": None,
    }
    thr = 1.0 / 15.0
    i15 = None
    for idx in range(len(gaps) - 2):
        if gaps[idx] < thr and gaps[idx + 1] < thr and gaps[idx + 2] < thr:
            cand = a + idx
            if cand <= b - 5:
                i15 = cand
            break
    if i15 is not None:
        rel = i15 - a
        out["open_gap_15"] = statistics.median(gaps[rel : rel + 5])
        out["leadin_15_s"] = t[i15] - t[a]
        out["dur_15_s"] = t[b] - t[i15]
        best_m = None
        best_i = rel
        for r in range(rel, (b - 5 - a) + 1):
            mv = statistics.median(gaps[r : r + 5])
            if best_m is None or mv < best_m:
                best_m = mv
                best_i = r
        out["ramp_15_s"] = t[a + best_i] - t[i15]
    return out


def vz_win(td: list[float], zd: list[float], lo: float, hi: float) -> float | None:
    pts = [(td[i], zd[i]) for i in range(len(td)) if lo <= td[i] <= hi]
    if len(pts) < 2 or pts[-1][0] - pts[0][0] < 5.0:
        return None
    return (pts[-1][1] - pts[0][1]) / (pts[-1][0] - pts[0][0])


# ----------------------------------------------------------- Cohort 1 parser
def load_c1(data_dir: Path) -> list[dict]:
    non_dom = set()
    with (data_dir / "ListOfTagsUsed.txt").open("r", encoding="utf-8") as f:
        next(f)
        for line in f:
            p = shlex.split(line)
            if len(p) >= 5 and p[2] != "Dominica":
                non_dom.add(p[1])
    raw = defaultdict(list)
    with (data_dir / "clall.txt").open("r", encoding="utf-8") as f:
        next(f)
        for line in f:
            p = line.split()
            if len(p) < 4:
                continue
            tag = p[2].strip('"')
            if tag in non_dom:
                if p[1] in ("NA", "NaN", "nan", "") or p[3] in ("NA", "NaN", "nan", ""):
                    continue
                tv, zv = float(p[1]), float(p[3])
                if math.isfinite(tv) and math.isfinite(zv):
                    raw[tag].append((tv, zv))
    all_rows = []
    for tag in sorted(raw.keys()):
        pts = sorted(raw[tag], key=lambda q: q[0])
        dedup = []
        for t, z in pts:
            if not dedup or t > dedup[-1][0]:
                dedup.append((t, z))
        if len(dedup) < 100:
            continue
        ts = [q[0] for q in dedup]
        zs = [q[1] for q in dedup]
        tag_end = ts[-1]
        bounds = [0]
        for i in range(1, len(ts)):
            if ts[i] - ts[i - 1] >= 480.0:
                bounds.append(i)
        bounds.append(len(ts))
        tag_rows = []
        d_idx = 0
        for da, db in zip(bounds, bounds[1:]):
            if db - da < 100:
                continue
            td = ts[da:db]
            zd = zs[da:db]
            if max(zd) < 250.0:
                continue
            rbounds = [0]
            for i in range(1, len(td)):
                if td[i] - td[i - 1] >= 0.2785:
                    rbounds.append(i)
            rbounds.append(len(td))
            qual = []
            for ra, rb in zip(rbounds, rbounds[1:]):
                if rb - ra < 20:
                    continue
                md = sum(zd[ra:rb]) / (rb - ra)
                if md < 100.0:
                    continue
                qual.append((ra, rb - 1, md))
            if not qual:
                continue
            d_idx += 1
            n_bd = len(qual)
            clean = (tag_end - td[-1]) >= 60.0
            deepest = 0.0
            for k0, (ra, rb, md) in enumerate(qual):
                k = k0 + 1
                left = n_bd - 1 - k0
                feats = run_features(td, ra, rb)
                t_a, t_b = td[ra], td[rb]
                vb = vz_win(td, zd, t_a - 30.0, t_a - 2.0)
                if vb is None:
                    vb = vz_win(td, zd, t_a - 60.0, t_a - 2.0)
                va = vz_win(td, zd, t_b + 2.0, t_b + 30.0)
                if va is None:
                    va = vz_win(td, zd, t_b + 2.0, t_b + 60.0)
                drel = 0.0 if k == 1 else (md - deepest)
                if md > deepest:
                    deepest = md
                row = {
                    "tag": tag,
                    "dive": d_idx,
                    "n_bd": n_bd,
                    "ln_k": math.log(k),
                    "time_in_dive": t_a - td[0],
                    "depth": md,
                    "depth_rel": drel,
                    "vz_before": vb,
                    "vz_before_sq": (vb * vb) if vb is not None else None,
                    "heading_down_before": (1.0 if vb > 0.0 else 0.0) if vb is not None else None,
                    "vz_after": va,
                    "vz_after_sq": (va * va) if va is not None else None,
                    "heading_down_after": (1.0 if va > 0.0 else 0.0) if va is not None else None,
                    "last": (left == 0),
                    "penult": (left == 1),
                    "clean": clean,
                }
                row.update(feats)
                tag_rows.append(row)
        if len(tag_rows) >= 10:
            all_rows.extend(tag_rows)
    return all_rows


# ----------------------------------------------------------- Cohort 2 parser
def mat_elem(buf: bytes, off: int):
    kind, n = struct.unpack_from("<II", buf, off)
    if kind >> 16:
        return kind & 0xFFFF, buf[off + 4 : off + 4 + (kind >> 16)], off + 8
    pad = (-n) % 8 if kind != 15 else 0
    return kind, buf[off + 8 : off + 8 + n], off + 8 + n + pad


def mat_parse(buf: bytes):
    _, fl, o = mat_elem(buf, 0)
    _, dm, o = mat_elem(buf, o)
    _, nm, o = mat_elem(buf, o)
    dims = struct.unpack(f"<{len(dm) // 4}i", dm)
    name = nm.decode("latin1")
    if fl[0] == 2:
        _, wb, o = mat_elem(buf, o)
        _, nb, o = mat_elem(buf, o)
        w = struct.unpack("<i", wb[:4])[0]
        fns = [nb[i : i + w].split(b"\0")[0].decode("latin1") for i in range(0, len(nb), w)]
        cnt = 1
        for d in dims:
            cnt *= d
        out = [{} for _ in range(cnt)]
        for rec in out:
            for fn in fns:
                _, db, o = mat_elem(buf, o)
                rec[fn] = mat_parse(db)[1] if db else []
        return name, out
    if fl[0] >= 6:
        kind, db, o = mat_elem(buf, o)
        fc = FMT_MAP[kind]
        sz = struct.calcsize(fc)
        return name, list(struct.unpack(f"<{len(db) // sz}{fc}", db))
    return name, []


def read_sfromtot(raw: bytes) -> list[float]:
    o = 128
    while o < len(raw):
        kind, db, o = mat_elem(raw, o)
        if kind == 15:
            kind, db, _ = mat_elem(zlib.decompress(db), 0)
        if kind == 14:
            nm, val = mat_parse(db)
            if nm == "sfromtot":
                return sorted(set(float(v) for v in val))
    return []


def opt_f(s: str) -> float | None:
    if s in ("", "NA", "NaN", "nan"):
        return None
    v = float(s)
    return v if math.isfinite(v) else None


def load_c2(data_dir: Path) -> list[dict]:
    clicks = {}
    for zn in ("data_sheet_2.zip", "data_sheet_3.zip"):
        with zipfile.ZipFile(data_dir / zn) as z:
            for m in sorted(z.namelist()):
                if m.endswith(".mat"):
                    tag = Path(m).stem.removeprefix("C_table_")
                    clicks[tag] = read_sfromtot(z.read(m))
    ltab = defaultdict(list)
    btab = defaultdict(list)
    with zipfile.ZipFile(data_dir / "Data_Sheet_1.ZIP") as z:
        with z.open("IsojunnoMiller_2018_ltab.csv") as fh:
            for r in csv.DictReader(io.TextIOWrapper(fh, encoding="utf-8", newline="")):
                tag = r["ind"]
                if tag not in clicks:
                    continue
                dur, dep, sfr = opt_f(r["duration"]), opt_f(r["depth"]), opt_f(r["sfromtot"])
                if dur is None or dep is None or sfr is None or abs(dur - 0.5) > 1e-6:
                    continue
                ltab[tag].append((sfr + 0.25, dep))
        with z.open("IsojunnoMiller_2018_btab.csv") as fh:
            for r in csv.DictReader(io.TextIOWrapper(fh, encoding="utf-8", newline="")):
                tag = r["ind"]
                if tag not in clicks:
                    continue
                sfr, dur, dep, vsp = opt_f(r["sfromtot"]), opt_f(r["duration"]), opt_f(r["depth_mean"]), opt_f(r["vspeed_mean"])
                if sfr is None or dur is None or dur <= 0.0 or dep is None or vsp is None:
                    continue
                btab[tag].append({
                    "s": sfr, "e": sfr + dur, "dur": dur, "dep": dep, "vsp": vsp,
                    "odba": opt_f(r["odba_rms"]), "pv": opt_f(r["pitch_var"]),
                })
    all_rows = []
    for tag in sorted(clicks.keys()):
        ts = clicks[tag]
        if len(ts) < 2:
            continue
        tag_end = ts[-1]
        dbounds = [0]
        for i in range(1, len(ts)):
            if ts[i] - ts[i - 1] >= 480.0:
                dbounds.append(i)
        dbounds.append(len(ts))
        dives = []
        for da, db in zip(dbounds, dbounds[1:]):
            td = ts[da:db]
            rb = [0]
            for i in range(1, len(td)):
                if td[i] - td[i - 1] >= 0.2785:
                    rb.append(i)
            rb.append(len(td))
            runs = [(a, b - 1, td[a], td[b - 1]) for a, b in zip(rb, rb[1:])]
            dives.append((td[0], td[-1], td, runs))
        lt = sorted(ltab[tag], key=lambda q: q[0])
        by_dive = defaultdict(list)
        for b in sorted(btab[tag], key=lambda x: x["s"]):
            mid = 0.5 * (b["s"] + b["e"])
            for di, (d0, d1, _, _) in enumerate(dives):
                if d0 - 5.0 <= mid <= d1 + 5.0:
                    by_dive[di].append(b)
                    break
        tag_rows = []
        for di in sorted(by_dive.keys()):
            d0, d1, td, runs = dives[di]
            blist = by_dive[di]
            n_bd = len(blist)
            deepest = 0.0
            for k0, b in enumerate(blist):
                k = k0 + 1
                left = n_bd - 1 - k0
                drel = 0.0 if k == 1 else (b["dep"] - deepest)
                if b["dep"] > deepest:
                    deepest = b["dep"]
                lo_s, hi_s = b["s"] - 0.5, b["e"] + 0.5
                best_ov = 0.0
                best_run = None
                for ra, rb, rt0, rt1 in runs:
                    ov = min(rt1, hi_s) - max(rt0, lo_s)
                    if ov > best_ov:
                        best_ov = ov
                        best_run = (ra, rb)
                feats = {"open_gap_15": None, "ramp_15_s": None, "leadin_15_s": None, "dur_15_s": None}
                if best_run is not None and (best_run[1] - best_run[0] + 1) >= 20:
                    feats = run_features(td, best_run[0], best_run[1])
                mid_b = 0.5 * (b["s"] + b["e"])
                h1 = [(t, z) for t, z in lt if b["s"] <= t < mid_b]
                h2 = [(t, z) for t, z in lt if mid_b <= t <= b["e"]]
                vz_h1 = (h1[-1][1] - h1[0][1]) / (h1[-1][0] - h1[0][0]) if len(h1) >= 2 and h1[-1][0] > h1[0][0] else None
                vz_h2 = (h2[-1][1] - h2[0][1]) / (h2[-1][0] - h2[0][0]) if len(h2) >= 2 and h2[-1][0] > h2[0][0] else None
                row = {
                    "tag": tag,
                    "dive": di + 1,
                    "n_bd": n_bd,
                    "ln_k": math.log(k),
                    "time_in_dive": b["s"] - d0,
                    "depth": b["dep"],
                    "depth_rel": drel,
                    "vspeed_mean": b["vsp"],
                    "vspeed_sq": b["vsp"] * b["vsp"],
                    "heading_down": 1.0 if b["vsp"] > 0.0 else 0.0,
                    "vz_h1": vz_h1,
                    "vz_h2": vz_h2,
                    "log1p_odba": math.log1p(b["odba"]) if (b["odba"] is not None and b["odba"] >= 0.0) else None,
                    "sqrt_pitch_var": math.sqrt(b["pv"]) if (b["pv"] is not None and b["pv"] >= 0.0) else None,
                    "last": (left == 0),
                    "penult": (left == 1),
                    "clean": (tag_end - d1) >= 60.0,
                }
                row.update(feats)
                tag_rows.append(row)
        if len(tag_rows) >= 10:
            all_rows.extend(tag_rows)
    return all_rows


def compare(label: str, got: dict, ref: dict, tol: float = 1e-6) -> float:
    if ref.get("status") != got.get("status"):
        raise AssertionError(f"{label}: status mismatch got={got.get('status')} ref={ref.get('status')}")
    if ref.get("status") != "OK":
        return 0.0
    for ck in ("n_rows", "n_tags", "n_dives", "n_target"):
        if got[ck] != ref[ck]:
            raise AssertionError(f"{label}: {ck} mismatch got={got[ck]} ref={ref[ck]}")
    err = 0.0
    for fk in ("observed", "expected", "excess_pts", "u_sum"):
        d = abs(got[fk] - ref[fk])
        err = max(err, d)
        if d > tol:
            raise AssertionError(f"{label}: {fk} mismatch got={got[fk]:.10f} ref={ref[fk]:.10f} (diff={d:.3e})")
    print(f"  [OK] {label:32s} max_err={err:.3e} (tags={got['n_tags']}, tgt={got['n_target']}, excess={got['excess_pts']:+.4f})")
    return err


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--results", type=Path, required=True)
    args = ap.parse_args()

    for name, exp in EXPECTED.items():
        got = digest(args.data_dir / name)
        if got != exp:
            raise SystemExit(f"SHA-256 mismatch on {name}: {got}")
    with zipfile.ZipFile(args.data_dir / "Data_Sheet_1.ZIP") as z:
        got_b = hashlib.sha256(z.read("IsojunnoMiller_2018_btab.csv")).hexdigest()
        if got_b != EXPECTED_BTAB:
            raise SystemExit(f"SHA-256 mismatch on btab: {got_b}")
    print("Pure-Python SHA-256 verification: ALL INPUTS OK")

    res = json.loads(args.results.read_text(encoding="utf-8"))
    max_err = 0.0

    # Cohort 1
    c1 = load_c1(args.data_dir)
    c1_pre = ["ln_k", "time_in_dive", "depth", "depth_rel", "vz_before", "vz_before_sq", "heading_down_before"]
    c1_pp = c1_pre + ["vz_after", "vz_after_sq", "heading_down_after"]
    c1_nl = [r for r in c1 if not r["last"]]
    c1_ref = res["cohort1_s429c_non_dominica"]
    for lbl, rows, tk, covs, feat, multi in (
        ("primary_open_gap_15_prepost", c1, "last", c1_pp, "open_gap_15", False),
        ("open_gap_15_preonly", c1, "last", c1_pre, "open_gap_15", False),
        ("open_gap_15_penult", c1_nl, "penult", c1_pp, "open_gap_15", True),
        ("ramp_15_s_prepost", c1, "last", c1_pp, "ramp_15_s", False),
        ("leadin_15_s_prepost", c1, "last", c1_pp, "leadin_15_s", False),
        ("dur_15_s_prepost", c1, "last", c1_pp, "dur_15_s", False),
    ):
        max_err = max(max_err, compare(f"C1:{lbl}", score_py(rows, tk, covs, feat, multi), c1_ref[lbl]))

    # Cohort 2
    c2 = load_c2(args.data_dir)
    c2_enh = ["ln_k", "time_in_dive", "depth", "depth_rel", "vspeed_mean", "vspeed_sq", "heading_down",
              "vz_h1", "vz_h2", "log1p_odba", "sqrt_pitch_var"]
    c2_nl = [r for r in c2 if not r["last"]]
    c2_ref = res["cohort2_norway_s101b_s243c"]
    for lbl, rows, tk, covs, feat, multi in (
        ("primary_open_gap_15_enh", c2, "last", c2_enh, "open_gap_15", False),
        ("open_gap_15_penult_enh", c2_nl, "penult", c2_enh, "open_gap_15", True),
        ("ramp_15_s_enh", c2, "last", c2_enh, "ramp_15_s", False),
        ("dur_15_s_enh", c2, "last", c2_enh, "dur_15_s", False),
    ):
        max_err = max(max_err, compare(f"C2:{lbl}", score_py(rows, tk, covs, feat, multi), c2_ref[lbl]))

    print(f"VERIFY: PASS (max_err={max_err:.3e} < 1e-6)")


if __name__ == "__main__":
    main()
