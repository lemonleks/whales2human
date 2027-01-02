#!/usr/bin/env python3
"""Upper-tail and reacting-minority audit of T-2565 air-gun responses.

Offline standard-library implementation (Python 3.11+) following the frozen plan
in experiments/air-gun-minority-tail/plan.md.

Usage:
    python3 -I -B experiments/air-gun-minority-tail/analyze.py
    python3 -I -B experiments/air-gun-minority-tail/analyze.py --no-write
"""

from __future__ import annotations

import argparse
import collections
import csv
import gzip
import hashlib
import math
import pathlib
from runpy import run_path
as_published = run_path(str(pathlib.Path(__file__).resolve().parents[2] / 'tools/as_published.py'))['as_published']
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
EXP_DIR = pathlib.Path(__file__).resolve().parent
SUMMARY_PATH = EXP_DIR / "summary.txt"

PINNED_SHA256: dict[str, str] = {
    "experiments/air-gun-pause/scores/heard-stn13.csv.gz": "64c1dbcfd53be76f27ca73c55f6f89755ed8dc9e1e1536b2af11b1bbd7509999",
    "experiments/air-gun-pause/scores/heard-stn15.csv.gz": "40ba2293e971f345ea380602b158212a9c18564eccacf12b7ab42f83ab2813ac",
    "experiments/air-gun-pause/scores/heard-stn17.csv.gz": "8b06e817b37c01b5e318a87a5f881c1235da47888b7219cd69fa95eecede6638",
    "experiments/air-gun-pause/scores/heard-stn19.csv.gz": "a016ec68575eb1c0593bda3fb284936ce0d950bc1d3bef60a0673cb20ae1540d",
    "experiments/air-gun-pause/scores/deaf.csv.gz": "db8192fd8ac8a978f95680fb1eae7b908af09f45cf22b70b323b843b5321a519",
    "experiments/air-gun-pause/scores/planted/stn13.csv.gz": "5029d8a46a657314800fb0cf4f6159c6f257dfb0bd94abbdaf3adc5cf5ad1d5f",
    "experiments/air-gun-pause/scores/planted/stn15.csv.gz": "501d61d0267f8da67d32bb1afac669bc2a4dc0d49a8e115cd7e6d2d028dd81ec",
    "experiments/air-gun-pause/scores/planted/stn17.csv.gz": "98c43f5cd792cef0a8e901b0f7e9fee93081d90db7ebca4e51c28e473fbd7596",
    "experiments/air-gun-pause/scores/planted/stn19.csv.gz": "be98c96d4154db2f12c3d3b87539f70a2b3ea55e8c1fea757f7f696f4d635bb5",
    "tools/known-faults.csv": "ed537ed2999cc279830cafca421fe6d26ceda0210f13296c2ba57771d68d4049",
}

LEAK_LIMIT = 0.1
Z_T2565 = 2.24
Z_TAIL = 2.64
ALPHA_BONF = 0.025 / 6.0
ALPHA_NOM = 0.0125
MIN_FILES = 500
MIN_WEEKS = 20

P_GRID = (0.10, 0.15, 0.20, 0.25, 0.35, 0.50, 1.00)
STATIONS = ("stn13", "stn15", "stn17", "stn19")
PLANTED_EXTRA_COLS = (
    ("3ms", "delay", "3 ms later after every shot"),
    ("4ms", "delay", "4 ms later after every shot"),
    ("5ms", "delay", "5 ms later after every shot"),
    ("6ms", "delay", "6 ms later after every shot"),
    ("1in40", "pause", "a pause after 1 shot in 40"),
    ("1in30", "pause", "a pause after 1 shot in 30"),
    ("1in25", "pause", "a pause after 1 shot in 25"),
)
C4_SIZES = ("6ms", "5ms", "4ms", "1in25", "1in30")

SEED_BOOT_MAIN = 2026123101
SEED_PERM = 2026123102
SEED_SPLIT = 2026123103
SEED_BOOT_LOUD = 2026123104
SEED_MC_REC = 2026123105
SEED_MC_WEEK = 2026123106

B_BOOT = 2000
B_PERM = 1000
B_SPLIT = 200
R_MC = 50


def verify_checksums() -> int:
    for rel, expected in PINNED_SHA256.items():
        path = as_published(ROOT / rel, expected)
        if not path.exists():
            raise SystemExit(f"Missing pinned input: {rel}")
        actual = hashlib.sha256(path.read_bytes()).hexdigest().lower()
        if actual != expected:
            raise SystemExit(f"SHA-256 mismatch for {rel}: expected {expected}, got {actual}")
    return len(PINNED_SHA256)


def check_known_faults() -> int:
    hits = 0
    with as_published(ROOT / "tools/known-faults.csv", PINNED_SHA256["tools/known-faults.csv"]).open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            blob = " ".join(row.values())
            if any(tok in blob for tok in ("S2184", "2565", "air-gun-pause")):
                hits += 1
    return hits


def parse_cell(cell: str) -> list[tuple[float, float, float, float] | None]:
    draws: list[tuple[float, float, float, float] | None] = []
    for part in cell.split("|"):
        toks = part.split()
        if not toks:
            draws.append(None)
        else:
            if len(toks) != 4:
                raise ValueError(f"Unexpected score draw length {len(toks)}: {part!r}")
            draws.append((float(toks[0]), float(toks[1]), float(toks[2]), float(toks[3])))
    return draws


