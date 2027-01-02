"""Independent raw-text recount for score.py; imports no project analysis code."""
from __future__ import annotations

import hashlib
import sys
from array import array
from pathlib import Path

import numpy as np

HASH = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
EDGES = np.exp(np.arange(np.log(0.25), np.log(2.2), np.log(1.15)))
EXPOSED = set("""sw05_199a sw05_199b sw05_199c sw08_152a sw09_141a sw09_142a sw09_160a
sw16_126a sw16_130a sw16_134b sw16_135a sw16_136a sw17_180a sw17_182a sw17_182b
sw17_184a sw17_186a sw17_188a sw17_186b sw17_191a sw19_241a sw19_241b sw19_243a
sw19_245a sw19_248a sw19_248b sw19_250a sw19_253c sw19_254a sw19_255b sw19_255c
sw19_259b""".split())
TWO = {"sw19_241a", "sw19_241b"}


def read_table(path: Path) -> dict[str, np.ndarray]:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b""):
            digest.update(block)
    if digest.hexdigest() != HASH:
        raise ValueError("S429C hash mismatch")
    groups: dict[str, array] = {}
    with path.open("r", encoding="utf-8") as f:
        header = [part.strip('"') for part in f.readline().split()]
        if not {"sss", "tag"}.issubset(header):
            raise ValueError(f"unexpected header: {header}")
        ti, si = header.index("tag"), header.index("sss")
        offset = None
        for line_no, line in enumerate(f, 2):
            part = [item.strip('"') for item in line.split()]
            current = len(part) - len(header)
            if current not in (0, 1) or (offset is not None and current != offset):
                raise ValueError(f"bad row shape {line_no}")
            offset = current
            groups.setdefault(part[ti + current], array("d")).append(float(part[si + current]))
    return {tag: np.sort(np.frombuffer(vals, dtype=np.float64).copy())
            for tag, vals in groups.items()}


def by_tag(g: np.ndarray) -> dict | None:
    if len(g) < 200:
        return None
    n = len(g)
    values: dict[int, list[tuple[int, float, float]]] = {}
    n_windows = max(0, n - 12)
    passed = 0
    for i in range(6, n - 6):
        v = g[i - 6:i + 7]
        if np.any(v < 0.1) or np.any(v > 4.0):
            continue
        passed += 1
        m = float(np.median(np.r_[v[:5], v[8:]]))
        b = int(np.searchsorted(EDGES, m, side="right"))
        if not (0 < b < len(EDGES)):
            continue
        values.setdefault(b, []).append((i, float(g[i] - m), m))
    all_centers = {i: (b, u) for b, vals in values.items() for i, u, _ in vals}
    bins = []
    for b, vals in sorted(values.items()):
        if len(vals) < 60:
            continue
        umean = sum(item[1] for item in vals) / len(vals)
        gamma0 = sum((item[1] - umean) ** 2 for item in vals) / len(vals)
        gamma = [gamma0]
        for lag in (1, 2):
            products = [(u - umean) * (all_centers[i + lag][1] - umean)
                        for i, u, _ in vals if i + lag in all_centers
                        and all_centers[i + lag][0] == b]
            gamma.append(sum(products) / len(products) if products else float("nan"))
        if gamma0 <= 0 or not np.isfinite(gamma).all():
            continue
        rho1, rho2 = gamma[1] / gamma0, gamma[2] / gamma0
        q = 1.5 - 2 * rho1 + 0.5 * rho2
        es = [u - (all_centers[i - 1][1] + all_centers[i + 1][1]) / 2
              for i, u, _ in vals if i - 1 in all_centers and i + 1 in all_centers
              and all_centers[i - 1][0] == b and all_centers[i + 1][0] == b]
        if not es:
            continue
        emean = sum(es) / len(es)
        vare = sum((x - emean) ** 2 for x in es) / len(es)
        implied = q * gamma0
        if q <= 0 or vare <= 0 or implied <= 0:
            continue
        bins.append((float(np.median([x[2] for x in vals])), np.sqrt(gamma0),
                     np.sqrt(vare / 1.5), rho1, rho2,
                     abs(vare - implied) / max(abs(vare), abs(implied), 1e-15)))
    if len(bins) < 4 or np.ptp(np.log([x[0] for x in bins])) < np.log(1.6):
        return {"bins": bins, "windows": n_windows, "passed": passed}
    xx = np.log([x[0] for x in bins])
    return {"bins": bins, "windows": n_windows, "passed": passed,
            "cov": float(np.polyfit(xx, np.log([x[1] for x in bins]), 1)[0]),
            "plain": float(np.polyfit(xx, np.log([x[2] for x in bins]), 1)[0])}


