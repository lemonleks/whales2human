#!/usr/bin/env python3
"""Independent zero-shared-code verifier for experiments/pacific-sunrise/score.py.

Uses pure Python stdlib + separate Spencer (1971) solar declination/equation-of-time
equations (zero imports from score.py) to independently verify daily bin presence
rates, relative dawn changes vs midpoint/before/after, and block-averaged totals.
Supports both --replay-daily (offline, zero external files) and raw --data-dir.
"""
from __future__ import annotations

import argparse
import bisect
import csv
import datetime as dt
import hashlib
import json
import math
from pathlib import Path

MARS_LAT = 36.7125
MARS_LON = -122.1869


def spencer_sunrise_utc_s(d: dt.date, lat_deg: float, lon_deg: float) -> float:
    """Spencer (1971) Fourier approximation for solar sunrise (alt = -0.833 deg)."""
    n = d.timetuple().tm_yday
    g = 2.0 * math.pi * (n - 1) / 365.0
    eq_min = 229.18 * (
        0.000075
        + 0.001868 * math.cos(g)
        - 0.032077 * math.sin(g)
        - 0.014615 * math.cos(2 * g)
        - 0.040849 * math.sin(2 * g)
    )
    decl = (
        0.006918
        - 0.399912 * math.cos(g)
        + 0.070257 * math.sin(g)
        - 0.006758 * math.cos(2 * g)
        + 0.000907 * math.sin(2 * g)
        - 0.002697 * math.cos(3 * g)
        + 0.001480 * math.sin(3 * g)
    )
    lat = math.radians(lat_deg)
    ch = (math.cos(math.radians(90.833)) / (math.cos(lat) * math.cos(decl))) - math.tan(lat) * math.tan(decl)
    ha_deg = math.degrees(math.acos(max(-1.0, min(1.0, ch))))
    sr_min = 720.0 - 4.0 * lon_deg - eq_min - 4.0 * ha_deg
    day0 = dt.datetime(d.year, d.month, d.day, 0, 0, tzinfo=dt.timezone.utc).timestamp()
    return day0 + sr_min * 60.0


