#!/usr/bin/env python3
"""Independent stdlib-only verifier for partner-click-count-convergence results.json.

ZERO imports from score.py and ZERO hardcoded local home paths.
Independently recomputes every count, slope, bootstrap CI, permutation p-value,
LODO metric, sensitivity, 40-world no_answer.py calibration summary, and verdict
directly from the raw S19A CSV, tools/coda-pairs.csv, tools/s06.py, and the
40 null-world tables, then checks exact numerical agreement with results.json.
"""
from __future__ import annotations

import argparse
import ast
import csv
import datetime
import hashlib
import json
import math
import os
import random
import re
import statistics
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

PINNED_S19A_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
PINNED_PAIRS_SHA = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"

HEB_MONTH = {
    "ינואר": "01",
    "פברואר": "02",
    "מרץ": "03",
    "אפריל": "04",
    "אפר": "04",
    "מאי": "05",
    "יוני": "06",
    "יולי": "07",
    "אוגוסט": "08",
    "ספטמבר": "09",
    "אוקטובר": "10",
    "נובמבר": "11",
    "דצמבר": "12",
}


def digest_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            blk = fh.read(1 << 16)
            if not blk:
                break
            h.update(blk)
    return h.hexdigest()


def parse_s06_cutoffs(s06_file: Path) -> dict[str, float]:
    tree = ast.parse(s06_file.read_text(encoding="utf-8"))
    for stmt in tree.body:
        if isinstance(stmt, ast.Assign):
            for t in stmt.targets:
                if isinstance(t, ast.Name) and t.id == "END":
                    raw = ast.literal_eval(stmt.value)
                    return {re.sub(r"^sw\d{2}_", "sw", k): float(v) for k, v in raw.items()}
    raise RuntimeError("Could not locate END dictionary in tools/s06.py")


def to_iso_date(raw_text: str) -> str:
    txt = raw_text.strip()
    for k, v in HEB_MONTH.items():
        if k in txt:
            txt = txt.replace(k, v)
    txt = txt.replace("/", "-")
    chunks = txt.split("-")
    if len(chunks) != 3:
        raise ValueError(f"Bad date {raw_text!r}")
    if len(chunks[0]) == 4:
        yy, mm, dd = int(chunks[0]), int(chunks[1]), int(chunks[2])
    else:
        dd, mm, yy = int(chunks[0]), int(chunks[1]), int(chunks[2])
    iso = datetime.date(yy, mm, dd).isoformat()
    return iso


def parse_num(text: str | None) -> float | None:
    s = (text or "").strip()
    if not s:
        return None
    val = float(s)
    return val if math.isfinite(val) else None


def load_table(csv_path: Path, expected_sha: str | None = None) -> list[dict]:
    if expected_sha is not None:
        got = digest_sha256(csv_path)
        assert got == expected_sha, f"SHA mismatch on {csv_path}: {got} != {expected_sha}"
    records: list[dict] = []
    per_tag_dates: dict[str, set[str]] = defaultdict(set)
    distinct_dates: set[str] = set()
    with csv_path.open("r", encoding="utf-8-sig", newline="") as fh:
        rdr = csv.DictReader(fh)
        for lineno, rec in enumerate(rdr, start=2):
            tag = (rec.get("Tag") or "").strip()
            iso = to_iso_date(rec.get("Date") or "")
            per_tag_dates[tag].add(iso)
            distinct_dates.add(iso)
            tsto = parse_num(rec.get("TsTo"))
            dur = parse_num(rec.get("Duration"))
            nc_f = parse_num(rec.get("nClicks"))
            nc = int(round(nc_f)) if (nc_f is not None and abs(nc_f - round(nc_f)) < 1e-9) else None
            foc_f = parse_num(rec.get("Focal"))
            foc = 1 if (foc_f is not None and abs(foc_f - 1.0) < 1e-9) else (0 if (foc_f is not None and abs(foc_f) < 1e-9) else None)
            bout = (rec.get("Bout") or "").strip()
            cnum = (rec.get("codaNUM2018") or "").strip()
            records.append(
                {
                    "line": lineno,
                    "tag": tag,
                    "date": iso,
                    "tsto": tsto,
                    "dur": dur,
                    "nclicks": nc,
                    "focal": foc,
                    "bout": bout,
                    "coda_num": cnum,
                }
            )
    for tag, ds in per_tag_dates.items():
        assert len(ds) == 1, f"Tag {tag} maps to multiple dates: {ds}"
    assert len(distinct_dates) == 14, f"Expected 14 canonical dates, got {len(distinct_dates)}"
    return records


