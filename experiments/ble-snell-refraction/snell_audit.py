"""Fit anonymous ADEON track-minutes. See plan.md for the locked rules."""

import ast
import hashlib
import re
import sys
from itertools import combinations
from pathlib import Path
from runpy import run_path
from types import SimpleNamespace

import numpy as np
import pandas as pd
from scipy.interpolate import CubicSpline

HERE = Path(__file__).resolve().parent
WM = HERE.parent / "whale-minutes"
AD = HERE.parent / "adeon"
DEV = ["BLE2018-508", "SAV2018-509"]
TEST = ["BLE2017-501", "BLE2019-705", "SAV2019-679"]
Z = np.arange(2.0, 1500.0, 2)
R = np.arange(2.0, 6502.0, 2)
SPEEDS = range(1470, 1531, 5)
MODELS = ["flat", "tuned", "snell", "reverse"]
as_published = run_path(str(HERE.parents[1] / "tools/as_published.py"))["as_published"]
TABLES = {
    f"../whale-minutes/{name}": as_published(WM / name, sha)
    for name, sha in (
        ("recorders.csv", "637fe5fc14e8ea93b43a0b6aef68ae3355b984a856d78b776a1943786c976da1"),
        ("days.csv", "fcee32a0aad62fc88d7bd7cd75db8f8ff3fb4c261dc82912148551de8bac3b82"),
    )
}


def verify(cache):
    for line in (HERE / "inputs.tsv").read_text().splitlines():
        digest, _, name, url = line.split("\t")
        file = TABLES.get(name) or (HERE if url == "git" else cache) / name
        with file.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(name)


def speed(t, s, z):
    return (
        1448.96
        + 4.591 * t
        - 0.05304 * t**2
        + 0.0002374 * t**3
        + 1.340 * (s - 35)
        + 0.01630 * z
        + 1.675e-7 * z**2
        - 0.01025 * t * (s - 35)
        - 7.139e-13 * t * z**3
    )


def profiles(cache):
    import gzip

    result = {}
    for var in "ts":
        with gzip.open(cache / f"woa23_decav_{var}00an04.csv.gz", "rt") as f:
            next(f)
            levels = list(map(int, next(f).split(":")[1].split(",")))
            for line in f:
                if line.startswith(("29.375,-78.375,", "32.125,-77.375,")):
                    h = 868 if line.startswith("29") else 790
                    z = np.array([0, 100, 200, 300, 850 if h == 868 else 800])
                    a = np.array([float(line.split(",")[2 + levels.index(d)]) for d in z])
                    if var == "t":
                        result[h] = a
                    else:
                        c = speed(result[h], a, z)
                        c[-1] = c[-2] + (c[-1] - c[-2]) * (h - 300) / (z[-1] - 300)
                        z[-1] = h
                        result[h] = z, c
                        print("profile", h, c)
                    if (var == "t" and len(result) == 2) or (var == "s" and h == 790):
                        break
    return result


def monotone(nodes, velocities, bottom):
    # Tabulate one ray fan. The same p traverses every segment, including the bounce.
    p = np.sin(np.linspace(0, np.pi / 2, 4097)) / max(velocities)
    x = np.zeros_like(p)
    time = np.zeros_like(p)
    for dz, a, b in zip(abs(np.diff(nodes)), velocities, velocities[1:]):
        if dz == 0:
            continue
        q = np.sqrt(np.maximum(0, 1 - (p * a) ** 2)) + np.sqrt(np.maximum(0, 1 - (p * b) ** 2))
        dx = dz * p * (a + b) / q
        g = abs(a - b) / dz
        time += 2 * np.arcsinh(g * np.hypot(dx, dz) / (2 * np.sqrt(a * b))) / g if g else np.hypot(dx, dz) / a
        x += dx
    angles = np.degrees(np.arccos(np.minimum(1, p * bottom)))
    return CubicSpline(x, np.c_[time, angles], extrapolate=False)(R).T


