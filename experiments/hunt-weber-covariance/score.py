"""Covariance-aware timing-scale reanalysis of S429C hunting-click intervals.

Usage: python -I experiments/hunt-weber-covariance/score.py ../private/clall.txt
The planted numerical check runs before the input is read.
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd


HASH = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
EDGES = np.exp(np.arange(np.log(0.25), np.log(2.2), np.log(1.15)))
EXPOSED = set("""sw05_199a sw05_199b sw05_199c sw08_152a sw09_141a sw09_142a sw09_160a
sw16_126a sw16_130a sw16_134b sw16_135a sw16_136a sw17_180a sw17_182a sw17_182b
sw17_184a sw17_186a sw17_186b sw17_188a sw17_191a sw19_241a sw19_241b sw19_243a
sw19_245a sw19_248a sw19_248b sw19_250a sw19_253c sw19_254a sw19_255b sw19_255c
sw19_259b""".split())
TWO_EXPOSED = {"sw19_241a", "sw19_241b"}


def estimate_tag(gaps: np.ndarray) -> dict | None:
    """Return a tag's valid scale-bin estimates; gaps are sorted-time differences."""
    n = len(gaps)
    if n < 200:
        return None
    windows = np.lib.stride_tricks.sliding_window_view(gaps, 13)
    good = ((windows >= 0.1) & (windows <= 4.0)).all(axis=1)
    mids = 6 + np.flatnonzero(good)
    if not len(mids):
        return {"bins": [], "windows": len(windows), "good": 0, "bad_bins": 0}
    side = np.concatenate((windows[good, :5], windows[good, 8:]), axis=1)
    usual = np.median(side, axis=1)
    residual = gaps[mids] - usual
    bins = np.digitize(usual, EDGES)

    ok_center = np.zeros(n, dtype=bool)
    bin_at = np.full(n, -1, dtype=np.int16)
    u_at = np.zeros(n, dtype=np.float64)
    ok_center[mids] = True
    bin_at[mids] = bins
    u_at[mids] = residual
    rows = []
    for b in sorted(set(int(x) for x in bins if 0 < x < len(EDGES))):
        idx = mids[bins == b]
        if len(idx) < 60:
            continue
        mu = float(np.mean(u_at[idx]))
        centered = u_at[idx] - mu
        gamma0 = float(np.mean(centered * centered))
        gammas = [gamma0]
        pair_counts = [len(idx)]
        for lag in (1, 2):
            pair = idx[(idx + lag < n) & ok_center[np.minimum(idx + lag, n - 1)] &
                       (bin_at[np.minimum(idx + lag, n - 1)] == b)]
            pair_counts.append(len(pair))
            gammas.append(float(np.mean((u_at[pair] - mu) *
                                        (u_at[pair + lag] - mu))) if len(pair) else np.nan)
        if gamma0 <= 0 or not np.isfinite(gammas).all():
            rows.append({"b": b, "m": float(np.median(usual[bins == b])),
                         "gamma0": gamma0, "bad": "gamma"})
            continue
        rho1, rho2 = gammas[1] / gamma0, gammas[2] / gamma0
        q = 1.5 - 2 * rho1 + 0.5 * rho2
        same = idx[(idx > 0) & (idx + 1 < n)]
        same = same[ok_center[same - 1] & ok_center[same + 1] &
                    (bin_at[same - 1] == b) & (bin_at[same + 1] == b)]
        e = u_at[same] - (u_at[same - 1] + u_at[same + 1]) / 2
        var_e = float(np.mean((e - np.mean(e)) ** 2)) if len(e) else np.nan
        implied = q * gamma0
        if q <= 0 or var_e <= 0 or implied <= 0 or not np.isfinite(var_e + implied):
            rows.append({"b": b, "m": float(np.median(usual[bins == b])),
                         "gamma0": gamma0, "bad": "variance", "n_e": len(e)})
            continue
        rows.append({"b": b, "m": float(np.median(usual[bins == b])),
                     "cov": float(np.sqrt(gamma0)),
                     "plain": float(np.sqrt(var_e / 1.5)),
                     "rho1": rho1, "rho2": rho2, "q": q,
                     "identity_error": abs(var_e - implied) /
                                      max(abs(var_e), abs(implied), 1e-15),
                     "n": len(idx), "n_e": len(e), "pairs": pair_counts})
    bad_count = sum("bad" in x for x in rows)
    rows = [x for x in rows if "cov" in x]
    if len(rows) < 4 or np.ptp(np.log([x["m"] for x in rows])) < np.log(1.6):
        return {"bins": rows, "windows": len(windows), "good": int(good.sum()), "bad_bins": bad_count}
    x = np.log([x["m"] for x in rows])
    return {"bins": rows, "windows": len(windows), "good": int(good.sum()), "bad_bins": bad_count,
            "beta_cov": float(np.polyfit(x, np.log([z["cov"] for z in rows]), 1)[0]),
            "beta_plain": float(np.polyfit(x, np.log([z["plain"] for z in rows]), 1)[0])}