def load_s19a_pairs(pairs_csv: Path) -> list[tuple[int, int]]:
    assert digest_sha256(pairs_csv) == PINNED_PAIRS_SHA, "tools/coda-pairs.csv SHA mismatch"
    pairs = []
    with pairs_csv.open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            if row["table"] == "S19A":
                la, lb = int(row["line"]), int(row["other_line"])
                ct = int(row["click_twice"]) if (row["click_twice"] or "").strip() else 0
                behind = ct if ct else max(la, lb)
                stays = la + lb - behind
                pairs.append((stays, behind))
    return pairs


def solve_fe_ols_qr(obs: list[tuple[object, float, float, float]]) -> tuple[float, float, float, bool]:
    """Independent Gram-Schmidt solver for dy ~ b1*dx1 + b2*dx2 within session FE."""
    by_s: dict[object, list[tuple[float, float, float]]] = defaultdict(list)
    for sk, y, x1, x2 in obs:
        by_s[sk].append((y, x1, x2))

    dy_vec: list[float] = []
    dx1_vec: list[float] = []
    dx2_vec: list[float] = []
    for grp in by_s.values():
        if len(grp) < 2:
            continue
        m = len(grp)
        my = sum(g[0] for g in grp) / m
        m1 = sum(g[1] for g in grp) / m
        m2 = sum(g[2] for g in grp) / m
        for y, x1, x2 in grp:
            dy_vec.append(y - my)
            dx1_vec.append(x1 - m1)
            dx2_vec.append(x2 - m2)

    s22 = sum(v * v for v in dx2_vec)
    s2y = sum(a * b for a, b in zip(dx2_vec, dy_vec))
    b_rev_only = s2y / s22 if s22 > 1e-12 else 0.0

    # Gram-Schmidt: orthogonalize dx1 against dx2 (or vice versa)
    s11 = sum(v * v for v in dx1_vec)
    s12 = sum(a * b for a, b in zip(dx1_vec, dx2_vec))
    s1y = sum(a * b for a, b in zip(dx1_vec, dy_vec))
    if s22 <= 1e-12 or len(dy_vec) < 3:
        return 0.0, 0.0, b_rev_only, True
    proj = s12 / s22
    # u1 = dx1 - proj * dx2
    u1_sq = sum((a - proj * b) ** 2 for a, b in zip(dx1_vec, dx2_vec))
    if u1_sq * s22 <= 1e-12:
        return 0.0, 0.0, b_rev_only, True
    u1_y = sum((a - proj * b) * y for a, b, y in zip(dx1_vec, dx2_vec, dy_vec))
    b_conv = u1_y / u1_sq
    b_rev = (s2y - b_conv * s12) / s22
    return b_conv, b_rev, b_rev_only, False


def linear_q(values: list[float], q: float) -> float:
    sv = sorted(values)
    pos = q * (len(sv) - 1)
    lo = math.floor(pos)
    hi = math.ceil(pos)
    if lo == hi:
        return sv[lo]
    return sv[lo] + (pos - lo) * (sv[hi] - sv[lo])


