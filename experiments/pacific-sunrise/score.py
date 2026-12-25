#!/usr/bin/env python3
"""Pre-registered Pacific continental-slope replication of #2802 (T-2802).

Tests whether MBARI MARS Monterey Canyon (891 m, S470O 2015-2022, MIT) and
human-annotated California HARPs (SDCLDE15, 580-1,308 m) show a true pre-sunrise
drop in sperm whale click presence relative to BOTH flanks (before and after),
cancelling linear night->day trends and distinguishing a true hole from the
curved night->day step observed in the Atlantic (#2802 plan-6).
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np

MARS_LAT = 36.7125
MARS_LON_TRUE = -122.1869
MARS_LON_TYPO = -121.1868  # written in presence.R (4.0 min east / inland)
SPLIT_CUTOFF = "2018-12-17"  # #1670 reserved boundary
MIN_EFFORT_H = 23.0
N_FLIPS = 20000
N_BOOT = 10000
SEED = 20261225

# Standard Scripps HARP site coordinates (checked/logged against DCLDE 2015 metadata)
SDCLDE_SITES = {
    "CINMS-B": {"lat": 34.275, "lon": -120.018, "depth_m": 580, "band": "upper"},
    "CINMS-C": {"lat": 34.316, "lon": -120.803, "depth_m": 780, "band": "upper"},
    # Post-review fix (2026-12-25): official DCLDE 2015 metadata JSON DEPLOY_LAT/DEPLOY_LON (was 35.125, -120.996)
    "DCPP-C": {"lat": 35.4, "lon": -121.56, "depth_m": 1000, "band": "upper"},
    "SOCAL-R": {"lat": 33.128, "lon": -120.119, "depth_m": 1202, "band": "deep"},
    "SOCAL-E": {"lat": 32.658, "lon": -119.477, "depth_m": 1308, "band": "deep"},
}
# Known multi-day timestamp typos (documented in SOURCES.md #sdclde15)
SDCLDE_BAD_ROWS = {
    ("SOCAL-E", "hf_dev"): {66},
    ("SOCAL-R", "hf_dev"): {178},
    ("DCPP-C", "hf_dev"): {103},
}
SDCLDE_LINE32 = ("DCPP-C", "hf_dev", 32)


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while ch := f.read(4 * 1024 * 1024):
            h.update(ch)
    return h.hexdigest()


def noaa_solar_elevation_deg(unix_ts: np.ndarray, lat_deg: float, lon_deg: float) -> np.ndarray:
    """NOAA/Meeus solar elevation (degrees, unrefracted geometric) for UTC Unix timestamps."""
    jd = unix_ts / 86400.0 + 2440587.5
    t = (jd - 2451545.0) / 36525.0
    l0 = np.mod(280.46646 + t * (36000.76983 + t * 0.0003032), 360.0)
    m = 357.52911 + t * (35999.05029 - 0.0001537 * t)
    e = 0.016708634 - t * (0.000042037 + 0.0000001267 * t)
    m_rad = np.radians(m)
    c = (
        np.sin(m_rad) * (1.914602 - t * (0.004817 + 0.000014 * t))
        + np.sin(2.0 * m_rad) * (0.019993 - 0.000101 * t)
        + np.sin(3.0 * m_rad) * 0.000289
    )
    sun_long = l0 + c
    omega = 125.04 - 1934.136 * t
    app_long = sun_long - 0.00569 - 0.00478 * np.sin(np.radians(omega))
    obliq0 = 23.0 + (26.0 + (21.448 - t * (46.815 + t * (0.00059 - t * 0.001813))) / 60.0) / 60.0
    obliq = obliq0 + 0.00256 * np.cos(np.radians(omega))
    decl = np.arcsin(np.sin(np.radians(obliq)) * np.sin(np.radians(app_long)))
    y = np.tan(np.radians(obliq / 2.0)) ** 2
    l0_rad = np.radians(l0)
    eq_time = 4.0 * np.degrees(
        y * np.sin(2.0 * l0_rad)
        - 2.0 * e * np.sin(m_rad)
        + 4.0 * e * y * np.sin(m_rad) * np.cos(2.0 * l0_rad)
        - 0.5 * y * y * np.sin(4.0 * l0_rad)
        - 1.25 * e * e * np.sin(2.0 * m_rad)
    )
    utc_min = np.mod(unix_ts, 86400.0) / 60.0
    true_solar_min = np.mod(utc_min + eq_time + 4.0 * lon_deg, 1440.0)
    ha = np.where(true_solar_min / 4.0 < 0.0, true_solar_min / 4.0 + 180.0, true_solar_min / 4.0 - 180.0)
    lat_r = math.radians(lat_deg)
    cos_z = np.clip(
        math.sin(lat_r) * np.sin(decl) + math.cos(lat_r) * np.cos(decl) * np.cos(np.radians(ha)),
        -1.0,
        1.0,
    )
    return 90.0 - np.degrees(np.arccos(cos_z))


def noaa_sunrise_sunset_utc_s(date_obj: dt.date, lat_deg: float, lon_deg: float) -> tuple[float, float]:
    """Return UTC Unix timestamps of solar sunrise and sunset (alt = -0.833 deg) on date_obj."""
    t0 = dt.datetime(date_obj.year, date_obj.month, date_obj.day, 12, 0, tzinfo=dt.timezone.utc).timestamp()
    jd = t0 / 86400.0 + 2440587.5
    t = (jd - 2451545.0) / 36525.0
    l0 = (280.46646 + t * (36000.76983 + t * 0.0003032)) % 360.0
    m = 357.52911 + t * (35999.05029 - 0.0001537 * t)
    e = 0.016708634 - t * (0.000042037 + 0.0000001267 * t)
    mr = math.radians(m)
    c = math.sin(mr) * (1.914602 - t * (0.004817 + 0.000014 * t)) + math.sin(2 * mr) * (0.019993 - 0.000101 * t) + math.sin(3 * mr) * 0.000289
    omega = 125.04 - 1934.136 * t
    app_long = (l0 + c) - 0.00569 - 0.00478 * math.sin(math.radians(omega))
    obliq0 = 23.0 + (26.0 + (21.448 - t * (46.815 + t * (0.00059 - t * 0.001813))) / 60.0) / 60.0
    obliq = obliq0 + 0.00256 * math.cos(math.radians(omega))
    decl = math.asin(math.sin(math.radians(obliq)) * math.sin(math.radians(app_long)))
    y = math.tan(math.radians(obliq / 2.0)) ** 2
    lr = math.radians(l0)
    eq_time = 4.0 * math.degrees(
        y * math.sin(2 * lr)
        - 2 * e * math.sin(mr)
        + 4 * e * y * math.sin(mr) * math.cos(2 * lr)
        - 0.5 * y * y * math.sin(4 * lr)
        - 1.25 * e * e * math.sin(2 * mr)
    )
    cos_ha = (math.cos(math.radians(90.833)) / (math.cos(math.radians(lat_deg)) * math.cos(decl))) - math.tan(math.radians(lat_deg)) * math.tan(decl)
    cos_ha = max(-1.0, min(1.0, cos_ha))
    ha_deg = math.degrees(math.acos(cos_ha))
    noon_min = 720.0 - 4.0 * lon_deg - eq_time
    sr_min = noon_min - 4.0 * ha_deg
    ss_min = noon_min + 4.0 * ha_deg
    day0 = dt.datetime(date_obj.year, date_obj.month, date_obj.day, 0, 0, tzinfo=dt.timezone.utc).timestamp()
    return day0 + sr_min * 60.0, day0 + ss_min * 60.0


def block_stats(before: np.ndarray, dawn: np.ndarray, after: np.ndarray, block: int = 4, seed: int = SEED) -> dict[str, Any]:
    """Paired contiguous-block sign-flip & bootstrap relative change vs midpoint, before, and after."""
    ok = np.isfinite(before) & np.isfinite(dawn) & np.isfinite(after)
    b, m, a = before[ok], dawn[ok], after[ok]
    n = len(b)
    if n < 4:
        return {"n_days": n, "before": None, "dawn": None, "after": None}
    rng = np.random.default_rng(seed)
    n_blk = (n + block - 1) // block
    blk_ids = np.arange(n) // block

    def sign_flip_p(diff: np.ndarray) -> float:
        s = np.bincount(blk_ids, weights=diff, minlength=n_blk)
        flips = rng.choice(np.array([-1.0, 1.0]), size=(N_FLIPS, n_blk))
        obs = float(diff.sum())
        dist = flips @ s
        return float((1 + np.sum(dist <= obs)) / (N_FLIPS + 1))

    mid = 0.5 * (b + a)
    mb, mm, ma, mmid = float(b.mean()), float(m.mean()), float(a.mean()), float(mid.mean())

    def rel_pct(num: float, den: float) -> float | None:
        return round(100.0 * num / den, 2) if den > 1e-12 else None

    # Block bootstrap for relative % change vs midpoint (and vs before/after)
    blk_b = np.bincount(blk_ids, weights=b, minlength=n_blk)
    blk_m = np.bincount(blk_ids, weights=m, minlength=n_blk)
    blk_a = np.bincount(blk_ids, weights=a, minlength=n_blk)
    blk_mid = 0.5 * (blk_b + blk_a)
    picks = rng.integers(0, n_blk, size=(N_BOOT, n_blk))
    s_m = blk_m[picks].sum(axis=1)
    s_mid = blk_mid[picks].sum(axis=1)
    s_b = blk_b[picks].sum(axis=1)
    s_a = blk_a[picks].sum(axis=1)
    ok_mid = s_mid > 1e-12
    ci_mid = np.percentile(100.0 * (s_m[ok_mid] - s_mid[ok_mid]) / s_mid[ok_mid], [2.5, 97.5]) if ok_mid.any() else [None, None]
    ok_b = s_b > 1e-12
    ci_b = np.percentile(100.0 * (s_m[ok_b] - s_b[ok_b]) / s_b[ok_b], [2.5, 97.5]) if ok_b.any() else [None, None]
    ok_a = s_a > 1e-12
    ci_a = np.percentile(100.0 * (s_m[ok_a] - s_a[ok_a]) / s_a[ok_a], [2.5, 97.5]) if ok_a.any() else [None, None]

    return {
        "n_days": n,
        "block_days": block,
        "before": round(mb, 5),
        "dawn": round(mm, 5),
        "after": round(ma, 5),
        "mid": round(mmid, 5),
        "pct_vs_mid": rel_pct(mm - mmid, mmid),
        "ci_vs_mid": [round(float(ci_mid[0]), 2), round(float(ci_mid[1]), 2)] if ci_mid[0] is not None else None,
        "p_vs_mid": round(sign_flip_p(m - mid), 5),
        "pct_vs_before": rel_pct(mm - mb, mb),
        "ci_vs_before": [round(float(ci_b[0]), 2), round(float(ci_b[1]), 2)] if ci_b[0] is not None else None,
        "p_vs_before": round(sign_flip_p(m - b), 5),
        "pct_vs_after": rel_pct(mm - ma, ma),
        "ci_vs_after": [round(float(ci_a[0]), 2), round(float(ci_a[1]), 2)] if ci_a[0] is not None else None,
        "p_vs_after": round(sign_flip_p(m - a), 5),
    }


def eval_mars_windows(
    click_ts_sorted: np.ndarray,
    dates: list[dt.date],
    event_mode: str = "sunrise",
    lon_deg: float = MARS_LON_TRUE,
    bin_s: int = 300,
    w_before: tuple[int, int] = (-150, -70),
    w_dawn: tuple[int, int] = (-40, 0),
    w_after: tuple[int, int] = (30, 110),
    min_clicks: int = 1,
    count_mode: bool = False,
    active_only: bool = False,
    block: int = 4,
    fixed_utc_h: float | None = None,
    seed: int = SEED,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Compute per-day before/dawn/after bin rates relative to sunrise/sunset/fixed UTC."""
    b_arr, d_arr, a_arr = [], [], []
    daily_out = []
    for d in dates:
        if fixed_utc_h is not None:
            t_ev = dt.datetime(d.year, d.month, d.day, 0, 0, tzinfo=dt.timezone.utc).timestamp() + fixed_utc_h * 3600.0
        else:
            sr, ss = noaa_sunrise_sunset_utc_s(d, MARS_LAT, lon_deg)
            t_ev = sr if event_mode == "sunrise" else ss
        if active_only:
            i0 = int(np.searchsorted(click_ts_sorted, t_ev - 4 * 3600.0))
            i1 = int(np.searchsorted(click_ts_sorted, t_ev + 4 * 3600.0))
            if i1 - i0 == 0:
                continue

        def rate_in(win_min: tuple[int, int]) -> float:
            lo = t_ev + win_min[0] * 60.0
            hi = t_ev + win_min[1] * 60.0
            n_bins = int(round((hi - lo) / bin_s))
            i0 = int(np.searchsorted(click_ts_sorted, lo, side="left"))
            i1 = int(np.searchsorted(click_ts_sorted, hi, side="left"))
            if i1 == i0:
                return 0.0
            if count_mode:
                return float((i1 - i0) / n_bins)
            idx = np.floor((click_ts_sorted[i0:i1] - lo) / bin_s).astype(np.int64)
            idx = idx[(idx >= 0) & (idx < n_bins)]
            cnts = np.bincount(idx, minlength=n_bins)
            return float(np.mean(cnts >= min_clicks))

        vb, vd, va = rate_in(w_before), rate_in(w_dawn), rate_in(w_after)
        b_arr.append(vb); d_arr.append(vd); a_arr.append(va)
        daily_out.append({
            "date": d.isoformat(),
            "event_utc": round(t_ev, 1),
            "before": round(vb, 6),
            "dawn": round(vd, 6),
            "after": round(va, 6),
        })
    stats = block_stats(np.array(b_arr), np.array(d_arr), np.array(a_arr), block=block, seed=seed)
    return stats, daily_out


