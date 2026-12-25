#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for experiments/cross-ocean-coda-linear-vs-curved-contour.

Uses ZERO numpy/scipy. Verifies counts and val_bar across all 6 metrics x 4 datasets to < 1e-9.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

SHAS = {
    "pacific_coda_data.csv": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "med.csv": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "DominicaCodas.csv": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "S19A.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def median_linear(xs: list[float]) -> float:
    s = sorted(xs)
    n = len(s)
    m = n // 2
    return s[m] if n % 2 == 1 else 0.5 * (s[m - 1] + s[m])


def bad_str(s: str) -> bool:
    return s.strip().upper() in ("", "NA", "#N/A", "NAN", "NONE")


def parse_s01_date(s: str) -> str:
    s = s.strip()
    if "/" in s:
        p = s.split("/")
        if len(p) == 3:
            return f"{int(p[2]):04d}-{int(p[1]):02d}-{int(p[0]):02d}"
    elif "-" in s:
        p = s.split("-")
        if len(p) == 3:
            if len(p[0]) == 4:
                return f"{int(p[0]):04d}-{int(p[1]):02d}-{int(p[2]):02d}"
            return f"{int(p[2]):04d}-{int(p[1]):02d}-{int(p[0]):02d}"
    return ""


def parse_icis(row: dict, m: int) -> list[float] | None:
    out = []
    for k in range(1, m + 1):
        val = row.get(f"ICI{k}", "").strip()
        if not val or val.upper() == "NA":
            return None
        try:
            v = float(val)
        except ValueError:
            return None
        if not (math.isfinite(v) and v > 0.0):
            return None
        out.append(v)
    return out


def basis_vec(m: int, mode: str) -> list[float]:
    x = [k - 0.5 * (m + 1) for k in range(1, m + 1)]
    if mode == "lin":
        norm = math.sqrt(sum(v * v for v in x))
        return [v / norm for v in x]
    x2 = [v * v for v in x]
    mx2 = sum(x2) / m
    q = [v - mx2 for v in x2]
    norm = math.sqrt(sum(v * v for v in q))
    return [v / norm for v in q]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()

    score = json.loads(args.score_json.read_text(encoding="utf-8"))
    for fn, sh in SHAS.items():
        assert sha256_file(args.data_dir / fn) == sh

    ds: dict[str, list[dict]] = {"S02": [], "S782M": [], "S01": [], "S19A": []}
    with (args.data_dir / "pacific_coda_data.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            p = row.get("date", "").strip().split("-")
            dt = f"{int(p[0]):04d}-{int(p[1]):02d}-{int(p[2]):02d}" if len(p) == 3 and len(p[0]) == 4 else ""
            grp, ct = row.get("grpvar", "").strip(), row.get("coda_type", "").strip()
            if not dt or bad_str(grp) or bad_str(ct):
                continue
            try:
                m = int(float(row["nclicks"])) - 1
            except ValueError:
                continue
            if m >= 4:
                icis = parse_icis(row, m)
                if icis:
                    ds["S02"].append({"date": dt, "group": grp, "ctype": ct, "m": m, "icis": icis})

    with (args.data_dir / "med.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if row.get("codacontam", "").strip().lower() != "clean":
                continue
            p = row.get("date", "").strip().split("/")
            dt = f"{int(p[2]):04d}-{int(p[0]):02d}-{int(p[1]):02d}" if len(p) == 3 else ""
            grp, ct = row.get("grpvar", "").strip(), row.get("codatype", "").strip()
            if not dt or bad_str(grp) or bad_str(ct):
                continue
            try:
                m = int(float(row["nclicks"])) - 1
            except ValueError:
                continue
            if m >= 4:
                icis = parse_icis(row, m)
                if icis:
                    ds["S782M"].append({"date": dt, "group": grp, "ctype": ct, "m": m, "icis": icis})

    cnum_date = {}
    with (args.data_dir / "DominicaCodas.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            dt = parse_s01_date(row.get("Date", ""))
            cn = row.get("codaNUM2018", "").strip()
            if dt and cn:
                cnum_date[cn] = dt
            grp, ct = row.get("Unit", "").strip(), row.get("CodaType", "").strip()
            if not dt or bad_str(grp) or bad_str(ct):
                continue
            try:
                m = int(float(row["nClicks"])) - 1
            except ValueError:
                continue
            if m >= 4:
                icis = parse_icis(row, m)
                if icis:
                    ds["S01"].append({"date": dt, "group": grp, "ctype": ct, "m": m, "icis": icis})

    raw19 = []
    votes = defaultdict(Counter)
    with (args.data_dir / "S19A.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            tag = row.get("Tag", "").strip()
            cn = row.get("codaNUM2018", "").strip()
            if tag and cn in cnum_date:
                votes[tag][cnum_date[cn]] += 1
            if row.get("Focal", "").strip() not in ("1", "1.0"):
                continue
            ct = row.get("decision_tree_coda_type", "").strip()
            if bad_str(ct):
                ct = row.get("guy_coda_type", "").strip()
            if not tag or bad_str(ct):
                continue
            try:
                m = int(float(row["nClicks"])) - 1
            except ValueError:
                continue
            if m >= 4:
                icis = parse_icis(row, m)
                if icis:
                    raw19.append({"tag": tag, "ctype": ct, "m": m, "icis": icis})

    modal = {t: sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[0][0] for t, c in votes.items() if c}
    dated = [
        {"date": modal[r["tag"]], "group": r["tag"], "ctype": r["ctype"], "m": r["m"], "icis": r["icis"]}
        for r in raw19
        if r["tag"] in modal
    ]
    by_dm = defaultdict(list)
    for i, r in enumerate(dated):
        by_dm[(r["date"], r["m"])].append(i)
    bad = [False] * len(dated)
    for idxs in by_dm.values():
        for a in range(len(idxs)):
            ia = idxs[a]
            for b in range(a + 1, len(idxs)):
                ib = idxs[b]
                if dated[ia]["group"] != dated[ib]["group"]:
                    if max(abs(x - y) for x, y in zip(dated[ia]["icis"], dated[ib]["icis"])) <= 0.002:
                        bad[ia] = True
                        bad[ib] = True
    ds["S19A"] = [r for r, b in zip(dated, bad) if not b]

    specs = [
        ("P1_lin", "lin", None, 4, None),
        ("G1_lin_gt50ms", "lin", 0.050, 4, None),
        ("G2_quad", "quad", None, 4, None),
        ("G3_lin_even", "lin", None, 4, "even"),
        ("G3_lin_uneven", "lin", None, 4, "uneven"),
        ("G4_lin_m5plus", "lin", None, 5, None),
    ]
    max_diff = 0.0
    checked = 0
    for sname, mode, flr, min_m, arch in specs:
        for dname in ("S02", "S782M", "S01", "S19A"):
            cells = defaultdict(list)
            for r in ds[dname]:
                if r["m"] < min_m:
                    continue
                if flr is not None and min(r["icis"]) <= flr:
                    continue
                cells[(r["date"], r["group"], r["ctype"], r["m"])].append(r["icis"])
            by_date = defaultdict(list)
            n_cells = 0
            n_codas = 0
            for (dt, _, _, m), rows_c in cells.items():
                if len(rows_c) < 10:
                    continue
                if arch is not None:
                    rels = [[x / sum(r) for x in r] for r in rows_c]
                    meds = [median_linear([r[k] for r in rels]) for k in range(m)]
                    is_even = (max(meds) / min(meds)) <= 1.5
                    if (arch == "even" and not is_even) or (arch == "uneven" and is_even):
                        continue
                L = [[math.log(x) for x in r] for r in rows_c]
                n_r = len(L)
                mu = [sum(L[i][k] for i in range(n_r)) / n_r for k in range(m)]
                vec = basis_vec(m, mode)
                vals = []
                for row_l in L:
                    e = [row_l[k] - mu[k] for k in range(m)]
                    me = sum(e) / m
                    rv = [e[k] - me for k in range(m)]
                    s2 = sum(v * v for v in rv)
                    if s2 > 1e-18:
                        proj = sum(rv[k] * vec[k] for k in range(m))
                        vals.append((proj * proj) / s2 - 1.0 / (m - 1))
                if not vals:
                    continue
                by_date[dt].append(sum(vals) / len(vals))
                n_cells += 1
                n_codas += len(vals)

            ref = score["results"][sname][dname]
            assert len(by_date) == ref["n_dates"], f"{sname}/{dname} n_dates"
            assert n_cells == ref["n_cells"], f"{sname}/{dname} n_cells"
            assert n_codas == ref["n_codas"], f"{sname}/{dname} n_codas"
            if by_date:
                vbar = sum(sum(vs) / len(vs) for vs in by_date.values()) / len(by_date)
                max_diff = max(max_diff, abs(vbar - ref["val_bar"]))
            checked += 1

    assert max_diff < 1e-9, f"Max diff {max_diff} >= 1e-9"
    print(f"check.py PASSED ({checked} dataset x metric checks verified, max abs diff = {max_diff:.3e} < 1e-9)")


if __name__ == "__main__":
    main()