def evaluate_dataset(
    rows: list[dict],
    cutoffs: dict[str, float],
    dual_behind_keys: set[tuple[str, float, int, str]],
    dual_both_keys: set[tuple[str, float, int, str]],
    *,
    dedup_mode: str,
    all_second_lines: set[int] | None = None,
    drop_sw133b: bool = False,
    partner_rule: str = "latest",
    with_lodo: bool = True,
) -> dict:
    # Filter
    kept_stage1: list[dict] = []
    stats_cutoff = 0
    stats_two_tag = 0
    stats_single_dup = 0
    for r in rows:
        if drop_sw133b and r["tag"].lower() == "sw133b":
            continue
        if r["tsto"] is None or r["dur"] is None or r["nclicks"] is None or r["focal"] is None:
            continue
        if r["tsto"] < 0 or r["dur"] <= 0 or r["nclicks"] < 2 or not r["bout"]:
            continue
        if r["tag"] in cutoffs and r["tsto"] >= cutoffs[r["tag"]]:
            stats_cutoff += 1
            continue
        key = (r["tag"], round(r["tsto"], 6), r["nclicks"], r["coda_num"])
        if dedup_mode == "keep_one_dual_focal" and r["focal"] == 1 and key in dual_behind_keys:
            stats_two_tag += 1
            continue
        if dedup_mode == "drop_both_dual_focal" and r["focal"] == 1 and key in dual_both_keys:
            stats_two_tag += 1
            continue
        if dedup_mode == "drop_all_second_tag" and all_second_lines is not None and r["line"] in all_second_lines:
            stats_two_tag += 1
            continue
        kept_stage1.append(r)

    if dedup_mode == "one_tag_per_date":
        cnt: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
        for r in kept_stage1:
            cnt[r["date"]][r["tag"]] += 1
        winner = {d: min(tm.items(), key=lambda kv: (-kv[1], kv[0]))[0] for d, tm in cnt.items()}
        kept_stage1 = [r for r in kept_stage1 if r["tag"] == winner[r["date"]]]

    # Single-tag duplicates
    by_sess_raw: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for r in kept_stage1:
        by_sess_raw[(r["date"], r["tag"])].append(r)
    clean: list[dict] = []
    for sk in sorted(by_sess_raw):
        seen: list[dict] = []
        for r in sorted(by_sess_raw[sk], key=lambda x: (x["tsto"], x["line"])):
            if any(abs(r["tsto"] - p["tsto"]) <= 0.002 and r["nclicks"] == p["nclicks"] and r["focal"] == p["focal"] for p in seen):
                stats_single_dup += 1
            else:
                seen.append(r)
        clean.extend(seen)

    # Session focal means
    sess_foc: dict[tuple[str, str], list[int]] = defaultdict(list)
    by_bout: dict[tuple[str, str, str], list[dict]] = defaultdict(list)
    for r in clean:
        if r["focal"] == 1:
            sess_foc[(r["date"], r["tag"])].append(r["nclicks"])
        by_bout[(r["date"], r["tag"], r["bout"])].append(r)
    sess_mean = {k: sum(v) / len(v) for k, v in sess_foc.items()}

    raw_trans: list[dict] = []
    for bk in sorted(by_bout):
        brows = sorted(by_bout[bk], key=lambda x: (x["tsto"], x["line"]))
        focals = [r for r in brows if r["focal"] == 1]
        partners = [r for r in brows if r["focal"] == 0]
        dval, tval, _ = bk
        ms = sess_mean[(dval, tval)]
        for i in range(len(focals) - 1):
            p_c, n_c = focals[i], focals[i + 1]
            p_end = p_c["tsto"] + p_c["dur"]
            gap = n_c["tsto"] - p_end
            if not (0.0 < gap <= 20.0):
                continue
            elig = [q for q in partners if q["tsto"] > p_end and (q["tsto"] + q["dur"]) < n_c["tsto"]]
            if not elig:
                continue
            if partner_rule == "latest":
                ch = max(elig, key=lambda q: (q["tsto"] + q["dur"], q["tsto"], q["line"]))
            elif partner_rule == "first":
                ch = min(elig, key=lambda q: (q["tsto"], q["tsto"] + q["dur"], q["line"]))
            elif partner_rule == "single_only":
                if len(elig) != 1:
                    continue
                ch = elig[0]
            else:
                raise ValueError(partner_rule)
            raw_trans.append(
                {
                    "date": dval,
                    "tag": tval,
                    "session": (dval, tval),
                    "n_prev": p_c["nclicks"],
                    "n_partner": ch["nclicks"],
                    "n_next": n_c["nclicks"],
                    "y": float(n_c["nclicks"] - p_c["nclicks"]),
                    "x1": float(ch["nclicks"] - p_c["nclicks"]),
                    "x2": float(p_c["nclicks"]) - ms,
                }
            )

    scnt: dict[tuple[str, str], int] = defaultdict(int)
    for t in raw_trans:
        scnt[t["session"]] += 1
    trans = [t for t in raw_trans if scnt[t["session"]] >= 2]

    b_conv, b_rev, _, degen = solve_fe_ols_qr([(t["session"], t["y"], t["x1"], t["x2"]) for t in trans])

    # Bootstrap
    by_d: dict[str, list[dict]] = defaultdict(list)
    for t in trans:
        by_d[t["date"]].append(t)
    dsorted = sorted(by_d)
    rng_b = random.Random(20261229)
    bs_conv: list[float] = []
    bs_rev: list[float] = []
    for _ in range(1000):
        draw = [rng_b.choice(dsorted) for _ in range(len(dsorted))]
        obs_b = [
            ((pos, t["date"], t["tag"]), t["y"], t["x1"], t["x2"])
            for pos, d in enumerate(draw)
            for t in by_d[d]
        ]
        bc, br, _, _ = solve_fe_ols_qr(obs_b)
        bs_conv.append(bc)
        bs_rev.append(br)
    ci_conv = [linear_q(bs_conv, 0.025), linear_q(bs_conv, 0.975)]
    ci_rev = [linear_q(bs_rev, 0.025), linear_q(bs_rev, 0.975)]

    # Permutation
    by_s: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for t in trans:
        by_s[t["session"]].append(t)
    s_lists = [by_s[k] for k in sorted(by_s)]
    rng_p = random.Random(20261230)
    ge1 = ge2 = 0
    for _ in range(1000):
        obs_p = []
        for grp in s_lists:
            parts = [g["n_partner"] for g in grp]
            rng_p.shuffle(parts)
            for g, np_new in zip(grp, parts):
                obs_p.append((g["session"], g["y"], float(np_new - g["n_prev"]), g["x2"]))
        bp, _, _, _ = solve_fe_ols_qr(obs_p)
        if bp >= b_conv - 1e-15:
            ge1 += 1
        if abs(bp) >= abs(b_conv) - 1e-15:
            ge2 += 1
    p_one = (1 + ge1) / 1001
    p_two = (1 + ge2) / 1001

    # LODO
    lodo_delta_mse = 0.0
    lodo_delta_mae = 0.0
    lodo_dates = 0
    lodo_wins = 0
    if with_lodo:
        d_mses = []
        d_maes = []
        for d in dsorted:
            tr = [(t["session"], t["y"], t["x1"], t["x2"]) for t in trans if t["date"] != d]
            bc_tr, br_tr, bro_tr, _ = solve_fe_ols_qr(tr)
            te_s: dict[tuple[str, str], list[dict]] = defaultdict(list)
            for t in by_d[d]:
                te_s[t["session"]].append(t)
            se0, se1, ae0, ae1 = [], [], [], []
            for grp in te_s.values():
                if len(grp) < 2:
                    continue
                m = len(grp)
                my = sum(g["y"] for g in grp) / m
                m1 = sum(g["x1"] for g in grp) / m
                m2 = sum(g["x2"] for g in grp) / m
                for g in grp:
                    dy, dx1, dx2 = g["y"] - my, g["x1"] - m1, g["x2"] - m2
                    e0 = dy - bro_tr * dx2
                    e1 = dy - (bc_tr * dx1 + br_tr * dx2)
                    se0.append(e0 * e0)
                    se1.append(e1 * e1)
                    ae0.append(abs(e0))
                    ae1.append(abs(e1))
            if se0:
                dm = sum(se0) / len(se0) - sum(se1) / len(se1)
                da = sum(ae0) / len(ae0) - sum(ae1) / len(ae1)
                d_mses.append(dm)
                d_maes.append(da)
                if dm > 0:
                    lodo_wins += 1
        lodo_dates = len(d_mses)
        lodo_delta_mse = sum(d_mses) / lodo_dates if lodo_dates else 0.0
        lodo_delta_mae = sum(d_maes) / lodo_dates if lodo_dates else 0.0

    passes = (not degen) and (b_conv > 0.0) and (ci_conv[0] > 0.0) and (p_one < 0.025) and (lodo_delta_mse > 0.0)
    return {
        "excluded_s06_cutoff": stats_cutoff,
        "excluded_two_tag_dedup": stats_two_tag,
        "excluded_single_tag_dups": stats_single_dup,
        "n_obs": len(trans),
        "beta_conv": b_conv,
        "beta_rev": b_rev,
        "ci_conv": ci_conv,
        "ci_rev": ci_rev,
        "p_perm_one": p_one,
        "p_perm_two": p_two,
        "lodo_dates": lodo_dates,
        "lodo_wins": lodo_wins,
        "lodo_delta_mse": lodo_delta_mse,
        "lodo_delta_mae": lodo_delta_mae,
        "passes_primary_gate": passes,
    }