def load_data():
    heard_all = []
    for st in STATIONS:
        p = ROOT / f"experiments/air-gun-pause/scores/heard-{st}.csv.gz"
        with gzip.open(p, "rt", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                heard_all.append(
                    {
                        "file": r["file"],
                        "station": r["station"],
                        "weeks": tuple(int(v) for v in r["weeks"].split()),
                        "leak": float(r["leak"]),
                        "loud": float(r["loud"]),
                        "orig": parse_cell(r["as it was"])[0],
                        "later": parse_cell(r["later"]),
                        "pauses": parse_cell(r["pauses"]),
                    }
                )
    deaf_all = []
    with gzip.open(ROOT / "experiments/air-gun-pause/scores/deaf.csv.gz", "rt", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            deaf_all.append(
                {
                    "file": r["file"],
                    "station": r["station"],
                    "weeks": tuple(int(v) for v in r["weeks"].split()),
                    "leak": float(r["leak"]),
                    "loud": float(r["loud"]),
                    "orig": parse_cell(r["as it was"])[0],
                    "later": parse_cell(r["later"]),
                    "pauses": parse_cell(r["pauses"]),
                }
            )
    planted_extra: dict[str, dict[str, list[tuple[float, float, float, float] | None]]] = {}
    for st in STATIONS:
        p = ROOT / f"experiments/air-gun-pause/scores/planted/{st}.csv.gz"
        with gzip.open(p, "rt", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                planted_extra[r["file"]] = {
                    key: parse_cell(r[col]) for key, _kind, col in PLANTED_EXTRA_COLS
                }

    heard_quiet = [r for r in heard_all if r["leak"] <= LEAK_LIMIT]
    deaf_quiet = [r for r in deaf_all if r["leak"] <= LEAK_LIMIT]
    heard_elig = sorted((r for r in heard_quiet if r["orig"] is not None), key=lambda r: r["file"])
    deaf_elig = sorted((r for r in deaf_quiet if r["orig"] is not None), key=lambda r: r["file"])
    heard_leak = sorted((r for r in heard_all if r["leak"] > LEAK_LIMIT and r["orig"] is not None), key=lambda r: r["file"])
    deaf_leak = sorted((r for r in deaf_all if r["leak"] > LEAK_LIMIT and r["orig"] is not None), key=lambda r: r["file"])

    if sorted(planted_extra) != [r["file"] for r in heard_elig]:
        raise SystemExit("Planted extra files do not match eligible heard files 1-to-1")

    for r in heard_elig:
        r["extra"] = planted_extra[r["file"]]

    l_med = quantile_type7([r["loud"] for r in heard_quiet], 0.5)
    return {
        "heard_all": heard_all,
        "deaf_all": deaf_all,
        "heard_quiet": heard_quiet,
        "deaf_quiet": deaf_quiet,
        "heard_elig": heard_elig,
        "deaf_elig": deaf_elig,
        "heard_leak": heard_leak,
        "deaf_leak": deaf_leak,
        "planted_rows": len(planted_extra),
        "l_med": l_med,
    }


# ------------------------------------------------------------------ primitives


def quantile_type7(values: list[float], q: float) -> float:
    s = sorted(values)
    return quantile_type7_sorted(s, q)


def quantile_type7_sorted(sorted_vals: list[float], q: float) -> float:
    n = len(sorted_vals)
    if n == 0:
        raise ValueError("Empty sequence for quantile")
    pos = q * (n - 1)
    lo = math.floor(pos)
    hi = math.ceil(pos)
    if lo == hi:
        return sorted_vals[lo]
    return sorted_vals[lo] + (pos - lo) * (sorted_vals[hi] - sorted_vals[lo])


def quantile_type7_mult(sorted_vals: list[float], mults: list[int], total_n: int, q: float) -> float:
    """Exact R Type 7 quantile on sorted_vals with non-negative integer multiplicities."""
    if total_n <= 0:
        raise ValueError("Zero total multiplicity")
    pos = q * (total_n - 1)
    lo = math.floor(pos)
    hi = math.ceil(pos)
    if q >= 0.5:
        seen_after = 0
        val_hi = 0.0
        val_lo = 0.0
        found_hi = False
        for idx in range(len(sorted_vals) - 1, -1, -1):
            m = mults[idx]
            if m == 0:
                continue
            right_end = total_n - seen_after
            left_start = right_end - m
            if not found_hi and left_start <= hi < right_end:
                val_hi = sorted_vals[idx]
                found_hi = True
            if left_start <= lo < right_end:
                val_lo = sorted_vals[idx]
                break
            seen_after += m
        return val_lo if lo == hi else val_lo + (pos - lo) * (val_hi - val_lo)
    else:
        seen_before = 0
        val_lo = 0.0
        val_hi = 0.0
        found_lo = False
        for idx in range(len(sorted_vals)):
            m = mults[idx]
            if m == 0:
                continue
            left_start = seen_before
            right_end = seen_before + m
            if not found_lo and left_start <= lo < right_end:
                val_lo = sorted_vals[idx]
                found_lo = True
            if left_start <= hi < right_end:
                val_hi = sorted_vals[idx]
                break
            seen_before = right_end
        return val_lo if lo == hi else val_lo + (pos - lo) * (val_hi - val_lo)


def quantile_type7_drop_week(
    sorted_vals: list[float],
    sorted_weeks: list[tuple[int, ...]],
    total_n: int,
    drop_wk: int,
    q: float,
) -> float:
    """Exact R Type 7 quantile excluding rows whose weeks tuple contains drop_wk."""
    pos = q * (total_n - 1)
    lo = math.floor(pos)
    hi = math.ceil(pos)
    if q >= 0.5:
        seen_after = 0
        val_hi = 0.0
        val_lo = 0.0
        found_hi = False
        for idx in range(len(sorted_vals) - 1, -1, -1):
            if drop_wk in sorted_weeks[idx]:
                continue
            k = total_n - 1 - seen_after
            if not found_hi and k == hi:
                val_hi = sorted_vals[idx]
                found_hi = True
            if k == lo:
                val_lo = sorted_vals[idx]
                break
            seen_after += 1
        return val_lo if lo == hi else val_lo + (pos - lo) * (val_hi - val_lo)
    else:
        seen_before = 0
        val_lo = 0.0
        val_hi = 0.0
        found_lo = False
        for idx in range(len(sorted_vals)):
            if drop_wk in sorted_weeks[idx]:
                continue
            k = seen_before
            if not found_lo and k == lo:
                val_lo = sorted_vals[idx]
                found_lo = True
            if k == hi:
                val_hi = sorted_vals[idx]
                break
            seen_before += 1
        return val_lo if lo == hi else val_lo + (pos - lo) * (val_hi - val_lo)


def quantile_midpoint_sorted(
    sorted_vals: list[float],
    sorted_weights: list[float],
    q: float,
    total_w: float | None = None,
) -> float:
    """Continuous-weight midpoint linear-interpolation quantile (Plan Section 4.3)."""
    w_tot = math.fsum(sorted_weights) if total_w is None else total_w
    if w_tot <= 0.0:
        raise ValueError("Non-positive total weight")
    if q >= 0.5:
        cum_after = 0.0
        prev_val = 0.0
        prev_c = -1.0
        has_prev = False
        for idx in range(len(sorted_vals) - 1, -1, -1):
            w = sorted_weights[idx]
            if w <= 0.0:
                continue
            cum_before = w_tot - cum_after - w
            c = (cum_before + 0.5 * w) / w_tot
            if c <= q:
                if not has_prev:
                    return sorted_vals[idx]
                denom = prev_c - c
                if denom == 0.0:
                    return sorted_vals[idx]
                return sorted_vals[idx] + ((q - c) / denom) * (prev_val - sorted_vals[idx])
            prev_val = sorted_vals[idx]
            prev_c = c
            has_prev = True
            cum_after += w
        return prev_val
    else:
        cum_before = 0.0
        prev_val = 0.0
        prev_c = -1.0
        has_prev = False
        for idx in range(len(sorted_vals)):
            w = sorted_weights[idx]
            if w <= 0.0:
                continue
            c = (cum_before + 0.5 * w) / w_tot
            if c >= q:
                if not has_prev:
                    return sorted_vals[idx]
                denom = c - prev_c
                if denom == 0.0:
                    return prev_val
                return prev_val + ((q - prev_c) / denom) * (sorted_vals[idx] - prev_val)
            prev_val = sorted_vals[idx]
            prev_c = c
            has_prev = True
            cum_before += w
        return prev_val


def quantile_midpoint_drop_week(
    sorted_vals: list[float],
    sorted_weights: list[float],
    sorted_weeks: list[tuple[int, ...]],
    total_w: float,
    drop_wk: int,
    q: float,
) -> float:
    """Midpoint quantile excluding items whose weeks tuple contains drop_wk."""
    if q >= 0.5:
        cum_after = 0.0
        prev_val = 0.0
        prev_c = -1.0
        has_prev = False
        for idx in range(len(sorted_vals) - 1, -1, -1):
            w = sorted_weights[idx]
            if w <= 0.0 or drop_wk in sorted_weeks[idx]:
                continue
            cum_before = total_w - cum_after - w
            c = (cum_before + 0.5 * w) / total_w
            if c <= q:
                if not has_prev:
                    return sorted_vals[idx]
                denom = prev_c - c
                if denom == 0.0:
                    return sorted_vals[idx]
                return sorted_vals[idx] + ((q - c) / denom) * (prev_val - sorted_vals[idx])
            prev_val = sorted_vals[idx]
            prev_c = c
            has_prev = True
            cum_after += w
        return prev_val
    else:
        cum_before = 0.0
        prev_val = 0.0
        prev_c = -1.0
        has_prev = False
        for idx in range(len(sorted_vals)):
            w = sorted_weights[idx]
            if w <= 0.0 or drop_wk in sorted_weeks[idx]:
                continue
            c = (cum_before + 0.5 * w) / total_w
            if c >= q:
                if not has_prev:
                    return sorted_vals[idx]
                denom = c - prev_c
                if denom == 0.0:
                    return prev_val
                return prev_val + ((q - prev_c) / denom) * (sorted_vals[idx] - prev_val)
            prev_val = sorted_vals[idx]
            prev_c = c
            has_prev = True
            cum_before += w
        return prev_val


def exceed_share_sorted(sorted_vals: list[float], tau: float) -> float:
    count = 0
    for idx in range(len(sorted_vals) - 1, -1, -1):
        if sorted_vals[idx] > tau:
            count += 1
        else:
            break
    return count / len(sorted_vals)


def exceed_share_mult(sorted_vals: list[float], mults: list[int], total_n: int, tau: float) -> float:
    count = 0
    for idx in range(len(sorted_vals) - 1, -1, -1):
        if sorted_vals[idx] > tau:
            count += mults[idx]
        else:
            break
    return count / total_n


def exceed_share_drop_week(
    sorted_vals: list[float],
    sorted_weeks: list[tuple[int, ...]],
    total_n: int,
    drop_wk: int,
    tau: float,
) -> float:
    count = 0
    for idx in range(len(sorted_vals) - 1, -1, -1):
        if sorted_vals[idx] <= tau:
            break
        if drop_wk not in sorted_weeks[idx]:
            count += 1
    return count / total_n


def exceed_share_weighted_sorted(
    sorted_vals: list[float],
    sorted_weights: list[float],
    total_w: float,
    tau: float,
) -> float:
    acc = 0.0
    for idx in range(len(sorted_vals) - 1, -1, -1):
        if sorted_vals[idx] <= tau:
            break
        acc += sorted_weights[idx]
    return acc / total_w


def exceed_share_weighted_drop_week(
    sorted_vals: list[float],
    sorted_weights: list[float],
    sorted_weeks: list[tuple[int, ...]],
    total_w: float,
    drop_wk: int,
    tau: float,
) -> float:
    acc = 0.0
    for idx in range(len(sorted_vals) - 1, -1, -1):
        if sorted_vals[idx] <= tau:
            break
        w = sorted_weights[idx]
        if w > 0.0 and drop_wk not in sorted_weeks[idx]:
            acc += w
    return acc / total_w


def jackknife_summary(theta_full: float, weeks: list[int], leave_out_vals: list[float], eps: float = 1e-12):
    n_w = len(weeks)
    mean_lo = math.fsum(leave_out_vals) / n_w
    se = math.sqrt(((n_w - 1) / n_w) * math.fsum((v - mean_lo) ** 2 for v in leave_out_vals))
    z = theta_full / max(se, eps)
    lo_min = min(leave_out_vals)
    lo_max = max(leave_out_vals)
    infl_wk = weeks[0]
    infl_delta = -1.0
    for wk, v in zip(weeks, leave_out_vals):
        d = abs(v - theta_full)
        if d > infl_delta:
            infl_delta = d
            infl_wk = wk
    return se, z, lo_min, lo_max, infl_wk


# ------------------------------------------------------------------ Module A


def t2565_mean(items: list[tuple[float, float, tuple[int, ...]]]) -> float:
    return math.fsum(v for v, _, _ in items) / max(math.fsum(w for _, w, _ in items), 1e-9)


def t2565_contrast(*groups: tuple[float, list[tuple[float, float, tuple[int, ...]]]]) -> tuple[float, float]:
    weeks = sorted({w for _, items in groups for _, _, wks in items for w in wks})
    idx = {w: k for k, w in enumerate(weeks)}
    n_w = len(weeks)
    value = 0.0
    left = [0.0] * n_w
    for factor, items in groups:
        tot_v = math.fsum(v for v, _, _ in items)
        tot_w = math.fsum(w for _, w, _ in items)
        gone_v = [0.0] * n_w
        gone_w = [0.0] * n_w
        for v, w, wks in items:
            for d in set(wks):
                k = idx[d]
                gone_v[k] += v
                gone_w[k] += w
        value += factor * (tot_v / max(tot_w, 1e-9))
        for k in range(n_w):
            left[k] += factor * (tot_v - gone_v[k]) / max(tot_w - gone_w[k], 1e-9)
    mean_left = math.fsum(left) / max(n_w, 1)
    se = math.sqrt(((n_w - 1) / max(n_w, 1)) * math.fsum((x - mean_left) ** 2 for x in left))
    return value, se


def t2565_weeks_info(items: list[tuple[float, float, tuple[int, ...]]]) -> tuple[int, float]:
    if not items:
        return 0, 1.0
    dims = len(items[0][2])
    counters = [collections.Counter(wks[k] for v, _, wks in items if v) for k in range(dims)]
    n_min = min(len(c) for c in counters)
    most = max((max(c.values()) / sum(c.values()) for c in counters if c), default=1.0)
    return n_min, most


def make_t2565_items(rows, col: int):
    return [(r["orig"][col], r["orig"][1] if col == 0 else 1.0, r["weeks"]) for r in rows]


def make_t2565_added(rows, col: int, field: str, extra_key: str | None = None):
    out = []
    for r in rows:
        orig = r["orig"]
        v = orig[col]
        weight = orig[1] if col == 0 else 1.0
        draws = r["extra"][extra_key] if extra_key is not None else r[field]
        for s in draws:
            if s is not None:
                delta = s[col] * (weight / s[1] if col == 0 else 1.0) - v
            else:
                delta = 0.0
            out.append((delta, weight, r["weeks"]))
    return out


def run_t2565_verdict(heard_rows, deaf_rows):
    res = {}
    for name, col, field in (("delay", 0, "later"), ("pause", 2, "pauses")):
        heard = make_t2565_items(heard_rows, col)
        deaf = make_t2565_items(deaf_rows, col)
        adds = make_t2565_added(heard_rows, col, field)
        adds_deaf = make_t2565_added(deaf_rows, col, field)
        got = {
            "heard_over_nothing": t2565_contrast((1.0, heard)),
            "heard_over_deaf": t2565_contrast((1.0, heard), (-1.0, deaf)),
            "planted_more_than_shots_over_nothing": t2565_contrast((1.0, adds), (-1.0, heard)),
            "planted_more_than_shots_over_deaf": t2565_contrast((1.0, adds), (-1.0, heard), (1.0, deaf)),
            "planted_adds": t2565_contrast((1.0, adds)),
            "planted_adds_in_deaf": t2565_contrast((1.0, adds_deaf)),
            "deaf_over_nothing": t2565_contrast((1.0, deaf)),
        }
        deaf_mean = t2565_mean(deaf)
        stations = {}
        for st in STATIONS:
            here = make_t2565_items([r for r in heard_rows if r["station"] == st], col)
            if len(here) >= 100:
                stations[st] = t2565_mean(here) - deaf_mean
        clear = {k: (v > Z_T2565 * e) for k, (v, e) in got.items()}
        ready = (
            len(heard) >= MIN_FILES
            and min(t2565_weeks_info(g)[0] for g in (heard, deaf, adds)) >= MIN_WEEKS
        )
        yes = (
            ready
            and clear["heard_over_nothing"]
            and clear["heard_over_deaf"]
            and sum(v > 0 for v in stations.values()) > len(stations) / 2
        )
        no = (
            ready
            and clear["planted_more_than_shots_over_nothing"]
            and clear["planted_more_than_shots_over_deaf"]
            and clear["planted_adds"]
            and got["heard_over_nothing"][0] > -Z_T2565 * got["heard_over_nothing"][1]
        )
        verdict = "yes, but smaller than the planted reaction" if yes and no else "yes" if yes else "no" if no else "undecided"
        res[name] = {
            "verdict": verdict,
            "heard": (t2565_mean(heard), len(heard), *t2565_weeks_info(heard)),
            "deaf": (deaf_mean, len(deaf), *t2565_weeks_info(deaf)),
            "adds": (t2565_mean(adds), len(adds), *t2565_weeks_info(adds)),
            "contrasts": got,
            "stations": stations,
        }
    says = [res["delay"]["verdict"], res["pause"]["verdict"]]
    res["overall"] = "yes" if any(s.startswith("yes") for s in says) else "no" if says == ["no", "no"] else "undecided"
    return res


def run_limits_replay(heard_elig, deaf_elig):
    specs = [
        ("8ms", "delay", 0, "later", None),
        ("3ms", "delay", 0, None, "3ms"),
        ("4ms", "delay", 0, None, "4ms"),
        ("5ms", "delay", 0, None, "5ms"),
        ("6ms", "delay", 0, None, "6ms"),
        ("1in20", "pause", 2, "pauses", None),
        ("1in40", "pause", 2, None, "1in40"),
        ("1in30", "pause", 2, None, "1in30"),
        ("1in25", "pause", 2, None, "1in25"),
    ]
    out = []
    for label, kind, col, field, extra_key in specs:
        heard = make_t2565_items(heard_elig, col)
        deaf = make_t2565_items(deaf_elig, col)
        adds = make_t2565_added(heard_elig, col, field, extra_key)
        c_zero = t2565_contrast((1.0, adds), (-1.0, heard))
        c_deaf = t2565_contrast((1.0, adds), (-1.0, heard), (1.0, deaf))
        c_add = t2565_contrast((1.0, adds))
        z_zero = c_zero[0] / max(c_zero[1], 1e-9)
        z_deaf = c_deaf[0] / max(c_deaf[1], 1e-9)
        z_add = c_add[0] / max(c_add[1], 1e-9)
        wks = sorted({i[2][0] for i in adds})
        min_lowo = float("inf")
        for wk in wks:
            h_sub = [i for i in heard if wk not in i[2]]
            d_sub = [i for i in deaf if wk not in i[2]]
            a_sub = [i for i in adds if wk not in i[2]]
            for c_sub in (
                t2565_contrast((1.0, a_sub), (-1.0, h_sub)),
                t2565_contrast((1.0, a_sub), (-1.0, h_sub), (1.0, d_sub)),
                t2565_contrast((1.0, a_sub)),
            ):
                min_lowo = min(min_lowo, c_sub[0] / max(c_sub[1], 1e-9))
        status = "ruled_out" if min(z_zero, z_deaf, z_add) > Z_T2565 else "not_ruled_out"
        out.append((label, kind, z_zero, z_deaf, c_add[0], z_add, min_lowo, status))
    return out


# ------------------------------------------------------------------ Module B


def extract_score_pairs(rows, score_name: str):
    """Returns list sorted by (val, file): [(val, weeks_tuple, file), ...]."""
    out = []
    for r in rows:
        orig = r["orig"]
        val = orig[0] / orig[1] if score_name == "delay" else orig[2]
        out.append((val, r["weeks"], r["file"]))
    out.sort(key=lambda t: (t[0], t[2]))
    return out


def compute_tail_block(heard_rows, deaf_rows, boot_seed: int, n_boot: int):
    """Module B / Louder-half upper-tail & lower-tail contrasts with jackknife + week bootstrap."""
    w_union = sorted({w for r in heard_rows for w in r["weeks"]} | {w for r in deaf_rows for w in r["weeks"]})
    w_shot = sorted({r["weeks"][0] for r in heard_rows} | {r["weeks"][0] for r in deaf_rows})
    w_shot_idx = {w: i for i, w in enumerate(w_shot)}
    n_s = len(w_shot)

    pre = {}
    for sname in ("delay", "pause"):
        h_pairs = extract_score_pairs(heard_rows, sname)
        d_pairs = extract_score_pairs(deaf_rows, sname)
        h_vals = [t[0] for t in h_pairs]
        h_wks = [t[1] for t in h_pairs]
        h_sidx = [w_shot_idx[t[1][0]] for t in h_pairs]
        d_vals = [t[0] for t in d_pairs]
        d_wks = [t[1] for t in d_pairs]
        d_sidx = [w_shot_idx[t[1][0]] for t in d_pairs]
        h_wk_cnt = collections.Counter(w for wks in h_wks for w in set(wks))
        d_wk_cnt = collections.Counter(w for wks in d_wks for w in set(wks))
        pre[sname] = (h_vals, h_wks, h_sidx, h_wk_cnt, d_vals, d_wks, d_sidx, d_wk_cnt)

    stats_order = ("Q90", "Q95", "E95", "Q99", "Q05", "Q10")
    q_map = {"Q90": 0.90, "Q95": 0.95, "Q99": 0.99, "Q05": 0.05, "Q10": 0.10}

    results = {}
    for sname in ("delay", "pause"):
        h_vals, h_wks, _, h_wk_cnt, d_vals, d_wks, _, d_wk_cnt = pre[sname]
        n_h, n_d = len(h_vals), len(d_vals)
        tau_full = quantile_type7_sorted(d_vals, 0.95)
        e95_h_full = exceed_share_sorted(h_vals, tau_full)
        e95_d_full = exceed_share_sorted(d_vals, tau_full)
        results[sname] = {
            "tau_full": tau_full,
            "e95_h_full": e95_h_full,
            "e95_d_full": e95_d_full,
            "stats": {},
        }
        # Precompute leave-one-week-out values for all 6 stats
        lo_vals: dict[str, list[float]] = {st: [] for st in stats_order}
        for wk in w_union:
            nh_sub = n_h - h_wk_cnt[wk]
            nd_sub = n_d - d_wk_cnt[wk]
            tau_sub = quantile_type7_drop_week(d_vals, d_wks, nd_sub, wk, 0.95)
            for st in ("Q90", "Q95", "Q99", "Q05", "Q10"):
                q = q_map[st]
                qh = quantile_type7_drop_week(h_vals, h_wks, nh_sub, wk, q)
                qd = tau_sub if st == "Q95" else quantile_type7_drop_week(d_vals, d_wks, nd_sub, wk, q)
                lo_vals[st].append(qh - qd)
            eh = exceed_share_drop_week(h_vals, h_wks, nh_sub, wk, tau_sub)
            ed = exceed_share_drop_week(d_vals, d_wks, nd_sub, wk, tau_sub)
            lo_vals["E95"].append(eh - ed)

        for st in stats_order:
            if st == "E95":
                h_val, d_val = e95_h_full, e95_d_full
            else:
                q = q_map[st]
                h_val = quantile_type7_sorted(h_vals, q)
                d_val = tau_full if st == "Q95" else quantile_type7_sorted(d_vals, q)
            diff = h_val - d_val
            se_j, z_j, lo_min, lo_max, wk_infl = jackknife_summary(diff, w_union, lo_vals[st])
            results[sname]["stats"][st] = {
                "heard": h_val,
                "deaf": d_val,
                "diff": diff,
                "se_jack": se_j,
                "z_jack": z_j,
                "lowo_min": lo_min,
                "lowo_max": lo_max,
                "wk_infl": wk_infl,
            }

    # Week-block bootstrap (exact draw order specified in plan.md)
    rng = random.Random(boot_seed)
    boot_draws: dict[tuple[str, str], list[float]] = {
        (sname, st): [] for sname in ("delay", "pause") for st in stats_order
    }
    b_used = 0
    for _ in range(n_boot):
        counts = [0] * n_s
        for _ in range(n_s):
            counts[rng.randrange(n_s)] += 1
        # Check non-empty
        ok = True
        per_score_mults = {}
        for sname in ("delay", "pause"):
            h_vals, _, h_sidx, _, d_vals, _, d_sidx, _ = pre[sname]
            hm = [counts[i] for i in h_sidx]
            dm = [counts[i] for i in d_sidx]
            nh_b = sum(hm)
            nd_b = sum(dm)
            if nh_b == 0 or nd_b == 0:
                ok = False
                break
            per_score_mults[sname] = (hm, nh_b, dm, nd_b)
        if not ok:
            continue
        b_used += 1
        for sname in ("delay", "pause"):
            h_vals, _, _, _, d_vals, _, _, _ = pre[sname]
            hm, nh_b, dm, nd_b = per_score_mults[sname]
            tau_b = quantile_type7_mult(d_vals, dm, nd_b, 0.95)
            for st in ("Q90", "Q95", "Q99", "Q05", "Q10"):
                q = q_map[st]
                qh = quantile_type7_mult(h_vals, hm, nh_b, q)
                qd = tau_b if st == "Q95" else quantile_type7_mult(d_vals, dm, nd_b, q)
                boot_draws[(sname, st)].append(qh - qd)
            eh = exceed_share_mult(h_vals, hm, nh_b, tau_b)
            ed = exceed_share_mult(d_vals, dm, nd_b, tau_b)
            boot_draws[(sname, "E95")].append(eh - ed)

    for sname in ("delay", "pause"):
        results[sname]["b_used"] = b_used
        for st in stats_order:
            arr = sorted(boot_draws[(sname, st)])
            m_b = math.fsum(arr) / b_used
            se_b = math.sqrt(math.fsum((x - m_b) ** 2 for x in arr) / (b_used - 1))
            ci_lo = quantile_type7_sorted(arr, 0.025)
            ci_hi = quantile_type7_sorted(arr, 0.975)
            n_le_zero = sum(1 for x in arr if x <= 0.0)
            p_boot = (1 + n_le_zero) / (b_used + 1)
            results[sname]["stats"][st].update(
                {
                    "se_boot": se_b,
                    "ci95_lo": ci_lo,
                    "ci95_hi": ci_hi,
                    "p_boot": p_boot,
                    "boot_le_zero": n_le_zero,
                }
            )
    return results


# ------------------------------------------------------------------ Module C1 / C4


def build_mixture_entries(heard_rows, score_name: str, field: str | None, extra_key: str | None):
    """Build sorted 3-point entries for exact deterministic recording-level mixture.

    Each entry is (val, slot, file, weeks_tuple), sorted by (val, file, slot).
    slot 0 = original score (weight 1 - p), slot 1 = draw 0 (weight p/2), slot 2 = draw 1 (weight p/2).
    """
    entries = []
    for r in heard_rows:
        orig = r["orig"]
        y0 = orig[0] / orig[1] if score_name == "delay" else orig[2]
        entries.append((y0, 0, r["file"], r["weeks"]))
        draws = r["extra"][extra_key] if extra_key is not None else r[field]
        for slot_idx, s in enumerate(draws, 1):
            if s is not None:
                yp = s[0] / s[1] if score_name == "delay" else s[2]
            else:
                yp = y0
            entries.append((yp, slot_idx, r["file"], r["weeks"]))
    entries.sort(key=lambda t: (t[0], t[2], t[1]))
    return entries


def eval_c1_curve(heard_rows, deaf_rows, score_name: str, field: str | None, extra_key: str | None):
    """Exact deterministic recording-level minority-mixture curve across P_GRID."""
    col = 0 if score_name == "delay" else 2
    w_union = sorted({w for r in heard_rows for w in r["weeks"]} | {w for r in deaf_rows for w in r["weeks"]})
    w_heard = sorted({r["weeks"][0] for r in heard_rows})

    # Mean components (exact T-2565 weighted mean)
    heard_m_items = make_t2565_items(heard_rows, col)
    deaf_m_items = make_t2565_items(deaf_rows, col)
    adds_100 = make_t2565_added(heard_rows, col, field, extra_key)
    h_zero_val, h_zero_se = t2565_contrast((1.0, heard_m_items))
    z_heard_over_zero = h_zero_val / max(h_zero_se, 1e-12)

    # Quantile & E95 components (Section 4.3 continuous-weight midpoint quantile)
    h_orig_pairs = extract_score_pairs(heard_rows, score_name)
    h_vals = [t[0] for t in h_orig_pairs]
    h_wks = [t[1] for t in h_orig_pairs]
    h_ones = [1.0] * len(h_vals)
    h_wk_cnt = collections.Counter(w for wks in h_wks for w in set(wks))

    d_orig_pairs = extract_score_pairs(deaf_rows, score_name)
    d_vals = [t[0] for t in d_orig_pairs]
    d_wks = [t[1] for t in d_orig_pairs]
    d_ones = [1.0] * len(d_vals)
    d_wk_cnt = collections.Counter(w for wks in d_wks for w in set(wks))

    n_h = float(len(h_vals))
    n_d = float(len(d_vals))

    # Full-sample midpoint heard & deaf baselines
    qh_full = {
        "Q90": quantile_midpoint_sorted(h_vals, h_ones, 0.90, n_h),
        "Q95": quantile_midpoint_sorted(h_vals, h_ones, 0.95, n_h),
    }
    qd_full = {
        "Q90": quantile_midpoint_sorted(d_vals, d_ones, 0.90, n_d),
        "Q95": quantile_midpoint_sorted(d_vals, d_ones, 0.95, n_d),
    }
    tau_d_full = qd_full["Q95"]
    eh_full = exceed_share_weighted_sorted(h_vals, h_ones, n_h, tau_d_full)
    ed_full = exceed_share_weighted_sorted(d_vals, d_ones, n_d, tau_d_full)

    # Precompute leave-one-week-out baselines for heard and deaf across w_union
    qh_lo = {"Q90": [], "Q95": []}
    qd_lo = {"Q90": [], "Q95": []}
    tau_d_lo = []
    eh_lo = []
    ed_lo = []
    for wk in w_union:
        nh_sub = n_h - h_wk_cnt[wk]
        nd_sub = n_d - d_wk_cnt[wk]
        qh_lo["Q90"].append(quantile_midpoint_drop_week(h_vals, h_ones, h_wks, nh_sub, wk, 0.90))
        qh_lo["Q95"].append(quantile_midpoint_drop_week(h_vals, h_ones, h_wks, nh_sub, wk, 0.95))
        qd90 = quantile_midpoint_drop_week(d_vals, d_ones, d_wks, nd_sub, wk, 0.90)
        qd95 = quantile_midpoint_drop_week(d_vals, d_ones, d_wks, nd_sub, wk, 0.95)
        qd_lo["Q90"].append(qd90)
        qd_lo["Q95"].append(qd95)
        tau_d_lo.append(qd95)
        eh_lo.append(exceed_share_weighted_drop_week(h_vals, h_ones, h_wks, nh_sub, wk, qd95))
        ed_lo.append(exceed_share_weighted_drop_week(d_vals, d_ones, d_wks, nd_sub, wk, qd95))

    # Guardrail: observed heard - deaf must not be < -2.24 SE
    obs_z_guard = {}
    for st in ("Q90", "Q95"):
        obs_diff = qh_full[st] - qd_full[st]
        obs_lo = [a - b for a, b in zip(qh_lo[st], qd_lo[st])]
        _, z_obs, _, _, _ = jackknife_summary(obs_diff, w_union, obs_lo)
        obs_z_guard[st] = z_obs
    obs_e_diff = eh_full - ed_full
    obs_e_lo = [a - b for a, b in zip(eh_lo, ed_lo)]
    _, z_obs_e, _, _, _ = jackknife_summary(obs_e_diff, w_union, obs_e_lo)
    obs_z_guard["E95"] = z_obs_e

    # Pre-build 3-point sorted entries
    mix_entries = build_mixture_entries(heard_rows, score_name, field, extra_key)
    mix_vals = [t[0] for t in mix_entries]
    mix_slots = [t[1] for t in mix_entries]
    mix_wks = [t[3] for t in mix_entries]

    # Precompute heard-only jackknife index map for exact add(p) over w_heard
    w_union_pos = {wk: idx for idx, wk in enumerate(w_union)}
    heard_idx_in_union = [w_union_pos[wk] for wk in w_heard]

    # Precompute drop-2-week baselines for heard and deaf ONCE (independent of p)
    n_u = len(w_union)
    h_w1 = [wks[0] for wks in h_wks]
    d_w0 = [wks[0] for wks in d_wks]
    d_w1 = [wks[1] if len(wks) > 1 else wks[0] for wks in d_wks]
    d_pair_cnt: dict[tuple[int, int], int] = collections.Counter()
    for a0, a1 in zip(d_w0, d_w1):
        if a0 != a1:
            d_pair_cnt[(a0, a1) if a0 < a1 else (a1, a0)] += 1

    def d_drop2_n(w1: int, w2: int) -> float:
        a_w, b_w = (w1, w2) if w1 < w2 else (w2, w1)
        return n_d - d_wk_cnt[w1] - d_wk_cnt[w2] + d_pair_cnt[(a_w, b_w)]

    def qmid_drop2_1wk(vals, weights, w_arr, total_w, w1, w2, q):
        cum_after = 0.0
        prev_val = 0.0
        prev_c = -1.0
        has_prev = False
        for idx in range(len(vals) - 1, -1, -1):
            wk = w_arr[idx]
            if wk == w1 or wk == w2:
                continue
            w = weights[idx]
            cum_before = total_w - cum_after - w
            c = (cum_before + 0.5 * w) / total_w
            if c <= q:
                if not has_prev:
                    return vals[idx]
                denom = prev_c - c
                if denom == 0.0:
                    return vals[idx]
                return vals[idx] + ((q - c) / denom) * (prev_val - vals[idx])
            prev_val = vals[idx]
            prev_c = c
            has_prev = True
            cum_after += w
        return prev_val

    def qmid_drop2_2wk(vals, w0_arr, w1_arr, total_w, w1, w2, q):
        cum_after = 0.0
        prev_val = 0.0
        prev_c = -1.0
        has_prev = False
        for idx in range(len(vals) - 1, -1, -1):
            a0 = w0_arr[idx]
            a1 = w1_arr[idx]
            if a0 == w1 or a0 == w2 or a1 == w1 or a1 == w2:
                continue
            cum_before = total_w - cum_after - 1.0
            c = (cum_before + 0.5) / total_w
            if c <= q:
                if not has_prev:
                    return vals[idx]
                denom = prev_c - c
                if denom == 0.0:
                    return vals[idx]
                return vals[idx] + ((q - c) / denom) * (prev_val - vals[idx])
            prev_val = vals[idx]
            prev_c = c
            has_prev = True
            cum_after += 1.0
        return prev_val

    def ex_drop2_1wk(vals, weights, w_arr, total_w, w1, w2, tau):
        acc = 0.0
        for idx in range(len(vals) - 1, -1, -1):
            if vals[idx] <= tau:
                break
            wk = w_arr[idx]
            if wk != w1 and wk != w2:
                acc += weights[idx]
        return acc / total_w

    def ex_drop2_2wk(vals, w0_arr, w1_arr, total_w, w1, w2, tau):
        acc = 0.0
        for idx in range(len(vals) - 1, -1, -1):
            if vals[idx] <= tau:
                break
            a0 = w0_arr[idx]
            a1 = w1_arr[idx]
            if a0 != w1 and a0 != w2 and a1 != w1 and a1 != w2:
                acc += 1.0
        return acc / total_w

    base_d2 = {}
    for i in range(n_u):
        wi = w_union[i]
        for j in range(i + 1, n_u):
            wj = w_union[j]
            nh2 = n_h - h_wk_cnt[wi] - h_wk_cnt[wj]
            nd2 = d_drop2_n(wi, wj)
            qh90 = qmid_drop2_1wk(h_vals, h_ones, h_w1, nh2, wi, wj, 0.90)
            qh95 = qmid_drop2_1wk(h_vals, h_ones, h_w1, nh2, wi, wj, 0.95)
            qd90 = qmid_drop2_2wk(d_vals, d_w0, d_w1, nd2, wi, wj, 0.90)
            qd95 = qmid_drop2_2wk(d_vals, d_w0, d_w1, nd2, wi, wj, 0.95)
            eh2 = ex_drop2_1wk(h_vals, h_ones, h_w1, nh2, wi, wj, qd95)
            ed2 = ex_drop2_2wk(d_vals, d_w0, d_w1, nd2, wi, wj, qd95)
            base_d2[(i, j)] = (nh2, qh90, qh95, qd90, qd95, eh2, ed2)

    curve = {}
    for p in P_GRID:
        # 1. Mean
        adds_p = [(p * v, w, wks) for v, w, wks in adds_100]
        add_m_val, add_m_se = t2565_contrast((1.0, adds_p))
        mz_val, mz_se = t2565_contrast((1.0, adds_p), (-1.0, heard_m_items))
        md_val, md_se = t2565_contrast((1.0, adds_p), (-1.0, heard_m_items), (1.0, deaf_m_items))
        z_add_m = add_m_val / max(add_m_se, 1e-12)
        z_mz = mz_val / max(mz_se, 1e-12)
        z_md = md_val / max(md_se, 1e-12)

        # LOWO worst single-week z for mean
        min_z_mz = float("inf")
        min_z_md = float("inf")
        min_z_add_m = float("inf")
        for wk in w_union:
            h_sub = [i for i in heard_m_items if wk not in i[2]]
            d_sub = [i for i in deaf_m_items if wk not in i[2]]
            a_sub = [i for i in adds_p if wk not in i[2]]
            v1, e1 = t2565_contrast((1.0, a_sub), (-1.0, h_sub))
            v2, e2 = t2565_contrast((1.0, a_sub), (-1.0, h_sub), (1.0, d_sub))
            v3, e3 = t2565_contrast((1.0, a_sub))
            min_z_mz = min(min_z_mz, v1 / max(e1, 1e-12))
            min_z_md = min(min_z_md, v2 / max(e2, 1e-12))
            min_z_add_m = min(min_z_add_m, v3 / max(e3, 1e-12))

        excl_m = (z_mz > Z_T2565) and (z_md > Z_T2565) and (z_add_m > Z_T2565) and (z_heard_over_zero > -Z_T2565)
        excl_m_lowo = excl_m and (min_z_mz > Z_T2565) and (min_z_md > Z_T2565) and (min_z_add_m > Z_T2565)

        # 2. Q90, Q95, E95 on exact 3-point mixture (filter strictly positive weights once)
        w0 = 1.0 - p
        wp = 0.5 * p
        nz_vals: list[float] = []
        nz_w: list[float] = []
        nz_wks: list[tuple[int, ...]] = []
        nz_w1: list[int] = []
        for mv, sl, mwk in zip(mix_vals, mix_slots, mix_wks):
            wt = w0 if sl == 0 else wp
            if wt > 0.0:
                nz_vals.append(mv)
                nz_w.append(wt)
                nz_wks.append(mwk)
                nz_w1.append(mwk[0])

        qmix_full = {
            "Q90": quantile_midpoint_sorted(nz_vals, nz_w, 0.90, n_h),
            "Q95": quantile_midpoint_sorted(nz_vals, nz_w, 0.95, n_h),
        }
        emix_full = exceed_share_weighted_sorted(nz_vals, nz_w, n_h, tau_d_full)

        qmix_lo = {"Q90": [], "Q95": []}
        emix_lo = []
        for u_idx, wk in enumerate(w_union):
            nh_sub = n_h - h_wk_cnt[wk]
            qmix_lo["Q90"].append(quantile_midpoint_drop_week(nz_vals, nz_w, nz_wks, nh_sub, wk, 0.90))
            qmix_lo["Q95"].append(quantile_midpoint_drop_week(nz_vals, nz_w, nz_wks, nh_sub, wk, 0.95))
            emix_lo.append(exceed_share_weighted_drop_week(nz_vals, nz_w, nz_wks, nh_sub, wk, tau_d_lo[u_idx]))

        stat_res = {
            "mean": {
                "add": add_m_val,
                "se_add": add_m_se,
                "z_add": z_add_m,
                "margin_zero": mz_val,
                "se_zero": mz_se,
                "z_zero": z_mz,
                "lowo_min_z_zero": min_z_mz,
                "margin_deaf": md_val,
                "se_deaf": md_se,
                "z_deaf": z_md,
                "lowo_min_z_deaf": min_z_md,
                "excluded": excl_m,
                "excluded_lowo": excl_m_lowo,
            }
        }

        for st in ("Q90", "Q95"):
            add_val = qmix_full[st] - qh_full[st]
            add_lo_h = [qmix_lo[st][i] - qh_lo[st][i] for i in heard_idx_in_union]
            se_add, z_add, _, _, _ = jackknife_summary(add_val, w_heard, add_lo_h)

            md_q = add_val - (qh_full[st] - qd_full[st])
            md_lo = [(qmix_lo[st][i] - qh_lo[st][i]) - (qh_lo[st][i] - qd_lo[st][i]) for i in range(len(w_union))]
            se_md_q, z_md_q, _, _, _ = jackknife_summary(md_q, w_union, md_lo)

            stat_res[st] = {
                "add": add_val,
                "se_add": se_add,
                "z_add": z_add,
                "margin_deaf": md_q,
                "se_deaf": se_md_q,
                "z_deaf": z_md_q,
                "excluded": (z_md_q > Z_T2565) and (z_add > Z_T2565) and (obs_z_guard[st] > -Z_T2565),
            }

        # E95
        add_e = emix_full - eh_full
        add_e_lo = [emix_lo[i] - eh_lo[i] for i in range(len(w_union))]
        se_add_e, z_add_e, _, _, _ = jackknife_summary(add_e, w_union, add_e_lo)

        mz_e = add_e - (eh_full - 0.05)
        mz_e_lo = [(emix_lo[i] - eh_lo[i]) - (eh_lo[i] - 0.05) for i in range(len(w_union))]
        se_mz_e, z_mz_e, _, _, _ = jackknife_summary(mz_e, w_union, mz_e_lo)

        md_e = add_e - (eh_full - ed_full)
        md_e_lo = [(emix_lo[i] - eh_lo[i]) - (eh_lo[i] - ed_lo[i]) for i in range(len(w_union))]
        se_md_e, z_md_e, _, _, _ = jackknife_summary(md_e, w_union, md_e_lo)

        stat_res["E95"] = {
            "add": add_e,
            "se_add": se_add_e,
            "z_add": z_add_e,
            "margin_zero": mz_e,
            "se_zero": se_mz_e,
            "z_zero": z_mz_e,
            "margin_deaf": md_e,
            "se_deaf": se_md_e,
            "z_deaf": z_md_e,
            "excluded": (
                (z_mz_e > Z_T2565)
                and (z_md_e > Z_T2565)
                and (z_add_e > Z_T2565)
                and (obs_z_guard["E95"] > -Z_T2565)
            ),
        }

        d2_q90_md = [[0.0] * n_u for _ in range(n_u)]
        d2_q95_md = [[0.0] * n_u for _ in range(n_u)]
        d2_e95_md = [[0.0] * n_u for _ in range(n_u)]
        d2_e95_mz = [[0.0] * n_u for _ in range(n_u)]
        d2_q90_add = [[0.0] * n_u for _ in range(n_u)]
        d2_q95_add = [[0.0] * n_u for _ in range(n_u)]
        d2_e95_add = [[0.0] * n_u for _ in range(n_u)]

        for i in range(n_u):
            wi = w_union[i]
            for j in range(i + 1, n_u):
                wj = w_union[j]
                nh2, qh90, qh95, qd90, qd95, eh2, ed2 = base_d2[(i, j)]
                qm90 = qmid_drop2_1wk(nz_vals, nz_w, nz_w1, nh2, wi, wj, 0.90)
                qm95 = qmid_drop2_1wk(nz_vals, nz_w, nz_w1, nh2, wi, wj, 0.95)
                em2 = ex_drop2_1wk(nz_vals, nz_w, nz_w1, nh2, wi, wj, qd95)

                a90 = qm90 - qh90
                a95 = qm95 - qh95
                ae95 = em2 - eh2
                m90 = a90 - (qh90 - qd90)
                m95 = a95 - (qh95 - qd95)
                me_d = ae95 - (eh2 - ed2)
                me_z = ae95 - (eh2 - 0.05)

                d2_q90_add[i][j] = d2_q90_add[j][i] = a90
                d2_q95_add[i][j] = d2_q95_add[j][i] = a95
                d2_e95_add[i][j] = d2_e95_add[j][i] = ae95
                d2_q90_md[i][j] = d2_q90_md[j][i] = m90
                d2_q95_md[i][j] = d2_q95_md[j][i] = m95
                d2_e95_md[i][j] = d2_e95_md[j][i] = me_d
                d2_e95_mz[i][j] = d2_e95_mz[j][i] = me_z

        min_z_q90_md = float("inf")
        min_z_q90_add = float("inf")
        min_z_q95_md = float("inf")
        min_z_q95_add = float("inf")
        min_z_e95_md = float("inf")
        min_z_e95_mz = float("inf")
        min_z_e95_add = float("inf")

        for i in range(n_u):
            rem_idx = [j for j in range(n_u) if j != i]
            rem_h_idx = [j for j in heard_idx_in_union if j != i]
            n_r = len(rem_idx)
            n_rh = len(rem_h_idx)

            def jk_z(theta_i: float, vals_i: list[float], n_eff: int) -> float:
                mb = math.fsum(vals_i) / n_eff
                se = math.sqrt(((n_eff - 1) / n_eff) * math.fsum((x - mb) ** 2 for x in vals_i))
                return theta_i / max(se, 1e-12)

            th_q90_add = qmix_lo["Q90"][i] - qh_lo["Q90"][i]
            th_q95_add = qmix_lo["Q95"][i] - qh_lo["Q95"][i]
            th_e95_add = emix_lo[i] - eh_lo[i]
            th_q90_md = th_q90_add - (qh_lo["Q90"][i] - qd_lo["Q90"][i])
            th_q95_md = th_q95_add - (qh_lo["Q95"][i] - qd_lo["Q95"][i])
            th_e95_md = th_e95_add - (eh_lo[i] - ed_lo[i])
            th_e95_mz = th_e95_add - (eh_lo[i] - 0.05)

            min_z_q90_md = min(min_z_q90_md, jk_z(th_q90_md, [d2_q90_md[i][j] for j in rem_idx], n_r))
            min_z_q95_md = min(min_z_q95_md, jk_z(th_q95_md, [d2_q95_md[i][j] for j in rem_idx], n_r))
            min_z_e95_md = min(min_z_e95_md, jk_z(th_e95_md, [d2_e95_md[i][j] for j in rem_idx], n_r))
            min_z_e95_mz = min(min_z_e95_mz, jk_z(th_e95_mz, [d2_e95_mz[i][j] for j in rem_idx], n_r))
            min_z_e95_add = min(min_z_e95_add, jk_z(th_e95_add, [d2_e95_add[i][j] for j in rem_idx], n_r))
            min_z_q90_add = min(min_z_q90_add, jk_z(th_q90_add, [d2_q90_add[i][j] for j in rem_h_idx], n_rh))
            min_z_q95_add = min(min_z_q95_add, jk_z(th_q95_add, [d2_q95_add[i][j] for j in rem_h_idx], n_rh))

        stat_res["Q90"]["lowo_min_z_deaf"] = min_z_q90_md
        stat_res["Q90"]["excluded_lowo"] = (
            stat_res["Q90"]["excluded"] and (min_z_q90_md > Z_T2565) and (min_z_q90_add > Z_T2565)
        )
        stat_res["Q95"]["lowo_min_z_deaf"] = min_z_q95_md
        stat_res["Q95"]["excluded_lowo"] = (
            stat_res["Q95"]["excluded"] and (min_z_q95_md > Z_T2565) and (min_z_q95_add > Z_T2565)
        )
        stat_res["E95"]["lowo_min_z_deaf"] = min_z_e95_md
        stat_res["E95"]["excluded_lowo"] = (
            stat_res["E95"]["excluded"]
            and (min_z_e95_md > Z_T2565)
            and (min_z_e95_mz > Z_T2565)
            and (min_z_e95_add > Z_T2565)
        )

        curve[p] = stat_res

    p_star = {}
    p_star_lowo = {}
    for st in ("mean", "Q90", "Q95", "E95"):
        ps = "NONE"
        ps_l = "NONE"
        for i_p, p in enumerate(P_GRID):
            if all(curve[p2][st]["excluded"] for p2 in P_GRID[i_p:]):
                ps = f"{p:.2f}"
                break
        for i_p, p in enumerate(P_GRID):
            if all(curve[p2][st]["excluded_lowo"] for p2 in P_GRID[i_p:]):
                ps_l = f"{p:.2f}"
                break
        p_star[st] = ps
        p_star_lowo[st] = ps_l

    return {"curve": curve, "p_star": p_star, "p_star_lowo": p_star_lowo, "obs_z_guard": obs_z_guard}


# ------------------------------------------------------------------ Module C2 & C3


def eval_mc_realized_mixture(heard_rows, deaf_rows, mode: str, seed: int):
    """Module C2 (mode='recording') and C3 (mode='week') Monte Carlo cross-checks."""
    rng = random.Random(seed)
    w_union = sorted({w for r in heard_rows for w in r["weeks"]} | {w for r in deaf_rows for w in r["weeks"]})
    w_heard = sorted({r["weeks"][0] for r in heard_rows})
    w_union_pos = {wk: idx for idx, wk in enumerate(w_union)}
    heard_idx_in_union = [w_union_pos[wk] for wk in w_heard]

    out = {}
    for sname, col, field in (("delay", 0, "later"), ("pause", 2, "pauses")):
        h_m_items = make_t2565_items(heard_rows, col)
        d_m_items = make_t2565_items(deaf_rows, col)
        h_zero_val, h_zero_se = t2565_contrast((1.0, h_m_items))
        z_h_zero = h_zero_val / max(h_zero_se, 1e-12)

        h_pairs = extract_score_pairs(heard_rows, sname)
        h_vals = [t[0] for t in h_pairs]
        h_wks = [t[1] for t in h_pairs]
        h_wk_cnt = collections.Counter(w for wks in h_wks for w in set(wks))
        d_pairs = extract_score_pairs(deaf_rows, sname)
        d_vals = [t[0] for t in d_pairs]
        d_wks = [t[1] for t in d_pairs]
        d_wk_cnt = collections.Counter(w for wks in d_wks for w in set(wks))
        n_h, n_d = len(h_vals), len(d_vals)

        qh90_full = quantile_type7_sorted(h_vals, 0.90)
        qh95_full = quantile_type7_sorted(h_vals, 0.95)
        qd90_full = quantile_type7_sorted(d_vals, 0.90)
        qd95_full = quantile_type7_sorted(d_vals, 0.95)
        eh_full = exceed_share_sorted(h_vals, qd95_full)
        ed_full = exceed_share_sorted(d_vals, qd95_full)

        qh90_lo, qh95_lo, qd90_lo, qd95_lo, eh_lo, ed_lo = [], [], [], [], [], []
        for wk in w_union:
            nh_sub = n_h - h_wk_cnt[wk]
            nd_sub = n_d - d_wk_cnt[wk]
            qh90_lo.append(quantile_type7_drop_week(h_vals, h_wks, nh_sub, wk, 0.90))
            qh95_lo.append(quantile_type7_drop_week(h_vals, h_wks, nh_sub, wk, 0.95))
            qd90 = quantile_type7_drop_week(d_vals, d_wks, nd_sub, wk, 0.90)
            qd95 = quantile_type7_drop_week(d_vals, d_wks, nd_sub, wk, 0.95)
            qd90_lo.append(qd90)
            qd95_lo.append(qd95)
            eh_lo.append(exceed_share_drop_week(h_vals, h_wks, nh_sub, wk, qd95))
            ed_lo.append(exceed_share_drop_week(d_vals, d_wks, nd_sub, wk, qd95))

        _, z_obs_90, _, _, _ = jackknife_summary(qh90_full - qd90_full, w_union, [a - b for a, b in zip(qh90_lo, qd90_lo)])
        _, z_obs_95, _, _, _ = jackknife_summary(qh95_full - qd95_full, w_union, [a - b for a, b in zip(qh95_lo, qd95_lo)])
        _, z_obs_e, _, _, _ = jackknife_summary(eh_full - ed_full, w_union, [a - b for a, b in zip(eh_lo, ed_lo)])

        # Pre-extract per-row arrays in file-sorted order
        row_y0 = [r["orig"][0] / r["orig"][1] if sname == "delay" else r["orig"][2] for r in heard_rows]
        row_w = [r["orig"][1] if sname == "delay" else 1.0 for r in heard_rows]
        row_v0 = [r["orig"][col] for r in heard_rows]
        row_wks = [r["weeks"] for r in heard_rows]
        row_yp = []
        row_dv = []
        for idx_r, r in enumerate(heard_rows):
            yps = []
            dvs = []
            for s in r[field]:
                if s is not None:
                    yp = s[0] / s[1] if sname == "delay" else s[2]
                    dv = s[col] * (row_w[idx_r] / s[1] if col == 0 else 1.0) - row_v0[idx_r]
                else:
                    yp = row_y0[idx_r]
                    dv = 0.0
                yps.append(yp)
                dvs.append(dv)
            row_yp.append((yps[0], yps[1]))
            row_dv.append((dvs[0], dvs[1]))

        out[sname] = {}
        for p in P_GRID:
            k_w = max(1, round(len(w_heard) * p)) if mode == "week" else 0
            z_lists = {st: [] for st in ("mean", "Q90", "Q95", "E95")}
            pass_cnt = {st: 0 for st in ("mean", "Q90", "Q95", "E95")}
            for _ in range(R_MC):
                if mode == "week":
                    wl = list(w_heard)
                    rng.shuffle(wl)
                    active = set(wl[:k_w])
                    mix_pairs = []
                    adds_rep = []
                    for i_r in range(n_h):
                        d_idx = rng.randrange(2)
                        if row_wks[i_r][0] in active:
                            mix_pairs.append((row_yp[i_r][d_idx], row_wks[i_r]))
                            adds_rep.append((row_dv[i_r][d_idx], row_w[i_r], row_wks[i_r]))
                        else:
                            mix_pairs.append((row_y0[i_r], row_wks[i_r]))
                            adds_rep.append((0.0, row_w[i_r], row_wks[i_r]))
                else:
                    mix_pairs = []
                    adds_rep = []
                    for i_r in range(n_h):
                        u = rng.random()
                        d_idx = rng.randrange(2)
                        if u < p:
                            mix_pairs.append((row_yp[i_r][d_idx], row_wks[i_r]))
                            adds_rep.append((row_dv[i_r][d_idx], row_w[i_r], row_wks[i_r]))
                        else:
                            mix_pairs.append((row_y0[i_r], row_wks[i_r]))
                            adds_rep.append((0.0, row_w[i_r], row_wks[i_r]))

                # Mean
                am_v, am_e = t2565_contrast((1.0, adds_rep))
                mz_v, mz_e = t2565_contrast((1.0, adds_rep), (-1.0, h_m_items))
                md_v, md_e = t2565_contrast((1.0, adds_rep), (-1.0, h_m_items), (1.0, d_m_items))
                za_m = am_v / max(am_e, 1e-12)
                zz_m = mz_v / max(mz_e, 1e-12)
                zd_m = md_v / max(md_e, 1e-12)
                z_lists["mean"].append(zd_m)
                if zz_m > Z_T2565 and zd_m > Z_T2565 and za_m > Z_T2565 and z_h_zero > -Z_T2565:
                    pass_cnt["mean"] += 1

                # Q90, Q95, E95
                mix_pairs.sort(key=lambda t: t[0])
                m_vals = [t[0] for t in mix_pairs]
                m_wks = [t[1] for t in mix_pairs]
                qm90_f = quantile_type7_sorted(m_vals, 0.90)
                qm95_f = quantile_type7_sorted(m_vals, 0.95)
                em_f = exceed_share_sorted(m_vals, qd95_full)

                qm90_lo, qm95_lo, em_lo = [], [], []
                for u_idx, wk in enumerate(w_union):
                    nh_sub = n_h - h_wk_cnt[wk]
                    qm90_lo.append(quantile_type7_drop_week(m_vals, m_wks, nh_sub, wk, 0.90))
                    qm95_lo.append(quantile_type7_drop_week(m_vals, m_wks, nh_sub, wk, 0.95))
                    em_lo.append(exceed_share_drop_week(m_vals, m_wks, nh_sub, wk, qd95_lo[u_idx]))

                # Q90
                a90 = qm90_f - qh90_full
                _, za90, _, _, _ = jackknife_summary(a90, w_heard, [qm90_lo[i] - qh90_lo[i] for i in heard_idx_in_union])
                md90 = a90 - (qh90_full - qd90_full)
                _, zd90, _, _, _ = jackknife_summary(
                    md90, w_union, [(qm90_lo[i] - qh90_lo[i]) - (qh90_lo[i] - qd90_lo[i]) for i in range(len(w_union))]
                )
                z_lists["Q90"].append(zd90)
                if zd90 > Z_T2565 and za90 > Z_T2565 and z_obs_90 > -Z_T2565:
                    pass_cnt["Q90"] += 1

                # Q95
                a95 = qm95_f - qh95_full
                _, za95, _, _, _ = jackknife_summary(a95, w_heard, [qm95_lo[i] - qh95_lo[i] for i in heard_idx_in_union])
                md95 = a95 - (qh95_full - qd95_full)
                _, zd95, _, _, _ = jackknife_summary(
                    md95, w_union, [(qm95_lo[i] - qh95_lo[i]) - (qh95_lo[i] - qd95_lo[i]) for i in range(len(w_union))]
                )
                z_lists["Q95"].append(zd95)
                if zd95 > Z_T2565 and za95 > Z_T2565 and z_obs_95 > -Z_T2565:
                    pass_cnt["Q95"] += 1

                # E95
                ae = em_f - eh_full
                _, zae, _, _, _ = jackknife_summary(ae, w_union, [em_lo[i] - eh_lo[i] for i in range(len(w_union))])
                mze = ae - (eh_full - 0.05)
                _, zze, _, _, _ = jackknife_summary(
                    mze, w_union, [(em_lo[i] - eh_lo[i]) - (eh_lo[i] - 0.05) for i in range(len(w_union))]
                )
                mde = ae - (eh_full - ed_full)
                _, zde, _, _, _ = jackknife_summary(
                    mde, w_union, [(em_lo[i] - eh_lo[i]) - (eh_lo[i] - ed_lo[i]) for i in range(len(w_union))]
                )
                z_lists["E95"].append(zde)
                if zze > Z_T2565 and zde > Z_T2565 and zae > Z_T2565 and z_obs_e > -Z_T2565:
                    pass_cnt["E95"] += 1

            out[sname][p] = {
                "k_weeks": k_w,
                "stats": {
                    st: (quantile_type7(z_lists[st], 0.5), pass_cnt[st] / R_MC)
                    for st in ("mean", "Q90", "Q95", "E95")
                },
            }
    return out


# ------------------------------------------------------------------ Module D


def contrast_pair_tails(h_rows, d_rows, score_name: str):
    """Compute mean, Q90, Q95, E95 for h_rows vs d_rows with two-way LOWO jackknife."""
    col = 0 if score_name == "delay" else 2
    hm = make_t2565_items(h_rows, col)
    dm = make_t2565_items(d_rows, col)
    m_diff, m_se = t2565_contrast((1.0, hm), (-1.0, dm))
    out = {"mean": (t2565_mean(hm), t2565_mean(dm), m_diff, m_se, m_diff / max(m_se, 1e-12))}

    w_union = sorted({w for r in h_rows for w in r["weeks"]} | {w for r in d_rows for w in r["weeks"]})
    hp = extract_score_pairs(h_rows, score_name)
    dp = extract_score_pairs(d_rows, score_name)
    hv, hw = [t[0] for t in hp], [t[1] for t in hp]
    dv, dw = [t[0] for t in dp], [t[1] for t in dp]
    h_cnt = collections.Counter(w for wks in hw for w in set(wks))
    d_cnt = collections.Counter(w for wks in dw for w in set(wks))
    nh, nd = len(hv), len(dv)

    tau_f = quantile_type7_sorted(dv, 0.95)
    lo_map = {"Q90": [], "Q95": [], "E95": []}
    for wk in w_union:
        nh_s = nh - h_cnt[wk]
        nd_s = nd - d_cnt[wk]
        tau_s = quantile_type7_drop_week(dv, dw, nd_s, wk, 0.95)
        lo_map["Q90"].append(
            quantile_type7_drop_week(hv, hw, nh_s, wk, 0.90) - quantile_type7_drop_week(dv, dw, nd_s, wk, 0.90)
        )
        lo_map["Q95"].append(quantile_type7_drop_week(hv, hw, nh_s, wk, 0.95) - tau_s)
        lo_map["E95"].append(
            exceed_share_drop_week(hv, hw, nh_s, wk, tau_s) - exceed_share_drop_week(dv, dw, nd_s, wk, tau_s)
        )

    for st, q in (("Q90", 0.90), ("Q95", 0.95)):
        vh = quantile_type7_sorted(hv, q)
        vd = tau_f if st == "Q95" else quantile_type7_sorted(dv, q)
        diff = vh - vd
        se, z, _, _, _ = jackknife_summary(diff, w_union, lo_map[st])
        out[st] = (vh, vd, diff, se, z)
    eh = exceed_share_sorted(hv, tau_f)
    ed = exceed_share_sorted(dv, tau_f)
    diff_e = eh - ed
    se_e, z_e, _, _, _ = jackknife_summary(diff_e, w_union, lo_map["E95"])
    out["E95"] = (eh, ed, diff_e, se_e, z_e)
    return out


def eval_covariate_diagnostics(heard_rows, deaf_rows):
    w_union = sorted({w for r in heard_rows for w in r["weeks"]} | {w for r in deaf_rows for w in r["weeks"]})
    # Weight w_d distribution and active-pause share
    hw = sorted(r["orig"][1] for r in heard_rows)
    dw = sorted(r["orig"][1] for r in deaf_rows)
    h_act_share = sum(1 for r in heard_rows if round(r["orig"][3]) >= 2) / len(heard_rows)
    d_act_share = sum(1 for r in deaf_rows if round(r["orig"][3]) >= 2) / len(deaf_rows)

    # Interval-weighted delay Q90/Q95
    h_ent = sorted(
        [(r["orig"][0] / r["orig"][1], r["orig"][1], r["weeks"], r["file"]) for r in heard_rows],
        key=lambda t: (t[0], t[3]),
    )
    d_ent = sorted(
        [(r["orig"][0] / r["orig"][1], r["orig"][1], r["weeks"], r["file"]) for r in deaf_rows],
        key=lambda t: (t[0], t[3]),
    )
    hv, hwt, hwk = [t[0] for t in h_ent], [t[1] for t in h_ent], [t[2] for t in h_ent]
    dv, dwt, dwk = [t[0] for t in d_ent], [t[1] for t in d_ent], [t[2] for t in d_ent]
    htot = math.fsum(hwt)
    dtot = math.fsum(dwt)
    hw_gone = collections.defaultdict(float)
    for wv, wks in zip(hwt, hwk):
        for w in set(wks):
            hw_gone[w] += wv
    dw_gone = collections.defaultdict(float)
    for wv, wks in zip(dwt, dwk):
        for w in set(wks):
            dw_gone[w] += wv

    wdelay = {}
    for st, q in (("Q90", 0.90), ("Q95", 0.95)):
        qh = quantile_midpoint_sorted(hv, hwt, q, htot)
        qd = quantile_midpoint_sorted(dv, dwt, q, dtot)
        diff = qh - qd
        lo = [
            quantile_midpoint_drop_week(hv, hwt, hwk, htot - hw_gone[wk], wk, q)
            - quantile_midpoint_drop_week(dv, dwt, dwk, dtot - dw_gone[wk], wk, q)
            for wk in w_union
        ]
        se, z, _, _, _ = jackknife_summary(diff, w_union, lo)
        wdelay[st] = (qh, qd, diff, se, z)

    # Active-pause subset (n_p >= 2)
    h_act = [r for r in heard_rows if round(r["orig"][3]) >= 2]
    d_act = [r for r in deaf_rows if round(r["orig"][3]) >= 2]
    w_act = sorted({w for r in h_act for w in r["weeks"]} | {w for r in d_act for w in r["weeks"]})
    hp = extract_score_pairs(h_act, "pause")
    dp = extract_score_pairs(d_act, "pause")
    hpv, hpw = [t[0] for t in hp], [t[1] for t in hp]
    dpv, dpw = [t[0] for t in dp], [t[1] for t in dp]
    h_cnt = collections.Counter(w for wks in hpw for w in set(wks))
    d_cnt = collections.Counter(w for wks in dpw for w in set(wks))
    apause = {}
    for st, q in (("Q90", 0.90), ("Q95", 0.95)):
        qh = quantile_type7_sorted(hpv, q)
        qd = quantile_type7_sorted(dpv, q)
        diff = qh - qd
        lo = [
            quantile_type7_drop_week(hpv, hpw, len(hpv) - h_cnt[wk], wk, q)
            - quantile_type7_drop_week(dpv, dpw, len(dpv) - d_cnt[wk], wk, q)
            for wk in w_act
        ]
        se, z, _, _, _ = jackknife_summary(diff, w_act, lo)
        apause[st] = (qh, qd, diff, se, z)

    return {
        "w_d_heard": (math.fsum(hw) / len(hw), quantile_type7_sorted(hw, 0.5), quantile_type7_sorted(hw, 0.1), quantile_type7_sorted(hw, 0.9)),
        "w_d_deaf": (math.fsum(dw) / len(dw), quantile_type7_sorted(dw, 0.5), quantile_type7_sorted(dw, 0.1), quantile_type7_sorted(dw, 0.9)),
        "active_pause_heard": (len(h_act), h_act_share),
        "active_pause_deaf": (len(d_act), d_act_share),
        "weighted_delay": wdelay,
        "active_pause": apause,
    }


def eval_week_swap_permutation(heard_rows, deaf_rows, mod_b):
    """Negative Control D1: within-week heard/deaf block-swap permutation (B_perm = 1,000)."""
    rng = random.Random(SEED_PERM)
    w_shot = sorted({r["weeks"][0] for r in heard_rows} | {r["weeks"][0] for r in deaf_rows})
    w_idx = {w: i for i, w in enumerate(w_shot)}

    # Pre-sort combined (val, is_heard, w_shot_idx) for each score so each permutation is O(N) partition without re-sort!
    combined = {}
    for sname in ("delay", "pause"):
        arr = []
        for r in heard_rows:
            v = r["orig"][0] / r["orig"][1] if sname == "delay" else r["orig"][2]
            arr.append((v, 1, w_idx[r["weeks"][0]], r["file"]))
        for r in deaf_rows:
            v = r["orig"][0] / r["orig"][1] if sname == "delay" else r["orig"][2]
            arr.append((v, 0, w_idx[r["weeks"][0]], r["file"]))
        arr.sort(key=lambda t: (t[0], t[3]))
        combined[sname] = [(t[0], t[1], t[2]) for t in arr]

    perm_vals: dict[tuple[str, str], list[float]] = {
        (sname, st): [] for sname in ("delay", "pause") for st in ("Q90", "Q95", "E95")
    }
    for _ in range(B_PERM):
        swaps = [rng.random() < 0.5 for _ in w_shot]
        for sname in ("delay", "pause"):
            ph = []
            pd = []
            for v, is_h, wi in combined[sname]:
                go_h = (is_h == 1) ^ swaps[wi]
                if go_h:
                    ph.append(v)
                else:
                    pd.append(v)
            tau = quantile_type7_sorted(pd, 0.95)
            perm_vals[(sname, "Q90")].append(quantile_type7_sorted(ph, 0.90) - quantile_type7_sorted(pd, 0.90))
            perm_vals[(sname, "Q95")].append(quantile_type7_sorted(ph, 0.95) - tau)
            perm_vals[(sname, "E95")].append(exceed_share_sorted(ph, tau) - exceed_share_sorted(pd, tau))

    out = {}
    for sname in ("delay", "pause"):
        for st in ("Q90", "Q95", "E95"):
            obs = mod_b[sname]["stats"][st]["diff"]
            arr = perm_vals[(sname, st)]
            m = math.fsum(arr) / B_PERM
            sd = math.sqrt(math.fsum((x - m) ** 2 for x in arr) / (B_PERM - 1))
            ge = sum(1 for x in arr if x >= obs)
            p_perm = (1 + ge) / (B_PERM + 1)
            out[(sname, st)] = (obs, m, sd, p_perm, ge)
    return out


def eval_deaf_split_calibration(deaf_rows):
    """Negative Control D2: true-null deaf-vs-deaf week-split jackknife calibration (B_split = 200)."""
    rng = random.Random(SEED_SPLIT)
    w_deaf_shot = sorted({r["weeks"][0] for r in deaf_rows})
    w_deaf_union = sorted({w for r in deaf_rows for w in r["weeks"]})
    k_half = len(w_deaf_shot) // 2

    pre = {}
    for sname in ("delay", "pause"):
        dp = extract_score_pairs(deaf_rows, sname)
        pre[sname] = [(t[0], t[1]) for t in dp]

    z_store: dict[tuple[str, str], list[float]] = {
        (sname, st): [] for sname in ("delay", "pause") for st in ("Q90", "Q95", "E95")
    }
    for _ in range(B_SPLIT):
        perm_w = list(w_deaf_shot)
        rng.shuffle(perm_w)
        group_a = set(perm_w[:k_half])
        for sname in ("delay", "pause"):
            hv, hw, dv, dw = [], [], [], []
            for v, wks in pre[sname]:
                if wks[0] in group_a:
                    hv.append(v)
                    hw.append(wks)
                else:
                    dv.append(v)
                    dw.append(wks)
            nh, nd = len(hv), len(dv)
            h_cnt = collections.Counter(w for wks in hw for w in set(wks))
            d_cnt = collections.Counter(w for wks in dw for w in set(wks))
            tau_f = quantile_type7_sorted(dv, 0.95)
            d90_f = quantile_type7_sorted(hv, 0.90) - quantile_type7_sorted(dv, 0.90)
            d95_f = quantile_type7_sorted(hv, 0.95) - tau_f
            de_f = exceed_share_sorted(hv, tau_f) - exceed_share_sorted(dv, tau_f)

            lo90, lo95, loe = [], [], []
            for wk in w_deaf_union:
                nh_s = nh - h_cnt[wk]
                nd_s = nd - d_cnt[wk]
                tau_s = quantile_type7_drop_week(dv, dw, nd_s, wk, 0.95)
                lo90.append(
                    quantile_type7_drop_week(hv, hw, nh_s, wk, 0.90)
                    - quantile_type7_drop_week(dv, dw, nd_s, wk, 0.90)
                )
                lo95.append(quantile_type7_drop_week(hv, hw, nh_s, wk, 0.95) - tau_s)
                loe.append(
                    exceed_share_drop_week(hv, hw, nh_s, wk, tau_s)
                    - exceed_share_drop_week(dv, dw, nd_s, wk, tau_s)
                )
            for st, fval, lo in (("Q90", d90_f, lo90), ("Q95", d95_f, lo95), ("E95", de_f, loe)):
                _, z, _, _, _ = jackknife_summary(fval, w_deaf_union, lo)
                z_store[(sname, st)].append(z)

    out = {}
    for key, arr in z_store.items():
        m = math.fsum(arr) / B_SPLIT
        sd = math.sqrt(math.fsum((x - m) ** 2 for x in arr) / (B_SPLIT - 1))
        fpr224 = sum(1 for x in arr if x > Z_T2565) / B_SPLIT
        fpr264 = sum(1 for x in arr if x > Z_TAIL) / B_SPLIT
        out[key] = (m, sd, fpr224, fpr264)
    return out


# ------------------------------------------------------------------ Verdict


def evaluate_verdict(mod_b, mod_c1, d_stations, d_perm):
    gates = {}
    any_found = False
    any_nominal = False
    for sname in ("delay", "pause"):
        dq05 = mod_b[sname]["stats"]["Q05"]["diff"]
        dq10 = mod_b[sname]["stats"]["Q10"]["diff"]
        dq90 = mod_b[sname]["stats"]["Q90"]["diff"]
        dq95 = mod_b[sname]["stats"]["Q95"]["diff"]
        for st in ("Q90", "Q95", "E95"):
            rec = mod_b[sname]["stats"][st]
            p_perm = d_perm[(sname, st)][3]
            pos_stn = sum(1 for stn in STATIONS if d_stations[(stn, sname)]["vs_all"][st][2] > 0.0)
            g1 = rec["z_jack"] > Z_TAIL
            g2 = rec["p_boot"] < ALPHA_BONF
            g3 = p_perm < ALPHA_BONF
            g4 = pos_stn >= 3
            asym_ok = (dq90 > abs(min(0.0, dq10))) if st == "Q90" else (dq95 > abs(min(0.0, dq05)))
            g5 = (rec["lowo_min"] > 0.0) and asym_ok
            passed_all = g1 and g2 and g3 and g4 and g5
            nominal = (rec["z_jack"] > Z_T2565) and (rec["p_boot"] < ALPHA_NOM)
            if passed_all:
                any_found = True
            if nominal:
                any_nominal = True
            gates[(sname, st)] = {
                "g1_z_jack": g1,
                "g2_p_boot": g2,
                "g3_p_perm": g3,
                "g4_stations": g4,
                "pos_stations": pos_stn,
                "g5_lowo_asym": g5,
                "passed_all": passed_all,
                "nominal_flag": nominal,
            }

    delay_power = any(
        (mod_c1["delay"]["curve"][1.00][st]["z_deaf"] > Z_T2565)
        and (mod_c1["delay"]["curve"][1.00][st]["z_add"] > Z_T2565)
        for st in ("Q90", "Q95", "E95")
    )
    pause_power = any(
        (mod_c1["pause"]["curve"][1.00][st]["z_deaf"] > Z_T2565)
        and (mod_c1["pause"]["curve"][1.00][st]["z_add"] > Z_T2565)
        for st in ("Q90", "Q95", "E95")
    )

    if any_found:
        verdict = "TAIL_EXCESS_FOUND"
    elif (not any_nominal) and delay_power and pause_power:
        verdict = "NO_TAIL_EXCESS"
    else:
        verdict = "UNRESOLVED"

    return {
        "gates": gates,
        "delay_power_p100": delay_power,
        "pause_power_p100": pause_power,
        "verdict": verdict,
    }


# ------------------------------------------------------------------ Formatting


def build_summary_text() -> str:
    n_sha = verify_checksums()
    kf_hits = check_known_faults()
    data = load_data()
    h_el = data["heard_elig"]
    d_el = data["deaf_elig"]
    l_med = data["l_med"]
    h_loud = [r for r in h_el if r["loud"] >= l_med]
    d_loud = [r for r in d_el if r["loud"] >= l_med]

    # Module A
    a_main = run_t2565_verdict(h_el, d_el)
    a_loud = run_t2565_verdict(h_loud, d_loud)
    a_limits = run_limits_replay(h_el, d_el)

    # Verify against all 28/28 contrasts in score.txt (14 primary + 14 louder half)
    ref_score = {
        ("primary", "delay", "heard_over_nothing"): (0.0006, 0.0038, 0.16),
        ("primary", "delay", "heard_over_deaf"): (0.0020, 0.0089, 0.22),
        ("primary", "delay", "planted_more_than_shots_over_nothing"): (0.0722, 0.0079, 9.14),
        ("primary", "delay", "planted_more_than_shots_over_deaf"): (0.0708, 0.0107, 6.64),
        ("primary", "delay", "planted_adds"): (0.0728, 0.0051, 14.28),
        ("primary", "delay", "planted_adds_in_deaf"): (0.0932, 0.0083, 11.21),
        ("primary", "delay", "deaf_over_nothing"): (-0.0014, 0.0082, -0.17),
        ("primary", "pause", "heard_over_nothing"): (-0.0015, 0.0041, -0.35),
        ("primary", "pause", "heard_over_deaf"): (-0.0052, 0.0079, -0.66),
        ("primary", "pause", "planted_more_than_shots_over_nothing"): (0.0282, 0.0054, 5.24),
        ("primary", "pause", "planted_more_than_shots_over_deaf"): (0.0319, 0.0082, 3.91),
        ("primary", "pause", "planted_adds"): (0.0267, 0.0024, 11.35),
        ("primary", "pause", "planted_adds_in_deaf"): (0.1540, 0.0128, 12.02),
        ("primary", "pause", "deaf_over_nothing"): (0.0037, 0.0065, 0.58),
        ("louder_half", "delay", "heard_over_nothing"): (-0.0033, 0.0063, -0.52),
        ("louder_half", "delay", "heard_over_deaf"): (-0.0044, 0.0117, -0.37),
        ("louder_half", "delay", "planted_more_than_shots_over_nothing"): (0.0788, 0.0134, 5.90),
        ("louder_half", "delay", "planted_more_than_shots_over_deaf"): (0.0799, 0.0153, 5.22),
        ("louder_half", "delay", "planted_adds"): (0.0755, 0.0081, 9.35),
        ("louder_half", "delay", "planted_adds_in_deaf"): (0.0934, 0.0116, 8.05),
        ("louder_half", "delay", "deaf_over_nothing"): (0.0011, 0.0112, 0.10),
        ("louder_half", "pause", "heard_over_nothing"): (0.0044, 0.0058, 0.76),
        ("louder_half", "pause", "heard_over_deaf"): (-0.0010, 0.0103, -0.10),
        ("louder_half", "pause", "planted_more_than_shots_over_nothing"): (0.0256, 0.0074, 3.44),
        ("louder_half", "pause", "planted_more_than_shots_over_deaf"): (0.0310, 0.0104, 2.98),
        ("louder_half", "pause", "planted_adds"): (0.0300, 0.0035, 8.50),
        ("louder_half", "pause", "planted_adds_in_deaf"): (0.1600, 0.0162, 9.85),
        ("louder_half", "pause", "deaf_over_nothing"): (0.0055, 0.0089, 0.61),
    }
    cohort_blocks = {"primary": a_main, "louder_half": a_loud}
    replay_max_v_err = 0.0
    replay_max_e_err = 0.0
    replay_max_z_err = 0.0
    for (cname, sn, ck), (rv, re, rz) in ref_score.items():
        v, e = cohort_blocks[cname][sn]["contrasts"][ck]
        z = v / max(e, 1e-9)
        replay_max_v_err = max(replay_max_v_err, abs(v - rv))
        replay_max_e_err = max(replay_max_e_err, abs(e - re))
        replay_max_z_err = max(replay_max_z_err, abs(z - rz))
    ref_limits = {
        "8ms": "ruled_out",
        "3ms": "not_ruled_out",
        "4ms": "not_ruled_out",
        "5ms": "ruled_out",
        "6ms": "ruled_out",
        "1in20": "ruled_out",
        "1in40": "not_ruled_out",
        "1in30": "not_ruled_out",
        "1in25": "ruled_out",
    }
    limits_match = all(ref_limits[row[0]] == row[7] for row in a_limits)
    replay_pass = (
        replay_max_v_err <= 0.00015
        and replay_max_e_err <= 0.00015
        and replay_max_z_err <= 0.02
        and a_main["overall"] == "no"
        and a_loud["overall"] == "no"
        and limits_match
    )

    # Module B
    mod_b = compute_tail_block(h_el, d_el, SEED_BOOT_MAIN, B_BOOT)

    # Module C1
    mod_c1 = {
        "delay": eval_c1_curve(h_el, d_el, "delay", "later", None),
        "pause": eval_c1_curve(h_el, d_el, "pause", "pauses", None),
    }

    # Module C2 & C3
    mod_c2 = eval_mc_realized_mixture(h_el, d_el, "recording", SEED_MC_REC)
    mod_c3 = eval_mc_realized_mixture(h_el, d_el, "week", SEED_MC_WEEK)

    # Module C4
    extra_kind = {k: kind for k, kind, _ in PLANTED_EXTRA_COLS}
    mod_c4 = {
        sz: eval_c1_curve(h_el, d_el, extra_kind[sz], None, sz)
        for sz in C4_SIZES
    }

    # Module D
    d_stations = {}
    for stn in STATIONS:
        hs = [r for r in h_el if r["station"] == stn]
        ds = [r for r in d_el if r["station"] == stn]
        for sname in ("delay", "pause"):
            d_stations[(stn, sname)] = {
                "n_heard": len(hs),
                "n_deaf": len(ds),
                "vs_all": contrast_pair_tails(hs, d_el, sname),
                "vs_stn": contrast_pair_tails(hs, ds, sname),
            }
    d_loud_b = compute_tail_block(h_loud, d_loud, SEED_BOOT_LOUD, B_BOOT)
    d_loud_c1 = {
        "delay": eval_c1_curve(h_loud, d_loud, "delay", "later", None),
        "pause": eval_c1_curve(h_loud, d_loud, "pause", "pauses", None),
    }
    d_leak = {
        "n_heard": len(data["heard_leak"]),
        "n_deaf": len(data["deaf_leak"]),
        "delay": contrast_pair_tails(data["heard_leak"], data["deaf_leak"], "delay"),
        "pause": contrast_pair_tails(data["heard_leak"], data["deaf_leak"], "pause"),
    }
    d_cov = eval_covariate_diagnostics(h_el, d_el)
    d_perm = eval_week_swap_permutation(h_el, d_el, mod_b)
    d_split = eval_deaf_split_calibration(d_el)

    verdict_info = evaluate_verdict(mod_b, mod_c1, d_stations, d_perm)

    lines: list[str] = []
    lines.append("# T-2565 Air-Gun Minority-Tail Audit Summary")
    lines.append("# Frozen plan: experiments/air-gun-minority-tail/plan.md")
    lines.append("")

    # META
    lines.append("[META]")
    lines.append(f"sha256_verified={n_sha}/{len(PINNED_SHA256)}")
    lines.append(f"known_faults_s2184_hits={kf_hits}")
    lines.append(f"heard_total={len(data['heard_all'])} heard_quiet={len(data['heard_quiet'])} heard_eligible={len(h_el)} heard_leak={len(data['heard_leak'])}")
    lines.append(f"deaf_total={len(data['deaf_all'])} deaf_quiet={len(data['deaf_quiet'])} deaf_eligible={len(d_el)} deaf_leak={len(data['deaf_leak'])}")
    lines.append(f"planted_extra_rows={data['planted_rows']} louder_cutoff_db={l_med:.6f} louder_heard={len(h_loud)} louder_deaf={len(d_loud)}")
    lines.append("")

    # MODULE A
    lines.append("[MODULE_A_T2565_REPLAY]")
    for cohort_name, block in (("primary", a_main), ("louder_half", a_loud)):
        lines.append(f"A_VERDICT cohort={cohort_name} delay={block['delay']['verdict']} pause={block['pause']['verdict']} overall={block['overall']}")
        for sname in ("delay", "pause"):
            sb = block[sname]
            for grp in ("heard", "deaf", "adds"):
                mv, n_it, n_wk, share = sb[grp]
                lines.append(f"A_GROUP cohort={cohort_name} score={sname} group={grp} mean={mv:+.6f} n={n_it} weeks={n_wk} max_week_share={share:.6f}")
            for ck, (v, e) in sb["contrasts"].items():
                z = v / max(e, 1e-9)
                lines.append(f"A_CONTRAST cohort={cohort_name} score={sname} name={ck} val={v:+.6f} se={e:.6f} z={z:+.4f}")
            st_str = " ".join(f"{k}={v:+.6f}" for k, v in sb["stations"].items())
            lines.append(f"A_STATIONS cohort={cohort_name} score={sname} {st_str}")
    for label, kind, z0, zd, addv, za, min_l, status in a_limits:
        lines.append(
            f"A_LIMIT size={label} score={kind} z_zero={z0:+.4f} z_deaf={zd:+.4f} add={addv:+.6f} z_add={za:+.4f} lowo_min_z={min_l:+.4f} status={status}"
        )
    lines.append(
        f"A_REPLAY_CHECK pass={int(replay_pass)} checked_contrasts={len(ref_score)} max_val_err={replay_max_v_err:.6f} max_se_err={replay_max_e_err:.6f} max_z_err={replay_max_z_err:.4f} limits_match={int(limits_match)}"
    )
    lines.append("")

    # MODULE B
    lines.append("[MODULE_B_UPPER_TAILS]")
    for sname in ("delay", "pause"):
        rb = mod_b[sname]
        lines.append(
            f"B_THRESH score={sname} tau_deaf_q95={rb['tau_full']:+.6f} e95_heard={rb['e95_h_full']:.6f} e95_deaf={rb['e95_d_full']:.6f} b_used={rb['b_used']}"
        )
        for st in ("Q90", "Q95", "E95", "Q99", "Q05", "Q10"):
            r = rb["stats"][st]
            tier = "primary" if st in ("Q90", "Q95", "E95") else "secondary"
            lines.append(
                f"B_STAT score={sname} stat={st} tier={tier} heard={r['heard']:+.6f} deaf={r['deaf']:+.6f} diff={r['diff']:+.6f} "
                f"se_jack={r['se_jack']:.6f} z_jack={r['z_jack']:+.4f} lowo_min={r['lowo_min']:+.6f} lowo_max={r['lowo_max']:+.6f} "
                f"wk_infl={r['wk_infl']} se_boot={r['se_boot']:.6f} ci95_lo={r['ci95_lo']:+.6f} ci95_hi={r['ci95_hi']:+.6f} "
                f"p_boot={r['p_boot']:.6f} boot_le_zero={r['boot_le_zero']}"
            )
    lines.append("")

    # MODULE C1
    lines.append("[MODULE_C1_EXACT_MINORITY_MIXTURE]")
    for sname in ("delay", "pause"):
        c1 = mod_c1[sname]
        lines.append(
            f"C1_PSTAR score={sname} mean={c1['p_star']['mean']} Q90={c1['p_star']['Q90']} Q95={c1['p_star']['Q95']} E95={c1['p_star']['E95']} "
            f"lowo_mean={c1['p_star_lowo']['mean']} lowo_Q90={c1['p_star_lowo']['Q90']} lowo_Q95={c1['p_star_lowo']['Q95']} lowo_E95={c1['p_star_lowo']['E95']}"
        )
        for p in P_GRID:
            row_m = c1["curve"][p]["mean"]
            lines.append(
                f"C1_MEAN score={sname} p={p:.2f} add={row_m['add']:+.6f} se_add={row_m['se_add']:.6f} z_add={row_m['z_add']:+.4f} "
                f"m_zero={row_m['margin_zero']:+.6f} se_zero={row_m['se_zero']:.6f} z_zero={row_m['z_zero']:+.4f} lowo_z_zero={row_m['lowo_min_z_zero']:+.4f} "
                f"m_deaf={row_m['margin_deaf']:+.6f} se_deaf={row_m['se_deaf']:.6f} z_deaf={row_m['z_deaf']:+.4f} lowo_z_deaf={row_m['lowo_min_z_deaf']:+.4f} "
                f"excl={int(row_m['excluded'])} excl_lowo={int(row_m['excluded_lowo'])}"
            )
            for st in ("Q90", "Q95"):
                rq = c1["curve"][p][st]
                lines.append(
                    f"C1_TAIL score={sname} p={p:.2f} stat={st} add={rq['add']:+.6f} se_add={rq['se_add']:.6f} z_add={rq['z_add']:+.4f} "
                    f"m_deaf={rq['margin_deaf']:+.6f} se_deaf={rq['se_deaf']:.6f} z_deaf={rq['z_deaf']:+.4f} lowo_z_deaf={rq['lowo_min_z_deaf']:+.4f} "
                    f"excl={int(rq['excluded'])} excl_lowo={int(rq['excluded_lowo'])}"
                )
            re = c1["curve"][p]["E95"]
            lines.append(
                f"C1_E95 score={sname} p={p:.2f} add={re['add']:+.6f} se_add={re['se_add']:.6f} z_add={re['z_add']:+.4f} "
                f"m_zero={re['margin_zero']:+.6f} se_zero={re['se_zero']:.6f} z_zero={re['z_zero']:+.4f} "
                f"m_deaf={re['margin_deaf']:+.6f} se_deaf={re['se_deaf']:.6f} z_deaf={re['z_deaf']:+.4f} lowo_z_deaf={re['lowo_min_z_deaf']:+.4f} "
                f"excl={int(re['excluded'])} excl_lowo={int(re['excluded_lowo'])}"
            )
    lines.append("")

    # MODULE C2
    lines.append("[MODULE_C2_MC_RECORDING_MIXTURE]")
    for sname in ("delay", "pause"):
        for p in P_GRID:
            sts = mod_c2[sname][p]["stats"]
            parts = " ".join(f"{st}_med_z={sts[st][0]:+.4f} {st}_pass={sts[st][1]:.4f}" for st in ("mean", "Q90", "Q95", "E95"))
            lines.append(f"C2_MC score={sname} p={p:.2f} reps={R_MC} {parts}")
    lines.append("")

    # MODULE C3
    lines.append("[MODULE_C3_MC_WEEK_CLUSTERED_MIXTURE]")
    for sname in ("delay", "pause"):
        for p in P_GRID:
            rec = mod_c3[sname][p]
            sts = rec["stats"]
            parts = " ".join(f"{st}_med_z={sts[st][0]:+.4f} {st}_pass={sts[st][1]:.4f}" for st in ("mean", "Q90", "Q95", "E95"))
            lines.append(f"C3_WEEK score={sname} p={p:.2f} k_weeks={rec['k_weeks']} reps={R_MC} {parts}")
    lines.append("")

    # MODULE C4
    lines.append("[MODULE_C4_SMALLER_PLANTED_SIZES]")
    for sz in C4_SIZES:
        c4 = mod_c4[sz]
        sname = extra_kind[sz]
        lines.append(
            f"C4_PSTAR size={sz} score={sname} mean={c4['p_star']['mean']} Q90={c4['p_star']['Q90']} Q95={c4['p_star']['Q95']} E95={c4['p_star']['E95']} "
            f"lowo_mean={c4['p_star_lowo']['mean']} lowo_Q90={c4['p_star_lowo']['Q90']} lowo_Q95={c4['p_star_lowo']['Q95']} lowo_E95={c4['p_star_lowo']['E95']}"
        )
        for p in P_GRID:
            cv = c4["curve"][p]
            parts = " ".join(
                f"{st}_z={cv[st]['z_deaf']:+.4f} {st}_ex={int(cv[st]['excluded'])}" for st in ("mean", "Q90", "Q95", "E95")
            )
            lines.append(f"C4_ROW size={sz} score={sname} p={p:.2f} {parts}")
    lines.append("")

    # MODULE D
    lines.append("[MODULE_D_STRATA_DIAGNOSTICS_CONTROLS]")
    for stn in STATIONS:
        for sname in ("delay", "pause"):
            rec = d_stations[(stn, sname)]
            for ref_name, ref_key in (("all_deaf", "vs_all"), ("stn_deaf", "vs_stn")):
                for st in ("mean", "Q90", "Q95", "E95"):
                    vh, vd, diff, se, z = rec[ref_key][st]
                    lines.append(
                        f"D_STATION station={stn} score={sname} ref={ref_name} stat={st} n_heard={rec['n_heard']} n_deaf={rec['n_deaf']} "
                        f"heard={vh:+.6f} deaf={vd:+.6f} diff={diff:+.6f} se_jack={se:.6f} z_jack={z:+.4f}"
                    )

    for sname in ("delay", "pause"):
        rb = d_loud_b[sname]
        lines.append(
            f"D_LOUD_THRESH score={sname} tau_deaf_q95={rb['tau_full']:+.6f} e95_heard={rb['e95_h_full']:.6f} e95_deaf={rb['e95_d_full']:.6f} b_used={rb['b_used']}"
        )
        for st in ("Q90", "Q95", "E95", "Q99", "Q05", "Q10"):
            r = rb["stats"][st]
            lines.append(
                f"D_LOUD_STAT score={sname} stat={st} heard={r['heard']:+.6f} deaf={r['deaf']:+.6f} diff={r['diff']:+.6f} "
                f"se_jack={r['se_jack']:.6f} z_jack={r['z_jack']:+.4f} lowo_min={r['lowo_min']:+.6f} lowo_max={r['lowo_max']:+.6f} "
                f"wk_infl={r['wk_infl']} se_boot={r['se_boot']:.6f} ci95_lo={r['ci95_lo']:+.6f} ci95_hi={r['ci95_hi']:+.6f} "
                f"p_boot={r['p_boot']:.6f} boot_le_zero={r['boot_le_zero']}"
            )
        lc1 = d_loud_c1[sname]
        lines.append(
            f"D_LOUD_PSTAR score={sname} mean={lc1['p_star']['mean']} Q90={lc1['p_star']['Q90']} Q95={lc1['p_star']['Q95']} E95={lc1['p_star']['E95']} "
            f"lowo_mean={lc1['p_star_lowo']['mean']} lowo_Q90={lc1['p_star_lowo']['Q90']} lowo_Q95={lc1['p_star_lowo']['Q95']} lowo_E95={lc1['p_star_lowo']['E95']}"
        )

    for sname in ("delay", "pause"):
        for st in ("mean", "Q90", "Q95", "E95"):
            vh, vd, diff, se, z = d_leak[sname][st]
            lines.append(
                f"D_LEAK score={sname} stat={st} n_heard={d_leak['n_heard']} n_deaf={d_leak['n_deaf']} "
                f"heard={vh:+.6f} deaf={vd:+.6f} diff={diff:+.6f} se_jack={se:.6f} z_jack={z:+.4f}"
            )

    wh = d_cov["w_d_heard"]
    wd = d_cov["w_d_deaf"]
    lines.append(f"D_COV_WEIGHT group=heard mean={wh[0]:.6f} median={wh[1]:.6f} q10={wh[2]:.6f} q90={wh[3]:.6f}")
    lines.append(f"D_COV_WEIGHT group=deaf mean={wd[0]:.6f} median={wd[1]:.6f} q10={wd[2]:.6f} q90={wd[3]:.6f}")
    lines.append(
        f"D_COV_ACTIVE_PAUSE heard_n={d_cov['active_pause_heard'][0]} heard_share={d_cov['active_pause_heard'][1]:.6f} "
        f"deaf_n={d_cov['active_pause_deaf'][0]} deaf_share={d_cov['active_pause_deaf'][1]:.6f}"
    )
    for st in ("Q90", "Q95"):
        vh, vd, diff, se, z = d_cov["weighted_delay"][st]
        lines.append(f"D_COV_WEIGHTED_DELAY stat={st} heard={vh:+.6f} deaf={vd:+.6f} diff={diff:+.6f} se_jack={se:.6f} z_jack={z:+.4f}")
    for st in ("Q90", "Q95"):
        vh, vd, diff, se, z = d_cov["active_pause"][st]
        lines.append(f"D_COV_ACTIVE_PAUSE_TAIL stat={st} heard={vh:+.6f} deaf={vd:+.6f} diff={diff:+.6f} se_jack={se:.6f} z_jack={z:+.4f}")

    for sname in ("delay", "pause"):
        for st in ("Q90", "Q95", "E95"):
            obs, m, sd, p_perm, ge = d_perm[(sname, st)]
            lines.append(
                f"D_PERM score={sname} stat={st} obs={obs:+.6f} perm_mean={m:+.6f} perm_sd={sd:.6f} p_perm={p_perm:.6f} ge_count={ge} reps={B_PERM}"
            )
    for sname in ("delay", "pause"):
        for st in ("Q90", "Q95", "E95"):
            mz, sdz, f224, f264 = d_split[(sname, st)]
            lines.append(
                f"D_SPLIT score={sname} stat={st} mean_z={mz:+.4f} sd_z={sdz:.4f} fpr_224={f224:.4f} fpr_264={f264:.4f} reps={B_SPLIT}"
            )
    lines.append("")

    # VERDICT
    lines.append("[VERDICT]")
    for sname in ("delay", "pause"):
        for st in ("Q90", "Q95", "E95"):
            g = verdict_info["gates"][(sname, st)]
            lines.append(
                f"V_GATE score={sname} stat={st} g1_z={int(g['g1_z_jack'])} g2_boot={int(g['g2_p_boot'])} g3_perm={int(g['g3_p_perm'])} "
                f"g4_stn={int(g['g4_stations'])} pos_stn={g['pos_stations']} g5_lowo_asym={int(g['g5_lowo_asym'])} "
                f"passed_all={int(g['passed_all'])} nominal={int(g['nominal_flag'])}"
            )
    lines.append(
        f"V_POWER delay_p100={int(verdict_info['delay_power_p100'])} pause_p100={int(verdict_info['pause_power_p100'])}"
    )
    lines.append(f"PRIMARY_VERDICT={verdict_info['verdict']}")
    lines.append(
        f"PSTAR_DELAY_8MS mean={mod_c1['delay']['p_star']['mean']} Q90={mod_c1['delay']['p_star']['Q90']} "
        f"Q95={mod_c1['delay']['p_star']['Q95']} E95={mod_c1['delay']['p_star']['E95']}"
    )
    lines.append(
        f"PSTAR_PAUSE_1IN20 mean={mod_c1['pause']['p_star']['mean']} Q90={mod_c1['pause']['p_star']['Q90']} "
        f"Q95={mod_c1['pause']['p_star']['Q95']} E95={mod_c1['pause']['p_star']['E95']}"
    )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Run T-2565 air-gun minority-tail audit.")
    parser.add_argument("--no-write", action="store_true", help="Compare generated output with existing summary.txt without writing.")
    args = parser.parse_args()

    text = build_summary_text()
    if args.no_write:
        if not SUMMARY_PATH.exists():
            print("ERROR: summary.txt does not exist", file=sys.stderr)
            return 1
        raw = SUMMARY_PATH.read_bytes()
        if raw != text.encode("utf-8"):
            existing = raw.decode("utf-8", errors="replace")
            print("ERROR: --no-write output differs from summary.txt", file=sys.stderr)
            for i, (a_l, b_l) in enumerate(zip(existing.splitlines(), text.splitlines()), 1):
                if a_l != b_l:
                    print(f"First diff at line {i}:\n  file: {a_l}\n  calc: {b_l}", file=sys.stderr)
                    break
            return 1
        print("NO_WRITE_CHECK PASS: 0 differences from summary.txt")
        return 0

    SUMMARY_PATH.write_bytes(text.encode("utf-8"))
    print(f"Wrote {SUMMARY_PATH.relative_to(ROOT)} ({len(text.splitlines())} lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