def fan(levels, c, z):
    h = levels[-1]
    g = (c[-1] - c[-2]) / (h - 300)
    cz = np.interp(z, levels, c) if z < 300 else c[-1] + g * (z - h)
    inner = (levels > 0) & (levels < z)
    nodes = np.r_[levels[::-1], levels[inner], z]
    v = np.r_[c[::-1], c[inner], cz]
    echo, high = monotone(nodes, v, c[-1])
    if z < 300:
        k = levels > z
        direct, low = monotone(np.r_[levels[k][::-1], z], np.r_[c[k][::-1], cz], c[-1])
    else:
        # Exact circular arc, including grazing and a turn inside the last layer.
        length = np.hypot(R, h - z)
        direct = 2 * np.arcsinh(g * length / (2 * np.sqrt(cz * c[-1]))) / g
        low = np.arctan2(h - z - g * length**2 / (2 * c[-1]), R)
        upward = (low > 0) & (z - h - g * length**2 / (2 * cz) > 0)
        invalid = upward & (np.cos(low) * c[-2] < c[-1])
        direct[invalid] = low[invalid] = np.nan
        low = np.degrees(low)
    return np.array([echo - direct, low, high])


def table(profile, invert):
    levels, c = profile
    if invert:
        c = 2 * np.trapezoid(c, levels) / levels[-1] - c
    return np.array([fan(levels, c, z) for z in Z])


def uniform(h, a, b, t, c):
    s = t[:, None] * c
    d = 2 * h * Z / s - s / 2
    valid = d > abs(h - Z)
    d = np.where(valid, d, abs(h - Z) + 1)
    low = np.degrees(np.arcsin((h - Z) / d))
    high = np.degrees(np.arcsin(np.minimum((h + Z) / (d + s), 1)))
    error = np.where(valid, np.hypot(low - a[:, None], high - b[:, None]) / np.sqrt(2), np.inf)
    i, j = np.arange(len(t)), error.argmin(1)
    out = np.c_[Z[j], np.sqrt(d[i, j] ** 2 - (h - Z[j]) ** 2), error[i, j], low[i, j]]
    out[(j == 0) | (j == len(Z) - 1) | ~valid[i, j]] = np.nan
    return out


def fit(grid, a, b, t):
    out = np.full((len(a), 4), np.nan)
    best = np.full(len(t), np.inf)
    for z, (delay, low, high) in zip(Z, grid):
        ok = np.isfinite(delay)
        if not ok.any():
            continue
        end = ok.sum()
        if not ok[:end].all() or not np.all(np.diff(delay[:end]) < 0):
            raise ValueError(("nonmonotone fan", z))
        r = np.interp(t, delay[:end][::-1], R[:end][::-1], left=np.nan, right=np.nan)
        el = np.interp(r, R, low)
        rms = np.hypot(el - a, np.interp(r, R, high) - b) / np.sqrt(2)
        win = rms < best
        best[win] = rms[win]
        out[win] = np.c_[np.full(len(t), z), r, rms, el][win]
    out[np.isin(out[:, 0], Z[[0, -1]])] = np.nan
    return out