def assert_close(a: float, b: float, label: str, tol: float = 1e-12) -> None:
    diff = abs(a - b)
    assert diff <= tol, f"Mismatch for {label}: check={a!r} vs json={b!r} (diff={diff})"


def resolve_default_paths() -> tuple[Path, Path]:
    env_data = os.environ.get("WHALES_INPUTS_DIR")
    if env_data:
        s19a = Path(env_data) / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv"
    else:
        s19a = Path.home() / "whales2human-inputs" / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv"
    null_dir = Path(os.environ.get("PCC_NULL_DIR") or (Path(tempfile.gettempdir()) / "pcc_null_worlds"))
    return s19a, null_dir


def main() -> int:
    ap = argparse.ArgumentParser(description="Independent check of partner-click-count-convergence results.json")
    default_s19a, default_null = resolve_default_paths()
    ap.add_argument("--s19a", type=Path, default=default_s19a)
    ap.add_argument("--null-dir", type=Path, default=default_null)
    ap.add_argument("--coda-pairs", type=Path, default=Path(__file__).resolve().parents[2] / "tools" / "coda-pairs.csv")
    ap.add_argument("--results", type=Path, default=Path(__file__).resolve().parent / "results.json")
    args = ap.parse_args()

    res = json.loads(args.results.read_text(encoding="utf-8"))
    repo_root = Path(__file__).resolve().parents[2]
    cutoffs = parse_s06_cutoffs(repo_root / "tools" / "s06.py")
    pairs = load_s19a_pairs(args.coda_pairs)
    raw_rows = load_table(args.s19a, expected_sha=PINNED_S19A_SHA)

    by_line = {r["line"]: r for r in raw_rows}
    dual_behind_keys: set[tuple[str, float, int, str]] = set()
    dual_both_keys: set[tuple[str, float, int, str]] = set()
    all_second_lines: set[int] = set()
    dual_count = 0
    for s_line, b_line in pairs:
        all_second_lines.add(b_line)
        ra, rb = by_line[s_line], by_line[b_line]
        if ra["focal"] == 1 and rb["focal"] == 1:
            dual_count += 1
            for row, tset in ((rb, dual_behind_keys), (ra, dual_both_keys), (rb, dual_both_keys)):
                tset.add((row["tag"], round(row["tsto"], 6), row["nclicks"], row["coda_num"]))
    assert dual_count == res["inputs"]["dual_focal_pairs_count"] == 51

    # 1. Verify primary
    chk_prim = evaluate_dataset(raw_rows, cutoffs, dual_behind_keys, dual_both_keys, dedup_mode="keep_one_dual_focal")
    jp = res["primary"]
    assert chk_prim["n_obs"] == jp["transition_counts"]["scored_transitions"] == jp["fit"]["n_obs"]
    assert chk_prim["excluded_s06_cutoff"] == jp["filter_stats"]["excluded_s06_cutoff"]
    assert chk_prim["excluded_two_tag_dedup"] == jp["filter_stats"]["excluded_two_tag_dedup"]
    assert chk_prim["excluded_single_tag_dups"] == jp["filter_stats"]["excluded_single_tag_dups"]
    assert_close(chk_prim["beta_conv"], jp["fit"]["beta_conv"], "primary.beta_conv")
    assert_close(chk_prim["beta_rev"], jp["fit"]["beta_rev"], "primary.beta_rev")
    assert_close(chk_prim["ci_conv"][0], jp["bootstrap"]["beta_conv_ci95"][0], "primary.ci_conv[0]")
    assert_close(chk_prim["ci_conv"][1], jp["bootstrap"]["beta_conv_ci95"][1], "primary.ci_conv[1]")
    assert_close(chk_prim["ci_rev"][0], jp["bootstrap"]["beta_rev_ci95"][0], "primary.ci_rev[0]")
    assert_close(chk_prim["ci_rev"][1], jp["bootstrap"]["beta_rev_ci95"][1], "primary.ci_rev[1]")
    assert_close(chk_prim["p_perm_one"], jp["permutation"]["p_perm_one"], "primary.p_perm_one")
    assert_close(chk_prim["p_perm_two"], jp["permutation"]["p_perm_two"], "primary.p_perm_two")
    assert_close(chk_prim["lodo_delta_mse"], jp["lodo"]["delta_mse"], "primary.lodo_delta_mse")
    assert_close(chk_prim["lodo_delta_mae"], jp["lodo"]["delta_mae"], "primary.lodo_delta_mae")
    assert chk_prim["lodo_wins"] == jp["lodo"]["dates_won_mse"]
    assert chk_prim["passes_primary_gate"] == jp["passes_primary_gate"]

    # 2. Verify all 6 sensitivities
    sens_specs = {
        "S_DROP_BOTH_DUAL_FOCAL": dict(dedup_mode="drop_both_dual_focal", drop_sw133b=False, partner_rule="latest"),
        "S_DROP_ALL_SECOND_TAG": dict(dedup_mode="drop_all_second_tag", all_second_lines=all_second_lines, drop_sw133b=False, partner_rule="latest"),
        "S_ONE_TAG_PER_DATE": dict(dedup_mode="one_tag_per_date", drop_sw133b=False, partner_rule="latest"),
        "S_NO_SW133B": dict(dedup_mode="keep_one_dual_focal", drop_sw133b=True, partner_rule="latest"),
        "S_FIRST_PARTNER": dict(dedup_mode="keep_one_dual_focal", drop_sw133b=False, partner_rule="first"),
        "S_SINGLE_PARTNER": dict(dedup_mode="keep_one_dual_focal", drop_sw133b=False, partner_rule="single_only"),
    }
    for sname, kw in sens_specs.items():
        chk_s = evaluate_dataset(raw_rows, cutoffs, dual_behind_keys, dual_both_keys, **kw)
        js = res["sensitivities"][sname]
        assert chk_s["n_obs"] == js["transition_counts"]["scored_transitions"], f"{sname} n_obs mismatch"
        assert_close(chk_s["beta_conv"], js["fit"]["beta_conv"], f"{sname}.beta_conv")
        assert_close(chk_s["beta_rev"], js["fit"]["beta_rev"], f"{sname}.beta_rev")
        assert_close(chk_s["ci_conv"][0], js["bootstrap"]["beta_conv_ci95"][0], f"{sname}.ci_conv[0]")
        assert_close(chk_s["ci_conv"][1], js["bootstrap"]["beta_conv_ci95"][1], f"{sname}.ci_conv[1]")
        assert_close(chk_s["p_perm_one"], js["permutation"]["p_perm_one"], f"{sname}.p_perm_one")
        assert_close(chk_s["lodo_delta_mse"], js["lodo"]["delta_mse"], f"{sname}.lodo_delta_mse")

    # 3. Verify all 40 no_answer.py null worlds and even-length statistics.median summaries
    for fam in ("turned", "family"):
        jf = res["calibration"]["families"][fam]
        assert jf["n_worlds"] == 20
        bcs, brs, p1s, dms, nobs = [], [], [], [], []
        fa_p = fa_n1 = fa_n2 = 0
        for idx in range(1, 21):
            wname = f"{fam}{idx:02d}"
            wrows = load_table(args.null_dir / wname / "retag.csv", expected_sha=None)
            chk_w = evaluate_dataset(wrows, cutoffs, dual_behind_keys, dual_both_keys, dedup_mode="keep_one_dual_focal")
            jw = jf["worlds"][idx - 1]
            assert jw["world_id"] == wname
            assert chk_w["n_obs"] == jw["scored_transitions"]
            assert_close(chk_w["beta_conv"], jw["beta_conv"], f"{wname}.beta_conv")
            assert_close(chk_w["beta_rev"], jw["beta_rev"], f"{wname}.beta_rev")
            assert_close(chk_w["ci_conv"][0], jw["beta_conv_ci95"][0], f"{wname}.ci0")
            assert_close(chk_w["ci_conv"][1], jw["beta_conv_ci95"][1], f"{wname}.ci1")
            assert_close(chk_w["p_perm_one"], jw["p_perm_one"], f"{wname}.p1")
            assert_close(chk_w["p_perm_two"], jw["p_perm_two"], f"{wname}.p2")
            assert_close(chk_w["lodo_delta_mse"], jw["lodo_delta_mse"], f"{wname}.dmse")
            assert chk_w["passes_primary_gate"] == jw["passes_primary_gate"]
            bcs.append(chk_w["beta_conv"])
            brs.append(chk_w["beta_rev"])
            p1s.append(chk_w["p_perm_one"])
            dms.append(chk_w["lodo_delta_mse"])
            nobs.append(chk_w["n_obs"])
            if chk_w["passes_primary_gate"]:
                fa_p += 1
            if chk_w["beta_conv"] > 0 and chk_w["p_perm_one"] < 0.05:
                fa_n1 += 1
            if chk_w["p_perm_two"] < 0.05:
                fa_n2 += 1
        assert fa_p == jf["fa_primary_gate"]
        assert fa_n1 == jf["fa_nominal_one_05"]
        assert fa_n2 == jf["fa_nominal_two_05"]
        assert_close(statistics.median(nobs), jf["median_scored_transitions"], f"{fam}.med_nobs")
        assert_close(statistics.median(bcs), jf["median_beta_conv"], f"{fam}.med_bc")
        assert_close(statistics.median(brs), jf["median_beta_rev"], f"{fam}.med_br")
        assert_close(statistics.median(p1s), jf["median_p_perm_one"], f"{fam}.med_p1")
        assert_close(statistics.median(dms), jf["median_lodo_delta_mse"], f"{fam}.med_dmse")
        assert (fa_p <= 2) == jf["calibration_pass"]

    # 4. Verify overall verdict
    cal_ok = res["calibration"]["families"]["turned"]["calibration_pass"] and res["calibration"]["families"]["family"]["calibration_pass"]
    assert cal_ok == res["calibration"]["all_calibration_pass"]
    s_db = res["sensitivities"]["S_DROP_BOTH_DUAL_FOCAL"]
    s_da = res["sensitivities"]["S_DROP_ALL_SECOND_TAG"]
    db_ok = s_db["fit"]["beta_conv"] > 0 and s_db["permutation"]["p_perm_one"] < 0.05
    da_ok = s_da["fit"]["beta_conv"] > 0 and s_da["permutation"]["p_perm_one"] < 0.05
    expected_verdict = "SUPPORTED_CONVERGENCE" if (cal_ok and chk_prim["passes_primary_gate"] and db_ok and da_ok) else "NULL_OR_NO_ANSWER_ARTIFACT"
    assert res["verdict"] == expected_verdict, f"Verdict mismatch: {res['verdict']} != {expected_verdict}"

    print(
        f"CHECK_PASS (0 mismatches; verdict={expected_verdict}, "
        f"N={chk_prim['n_obs']}, beta_conv={chk_prim['beta_conv']:+.6f}, "
        f"FA_turned={res['calibration']['families']['turned']['fa_primary_gate']}/20, "
        f"FA_family={res['calibration']['families']['family']['fa_primary_gate']}/20)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
