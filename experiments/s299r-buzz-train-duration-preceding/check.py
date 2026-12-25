#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for experiments/s299r-buzz-train-duration-preceding.

Uses ZERO numpy/scipy. Verifies counts, LODCO dMSE/%dMSE, and exact p_cluster to < 1e-9.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

SHA_S299R = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
SONAR_TYPES = {"CAS", "HPS", "MPS"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def pf(s: str) -> float | None:
    s = s.strip()
    if not s or s.upper() == "NA":
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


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


def exact_sign_flip_p(vals: list[float]) -> float:
    n = len(vals)
    obs = abs(sum(vals) / n)
    total = 1 << n
    cnt = 0
    for mask in range(total):
        s = 0.0
        for i in range(n):
            s += vals[i] if ((mask >> i) & 1) else -vals[i]
        if abs(s / n) >= obs - 1e-15:
            cnt += 1
    return cnt / total


def eval_lodco(pairs: list[dict], cols0: list[str], cols1: list[str]) -> dict:
    clusters = sorted(set(r["cluster"] for r in pairs))
    m0s, m1s, dms = [], [], []
    for c in clusters:
        X0_tr, X1_tr, y_tr = [], [], []
        X0_te, X1_te, y_te = [], [], []
        for r in pairs:
            x0 = [r[k] for k in cols0]
            x1 = [r[k] for k in cols1]
            if r["cluster"] == c:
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
        m0s.append(m0)
        m1s.append(m1)
        dms.append(m0 - m1)
    m0_mean = sum(m0s) / len(clusters)
    m1_mean = sum(m1s) / len(clusters)
    dmse = m0_mean - m1_mean
    pct = 100.0 * dmse / m0_mean if m0_mean > 0 else 0.0
    return {
        "n_clusters": len(clusters),
        "n_rows": len(pairs),
        "mse0": m0_mean,
        "mse1": m1_mean,
        "dmse": dmse,
        "pct_dmse": pct,
        "p_cluster": exact_sign_flip_p(dms),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()

    score = json.loads(args.score_json.read_text(encoding="utf-8"))
    csv_path = args.data_dir / "s299r_supplement.csv"
    assert sha256_file(csv_path) == SHA_S299R

    seen = set()
    by_tag = defaultdict(list)
    first_sonar = {}
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            ind = row["ind"].strip()
            st = pf(row["sfromtot"])
            if st is None or (ind, st) in seen:
                continue
            seen.add((ind, st))
            exp = row["ExposureType"].strip()
            if exp in SONAR_TYPES and (ind not in first_sonar or st < first_sonar[ind]):
                first_sonar[ind] = st
            by_tag[ind].append(
                {
                    "ind": ind,
                    "sfromtot": st,
                    "duration": pf(row["duration"]),
                    "label": row["label"].strip(),
                    "Focal": row["Focal"].strip().upper() == "TRUE",
                    "ExposureType": exp,
                    "depth_last": pf(row["depth_last"]),
                    "vspeed_mean": pf(row["vspeed_mean"]),
                    "pitch_mean": pf(row["pitch_mean"]),
                    "odba_rms": pf(row["odba_rms"]),
                    "fluken": pf(row["fluken"]),
                    "ICI_first": pf(row["ICI_first"]),
                    "ICI_med": pf(row["ICI_med"]),
                }
            )

    def extract(pre_sonar: bool, min_d: float | None):
        out = []
        for ind in sorted(by_tag.keys()):
            rows = sorted(by_tag[ind], key=lambda r: r["sfromtot"])
            t_cut = first_sonar.get(ind, math.inf)
            for i in range(len(rows) - 1):
                a, b = rows[i], rows[i + 1]
                if a["label"] != "RC" or b["label"] != "BUZZ":
                    continue
                if not (a["Focal"] and b["Focal"]) or a["ExposureType"] != "BP" or b["ExposureType"] != "BP":
                    continue
                if pre_sonar and not (a["sfromtot"] < t_cut and b["sfromtot"] < t_cut):
                    continue
                if a["duration"] is None or b["duration"] is None or a["duration"] <= 0 or b["duration"] <= 0:
                    continue
                gap = b["sfromtot"] - (a["sfromtot"] + a["duration"])
                if not (-1.0 <= gap <= 60.0):
                    continue
                if a["ICI_first"] is None or a["ICI_med"] is None or a["ICI_first"] <= 0 or a["ICI_med"] <= 0:
                    continue
                if any(a[k] is None for k in ("depth_last", "vspeed_mean", "pitch_mean", "odba_rms", "fluken")):
                    continue
                if min_d is not None and a["depth_last"] < min_d:
                    continue
                out.append(
                    {
                        "ind": ind,
                        "cluster": ind[:8],
                        "depth_last": a["depth_last"],
                        "vspeed_mean": a["vspeed_mean"],
                        "pitch_mean": a["pitch_mean"],
                        "odba_rms": a["odba_rms"],
                        "fluken": a["fluken"],
                        "ln_rc_dur": math.log(a["duration"]),
                        "ln_ici_med": math.log(a["ICI_med"]),
                        "ln_accel": math.log(a["ICI_first"]) - math.log(a["ICI_med"]),
                        "y": math.log(b["duration"]),
                    }
                )
        return out

    p1_rows = extract(True, None)
    g1_rows = extract(True, 200.0)
    g3_rows = extract(False, None)
    c0 = ["depth_last", "vspeed_mean", "pitch_mean", "odba_rms", "fluken", "ln_rc_dur"]
    c1 = c0 + ["ln_ici_med", "ln_accel"]

    checks = [
        ("P1_pre_sonar", eval_lodco(p1_rows, c0, c1)),
        ("G1_deep200", eval_lodco(g1_rows, c0, c1)),
        ("G2a_ln_ici_med", eval_lodco(p1_rows, c0, c0 + ["ln_ici_med"])),
        ("G2b_ln_accel", eval_lodco(p1_rows, c0, c0 + ["ln_accel"])),
        ("G3_all_bp", eval_lodco(g3_rows, c0, c1)),
    ]

    max_diff = 0.0
    for key, res in checks:
        ref = score[key]
        assert res["n_clusters"] == ref["n_clusters"], f"{key} clusters mismatch"
        assert res["n_rows"] == ref["n_rows"], f"{key} rows mismatch"
        for f in ("mse0", "mse1", "dmse", "pct_dmse", "p_cluster"):
            max_diff = max(max_diff, abs(res[f] - ref[f]))

    assert max_diff < 1e-9, f"Max diff {max_diff} >= 1e-9"
    print(f"check.py PASSED (5 LODCO evaluations + exact p_cluster verified, max abs diff = {max_diff:.3e} < 1e-9)")


if __name__ == "__main__":
    main()