def check(grid, h):
    # Execute only the two pinned reference function bodies, without audio dependencies.
    scope = {"np": np, "DEEPEST": 1500, "lander": SimpleNamespace(C=1500), "C": 1500}
    for path, name in [(WM / "place.py", "fits"), (AD / "lander.py", "locate")]:
        f = next(n for n in ast.parse(path.read_text()).body if getattr(n, "name", "") == name)
        exec(compile(ast.Module([f], []), path.name, "exec"), scope)  # noqa: S102 - two SHA-verified local functions
    z, r = np.array([100, 450, 650]), np.array([800, 1500, 2000])
    a, b = [np.degrees(np.arctan2(x, r)) for x in (h - z, h + z)]
    t = (np.hypot(h + z, r) - np.hypot(h - z, r)) / 1500
    dz, dr, miss = scope["fits"](a, b, t, h)
    lr, lz = scope["locate"](a, t, h)
    u = uniform(h, a, b, t, 1500)
    lag, lo, hi = grid[z // 2 - 1, :, r // 2 - 1].T
    s = fit(grid, lo, hi, lag)
    error = np.max(
        np.abs(
            np.c_[u[:, 0] - dz, u[:, 1] - dr, miss.T, lr - r, lz - z, s[:, 0] - z, s[:, 1] - r, s[:, 2], u[:, 2]]
        )
    )
    print("roundtrip", h, error)
    assert error < 1e-6


def groups():
    m = {k: pd.read_csv(WM / "minutes" / (k + ".csv.gz")) for k in DEV + TEST}
    parent = {}
    for frame in m.values():
        dt = pd.to_datetime(frame.recording, format="%Y%m%dT%H%M%SZ")
        stop = dt + pd.to_timedelta(60 * frame.minute + 59.999, unit="s")
        frame["date"] = frame.recording.str[:8]
        for d, e in set(zip(frame.date, stop.dt.strftime("%Y%m%d"))):
            if d != e:
                parent[e] = d

    def root(d):
        while d in parent:
            d = parent[d]
        return d

    for frame in m.values():
        frame["group"] = frame.date.map(root)
    seen = lambda keys: set().union(*(set(m[k].group) for k in keys))
    assert not seen(DEV) & seen(TEST)
    return m


def association(x):
    x = x.sort_values("lag")
    lags = x.lag.to_numpy()
    stops = np.searchsorted(lags, lags + 0.04, side="right")
    i = (stops - np.arange(len(x))).argmax()
    w = x.iloc[i : stops[i]]
    w = w[~w.second.duplicated(False) & ~w.returned.duplicated(False)]
    if len(w) >= 8:
        return *w[["low", "high", "lag"]].median().values, len(w)


def observe(cache, k, m):
    rec = pd.read_csv(WM / "recordings" / (k + ".csv.gz")).set_index("recording")
    days = pd.read_csv(TABLES["../whale-minutes/days.csv"], dtype=str).query("recorder == @k").set_index("day")
    valid = (m.recording.map(rec.fit) >= 70) & (m.date.map(days.kind) != "other")
    fields = ["recording", "whale", "second", "echo", "height", "bearing"]
    q = pd.read_parquet(cache / (k + ".parquet"), columns=fields)
    q = q[q.recording.isin(m.recording[valid])].astype(dict.fromkeys(fields[2:3] + fields[4:], float))
    links = []
    for stamp, frame in q.groupby("recording"):
        d = frame[(frame.whale >= 0) & ~frame.echo]
        e = frame[frame.echo].sort_values("second")
        t, u = d.second.values, e.second.values
        left, right = u.searchsorted(t + 0.01), u.searchsorted(t + 1.15, "right")
        sizes = right - left
        i = np.repeat(np.arange(len(t)), sizes)
        j = np.arange(len(i)) + np.repeat(left - sizes.cumsum() + sizes, sizes)
        a, b = d.height.values[i], e.height.values[j]
        keep = (a < b) & (abs((d.bearing.values[i] - e.bearing.values[j] + 180) % 360 - 180) <= 3)
        x = pd.DataFrame(
            {
                "whale": d.whale.values[i],
                "minute": t[i] // 60,
                "second": t[i],
                "returned": u[j],
                "lag": u[j] - t[i],
                "low": a,
                "high": b,
            }
        )[keep]
        for key, rows in x.groupby(["whale", "minute"]):
            if len(rows) >= 8 and (obs := association(rows)):
                links.append([stamp, *key, *obs])
    cols = ["recording", "whale", "minute", "low", "high", "lag", "echoes"]
    linked = m[valid].merge(pd.DataFrame(links, columns=cols), validate="1:1")
    data = linked[(linked.low + linked.high) >= 19].copy()
    data["unit"] = k
    print("inventory / clean / linked / height", k, len(m), valid.sum(), len(linked), len(data))
    return data


def sample(frame):
    return frame.low.values, frame.high.values, frame.lag.values


def calibration(k, frame, h):
    u = np.array([uniform(h, *sample(frame), c) for c in SPEEDS])
    mask = np.all(np.isfinite(u[:, :, 0]), axis=0)
    d = u[6]
    mask &= (d[:, 2] < 3) & (d[:, 1] >= 200) & (d[:, 1] <= 5000)
    scores = np.median(u[:, mask, 2], axis=1)
    print("tuning", k, mask.sum(), scores)
    assert mask.any()
    return scores


def localize(frame, h, grids, c):
    args = sample(frame)
    nominal = uniform(h, *args, 1500)
    keep = (nominal[:, 2] < 3) & (nominal[:, 1] >= 200) & (nominal[:, 1] <= 5000)
    d = frame[keep].copy()
    f = [nominal[keep], uniform(h, *sample(d), c), *(fit(g, *sample(d)) for g in grids)]
    for name, values in zip(MODELS, f):
        d[name], d[name + "_err"] = values[:, 0], values[:, 2]
    d["r"] = f[0][:, 1]
    d["obs"] = d.low - f[0][:, 3]
    d["angle"] = [np.interp(r, R, grids[0][int(z / 2) - 1, 1]) - a for z, r, _, a in f[0]]
    d["h"] = h
    print("nominal screen / interior", keep.sum(), d[MODELS].count().values)
    return d.dropna(subset=MODELS).reset_index(drop=True)


def pairs(d):
    rows = []
    z = (d[MODELS].values - d.flat.mean()) / d.flat.std(ddof=0)
    outside = d[MODELS].values > d.h.values[:, None]
    g, r = d.group.values, d.r.values
    for indices in d.groupby(["recording", "minute"]).groups.values():
        for i, j in combinations(indices, 2):
            if abs((round(10 * d.bearing[i]) - round(10 * d.bearing[j]) + 1800) % 3600 - 1800) <= 200:
                continue
            donors = [(g != g[k]) & (r >= r[k] * 0.9) & (r <= r[k] * 1.1) for k in (i, j)]
            row = {"unit": d.unit[i], "group": g[i]}
            for l, model in enumerate(MODELS):
                row[model + "A"], row[model + "B"] = z[i, l], z[j, l]
                row[model + "out"] = outside[i, l] or outside[j, l]
                row[model] = row[model + "don"] = np.nan
            if min(map(np.sum, donors)) >= 20:
                diff = z[i] * z[j] - z[donors[0]].mean(0) * z[donors[1]].mean(0)
                for l, model in enumerate(MODELS):
                    row[model] = diff[l]
                    row[model + "don"] = int(outside[donors[0] | donors[1], l].any())
            rows.append(row)
    return pd.DataFrame(rows)


def describe(label, rows, links, verbose=True):
    med = rows.groupby("unit")[[m + "_err" for m in MODELS]].median().median().values
    out = (rows[MODELS].values > rows.h.values[:, None]).sum(0)
    delta = (out[0] - out[2]) / out[0] if out[0] else np.nan
    if len(links):
        excess = links[MODELS].mean().values
    else:
        excess = np.full(4, np.nan)
    stats = np.array([med[2] - med[1], med[2] - med[3], delta, excess[2] - excess[0]])
    if verbose:
        print(
            label,
            "tracks",
            len(rows),
            "groups",
            rows.group.nunique(),
            "files",
            rows.recording.nunique(),
            "echoes",
            rows.echoes.sum(),
            "RMS",
            med,
            "outside",
            out,
        )
        print("wide", len(links), "excess", excess, "contrasts", stats)
        if len(links):
            print("supported/groups", links.flat.count(), links.dropna(subset=["flat"]).group.nunique())
            for m in MODELS:
                a, b = links[m + "A"].values, links[m + "B"].values
                print(
                    m,
                    "r",
                    np.corrcoef(np.r_[a, b], np.r_[b, a])[0, 1],
                    "real / donor",
                    links[m + "out"].sum(),
                    links[m + "don"].sum(),
                )
        for near in (True, False):
            d = rows[(rows.r < 2000) == near].dropna(subset=["angle"])
            print(
                "near" if near else "far", len(d), d.angle.median(), (d.snell - d.flat).median(), d.obs.median()
            )
    return stats


def daily(cache, k, frame):
    names = {
        "501": ["BLE18"],
        "508": ["BLEdev"],
        "509": ["SAVdev"],
        "705": ["BLE19", "BLE20"],
        "679": ["SAV19", "SAV20"],
    }[k[-3:]]
    points = []
    for name in names:
        raw = (cache / (name + ".dat")).read_text()
        hours = re.search(r"water_temp.time\[\d+\]\n(.+)", raw)[1]
        dates = pd.to_datetime(np.fromstring(hours, sep=","), unit="h", origin="2000-01-01")
        t, s = (
            np.array(re.findall(r"(?m)^\[\d+\]\[\d+\]\[0\], (-?\d+)", raw), float).reshape(2, -1, 2) * 0.001 + 20
        )
        good = ((t >= 2) & (t <= 30) & (s >= 25) & (s <= 40)).all(1)
        grad = -np.diff(speed(t, s, np.array([0, 500])), axis=1).ravel()
        points.extend(zip(dates.strftime("%Y%m%d")[good], grad[good]))
    env = pd.DataFrame(points, columns=["date", "gradient"]).groupby("date").mean()
    d = frame.groupby("date")[["flat", "snell"]].median().join(env).dropna()
    print(
        "daily",
        k,
        len(d),
        np.polyfit(d.gradient, d[["flat", "snell"]], 1)[0] if len(d) >= 5 and d.gradient.std() > 0 else None,
    )


def audit(cache, mode, c):
    verify(cache)
    units = DEV if mode == "dev" else TEST
    minutes = groups()
    bottom = pd.read_csv(TABLES["../whale-minutes/recorders.csv"]).set_index("recorder").depth_m
    prof = profiles(cache)
    frames = {k: observe(cache, k, minutes[k]) for k in units}
    if mode == "dev":
        scores = [calibration(k, frames[k], bottom[k]) for k in units]
        c = SPEEDS[np.mean(scores, 0).argmin()]
    print("locked", c)
    all_rows, all_pairs, boundaries = [], [], {}
    for h in prof:
        grids = [table(prof[h], rev) for rev in (False, True)]
        for grid in grids:
            check(grid, h)
        boundaries[h] = np.array([grid[h // 2 - 1, 0] for grid in grids])
        for k in units:
            if bottom[k] == h:
                d = localize(frames[k], h, grids, c)
                p = pairs(d)
                describe(k, d, p)
                daily(cache, k, d)
                all_rows.append(d)
                all_pairs.append(p)
    rows, links = pd.concat(all_rows), pd.concat(all_pairs)
    describe("pooled", rows, links)
    for field in ("unit", "group"):
        vals = []
        for key in sorted(rows[field].unique()):
            stats = describe(key, rows[rows[field] != key], links[links[field] != key], False)
            print("omit", key, *stats)
            vals.append(stats)
        print("limits", field, np.nanmin(vals, 0), np.nanmax(vals, 0))
    if mode == "holdout":
        legacy(boundaries, c)


def legacy(boundaries, c):
    """Keep original eligibility before separating the overlapping deployment views."""
    parent, runs = [], {}
    for era, label in [("season", "season"), ("vertical", "heading")]:
        name = era + "-minutes.csv"
        pairs = pd.read_csv(AD / (label + "-pairs.csv")).query("degrees_apart >= 20")
        qualified = pairs[["recording", "whale_a", "whale_b"]]
        for phase in ("", "corrected"):
            d = pd.read_csv(AD / phase / name)
            keys = ["recording", "whale", "minute", "idx"]
            d["idx"] = d.index
            for suffix in ("a", "b"):
                qualified = qualified.merge(
                    d[keys].rename(columns={"whale": "whale_" + suffix, "idx": "i" + suffix}),
                    on=(["recording", "whale_" + suffix] + (["minute"] if phase or suffix == "b" else [])),
                )
            day, r, z = d.station_day.values, d.range.values, d.depth.values
            site, unit = d.station_day.str[:3].values, d.recording.str[4:7].values

            def donors(i, split=False, *, unit=unit, site=site, day=day, r=r):
                ids = unit if split else site
                return np.flatnonzero((ids == ids[i]) & (day != day[i]) & (r >= 0.9 * r[i]) & (r <= 1.1 * r[i]))

            both = qualified[["ia", "ib"]].values
            pools = {i: donors(i) for i in np.unique(both)}
            keep = [min(len(pools[i]), len(pools[j])) >= 20 for i, j in both]
            print(era, phase, "complete / supported", len(both), sum(keep))
            qualified = qualified[keep].drop(columns=["ia", "ib"])
        bad = (z < 0) | (z > pd.Series(site).map({"ble": 868, "sav": 790, "wil": 460, "chb": 401}).values)
        for i, j in both[keep]:
            other = np.r_[pools[i], pools[j]]
            parent.append((bad[i] or bad[j], bad[other].any()))
            if site[i] not in ("ble", "sav"):
                continue
            a, b = donors(i, True), donors(j, True)
            counts = runs.setdefault(unit[i], np.zeros(15, int))
            counts[0] += 1
            if min(len(a), len(b)) < 20:
                continue
            counts[1] += 1
            ids = np.r_[i, j, a, b]
            x, y = r[ids], z[ids]
            h = 868 if site[i] == "ble" else 790
            lag = (np.hypot(x, h + y) - np.hypot(x, h - y)) / 1500
            edge = np.hypot(x, 2 * h) - x
            bounds = np.array(
                [edge / 1500, edge / c, *(np.interp(x, R, w, left=np.nan, right=np.nan) for w in boundaries[h])]
            )
            if not np.isfinite(bounds).all():
                continue
            miss = (lag < 0) | (lag > bounds)
            counts[2:] += np.r_[1, miss[:, :2].any(1), miss[:, 2:].any(1), miss.any(1)].astype(int)
    x = np.array(parent)
    print("parent", len(x), x.sum(0), x.any(1).sum())
    for key, value in runs.items():
        print("boundary", key, value)


if __name__ == "__main__":
    cache, mode, *args = sys.argv[1:]
    assert mode in ("dev", "holdout")
    if mode == "holdout" and args != ["1530"]:
        raise ValueError("DEV locked 1530")
    audit(Path(cache), mode, int(args[0]) if args else None)