def ar_series(rng: np.random.Generator, kind: str, n: int) -> np.ndarray:
    burn = 500
    if kind == "independent":
        return rng.normal(size=n)
    noise = rng.normal(size=n + burn)
    x = np.zeros(n + burn)
    if kind == "AR(1) phi=.4":
        for i in range(1, len(x)):
            x[i] = 0.4 * x[i - 1] + np.sqrt(0.84) * noise[i]
    else:
        for i in range(2, len(x)):
            x[i] = 0.4 * x[i - 1] + 0.2 * x[i - 2] + np.sqrt(0.72) * noise[i]
    return x[burn:]


def planted_check() -> None:
    rng = np.random.default_rng(7007)
    scales = np.exp(np.linspace(np.log(0.25), np.log(2.2), 8))
    max_mean_error, max_identity_error = 0.0, 0.0
    for beta in (0.0, 0.5, 1.0):
        for kind in ("independent", "AR(1) phi=.4", "AR(2) phi1=.4 phi2=.2"):
            slopes = []
            for _ in range(100):
                sd = []
                for m in scales:
                    u = 0.01 * (m / 0.6) ** beta * ar_series(rng, kind, 1000)
                    gamma = [float(np.mean((u - u.mean()) *
                                           (np.roll(u, -k) - u.mean()))) for k in (0, 1, 2)]
                    rho1, rho2 = gamma[1] / gamma[0], gamma[2] / gamma[0]
                    q = 1.5 - 2 * rho1 + 0.5 * rho2
                    e = u - (np.roll(u, 1) + np.roll(u, -1)) / 2
                    pred = q * gamma[0]
                    got = float(np.mean((e - e.mean()) ** 2))
                    err = abs(got - pred) / max(abs(got), abs(pred), 1e-15)
                    max_identity_error = max(max_identity_error, err)
                    sd.append(np.sqrt(gamma[0]))
                slopes.append(float(np.polyfit(np.log(scales), np.log(sd), 1)[0]))
            error = abs(float(np.mean(slopes)) - beta)
            max_mean_error = max(max_mean_error, error)
            if error > 0.05:
                raise AssertionError(f"planted beta {beta:g}, {kind}: mean error {error:.6g}")
    if max_identity_error > 1e-8:
        raise AssertionError(f"circular covariance identity error {max_identity_error:.3g}")
    print(f"PLANTED ok max mean beta error {max_mean_error:.6g}; "
          f"max circular identity error {max_identity_error:.3g}")


def load(path: Path) -> dict[str, np.ndarray]:
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            hasher.update(block)
    digest = hasher.hexdigest()
    if digest != HASH:
        raise ValueError(f"Wrong S429C clall.txt SHA-256: {digest}")
    frame = pd.read_csv(path, sep=r"\s+", usecols=["tag", "sss"])
    if not np.isfinite(frame["sss"].to_numpy(dtype=float)).all():
        raise ValueError("Non-finite click time")
    return {str(tag): np.sort(group["sss"].to_numpy(dtype=float))
            for tag, group in frame.groupby("tag", sort=True)}


def bootstrap(x: np.ndarray, seed: int = 1) -> tuple[float, float, float]:
    x = np.asarray(x, dtype=float)
    rng = np.random.default_rng(seed)
    sample = x[rng.integers(len(x), size=(5000, len(x)))].mean(axis=1)
    lo, hi = np.quantile(sample, [0.025, 0.975])
    return float(np.mean(x)), float(lo), float(hi)