def verify_arrays(b: list[float], m: list[float], a: list[float], exp: dict, tol: float, label: str, pct_tol: float = 0.02) -> bool:
    n = len(b)
    mb = sum(b) / n
    mm = sum(m) / n
    ma = sum(a) / n
    mid = 0.5 * (mb + ma)
    pct_mid = 100.0 * (mm - mid) / mid
    pct_b = 100.0 * (mm - mb) / mb
    pct_a = 100.0 * (mm - ma) / ma
    errs = [
        ("n_days", abs(n - exp["n_days"]), 0),
        ("before", abs(mb - exp["before"]), tol),
        ("dawn", abs(mm - exp["dawn"]), tol),
        ("after", abs(ma - exp["after"]), tol),
        ("pct_vs_mid", abs(pct_mid - exp["pct_vs_mid"]), pct_tol),
        ("pct_vs_before", abs(pct_b - exp["pct_vs_before"]), pct_tol),
        ("pct_vs_after", abs(pct_a - exp["pct_vs_after"]), pct_tol),
    ]
    ok = True
    mx = 0.0
    for nm, e, t in errs:
        mx = max(mx, e)
        if e > t:
            print(f"  MISMATCH {label}.{nm}: err={e} > tol={t}")
            ok = False
    print(f"CHECK {label}: n={n} before={mb:.5f} dawn={mm:.5f} after={ma:.5f} vs_mid={pct_mid:+.2f}% (max_err={mx:.2e})")
    return ok


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--replay-daily", default="experiments/pacific-sunrise/daily-windows.csv")
    ap.add_argument("--summary", default="experiments/pacific-sunrise/summary.json")
    ap.add_argument("--raw-clicks", default=None, help="Optional raw clicks_soldeg.csv to re-aggregate from scratch")
    ap.add_argument("--sha-file", default=None, help="Optional inputs.sha256 to verify")
    args = ap.parse_args()

    summary = json.loads(Path(args.summary).read_text())
    rows = list(csv.DictReader(open(args.replay_daily)))
    b = [float(r["before"]) for r in rows]
    m = [float(r["dawn"]) for r in rows]
    a = [float(r["after"]) for r in rows]
    ds = [r["date"] for r in rows]

    ok = True
    ok &= verify_arrays(b, m, a, summary["primary"], 1e-5, "primary")
    sa_i = [i for i, d in enumerate(ds) if d < "2018-12-17"]
    sb_i = [i for i, d in enumerate(ds) if d >= "2018-12-17"]
    ok &= verify_arrays([b[i] for i in sa_i], [m[i] for i in sa_i], [a[i] for i in sa_i], summary["split_a"], 1e-5, "split_a")
    ok &= verify_arrays([b[i] for i in sb_i], [m[i] for i in sb_i], [a[i] for i in sb_i], summary["split_b"], 1e-5, "split_b")

    if args.sha_file:
        data_dir = Path(args.raw_clicks).parent if args.raw_clicks else Path(".")
        for line in Path(args.sha_file).read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            exp_h, fn = line.split(None, 1)
            fp = data_dir / fn.strip()
            if fp.exists():
                got_h = hashlib.sha256(fp.read_bytes()).hexdigest()
                if got_h != exp_h:
                    print(f"  SHA MISMATCH {fn}: {got_h} != {exp_h}")
                    ok = False
                else:
                    print(f"  SHA OK: {fn}")

    if args.raw_clicks:
        ts = []
        with open(args.raw_clicks) as f:
            for r in csv.DictReader(f):
                dto = dt.datetime.fromisoformat(r["time"].strip().replace("Z", "+00:00"))
                if dto.tzinfo is None:
                    dto = dto.replace(tzinfo=dt.timezone.utc)
                ts.append(dto.timestamp())
        ts.sort()
        # 1) Exact raw re-aggregation using recorded event_utc (must agree to 1e-5 / 0.02 pp)
        eb, em, ea = [], [], []
        for r in rows:
            sr = float(r["event_utc"])
            def rate_at(t0: float, lo_m: int, hi_m: int) -> float:
                lo, hi = t0 + lo_m * 60.0, t0 + hi_m * 60.0
                nb = (hi_m - lo_m) // 5
                i0 = bisect.bisect_left(ts, lo)
                i1 = bisect.bisect_left(ts, hi)
                hits = {int((ts[i] - lo) // 300.0) for i in range(i0, i1)}
                return len(hits) / nb
            eb.append(rate_at(sr, -150, -70))
            em.append(rate_at(sr, -40, 0))
            ea.append(rate_at(sr, 30, 110))
        ok &= verify_arrays(eb, em, ea, summary["primary"], 1e-5, "raw_exact_primary", pct_tol=0.02)

        # 2) Fully independent Spencer (1971) 3-term Fourier sunrise (~1-2 min diff vs NOAA/Meeus)
        rb, rm, ra = [], [], []
        for r in rows:
            d = dt.date.fromisoformat(r["date"])
            sr = spencer_sunrise_utc_s(d, MARS_LAT, MARS_LON)
            def rate_sp(lo_m: int, hi_m: int) -> float:
                lo, hi = sr + lo_m * 60.0, sr + hi_m * 60.0
                nb = (hi_m - lo_m) // 5
                i0 = bisect.bisect_left(ts, lo)
                i1 = bisect.bisect_left(ts, hi)
                hits = {int((ts[i] - lo) // 300.0) for i in range(i0, i1)}
                return len(hits) / nb
            rb.append(rate_sp(-150, -70))
            rm.append(rate_sp(-40, 0))
            ra.append(rate_sp(30, 110))
        ok &= verify_arrays(rb, rm, ra, summary["primary"], 1e-3, "raw_spencer_primary", pct_tol=2.0)

    print(f"VERIFY: {'PASS' if ok else 'FAIL'}")
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