def profile_around_event(
    click_ts_sorted: np.ndarray,
    dates: list[dt.date],
    event_mode: str = "sunrise",
    lon_deg: float = MARS_LON_TRUE,
    half_h: float = 4.0,
    step_min: int = 30,
) -> list[dict[str, Any]]:
    edges = np.arange(-half_h * 60.0, half_h * 60.0 + step_min, step_min)
    n_slots = len(edges) - 1
    n_sub = int(step_min // 5)
    sums = np.zeros(n_slots, dtype=np.float64)
    for d in dates:
        sr, ss = noaa_sunrise_sunset_utc_s(d, MARS_LAT, lon_deg)
        t_ev = sr if event_mode == "sunrise" else ss
        lo = t_ev + edges[0] * 60.0
        hi = t_ev + edges[-1] * 60.0
        i0 = int(np.searchsorted(click_ts_sorted, lo, side="left"))
        i1 = int(np.searchsorted(click_ts_sorted, hi, side="left"))
        if i1 == i0:
            continue
        idx = np.floor((click_ts_sorted[i0:i1] - lo) / 300.0).astype(np.int64)
        idx = idx[(idx >= 0) & (idx < n_slots * n_sub)]
        if len(idx):
            pres = (np.bincount(idx, minlength=n_slots * n_sub) >= 1).reshape(n_slots, n_sub).mean(axis=1)
            sums += pres
    out = []
    for k in range(n_slots):
        out.append({
            "start_min": float(edges[k]),
            "end_min": float(edges[k + 1]),
            "center_min": float(0.5 * (edges[k] + edges[k + 1])),
            "rate": round(float(sums[k] / max(1, len(dates))), 5),
        })
    return out


def solar_elev_profile(click_ts_sorted: np.ndarray, dates: list[dt.date], lon_deg: float = MARS_LON_TRUE, step_deg: float = 3.0) -> list[dict[str, Any]]:
    edges = np.arange(-24.0, 24.0 + step_deg, step_deg)
    n_b = len(edges) - 1
    # Evaluate 5-min bin centers for all eligible days
    day_ts = []
    for d in dates:
        d0 = dt.datetime(d.year, d.month, d.day, 0, 0, tzinfo=dt.timezone.utc).timestamp()
        day_ts.append(d0 + np.arange(150.0, 86400.0, 300.0))
    all_c = np.concatenate(day_ts)
    elev = noaa_solar_elevation_deg(all_c, MARS_LAT, lon_deg)
    # Mark presence for each 5-min bin
    pres = np.zeros(len(all_c), dtype=np.float64)
    idx_c = np.searchsorted(all_c - 150.0, click_ts_sorted, side="right") - 1
    ok = (idx_c >= 0) & (idx_c < len(all_c)) & (click_ts_sorted >= all_c[np.clip(idx_c, 0, len(all_c) - 1)] - 150.0) & (click_ts_sorted < all_c[np.clip(idx_c, 0, len(all_c) - 1)] + 150.0)
    pres[idx_c[ok]] = 1.0
    # Only morning bins (local solar time before noon -> UTC < 20:00 at -122.2 W)
    tod_h = np.mod(all_c, 86400.0) / 3600.0
    am_mask = (tod_h >= 6.0) & (tod_h < 20.0)
    out = []
    for k in range(n_b):
        m = am_mask & (elev >= edges[k]) & (elev < edges[k + 1])
        out.append({
            "lo_deg": float(edges[k]),
            "hi_deg": float(edges[k + 1]),
            "center_deg": float(0.5 * (edges[k] + edges[k + 1])),
            "n_bins": int(m.sum()),
            "rate": round(float(pres[m].mean()), 5) if m.any() else None,
        })
    return out


def load_effort_dates(mat_path: Path, min_hours: float = MIN_EFFORT_H) -> tuple[list[dt.date], dict[str, Any]]:
    import scipy.io
    mat = scipy.io.loadmat(str(mat_path), simplify_cells=True)
    D = mat["D"]
    # Mirror presence.R: ct = D[[2]], ct_n = ct[44,,1]/12/60, dnum = D[[5]]
    # Handle 0-based indexing in Python carefully & log exact array shapes!
    if isinstance(D, dict):
        ct = np.asarray(D["ct"], dtype=np.float64)
        dnum = np.asarray(D["time"], dtype=np.float64).ravel()
    elif isinstance(D, (list, tuple, np.ndarray)):
        ct = np.asarray(D[1], dtype=np.float64)
        dnum = np.asarray(D[4], dtype=np.float64).ravel()
    else:
        raise ValueError(f"Unexpected D type in recording_time.mat: {type(D)}")
    # ct shape expected: (>=44, n_days, 3) for 5-min bins (12 per hour -> /12 = hours)
    # In R: ct[44,,1]/12/60 -> probably seconds or 5-s samples (12/min * 60 min/hr)!
    # Check median of total sum across axis=-1 to confirm units transparently.
    row43 = ct[43] if ct.ndim == 3 else ct
    tot_raw = row43.sum(axis=-1)
    med_raw = float(np.median(tot_raw[tot_raw > 0])) if np.any(tot_raw > 0) else 0.0
    # Convert to hours: in presence.R it divides by 12 and 60 (=720) -> 5-s bins per day = 17280!
    scale = 720.0 if med_raw > 5000 else (12.0 if med_raw > 100 else 1.0)
    hours = tot_raw / scale
    eligible = []
    for dn, hr in zip(dnum, hours):
        if np.isfinite(dn) and np.isfinite(hr) and hr >= min_hours:
            d_obj = dt.date.fromordinal(int(round(dn - 366.0)))
            if d_obj >= dt.date(2015, 8, 1):
                eligible.append(d_obj)
    eligible = sorted(set(eligible))
    meta = {
        "ct_shape": list(ct.shape),
        "dnum_len": int(len(dnum)),
        "med_raw_total": round(med_raw, 2),
        "divisor_to_hours": scale,
        "min_hours": min_hours,
        "n_eligible_days": len(eligible),
        "first_day": eligible[0].isoformat() if eligible else None,
        "last_day": eligible[-1].isoformat() if eligible else None,
    }
    return eligible, meta


def load_mars_clicks(csv_path: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    ts_list, ici_list, sol_list = [], [], []
    with open(csv_path) as f:
        rdr = csv.DictReader(f)
        for r in rdr:
            t_str = r["time"].strip()
            # Handle optional fractional seconds
            dto = dt.datetime.fromisoformat(t_str.replace("Z", "+00:00"))
            if dto.tzinfo is None:
                dto = dto.replace(tzinfo=dt.timezone.utc)
            ts_list.append(dto.timestamp())
            ici_list.append(float(r["ICI"]))
            sol_list.append(float(r["soldeg"]))
    ts = np.array(ts_list, dtype=np.float64)
    ici = np.array(ici_list, dtype=np.float64)
    sol = np.array(sol_list, dtype=np.float64)
    order = np.argsort(ts)
    return ts[order], ici[order], sol[order]


def score_sdclde15(data_dir: Path, drop_line32: bool = False) -> dict[str, Any]:
    """Secondary independent human-annotated California HARP panel (active mornings)."""
    files = [
        ("CINMS-B", "hf_dev", data_dir / "CINMS-B_hf_dev.csv"),
        ("CINMS-C", "hf_dev", data_dir / "CINMS-C_hf_dev.csv"),
        ("DCPP-C", "hf_dev", data_dir / "DCPP-C_hf_dev.csv"),
        ("DCPP-C", "hf_eval", data_dir / "DCPP-C_hf_eval.csv"),
        ("SOCAL-R", "hf_dev", data_dir / "SOCAL-R_hf_dev.csv"),
        ("SOCAL-E", "hf_dev", data_dir / "SOCAL-E_hf_dev.csv"),
    ]
    spans_by_site: dict[str, list[tuple[float, float]]] = defaultdict(list)
    skipped = 0
    for site, split, fp in files:
        if not fp.exists():
            continue
        bad = SDCLDE_BAD_ROWS.get((site, split), set())
        with open(fp) as f:
            rdr = csv.reader(f)
            for row_num, row in enumerate(rdr, start=1):
                if row_num in bad:
                    skipped += 1
                    continue
                if drop_line32 and (site, split, row_num) == SDCLDE_LINE32:
                    skipped += 1
                    continue
                joined = " ".join(row)
                if "Pm" not in joined and "pm" not in joined.lower() and not any(c.strip() == "Pm" for c in row):
                    continue
                # Extract ISO-like timestamps (Start, End) flexibly matching Scripps DCLDE CSV schema
                times = []
                for c in row:
                    cs = c.strip()
                    if len(cs) >= 16 and cs[4:5] == "-" and ("T" in cs or " " in cs):
                        try:
                            dto = dt.datetime.fromisoformat(cs.replace("Z", "+00:00"))
                            if dto.tzinfo is None:
                                dto = dto.replace(tzinfo=dt.timezone.utc)
                            times.append(dto.timestamp())
                        except ValueError:
                            pass
                if len(times) >= 2 and times[1] >= times[0]:
                    spans_by_site[site].append((times[0], times[1]))

    def score_band(sites: list[str]) -> dict[str, Any]:
        bs, ds, as_ = [], [], []
        for site in sites:
            sps = spans_by_site.get(site, [])
            if not sps:
                continue
            info = SDCLDE_SITES[site]
            # Candidate UTC dates spanned by any Pm annotation +-1 day
            cand_dates = set()
            for t0, t1 in sps:
                d0 = dt.datetime.fromtimestamp(t0, tz=dt.timezone.utc).date()
                d1 = dt.datetime.fromtimestamp(t1, tz=dt.timezone.utc).date()
                cur = d0 - dt.timedelta(days=1)
                while cur <= d1 + dt.timedelta(days=1):
                    cand_dates.add(cur)
                    cur += dt.timedelta(days=1)
            for d in sorted(cand_dates):
                sr, _ = noaa_sunrise_sunset_utc_s(d, info["lat"], info["lon"])
                lo_all, hi_all = sr - 4 * 3600.0, sr + 4 * 3600.0
                if not any(t1 >= lo_all and t0 <= hi_all for t0, t1 in sps):
                    continue
                def frac(win_min):
                    lo, hi = sr + win_min[0] * 60.0, sr + win_min[1] * 60.0
                    nb = int(round((hi - lo) / 300.0))
                    hits = 0
                    for k in range(nb):
                        bl, bh = lo + k * 300.0, lo + (k + 1) * 300.0
                        if any(t1 >= bl and t0 < bh for t0, t1 in sps):
                            hits += 1
                    return hits / nb
                bs.append(frac((-150, -70)))
                ds.append(frac((-40, 0)))
                as_.append(frac((30, 110)))
        if len(bs) < 4:
            return {"n_mornings": len(bs), "note": "too few active mornings"}
        return block_stats(np.array(bs), np.array(ds), np.array(as_), block=1, seed=SEED + 99)

    return {
        "drop_line32": drop_line32,
        "skipped_bad_rows": skipped,
        "n_spans_by_site": {k: len(v) for k, v in sorted(spans_by_site.items())},
        "upper_580_1000m": score_band(["CINMS-B", "CINMS-C", "DCPP-C"]),
        "deep_1202_1308m": score_band(["SOCAL-R", "SOCAL-E"]),
        "per_site": {s: score_band([s]) for s in sorted(SDCLDE_SITES)},
    }


def make_verdict(res: dict[str, Any]) -> tuple[str, str]:
    p = res["primary"]
    sa = res["split_a"]
    sb = res["split_b"]
    fx = res["fixed_utc_1400"]
    ci = p.get("ci_vs_mid")
    if p["n_days"] < 60 or ci is None:
        return "INCONCLUSIVE", f"Too few eligible days ({p['n_days']})."
    all_pass = (
        p["p_vs_mid"] < 0.025
        and p["p_vs_before"] < 0.025
        and p["p_vs_after"] < 0.025
        and p["pct_vs_mid"] <= -10.0
        and ci[1] < 0.0
        and (sa["pct_vs_before"] or 0.0) < 0.0
        and (sa["pct_vs_after"] or 0.0) < 0.0
        and (sb["pct_vs_before"] or 0.0) < 0.0
        and (sb["pct_vs_after"] or 0.0) < 0.0
        and p["pct_vs_mid"] < fx["pct_vs_mid"]
    )
    if all_pass:
        return "PASS", f"True pre-sunrise hole replicated at MARS 891 m: {p['pct_vs_mid']:+.2f}% {ci}, before {p['pct_vs_before']:+.2f}%, after {p['pct_vs_after']:+.2f}%."
    if ci[0] > -10.0 or p["p_vs_before"] >= 0.025 or p["p_vs_after"] >= 0.025:
        return "FAIL", f"No Gulf-like pre-sunrise hole at MARS 891 m: vs mid {p['pct_vs_mid']:+.2f}% {ci} (p={p['p_vs_mid']}), vs before {p['pct_vs_before']:+.2f}% (p={p['p_vs_before']}), vs after {p['pct_vs_after']:+.2f}% (p={p['p_vs_after']})."
    return "INCONCLUSIVE", f"Mixed / borderline: vs mid {p['pct_vs_mid']:+.2f}% {ci}, splits A={sa['pct_vs_mid']}%, B={sb['pct_vs_mid']}%."


def make_figure(res: dict[str, Any], out_png: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({
        "font.size": 8.8,
        "axes.titlesize": 10,
        "axes.titleweight": "bold",
        "axes.spines.top": False,
        "axes.spines.right": False,
    })
    fig, axes = plt.subplots(2, 2, figsize=(11.8, 8.2), constrained_layout=True)
    fig.suptitle(
        f"Pacific Slope Replication of T-2802 (MBARI MARS 891 m + SDCLDE15) · Verdict: {res['verdict']}",
        fontsize=11.8, fontweight="bold",
    )

    # Panel A: 30-min profile around sunrise vs sunset
    ax = axes[0, 0]
    sr_p = res["profile_sunrise_30m"]
    ss_p = res["profile_sunset_30m"]
    ax.axvspan(-40, 0, color="#ffb347", alpha=0.22, label="Dawn / dusk [−40, 0) min")
    ax.axvline(0.0, color="#444444", ls="--", lw=1.0)
    ax.plot([x["center_min"] for x in sr_p], [x["rate"] for x in sr_p], "-o", color="#1f77b4", lw=2.0, ms=4, label="Local solar sunrise")
    ax.plot([x["center_min"] for x in ss_p], [x["rate"] for x in ss_p], "--s", color="#ff7f0e", lw=1.6, ms=3.5, label="Local solar sunset (control)")
    ax.set_xlabel("Minutes from local solar sunrise / sunset")
    ax.set_ylabel("5-min bin click presence rate")
    ax.set_title("A. 30-Min Profile Around Sunrise vs Sunset (MARS 891 m)")
    ax.legend(loc="best", fontsize=7.5, frameon=False)
    ax.grid(alpha=0.25)

    # Panel B: 3-deg morning solar-elevation profile
    ax = axes[0, 1]
    ep = [x for x in res["profile_solar_elev_am"] if x["rate"] is not None]
    ax.axvspan(-9, 0, color="#ffb347", alpha=0.22, label="Pre-sunrise twilight")
    ax.axvline(0.0, color="#444444", ls="--", lw=1.0)
    ax.plot([x["center_deg"] for x in ep], [x["rate"] for x in ep], "-o", color="#2ca02c", lw=2.0, ms=4)
    ax.set_xlabel("Morning solar elevation (degrees, NOAA true MARS lon)")
    ax.set_ylabel("5-min bin click presence rate")
    ax.set_title("B. Morning Presence vs Solar Elevation (3° bins)")
    ax.legend(loc="best", fontsize=7.5, frameon=False)
    ax.grid(alpha=0.25)

    # Panel C: Forest plot (MARS primary/splits/controls + SDCLDE15 + #2802 Gulf reference)
    ax = axes[1, 0]
    entries = [
        ("MARS Combined (891 m)", res["primary"], "#1f77b4"),
        ("MARS Split A (2015–18)", res["split_a"], "#1f77b4"),
        ("MARS Split B (2019–22)", res["split_b"], "#1f77b4"),
        ("MARS Active mornings", res["active_only"], "#17becf"),
        ("MARS Winter (Nov–Apr)", res["winter"], "#9467bd"),
        ("MARS Summer (May–Oct)", res["summer"], "#9467bd"),
        ("MARS Fixed 14:00 UTC", res["fixed_utc_1400"], "#7f7f7f"),
        ("MARS Sunset control", res["sunset"], "#ff7f0e"),
        ("SDCLDE15 Upper (580–1000m)", res["sdclde15"]["upper_580_1000m"], "#2ca02c"),
        ("SDCLDE15 Deep (1202–1308m)", res["sdclde15"]["deep_1202_1308m"], "#8c564b"),
    ]
    ys = np.arange(len(entries))[::-1]
    ax.axvline(0.0, color="black", lw=1.0)
    ax.axvline(-10.0, color="#888888", lw=1.0, ls="--", label="−10% gate")
    ax.axvline(-25.0, color="#d62728", lw=1.0, ls=":", label="#2802 Gulf S9 (−25%, 1067m)")
    ax.axvline(-35.0, color="#a50f15", lw=1.0, ls="-.", label="#2802 Gulf S3 (−35%, 712m)")
    for y, (lbl, st, col) in zip(ys, entries):
        v = st.get("pct_vs_mid")
        ci = st.get("ci_vs_mid")
        if v is None:
            continue
        if ci is not None:
            ax.plot([ci[0], ci[1]], [y, y], color=col, lw=2.0)
        ax.scatter([v], [y], color=col, s=42, zorder=4)
        tx = (ci[1] if ci is not None else v) + 1.5
        ax.text(tx, y, f"{v:+.1f}%", va="center", fontsize=7.2)
    ax.set_yticks(ys)
    ax.set_yticklabels([x[0] for x in entries], fontsize=7.6)
    ax.set_xlabel("% change at dawn vs midpoint of flanks (95% 4-d block CI)")
    ax.set_title("C. Dawn Contrasts vs Gulf #2802 Reference")
    ax.legend(loc="lower left", fontsize=6.9, frameon=True, framealpha=0.9, edgecolor="none")
    ax.grid(axis="x", alpha=0.25)

    # Panel D: Year-by-year 2015-2022
    ax = axes[1, 1]
    yrs = sorted(res["by_year"].keys())
    vals = [res["by_year"][y]["pct_vs_mid"] or 0.0 for y in yrs]
    cols = ["#1f77b4" if v < 0 else "#ff7f0e" for v in vals]
    xs = np.arange(len(yrs))
    ax.axhline(0.0, color="black", lw=1.0)
    ax.axhline(-10.0, color="#888888", lw=1.0, ls="--")
    ax.bar(xs, vals, color=cols, alpha=0.85, edgecolor="#333333", lw=0.6)
    for x, y, v in zip(xs, yrs, vals):
        dy = -1.6 if v < 0 else 1.2
        va = "top" if v < 0 else "bottom"
        ax.text(x, v + dy, f"{v:+.1f}%\n(n={res['by_year'][y]['n_days']})", ha="center", va=va, fontsize=6.6)
    ax.set_xticks(xs)
    ax.set_xticklabels(yrs, fontsize=8.2)
    ax.set_ylim(-49.5, 17.5)
    ax.set_ylabel("% change vs midpoint")
    ax.set_title("D. Year-by-Year Dawn Contrast (MARS 891 m)")
    ax.grid(axis="y", alpha=0.25)

    fig.savefig(out_png, dpi=150)
    plt.close(fig)
    print(f"Wrote {out_png} ({out_png.stat().st_size} bytes)")


def self_test() -> None:
    # 1. NOAA sunrise check at Monterey on Jun 21 and Dec 21
    sr_jun, ss_jun = noaa_sunrise_sunset_utc_s(dt.date(2020, 6, 21), MARS_LAT, MARS_LON_TRUE)
    sr_dec, ss_dec = noaa_sunrise_sunset_utc_s(dt.date(2020, 12, 21), MARS_LAT, MARS_LON_TRUE)
    jun_h = (sr_jun % 86400.0) / 3600.0  # ~12:49 UTC (05:49 PDT)
    dec_h = (sr_dec % 86400.0) / 3600.0  # ~15:18 UTC (07:18 PST)
    assert abs(jun_h - 12.82) < 0.06, f"Jun 21 sunrise off: {jun_h:.3f} UTC"
    assert abs(dec_h - 15.30) < 0.06, f"Dec 21 sunrise off: {dec_h:.3f} UTC"

    rng = np.random.default_rng(7)
    n = 400
    # 2. Planted -30% pre-sunrise hole must pass all 3 gates
    base = 0.20 + 0.02 * rng.normal(size=n)
    st_hole = block_stats(base + 0.01 * rng.normal(size=n), 0.70 * base + 0.01 * rng.normal(size=n), base + 0.01 * rng.normal(size=n))
    assert st_hole["p_vs_mid"] < 0.005 and st_hole["p_vs_before"] < 0.005 and st_hole["p_vs_after"] < 0.005 and st_hole["pct_vs_mid"] < -20.0, f"Hole failed: {st_hole}"

    # 3. Planted curved night->day step (Atlantic #2802 artifact: night 0.070, dawn 0.073, day 0.095) MUST fail dawn < before!
    st_step = block_stats(
        0.070 + 0.008 * rng.normal(size=n),
        0.073 + 0.008 * rng.normal(size=n),
        0.095 + 0.008 * rng.normal(size=n),
    )
    assert st_step["p_vs_mid"] < 0.005 and st_step["p_vs_before"] > 0.50, f"Curved step trap failed: {st_step}"

    # 4. Flat null must not pass
    st_null = block_stats(
        0.10 + 0.02 * rng.normal(size=n),
        0.10 + 0.02 * rng.normal(size=n),
        0.10 + 0.02 * rng.normal(size=n),
    )
    assert st_null["p_vs_mid"] > 0.05, f"Flat null falsely passed: {st_null}"
    print(f"SELF-TEST OK (Jun21 SR={jun_h:.3f} UTC, Dec21 SR={dec_h:.3f} UTC, hole={st_hole['pct_vs_mid']:+.1f}%, curved_step_p_before={st_step['p_vs_before']:.3f}, null_p={st_null['p_vs_mid']:.3f})")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--data-dir", default=None)
    ap.add_argument("--replay-daily", default=None, help="Offline replay from committed daily-windows.csv")
    ap.add_argument("--out-json", default="experiments/pacific-sunrise/summary.json")
    ap.add_argument("--out-daily", default="experiments/pacific-sunrise/daily-windows.csv")
    ap.add_argument("--figure", default="experiments/pacific-sunrise/results.png")
    args = ap.parse_args()

    if args.self_test:
        self_test()
        return

    if args.replay_daily:
        b, d, a, ds = [], [], [], []
        with open(args.replay_daily) as f:
            for r in csv.DictReader(f):
                ds.append(r["date"])
                b.append(float(r["before"]))
                d.append(float(r["dawn"]))
                a.append(float(r["after"]))
        b, d, a = np.array(b), np.array(d), np.array(a)
        ds_arr = np.array(ds)
        p = block_stats(b, d, a, block=4, seed=SEED)
        sa_m = ds_arr < SPLIT_CUTOFF
        sa = block_stats(b[sa_m], d[sa_m], a[sa_m], block=4, seed=SEED + 1)
        sb = block_stats(b[~sa_m], d[~sa_m], a[~sa_m], block=4, seed=SEED + 2)
        print("REPLAY PRIMARY:", json.dumps(p, indent=2))
        print("REPLAY SPLIT A:", json.dumps(sa, indent=2))
        print("REPLAY SPLIT B:", json.dumps(sb, indent=2))
        return

    assert args.data_dir, "--data-dir required"
    dd = Path(args.data_dir)
    clicks_p = dd / "clicks_soldeg.csv"
    rt_p = dd / "recording_time.mat"
    dates, effort_meta = load_effort_dates(rt_p, min_hours=MIN_EFFORT_H)
    ts, ici, sol_file = load_mars_clicks(clicks_p)

    # Coordinate-typo audit: compare file soldeg vs NOAA at true -122.1869 and typo -121.1868
    sol_true = noaa_solar_elevation_deg(ts, MARS_LAT, MARS_LON_TRUE)
    sol_typo = noaa_solar_elevation_deg(ts, MARS_LAT, MARS_LON_TYPO)
    coord_audit = {
        "n_clicks": int(len(ts)),
        "mae_vs_true_lon_122_1869": round(float(np.mean(np.abs(sol_file - sol_true))), 4),
        "mae_vs_typo_lon_121_1868": round(float(np.mean(np.abs(sol_file - sol_typo))), 4),
        "max_abs_vs_true": round(float(np.max(np.abs(sol_file - sol_true))), 4),
        "max_abs_vs_typo": round(float(np.max(np.abs(sol_file - sol_typo))), 4),
    }

    primary, daily_rows = eval_mars_windows(ts, dates, "sunrise", MARS_LON_TRUE, 300, (-150, -70), (-40, 0), (30, 110), 1, False, False, 4, None, SEED)
    dates_a = [d for d in dates if d.isoformat() < SPLIT_CUTOFF]
    dates_b = [d for d in dates if d.isoformat() >= SPLIT_CUTOFF]
    split_a, _ = eval_mars_windows(ts, dates_a, "sunrise", MARS_LON_TRUE, 300, (-150, -70), (-40, 0), (30, 110), 1, False, False, 4, None, SEED + 1)
    split_b, _ = eval_mars_windows(ts, dates_b, "sunrise", MARS_LON_TRUE, 300, (-150, -70), (-40, 0), (30, 110), 1, False, False, 4, None, SEED + 2)
    win_2802_1m, _ = eval_mars_windows(ts, dates, "sunrise", MARS_LON_TRUE, 60, (-150, -66), (-42, 0), (24, 108), 1, False, False, 4, None, SEED + 3)
    win_30m, _ = eval_mars_windows(ts, dates, "sunrise", MARS_LON_TRUE, 300, (-135, -60), (-30, 0), (30, 105), 1, False, False, 4, None, SEED + 4)
    thr_5, _ = eval_mars_windows(ts, dates, "sunrise", MARS_LON_TRUE, 300, (-150, -70), (-40, 0), (30, 110), 5, False, False, 4, None, SEED + 5)
    thr_20, _ = eval_mars_windows(ts, dates, "sunrise", MARS_LON_TRUE, 300, (-150, -70), (-40, 0), (30, 110), 20, False, False, 4, None, SEED + 6)
    cnt_bin, _ = eval_mars_windows(ts, dates, "sunrise", MARS_LON_TRUE, 300, (-150, -70), (-40, 0), (30, 110), 1, True, False, 4, None, SEED + 7)
    active_only, _ = eval_mars_windows(ts, dates, "sunrise", MARS_LON_TRUE, 300, (-150, -70), (-40, 0), (30, 110), 1, False, True, 4, None, SEED + 8)
    fixed_utc, _ = eval_mars_windows(ts, dates, "sunrise", MARS_LON_TRUE, 300, (-150, -70), (-40, 0), (30, 110), 1, False, False, 4, 14.0, SEED + 9)
    sunset, _ = eval_mars_windows(ts, dates, "sunset", MARS_LON_TRUE, 300, (-150, -70), (-40, 0), (30, 110), 1, False, False, 4, None, SEED + 10)
    typo_lon, _ = eval_mars_windows(ts, dates, "sunrise", MARS_LON_TYPO, 300, (-150, -70), (-40, 0), (30, 110), 1, False, False, 4, None, SEED + 11)
    blk7, _ = eval_mars_windows(ts, dates, "sunrise", MARS_LON_TRUE, 300, (-150, -70), (-40, 0), (30, 110), 1, False, False, 7, None, SEED + 12)

    winter_d = [d for d in dates if d.month in (11, 12, 1, 2, 3, 4)]
    summer_d = [d for d in dates if d.month in (5, 6, 7, 8, 9, 10)]
    winter, _ = eval_mars_windows(ts, winter_d, "sunrise", MARS_LON_TRUE, 300, (-150, -70), (-40, 0), (30, 110), 1, False, False, 4, None, SEED + 13)
    summer, _ = eval_mars_windows(ts, summer_d, "sunrise", MARS_LON_TRUE, 300, (-150, -70), (-40, 0), (30, 110), 1, False, False, 4, None, SEED + 14)

    ts_short = ts[ici <= 0.5]
    ts_long = ts[ici > 0.5]
    short_ici, _ = eval_mars_windows(ts_short, dates, "sunrise", MARS_LON_TRUE, 300, (-150, -70), (-40, 0), (30, 110), 1, False, False, 4, None, SEED + 15)
    long_ici, _ = eval_mars_windows(ts_long, dates, "sunrise", MARS_LON_TRUE, 300, (-150, -70), (-40, 0), (30, 110), 1, False, False, 4, None, SEED + 16)

    by_year = {}
    loyo = {}
    years = sorted({d.year for d in dates})
    for yr in years:
        dy = [d for d in dates if d.year == yr]
        d_out = [d for d in dates if d.year != yr]
        by_year[str(yr)], _ = eval_mars_windows(ts, dy, "sunrise", MARS_LON_TRUE, 300, (-150, -70), (-40, 0), (30, 110), 1, False, False, 4, None, SEED + yr)
        loyo[str(yr)], _ = eval_mars_windows(ts, d_out, "sunrise", MARS_LON_TRUE, 300, (-150, -70), (-40, 0), (30, 110), 1, False, False, 4, None, SEED + 1000 + yr)

    sdclde = score_sdclde15(dd, drop_line32=False)
    sdclde_no32 = score_sdclde15(dd, drop_line32=True)

    res = {
        "effort_meta": effort_meta,
        "coord_audit": coord_audit,
        "primary": primary,
        "split_a": split_a,
        "split_b": split_b,
        "win_2802_1m": win_2802_1m,
        "win_30m": win_30m,
        "thr_5_clicks": thr_5,
        "thr_20_clicks": thr_20,
        "mean_clicks_per_bin": cnt_bin,
        "active_only": active_only,
        "fixed_utc_1400": fixed_utc,
        "sunset": sunset,
        "typo_lon_121_1868": typo_lon,
        "block_7d": blk7,
        "winter": winter,
        "summer": summer,
        "short_ici_le_05s": short_ici,
        "long_ici_gt_05s": long_ici,
        "by_year": by_year,
        "leave_one_year_out": loyo,
        "profile_sunrise_30m": profile_around_event(ts, dates, "sunrise", MARS_LON_TRUE),
        "profile_sunset_30m": profile_around_event(ts, dates, "sunset", MARS_LON_TRUE),
        "profile_solar_elev_am": solar_elev_profile(ts, dates, MARS_LON_TRUE),
        "sdclde15": sdclde,
        "sdclde15_no_line32": sdclde_no32,
    }
    verdict, reason = make_verdict(res)
    res = {"verdict": verdict, "reason": reason} | res

    if args.out_daily:
        with open(args.out_daily, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["date", "event_utc", "before", "dawn", "after"])
            w.writeheader()
            w.writerows(daily_rows)
        print(f"Wrote {args.out_daily} ({len(daily_rows)} days)")
    if args.out_json:
        Path(args.out_json).write_text(json.dumps(res, indent=2) + "\n")
        print(f"Wrote {args.out_json}")
    if args.figure:
        make_figure(res, Path(args.figure))

    print(f"VERDICT: {verdict} — {reason}")
    print(f"  coord_audit: {coord_audit}")
    print(f"  primary    : {primary}")
    print(f"  split_a    : {split_a}")
    print(f"  split_b    : {split_b}")
    print(f"  fixed_utc  : {fixed_utc}")
    print(f"  sunset     : {sunset}")
    print(f"  active_only: {active_only}")


if __name__ == "__main__":
    main()