def summarize(data: dict[str, dict | None], excluded: set[str], label: str) -> None:
    fit = {tag: r for tag, r in data.items() if r and "beta_cov" in r and tag not in excluded}
    if not fit:
        print(label, "no fitted tags")
        return
    tags = sorted(fit)
    bc = np.array([fit[t]["beta_cov"] for t in tags])
    bp = np.array([fit[t]["beta_plain"] for t in tags])
    delta = bc - bp
    print(f"{label}: fitted_tags {len(tags)} beta_cov {bootstrap(bc)} "
          f"beta_no_cov {bootstrap(bp)} paired_delta {bootstrap(delta)}")
    loo = np.array([(delta.sum() - d) / (len(delta) - 1)
                    for d in delta]) if len(delta) > 1 else np.array([np.nan])
    bins = [z for t in tags for z in fit[t]["bins"]]
    iderr = np.array([z["identity_error"] for z in bins])
    rho1 = np.array([z["rho1"] for z in bins])
    rho2 = np.array([z["rho2"] for z in bins])
    print(f"  paired_delta leave_one_tag_out [{np.nanmin(loo):.6f}, {np.nanmax(loo):.6f}]; "
          f"bins {len(bins)} mean_rho1 {rho1.mean():.6f} mean_rho2 {rho2.mean():.6f}; "
          f"real_identity_relerr median {np.median(iderr):.6g} p95 {np.quantile(iderr,.95):.6g} "
          f"max {np.max(iderr):.6g}")


def main(path: Path) -> None:
    planted_check()
    raw = load(path)
    print(f"input tags {len(raw)} clicks {sum(map(len, raw.values()))}; "
          f"32 exposed IDs present {len(EXPOSED & raw.keys())}; "
          f"two-tag subset present {len(TWO_EXPOSED & raw.keys())}")
    zero_or_negative = 0
    data = {}
    tag_ge_200 = 0
    total_windows = total_good = 0
    for tag, times in raw.items():
        gaps = np.diff(times)
        zero_or_negative += int(np.count_nonzero(gaps <= 0))
        if len(gaps) >= 200:
            tag_ge_200 += 1
        result = estimate_tag(gaps)
        data[tag] = result
        if result:
            total_windows += result["windows"]
            total_good += result["good"]
    bad_bins = sum(r["bad_bins"] for r in data.values() if r)
    fit_n = sum(bool(r and "beta_cov" in r) for r in data.values())
    fraction = total_good / total_windows if total_windows else float("nan")
    print(f"tags with >=200 gaps {tag_ge_200}; nonpositive gaps {zero_or_negative}; "
          f"13-gap windows in eligible tags {total_windows}; pass [0.1,4] {total_good} "
          f"({fraction:.6f}); unusable scale bins {bad_bins}")
    print(f"all-tag support-eligible fitted tags {fit_n}; "
          f"exposed IDs among fitted {sum(bool(t in EXPOSED and r and 'beta_cov' in r) for t,r in data.items())}; "
          f"two-tag subset among fitted {sum(bool(t in TWO_EXPOSED and r and 'beta_cov' in r) for t,r in data.items())}")
    private = path.parent / "hunt-weber-covariance-tags.tsv"
    all_fit = {tag: r for tag, r in data.items() if r and "beta_cov" in r}
    all_delta = {tag: r["beta_cov"] - r["beta_plain"] for tag, r in all_fit.items()}
    with private.open("w", encoding="utf-8", newline="") as stream:
        sep, nl = chr(9), chr(10)
        stream.write(sep.join(("tag", "windows", "passed", "bins", "beta_cov",
                               "beta_no_cov", "delta", "delta_loo", "sonar_exposed")) + nl)
        for tag, r in sorted(all_fit.items()):
            delta = all_delta[tag]
            loo = (sum(all_delta.values()) - delta) / (len(all_delta) - 1)
            fields = (tag, str(r["windows"]), str(r["good"]), str(len(r["bins"])),
                      f"{r['beta_cov']:.12g}", f"{r['beta_plain']:.12g}", f"{delta:.12g}",
                      f"{loo:.12g}", str(int(tag in EXPOSED)))
            stream.write(sep.join(fields) + nl)
    print(f"private per-tag audit: {private.name} ({fit_n} rows)")
    summarize(data, set(), "ALL")
    summarize(data, TWO_EXPOSED, "OMIT_241_PAIR")
    summarize(data, EXPOSED, "OMIT_ALL_32_SONAR")


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "--planted":
        planted_check()
    elif len(sys.argv) == 2:
        main(Path(sys.argv[1]))
    else:
        raise SystemExit("usage: score.py ../private/clall.txt | --planted")
