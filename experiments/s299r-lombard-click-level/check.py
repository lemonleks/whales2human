#!/usr/bin/env python3
"""Independent pure-Python stdlib verification for s299r-lombard-click-level.

Zero shared code with score.py; uses only Python stdlib (no numpy/scipy).
Solves all within-tag OLS normal equations and LODCO ridge normal equations via
Gaussian elimination with partial pivoting and verifies all 7 evaluations to < 1e-9.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import statistics
import sys
from collections import defaultdict
from pathlib import Path

SHA_EXP = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"


def sha_ok(p: Path) -> None:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while True:
            b = f.read(65536)
            if not b:
                break
            h.update(b)
    if h.hexdigest() != SHA_EXP:
        raise SystemExit("SHA mismatch")


def fval(s: str | None) -> float | None:
    if s is None:
        return None
    t = s.strip()
    if not t or t.upper() in ("NA", "NAN", "NULL"):
        return None
    try:
        v = float(t)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def gauss(A: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    M = [A[i][:] + [b[i]] for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        d = M[col][col]
        for j in range(col, n + 1):
            M[col][j] /= d
        for r in range(n):
            if r != col and M[r][col] != 0.0:
                fac = M[r][col]
                for j in range(col, n + 1):
                    M[r][j] -= fac * M[col][j]
    return [M[i][n] for i in range(n)]


def ols_last_py(rows_x: list[list[float]], cue: list[float], y: list[float], intercept: bool = True) -> float:
    n = len(y)
    mat = [([1.0] if intercept else []) + rows_x[i] + [cue[i]] for i in range(n)]
    p = len(mat[0])
    A = [[0.0] * p for _ in range(p)]
    b = [0.0] * p
    for i in range(n):
        mi = mat[i]
        yi = y[i]
        for r in range(p):
            mr = mi[r]
            b[r] += mr * yi
            for c in range(p):
                A[r][c] += mr * mi[c]
    return gauss(A, b)[-1]


def eval_ols_py(tag_data: dict[str, tuple[list[list[float]], list[float], list[float]]], intercept: bool = True):
    by_cl = defaultdict(list)
    nr = 0
    for tag in sorted(tag_data):
        xs, cs, ys = tag_data[tag]
        nr += len(ys)
        by_cl[tag[:8]].append(ols_last_py(xs, cs, ys, intercept))
    b_cl = sum(sum(v) / len(v) for v in by_cl.values()) / len(by_cl)
    return nr, len(tag_data), len(by_cl), b_cl


def ridge_py(Xtr: list[list[float]], ytr: list[float], Xte: list[list[float]], lam: float = 1.0) -> list[float]:
    n = len(Xtr)
    p = len(Xtr[0])
    mu = [sum(Xtr[i][j] for i in range(n)) / n for j in range(p)]
    sd = [math.sqrt(sum((Xtr[i][j] - mu[j]) ** 2 for i in range(n)) / (n - 1)) for j in range(p)]
    sd = [s if s > 0.0 else 1.0 for s in sd]
    Ztr = [[(Xtr[i][j] - mu[j]) / sd[j] for j in range(p)] for i in range(n)]
    Zte = [[(Xte[i][j] - mu[j]) / sd[j] for j in range(p)] for i in range(len(Xte))]
    ym = sum(ytr) / n
    yc = [v - ym for v in ytr]
    A = [[(lam if r == c else 0.0) for c in range(p)] for r in range(p)]
    b = [0.0] * p
    for i in range(n):
        zi = Ztr[i]
        yi = yc[i]
        for r in range(p):
            zr = zi[r]
            b[r] += zr * yi
            for c in range(p):
                A[r][c] += zr * zi[c]
    beta = gauss(A, b)
    return [ym + sum(z[j] * beta[j] for j in range(p)) for z in Zte]


def tobit_py(rows_x: list[list[float]], cue: list[float], y: list[float], cap: float = 187.9) -> float:
    n = len(y)
    Xr = [rows_x[i] + [cue[i]] for i in range(n)]
    q = len(Xr[0])
    mu = [sum(Xr[i][j] for i in range(n)) / n for j in range(q)]
    sd = [math.sqrt(sum((Xr[i][j] - mu[j]) ** 2 for i in range(n)) / (n - 1)) for j in range(q)]
    sd = [s if s > 0.0 else 1.0 for s in sd]
    Z = [[1.0] + [(Xr[i][j] - mu[j]) / sd[j] for j in range(q)] for i in range(n)]
    p = q + 1
    ys = [v - cap for v in y]
    # OLS init
    A0 = [[(1e-8 if r == c else 0.0) for c in range(p)] for r in range(p)]
    b0 = [0.0] * p
    for i in range(n):
        zi, yi = Z[i], ys[i]
        for r in range(p):
            b0[r] += zi[r] * yi
            for c in range(p):
                A0[r][c] += zi[r] * zi[c]
    beta0 = gauss(A0, b0)
    res = [ys[i] - sum(Z[i][j] * beta0[j] for j in range(p)) for i in range(n)]
    mr = sum(res) / n
    sig = max(math.sqrt(sum((v - mr) ** 2 for v in res) / (n - 1)), 0.5)
    gm = 1.0 / sig
    th = [v * gm for v in beta0]

    def eval_fgh(tv, gv):
        ll = 0.0
        gt = [0.0] * p
        gg = 0.0
        H = [[0.0] * (p + 1) for _ in range(p + 1)]
        for i in range(n):
            zi = Z[i]
            eta = sum(zi[j] * tv[j] for j in range(p))
            yi = ys[i]
            if yi < 0.0:
                zu = gv * yi - eta
                ll += math.log(gv) - 0.5 * zu * zu
                for r in range(p):
                    gt[r] += zi[r] * zu
                    H[r][p] += zi[r] * yi
                    H[p][r] += zi[r] * yi
                    for c in range(p):
                        H[r][c] -= zi[r] * zi[c]
                gg += 1.0 / gv - zu * yi
                H[p][p] -= 1.0 / (gv * gv) + yi * yi
            else:
                u = eta
                if u > -25.0:
                    Phi = 0.5 * math.erfc(-u / math.sqrt(2.0))
                    phi = math.exp(-0.5 * u * u) / math.sqrt(2.0 * math.pi)
                    lp, lam = math.log(Phi), phi / Phi
                else:
                    iu = 1.0 / u
                    lam = -u - iu + 2.0 * iu * iu * iu
                    lp = -0.5 * u * u - 0.5 * math.log(2.0 * math.pi) - math.log(lam)
                w = max(lam * (lam + u), 1e-12)
                ll += lp
                for r in range(p):
                    gt[r] += zi[r] * lam
                    for c in range(p):
                        H[r][c] -= w * zi[r] * zi[c]
        return ll, gt + [gg], H

    for _ in range(60):
        ll, grad, H = eval_fgh(th, gm)
        if max(abs(x) for x in grad) < 1e-10:
            break
        negH = [[-H[r][c] + (1e-10 if r == c else 0.0) for c in range(p + 1)] for r in range(p + 1)]
        step = gauss(negH, grad)
        al = 1.0
        while al > 1e-8:
            gn = gm + al * step[p]
            if gn > 1e-6:
                tn = [th[j] + al * step[j] for j in range(p)]
                lln, _, _ = eval_fgh(tn, gn)
                if lln >= ll - 1e-12:
                    th, gm = tn, gn
                    break
            al *= 0.5
        else:
            break
    return (th[-1] / gm) / sd[-1]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=str, default=os.environ.get("W2H_DATA_DIR", "."))
    ap.add_argument("--score-json", type=str, required=True)
    args = ap.parse_args()

    ref = json.loads(Path(args.score_json).read_text(encoding="utf-8"))
    p = Path(args.data_dir) / "s299r_supplement.csv"
    if not p.exists():
        p = Path(args.data_dir) / "Supplement_data.csv"
    sha_ok(p)

    first_sonar: dict[str, float] = {}
    raw: dict[str, list[dict]] = defaultdict(list)
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            ind = (r.get("ind", "") or "").strip()
            t0 = fval(r.get("sfromtot"))
            et = (r.get("ExposureType", "") or "").strip()
            if not ind or t0 is None:
                continue
            if et in ("CAS", "HPS", "MPS"):
                if ind not in first_sonar or t0 < first_sonar[ind]:
                    first_sonar[ind] = t0
                continue
            if et != "BP" or (r.get("label", "") or "").strip() != "RC":
                continue
            vals = [fval(r.get(k)) for k in ("duration", "zpeak0", "rms2_25", "rms1_25", "depth_first", "vspeed_mean", "pitch_mean", "odba_rms", "fluken", "ICI_med")]
            if any(v is None for v in vals):
                continue
            dur, zp, r2, r1, df, vs, pm, od, fl, im = vals
            if dur <= 0.0 or not (0.20 <= im <= 2.50):
                continue
            raw[ind].append({"t0": t0, "dur": dur, "zp": zp, "r2": r2, "r1": r1, "od": od, "x0": [df, vs, pm, od, fl, math.log(im), math.log(dur)]})

    by_tag = {}
    for ind in sorted(raw):
        cut = first_sonar.get(ind, math.inf)
        arr = sorted([x for x in raw[ind] if x["t0"] < cut], key=lambda x: x["t0"])
        if len(arr) >= 20:
            by_tag[ind] = arr

    d_p1 = {k: ([x["x0"] for x in v], [x["r2"] for x in v], [x["zp"] for x in v]) for k, v in by_tag.items()}
    d_s1 = {k: ([x["x0"] for x in v], [x["r1"] for x in v], [x["zp"] for x in v]) for k, v in by_tag.items()}
    d_g1 = {}
    for k, v in by_tag.items():
        med = statistics.median([x["od"] for x in v])
        sub = [x for x in v if x["od"] <= med]
        if len(sub) >= 20:
            d_g1[k] = ([x["x0"] for x in sub], [x["r2"] for x in sub], [x["zp"] for x in sub])

    d_g2p, d_g2f = {}, {}
    for k, v in by_tag.items():
        xs, cp, cf, ys = [], [], [], []
        for i in range(1, len(v) - 1):
            gp = v[i]["t0"] - (v[i - 1]["t0"] + v[i - 1]["dur"])
            gn = v[i + 1]["t0"] - (v[i]["t0"] + v[i]["dur"])
            if 0.0 <= gp <= 120.0 and 0.0 <= gn <= 120.0:
                xs.append(v[i]["x0"] + [v[i - 1]["zp"]])
                cp.append(v[i - 1]["r2"])
                cf.append(v[i + 1]["r2"])
                ys.append(v[i]["zp"])
        if len(ys) >= 20:
            d_g2p[k] = (xs, cp, ys)
            d_g2f[k] = (xs, cf, ys)

    d_g3 = {}
    for k, v in by_tag.items():
        dives, cur = [], [v[0]]
        for x in v[1:]:
            if x["t0"] - cur[-1]["t0"] > 600.0:
                if len(cur) >= 10:
                    dives.append(cur)
                cur = [x]
            else:
                cur.append(x)
        if len(cur) >= 10:
            dives.append(cur)
        xs, cs, ys = [], [], []
        for dv in dives:
            m = len(dv)
            mx = [sum(r["x0"][j] for r in dv) / m for j in range(7)]
            mc = sum(r["r2"] for r in dv) / m
            my = sum(r["zp"] for r in dv) / m
            for r in dv:
                xs.append([r["x0"][j] - mx[j] for j in range(7)])
                cs.append(r["r2"] - mc)
                ys.append(r["zp"] - my)
        if len(ys) >= 20:
            d_g3[k] = (xs, cs, ys)

    md = 0.0
    for name, dat, inc in (("p1", d_p1, True), ("s1", d_s1, True), ("g1", d_g1, True), ("g2_prev", d_g2p, True), ("g2_fut", d_g2f, True), ("g3", d_g3, False)):
        nr, nt, nc, bc = eval_ols_py(dat, inc)
        exp = ref[name]
        assert nr == exp["n_rows"] and nt == exp["n_tags"] and nc == exp["n_clusters"], f"{name} count mismatch"
        diff = abs(bc - exp["b_cluster"])
        md = max(md, diff)
        assert diff < 1e-9, f"{name} diff {diff}"

    # P2 LODCO ridge
    diffs = []
    for k, v in sorted(by_tag.items()):
        for i in range(1, len(v)):
            gp = v[i]["t0"] - (v[i - 1]["t0"] + v[i - 1]["dur"])
            if 0.0 <= gp <= 120.0:
                diffs.append((k[:8], [a - b for a, b in zip(v[i]["x0"], v[i - 1]["x0"])], v[i]["r2"] - v[i - 1]["r2"], v[i]["zp"] - v[i - 1]["zp"]))
    cls = sorted({x[0] for x in diffs})
    m0s, m1s, rels = [], [], []
    for cl in cls:
        tr = [x for x in diffs if x[0] != cl]
        te = [x for x in diffs if x[0] == cl]
        p0 = ridge_py([x[1] for x in tr], [x[3] for x in tr], [x[1] for x in te])
        p1 = ridge_py([x[1] + [x[2]] for x in tr], [x[3] for x in tr], [x[1] + [x[2]] for x in te])
        yt = [x[3] for x in te]
        m0 = sum((a - b) ** 2 for a, b in zip(yt, p0)) / len(yt)
        m1 = sum((a - b) ** 2 for a, b in zip(yt, p1)) / len(yt)
        m0s.append(m0)
        m1s.append(m1)
        rels.append(100.0 * (m0 - m1) / m0)
    exp2 = ref["p2"]
    assert len(diffs) == exp2["n_diffs"] and len(cls) == exp2["n_clusters"]
    for a, b in ((sum(m0s) / len(cls), exp2["eq_mse0"]), (sum(m1s) / len(cls), exp2["eq_mse1"]), (sum(rels) / len(cls), exp2["eq_rel_gain"])):
        d = abs(a - b)
        md = max(md, d)
        assert d < 1e-9, f"p2 diff {d}"

    # Verify post hoc Tobit MLE & deduplicated P1
    t_by_cl = defaultdict(list)
    n_clip = 0
    for k, v in sorted(by_tag.items()):
        n_clip += sum(1 for x in v if x["zp"] >= 187.9)
        t_by_cl[k[:8]].append(tobit_py([x["x0"] for x in v], [x["r2"] for x in v], [x["zp"] for x in v]))
    tb_all = sum(sum(v) / len(v) for v in t_by_cl.values()) / len(t_by_cl)
    assert n_clip == ref["tobit_all"]["n_clipped"], f"n_clipped {n_clip} != {ref['tobit_all']['n_clipped']}"
    d_tb = abs(tb_all - ref["tobit_all"]["b_cluster"])
    md = max(md, d_tb)
    assert d_tb < 1e-7, f"tobit diff {d_tb}"

    ded = {}
    for k, v in by_tag.items():
        seen = set()
        kept = []
        for x in v:
            if x["t0"] in seen:
                continue
            seen.add(x["t0"])
            kept.append(x)
        ded[k] = ([x["x0"] for x in kept], [x["r2"] for x in kept], [x["zp"] for x in kept])
    nr_d, _, _, bc_d = eval_ols_py(ded, True)
    assert nr_d == ref["p1_dedup"]["n_rows"]
    d_dd = abs(bc_d - ref["p1_dedup"]["b_cluster"])
    md = max(md, d_dd)
    assert d_dd < 1e-9, f"dedup diff {d_dd}"

    print(f"check.py PASSED (9 evaluations incl. Tobit MLE & dedup verified, max abs diff = {md:.3e} < 1e-7)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