def ci(values: np.ndarray) -> tuple[float, float, float]:
    rng = np.random.default_rng(1)
    boot = values[rng.integers(len(values), size=(5000, len(values)))].mean(axis=1)
    lo, hi = np.quantile(boot, [0.025, 0.975])
    return float(values.mean()), float(lo), float(hi)


def report(results: dict[str, dict | None], excluded: set[str], label: str) -> None:
    f = {tag: r for tag, r in results.items()
         if r and "cov" in r and tag not in excluded}
    if not f:
        print(label, "no fitted tags")
        return
    tags = sorted(f)
    cov = np.array([f[t]["cov"] for t in tags])
    plain = np.array([f[t]["plain"] for t in tags])
    delta = cov - plain
    errors = np.array([x[5] for t in tags for x in f[t]["bins"]])
    rho1 = np.array([x[3] for t in tags for x in f[t]["bins"]])
    rho2 = np.array([x[4] for t in tags for x in f[t]["bins"]])
    loo = np.array([(delta.sum() - d) / (len(delta) - 1) for d in delta])
    print(f"{label}: fitted_tags {len(tags)} beta_cov {ci(cov)} beta_no_cov {ci(plain)} "
          f"paired_delta {ci(delta)}")
    print(f"  paired_delta leave_one_tag_out [{loo.min():.6f}, {loo.max():.6f}]; "
          f"bins {len(errors)} mean_rho1 {rho1.mean():.6f} mean_rho2 {rho2.mean():.6f}; "
          f"real_identity_relerr median {np.median(errors):.6g} p95 {np.quantile(errors,.95):.6g} "
          f"max {errors.max():.6g}")


def main(path: Path) -> None:
    raw = read_table(path)
    print(f"CHECK input tags {len(raw)} clicks {sum(map(len, raw.values()))}; "
          f"32 exposed IDs present {len(EXPOSED & raw.keys())}; two-tag subset present {len(TWO & raw.keys())}")
    results = {}
    windows = passed = nonpositive = tags200 = 0
    for tag, times in raw.items():
        gaps = np.diff(times)
        nonpositive += int(np.count_nonzero(gaps <= 0))
        tags200 += int(len(gaps) >= 200)
        r = by_tag(gaps)
        results[tag] = r
        if r:
            windows += r["windows"]
            passed += r["passed"]
    nfit = sum(bool(r and "cov" in r) for r in results.values())
    print(f"CHECK tags with >=200 gaps {tags200}; nonpositive gaps {nonpositive}; "
          f"13-gap windows {windows}; pass [0.1,4] {passed} ({passed/windows:.6f}); "
          f"fitted_tags {nfit}; exposed fitted "
          f"{sum(bool(t in EXPOSED and r and 'cov' in r) for t,r in results.items())}; "
          f"two-tag fitted {sum(bool(t in TWO and r and 'cov' in r) for t,r in results.items())}")
    report(results, set(), "CHECK_ALL")
    report(results, TWO, "CHECK_OMIT_241_PAIR")
    report(results, EXPOSED, "CHECK_OMIT_ALL_32_SONAR")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: check.py ../private/clall.txt")
    main(Path(sys.argv[1]))
