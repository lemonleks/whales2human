#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for experiments/s429c-inter-dive-surface-pause.

Uses ZERO numpy/scipy. Verifies counts, LORO dMSE/%dMSE/p_region, LOTO dMSE,
single-feature ablations, and all-tags LOTO to < 1e-9.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

SHA_CLALL = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
SHA_TAGS = "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def solve_linear(A: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        diag = M[col][col]
        for j in range(col, n + 1):
            M[col][j] /= diag
        for r in range(n):
            if r != col:
                fac = M[r][col]
                for j in range(col, n + 1):
                    M[r][j] -= fac * M[col][j]
    return [M[i][n] for i in range(n)]


def ridge_predict(X_tr: list[list[float]], y_tr: list[float], X_te: list[list[float]], lam: float = 1.0) -> list[float]:
    n = len(X_tr)
    p = len(X_tr[0])
    mu = [sum(row[j] for row in X_tr) / n for j in range(p)]
    sd = []
    for j in range(p):
        v = sum((row[j] - mu[j]) ** 2 for row in X_tr) / n
        s = math.sqrt(v)
        sd.append(1.0 if s == 0.0 else s)
    Xs_tr = [[(row[j] - mu[j]) / sd[j] for j in range(p)] for row in X_tr]
    Xs_te = [[(row[j] - mu[j]) / sd[j] for j in range(p)] for row in X_te]
    b0 = sum(y_tr) / n
    yc = [yv - b0 for yv in y_tr]
    A = [[(lam if i == j else 0.0) for j in range(p)] for i in range(p)]
    rhs = [0.0] * p
    for row, yv in zip(Xs_tr, yc):
        for i in range(p):
            rhs[i] += row[i] * yv
            for j in range(p):
                A[i][j] += row[i] * row[j]
    beta = solve_linear(A, rhs)
    return [b0 + sum(row[j] * beta[j] for j in range(p)) for row in Xs_te]


def eval_cv(rows: list[dict], cols0: list[str], cols1: list[str], group_key: str) -> dict:
    groups = sorted(set(r[group_key] for r in rows))
    m0_sum = 0.0
    m1_sum = 0.0
    dmse_by_g = {}
    for g in groups:
        X0_tr, X1_tr, y_tr = [], [], []
        X0_te, X1_te, y_te = [], [], []
        for r in rows:
            x0 = [r[c] for c in cols0]
            x1 = [r[c] for c in cols1]
            if r[group_key] == g:
                X0_te.append(x0)
                X1_te.append(x1)
                y_te.append(r["y"])
            else:
                X0_tr.append(x0)
                X1_tr.append(x1)
                y_tr.append(r["y"])
        p0 = ridge_predict(X0_tr, y_tr, X0_te, lam=1.0)
        p1 = ridge_predict(X1_tr, y_tr, X1_te, lam=1.0)
        m0 = sum((a - b) ** 2 for a, b in zip(y_te, p0)) / len(y_te)
        m1 = sum((a - b) ** 2 for a, b in zip(y_te, p1)) / len(y_te)
        m0_sum += m0
        m1_sum += m1
        dmse_by_g[g] = m0 - m1
    m0_mean = m0_sum / len(groups)
    m1_mean = m1_sum / len(groups)
    dmse = m0_mean - m1_mean
    pct = 100.0 * dmse / m0_mean if m0_mean > 0 else 0.0
    return {
        "n_groups": len(groups),
        "n_rows": len(rows),
        "mse0": m0_mean,
        "mse1": m1_mean,
        "dmse": dmse,
        "pct_dmse": pct,
        "dmse_by_group": dmse_by_g,
    }


def exact_sign_flip_p(vals: list[float]) -> float:
    n = len(vals)
    obs = abs(sum(vals) / n)
    cnt = 0
    total = 1 << n
    for mask in range(total):
        s = 0.0
        for i in range(n):
            s += vals[i] if ((mask >> i) & 1) else -vals[i]
        if abs(s / n) >= obs - 1e-15:
            cnt += 1
    return cnt / total


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()

    score = json.loads(args.score_json.read_text(encoding="utf-8"))
    assert sha256_file(args.data_dir / "ListOfTagsUsed.txt") == SHA_TAGS
    assert sha256_file(args.data_dir / "clall.txt") == SHA_CLALL

    tag_reg = {}
    with (args.data_dir / "ListOfTagsUsed.txt").open("r", encoding="utf-8-sig") as f:
        f.readline()
        for line in f:
            parts = line.strip().split()
            if len(parts) >= 5:
                tag_reg[parts[1].strip('"')] = parts[2].strip('"')

    raw = defaultdict(list)
    with (args.data_dir / "clall.txt").open("r", encoding="utf-8-sig") as f:
        f.readline()
        for line in f:
            parts = line.split()
            if len(parts) < 4:
                continue
            ts, zs = parts[1], parts[3]
            if ts == "NA" or zs == "NA":
                continue
            try:
                tv, zv = float(ts), float(zs)
            except ValueError:
                continue
            if math.isfinite(tv) and math.isfinite(zv):
                raw[parts[2].strip('"')].append((tv, zv))

    rows_listed = []
    rows_all = []
    for tag in sorted(raw.keys()):
        pts = raw[tag]
        pts.sort(key=lambda x: x[0])
        n = len(pts)
        if n < 2:
            continue
        t = [p[0] for p in pts]
        z = [p[1] for p in pts]
        um = [False] * n
        for i in range(n):
            gp = 9.0 if i == 0 else (t[i] - t[i - 1])
            gn = 9.0 if i == n - 1 else (t[i + 1] - t[i])
            um[i] = (gp > 0.2) and (gn > 0.2)

        starts = [0]
        for i in range(n - 1):
            if t[i + 1] - t[i] > 600.0:
                starts.append(i + 1)
        ends = starts[1:] + [n]
        if len(starts) < 2:
            continue

        reg = tag_reg.get(tag, "Unlisted")
        for d in range(len(starts) - 1):
            s0, e0 = starts[d], ends[d]
            s1, e1 = starts[d + 1], ends[d + 1]
            max_z = max(z[s0:e0])
            max_zn = max(z[s1:e1])
            if max_z < 200.0 or max_zn < 200.0:
                continue
            dive_dur = t[e0 - 1] - t[s0]
            if dive_dur < 300.0:
                continue
            sgap = t[s1] - t[e0 - 1]
            if not (600.0 < sgap <= 3600.0):
                continue

            tu = [t[i] for i in range(s0, e0) if um[i]]
            zu = [z[i] for i in range(s0, e0) if um[i]]
            ln_icis = []
            for i in range(len(tu) - 1):
                ici = tu[i + 1] - tu[i]
                if zu[i] >= 0.0 and zu[i + 1] >= 0.0 and 0.20 < ici <= 2.50:
                    ln_icis.append(math.log(ici))
            if len(ln_icis) < 30:
                continue
            mean_ln_ici = sum(ln_icis) / len(ln_icis)

            tb = [t[i] for i in range(s0, e0) if z[i] >= 0.75 * max_z]
            if len(tb) < 20:
                continue
            bspan = tb[-1] - tb[0]
            if bspan < 60.0:
                continue
            p_sum = 0.0
            for i in range(len(tb) - 1):
                dt = tb[i + 1] - tb[i]
                if dt > 2.50:
                    p_sum += dt
            pause_frac = p_sum / bspan

            row = {
                "tag": tag,
                "region": reg,
                "ln_dive_dur": math.log(dive_dur),
                "max_dive_z_km": max_z / 1000.0,
                "pause_frac": pause_frac,
                "mean_ln_ici": mean_ln_ici,
                "y": math.log(sgap),
            }
            rows_all.append(row)
            if tag in tag_reg:
                rows_listed.append(row)

    c0 = ["ln_dive_dur", "max_dive_z_km"]
    c1 = c0 + ["pause_frac", "mean_ln_ici"]
    checks = [
        ("P1_loro", eval_cv(rows_listed, c0, c1, "region")),
        ("G1_loto_listed", eval_cv(rows_listed, c0, c1, "tag")),
        ("G2a_loro_pause_frac", eval_cv(rows_listed, c0, c0 + ["pause_frac"], "region")),
        ("G2b_loro_mean_ln_ici", eval_cv(rows_listed, c0, c0 + ["mean_ln_ici"], "region")),
        ("G3_loto_all", eval_cv(rows_all, c0, c1, "tag")),
    ]

    max_diff = 0.0
    for key, res in checks:
        ref = score[key]
        assert res["n_groups"] == ref["n_groups"], f"{key} n_groups mismatch"
        assert res["n_rows"] == ref["n_rows"], f"{key} n_rows mismatch"
        for f in ("mse0", "mse1", "dmse", "pct_dmse"):
            max_diff = max(max_diff, abs(res[f] - ref[f]))
        if key.startswith("P1") or key.startswith("G2"):
            pr = exact_sign_flip_p([res["dmse_by_group"][g] for g in sorted(res["dmse_by_group"].keys())])
            max_diff = max(max_diff, abs(pr - ref["p_region"]))

    assert max_diff < 1e-9, f"Max diff {max_diff} >= 1e-9"
    print(f"check.py PASSED (5 CV evaluations + exact p_region verified, max abs diff = {max_diff:.3e} < 1e-9)")


if __name__ == "__main__":
    main()
