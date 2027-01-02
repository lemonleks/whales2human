"""Independent reconstruction. Reads only the manifest, release inputs and source tables."""

import csv
import gzip
import hashlib
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from itertools import combinations, pairwise
from pathlib import Path
from runpy import run_path
from statistics import median

import numpy as np
import pyarrow.parquet as pq
from scipy.interpolate import make_interp_spline

ROOT = Path(__file__).resolve().parent
WHALE = ROOT.parent / "whale-minutes"
as_published = run_path(str(ROOT.parents[1] / "tools/as_published.py"))["as_published"]
TABLES = {
    f"../whale-minutes/{name}": as_published(WHALE / name, sha)
    for name, sha in (
        ("recorders.csv", "637fe5fc14e8ea93b43a0b6aef68ae3355b984a856d78b776a1943786c976da1"),
        ("days.csv", "fcee32a0aad62fc88d7bd7cd75db8f8ff3fb4c261dc82912148551de8bac3b82"),
    )
}
CACHE = Path(sys.argv[1])
TRAIN = ("BLE2018-508", "SAV2018-509")
HELD = ("BLE2017-501", "BLE2019-705", "SAV2019-679")
X = np.arange(1, 3251) * 2.0
DEPTHS = range(2, 1500, 2)


def read(path):
    with gzip.open(path, "rt") if path.suffix == ".gz" else path.open() as stream:
        yield from csv.DictReader(stream)


def validate():
    with (ROOT / "inputs.tsv").open() as f:
        for digest, _, file, source in csv.reader(f, delimiter="\t"):
            sha = hashlib.sha256()
            path = TABLES.get(file) or (CACHE if source.startswith("https:") else ROOT) / file
            with path.open("rb") as data:
                while chunk := data.read(2**20):
                    sha.update(chunk)
            if sha.hexdigest() != digest:
                raise RuntimeError(file)
    print("digests verified")


def mack(t, s, z):
    return (
        1448.96
        + t * (4.591 + t * (-0.05304 + t * 0.0002374))
        + (s - 35) * (1.34 - 0.01025 * t)
        + z * (0.0163 + z * (0.0000001675 - 7.139e-13 * t * z))
    )


def water():
    columns = {}
    for prop in ["s", "t"]:
        with gzip.open(CACHE / f"woa23_decav_{prop}00an04.csv.gz", "rb") as data:
            next(data)
            z = list(map(int, next(data).split(b":")[-1].split(b",")))
            for line in data:
                if line.startswith((b"29.375,-78.375,", b"32.125,-77.375,")):
                    lat, _, *values = line.split(b",")
                    h = 790 if float(lat) > 31 else 868
                    columns[h, prop] = dict(zip(z, map(float, values)))
                    if h == 790:
                        break
    for h, last in [(868, 850), (790, 800)]:
        nodes = [0, 100, 200, 300, last]
        v = [mack(columns[h, "t"][j], columns[h, "s"][j], j) for j in nodes]
        v[-1] += (h - last) * (v[-1] - v[-2]) / (last - 300)
        nodes[-1] = h
        twice = sum((b - a) * (u + w) for a, b, u, w in zip(nodes, nodes[1:], v, v[1:])) / h
        yield h, nodes, np.array(v), twice - np.array(v)


def integrate(legs, receiver):
    # Independent primitives in vertical slowness. Log ratios stay finite near vertical.
    vmax = max(v for d, v in legs)
    u = np.linspace(0, 1, 6001)
    p = u * (2 - u) / vmax
    length = np.zeros(len(u))
    duration = np.zeros(len(u))
    for (a, ca), (b, cb) in pairwise(legs):
        if a == b:
            continue
        qa, qb = [np.sqrt(np.clip((1 - p * c) * (1 + p * c), 0, 1)) for c in (ca, cb)]
        grad = (cb - ca) / abs(b - a)
        length[1:] += (qa[1:] - qb[1:]) / (grad * p[1:])
        duration += np.log((1 + qa) * cb / ((1 + qb) * ca)) / grad
    theta = np.rad2deg(np.arccos(np.minimum(p * receiver, 1)))
    result = make_interp_spline(length, np.vstack([theta, duration]).T)(X, extrapolate=False)
    return result.T


def rays(h, nodes, speeds, z):
    cz = np.interp(z, nodes, speeds)
    gradient = (speeds[-1] - speeds[-2]) / (h - 300)
    if z > h:
        cz += (z - h) * gradient
    path = list(zip(nodes, speeds))
    start = speeds[-1]
    reflection = path[::-1] + [(j, c) for j, c in path if 0 < j < z] + [(z, cz)]
    high, later = integrate(reflection, start)
    if z < 300:
        low, first = integrate([(z, cz)] + [(j, c) for j, c in path if j > z], start)
    else:
        # Rotate the chord by half the arc. Integrate sec(theta) along the circle.
        beta = np.arctan2(h - z, X)
        half = np.arctan(-gradient * X / (cz + start))
        phi = beta + half
        low = np.rad2deg(phi)
        points, weights = np.polynomial.legendre.leggauss(8)
        first = sum(w / np.cos(beta + q * half) for q, w in zip(points, weights)) * abs(half / gradient)
        apex = (phi > 0) & (beta - half < 0)
        first[apex & (start / np.cos(phi) > speeds[-2])] = np.nan
    return later - first, low, high


def click_matches(unit, rows, daymap):
    good = {r["recording"] for r in read(WHALE / "recordings" / (unit + ".csv.gz")) if float(r["fit"] or 0) >= 70}
    other = {r["day"] for r in read(TABLES["../whale-minutes/days.csv"]) if r["recorder"] == unit and r["kind"] == "other"}
    accepted = {
        (row["recording"], int(row["whale"]), int(row["minute"])): float(row["bearing"])
        for row in rows
        if row["recording"] in good and row["recording"][:8] not in other
    }
    clicks, echoes = defaultdict(list), defaultdict(list)
    for batch in pq.ParquetFile(CACHE / (unit + ".parquet")).iter_batches(
        columns=["recording", "echo", "whale", "second", "bearing", "height"]
    ):
        for rec, echo, w, t, b, e in zip(*(col.to_pylist() for col in batch.columns)):
            if echo:
                echoes[rec].append((t, b, e))
            elif w >= 0 and (key := (rec, w, int(t // 60))) in accepted:
                clicks[key].append((t, b, e))
    for returns in echoes.values():
        returns.sort()
    out, n = [], 0
    for key, ds in clicks.items():
        es = echoes[key[0]]
        options = []
        for t, az, lo in ds:
            first = bisect_left(es, (t + 0.01,))
            last = bisect_right(es, (t + 1.15, float("inf")))
            for s, b, hi in es[first:last]:
                if hi > lo and min((az - b) % 360, (b - az) % 360) <= 3:
                    options.append((s - t, t, s, lo, hi))
        if len(options) < 8:
            continue
        options.sort()
        length, index = 0, 0
        for i, op in enumerate(options):
            k = bisect_right(options, (op[0] + 0.04, float("inf"))) - i
            if k > length:
                length, index = k, i
        window = options[index : index + length]
        ctr = [Counter(x[j] for x in window) for j in (1, 2)]
        keep = [x for x in window if ctr[0][x[1]] == ctr[1][x[2]] == 1]
        if len(keep) < 8:
            continue
        n += 1
        delay, a, b = (median(x[i] for x in keep) for i in (0, 3, 4))
        if a + b >= 19:
            out.append((key, accepted[key], daymap[key[0][:8]], a, b, delay, len(keep)))
    print(unit, "minutes, clean, linked, heights", len(rows), len(accepted), n, len(out))
    return out


def straight(h, samples, speed):
    result = []
    z = np.array(DEPTHS, dtype=float)
    for *_, a, b, t, _ in samples:
        u = speed * t / 2
        r2 = ((h / u) ** 2 - 1) * (z * z - u * u)
        r = np.sqrt(np.maximum(r2, 0))
        lo, hi = [np.rad2deg(np.arctan2(d, r)) for d in (h - z, h + z)]
        loss = np.where((r2 > 0) & (h > u), ((lo - a) ** 2 + (hi - b) ** 2) / 2, np.inf)
        j = np.argmin(loss)
        result.append((z[j], r[j], loss[j] ** 0.5, lo[j]) if 0 < j < len(z) - 1 else (np.nan,) * 4)
    return np.array(result)


def refit(h, nodes, speeds, observations, nominal):
    a, b, t = np.array([row[3:6] for row in observations]).T
    chosen = np.zeros(len(t))
    loss = np.full(len(t), np.inf)
    sign = np.full(len(t), np.nan)
    for z in DEPTHS:
        delay, lo, hi = rays(h, nodes, speeds, z)
        if h == z:
            edge = delay
        use = nominal[:, 0] == z
        sign[use] = np.interp(nominal[use, 1], X, lo) - nominal[use, 3]
        # Search each monotone ray sequence for bracketing samples.
        j = np.searchsorted(-delay, -t)
        valid = (j > 0) & (j < len(X))
        j = np.minimum(j, len(X) - 1)
        f = (t - delay[j]) / (delay[j - 1] - delay[j])
        y = lo[j] + f * (lo[j - 1] - lo[j])
        w = hi[j] + f * (hi[j - 1] - hi[j])
        sse = (a - y) ** 2 + (b - w) ** 2
        take = valid & (sse < loss)
        chosen[take], loss[take] = z, sse[take]
    chosen[(chosen <= 2) | (chosen >= 1498)] = np.nan
    return chosen, np.sqrt(loss / 2), sign, edge


def dates(data):
    keys = {r["recording"][:8] for rows in data.values() for r in rows}
    crossings = {}
    for rows in data.values():
        for row in rows:
            stamp = datetime.strptime(row["recording"], "%Y%m%dT%H%M%SZ")
            stop = stamp + timedelta(seconds=60 * int(row["minute"]) + 59.999)
            if stop.date() != stamp.date():
                crossings[stop.strftime("%Y%m%d")] = row["recording"][:8]
    result = {}
    for key in sorted(keys | set(crossings.values())):
        result[key] = result[crossings[key]] if key in crossings else key
    return result


def hycom(unit, samples, depths):
    names = {
        "501": ["BLE18"],
        "508": ["BLEdev"],
        "509": ["SAVdev"],
        "705": ["BLE19", "BLE20"],
        "679": ["SAV19", "SAV20"],
    }
    measured, series = defaultdict(list), defaultdict(list)
    for obs, vals in zip(samples, depths):
        measured[obs[0][0][:8]].append(vals)
    for name in names[unit[-3:]]:
        lines = (CACHE / (name + ".dat")).read_text().splitlines()
        fields = [float(r.split(", ")[-1]) / 1000 + 20 for r in lines if r.startswith("[")]
        hours = next(lines[i + 1] for i, r in enumerate(lines) if r.startswith("salinity.time["))
        for i, hour in enumerate(hours.split(", ")):
            stamp = (datetime(2000, 1, 1) + timedelta(hours=float(hour))).strftime("%Y%m%d")
            a, b = fields[2 * i : 2 * i + 2]
            j = len(fields) // 2 + 2 * i
            s, u = fields[j : j + 2]
            if min(a, b) >= 2 and max(a, b) <= 30 and min(s, u) >= 25 and max(s, u) <= 40:
                series[stamp].append(mack(a, s, 0) - mack(b, u, 500))
    days = sorted(series.keys() & measured.keys())
    x = np.array([np.mean(series[d]) for d in days])
    y = np.array([np.median(measured[d], axis=0) for d in days])
    if len(x) >= 5 and x.std() > 0:
        x -= x.mean()
        print("HYCOM", len(x), (x @ y / (x @ x))[[0, 2]])


def compare(unit, h, obs, base, tuned, snell, inverse):
    a = np.array([base[:, 0], tuned[:, 0], snell[0], inverse[0]]).T
    rms = np.array([base[:, 2], tuned[:, 2], snell[1], inverse[1]]).T
    mask = np.isfinite(a).all(1)
    obs = [row for row, retain in zip(obs, mask) if retain]
    dep = a[mask]
    hycom(unit, obs, dep)
    norm = (dep - dep[:, 0].mean()) / dep[:, 0].std()
    far = base[mask, 1]
    day = np.array([row[2] for row in obs])
    files = defaultdict(list)
    for i, ((name, w, m), *_) in enumerate(obs):
        files[name, m].append(i)
    wide = []
    for group in files.values():
        for i, j in combinations(group, 2):
            dist = abs(round(10 * obs[i][1]) - round(10 * obs[j][1]))
            if min(dist, 3600 - dist) <= 200:
                continue
            controls = [
                np.where((day != day[k]) & (far >= 0.9 * far[k]) & (far <= 1.1 * far[k]))[0] for k in [i, j]
            ]
            score = donor = np.full(4, np.nan)
            if all(len(row) >= 20 for row in controls):
                l, r = controls
                score = norm[i] * norm[j] - np.mean(norm[l], 0) * np.mean(norm[r], 0)
                donor = (np.max(dep[np.r_[l, r]], axis=0) > h).astype(float)
            wide.append((unit, day[i], score, donor, norm[i], norm[j], np.maximum(dep[i], dep[j]) > h))
    rows = []
    for i, k in enumerate(np.where(mask)[0]):
        rows.append(
            (
                unit,
                day[i],
                rms[k],
                dep[i] > h,
                far[i],
                snell[2][k],
                dep[i, 2] - dep[i, 0],
                obs[i][3] - base[k, 3],
                obs[i][0][0],
                obs[i][-1],
            )
        )
    return rows, wide


def summarize(rows, wide, verbose=False):
    by = defaultdict(list)
    for r in rows:
        by[r[0]].append(r[2])
    rms = np.median([np.median(v, 0) for v in by.values()], 0)
    flags = np.sum([v[3] for v in rows], axis=0)
    matched = [v for v in wide if np.isfinite(v[2][0])]
    excess = np.mean([v[2] for v in matched], 0) if matched else np.full(4, np.nan)
    if verbose:
        print(
            "track-minutes/dates/recordings/returns",
            len(rows),
            len({x[1] for x in rows}),
            len({x[8] for x in rows}),
            sum(x[9] for x in rows),
            "rms",
            rms,
            "out",
            flags,
        )
        print("wide/supported/dates", len(wide), len(matched), len({x[1] for x in matched}), "excess", excess)
        if wide:
            p = np.array([x[4] for x in wide] + [x[5] for x in wide])
            p -= p.mean(0)
            print(
                "r",
                (p * np.roll(p, len(wide), axis=0)).sum(0) / (p * p).sum(0),
                "out",
                np.sum([x[6] for x in wide], 0),
                "donor",
                np.sum([x[3] for x in matched], 0),
            )
        for near in (True, False):
            vals = [r[5:8] for r in rows if (r[4] < 2000) == near and np.isfinite(r[5])]
            print("range", near, len(vals), np.median(vals, 0))
    return np.array(
        [rms[2] - rms[1], rms[2] - rms[3], 1 - flags[2] / flags[0] if flags[0] else np.nan, excess[2] - excess[0]]
    )


def run():
    validate()
    data = {u: list(read(WHALE / "minutes" / (u + ".csv.gz"))) for u in TRAIN + HELD}
    date_map = dates(data)
    bottom = {
        r["recorder"]: int(float(r["depth_m"])) for r in read(TABLES["../whale-minutes/recorders.csv"]) if r["recorder"] in data
    }
    obs = {u: click_matches(u, data[u], date_map) for u in data}
    options = list(range(1470, 1531, 5))
    scores = []

    def eligible(x):
        return (x[:, 1] >= 200) & (x[:, 1] <= 5000) & (x[:, 2] < 3)

    for u in TRAIN:
        all_c = np.array([straight(bottom[u], obs[u], c) for c in options])
        mask = np.isfinite(all_c[:, :, 0]).all(0) & eligible(all_c[6])
        scores.append(np.median(all_c[:, mask, 2], axis=1))
    c = options[np.argmin(np.sum(scores, 0))]
    print("DEV speed", c)
    assert c == 1530
    results, edges = {}, {}
    for h, nodes, forward, backward in water():
        for u in data:
            if bottom[u] != h:
                continue
            print(u)
            flat = straight(h, obs[u], 1500)
            use = eligible(flat)
            samples = [row for row, ok in zip(obs[u], use) if ok]
            tuned = straight(h, samples, c)
            flat = flat[use]
            left, right = [refit(h, nodes, field, samples, flat) for field in [forward, backward]]
            edges[h] = left[-1], right[-1]
            results[u] = compare(u, h, samples, flat, tuned, left, right)
            print("screen", use.sum(), summarize(*results[u], True))
    for units in (TRAIN, HELD):
        rows, wide = [[x for u in units for x in results[u][idx]] for idx in (0, 1)]
        print("pooled", summarize(rows, wide, True))
        for index in (0, 1):
            deletions = []
            for key in sorted({r[index] for r in rows}):
                values = summarize([r for r in rows if r[index] != key], [r for r in wide if r[index] != key])
                deletions.append(values)
                print("drop", key, *values)
            print("limits", index, np.min(deletions, 0), np.max(deletions, 0))
    return edges


def historical(edges):
    """Build parent intersections with dictionary joins and sorted range indices."""
    base = ROOT.parent / "adeon"
    total = Counter()
    cohort = defaultdict(lambda: np.zeros(15, int))
    for prefix, pairs in (("season", "season"), ("vertical", "heading")):
        tables = []
        for folder in [base, base / "corrected"]:
            records, ranges, tracks = {}, defaultdict(list), defaultdict(set)
            for row in read(folder / (prefix + "-minutes.csv")):
                file = row["recording"]
                key = file, row["whale"], row["minute"]
                r, d = float(row["range"]), float(row["depth"])
                day = row["station_day"]
                site = day[:3]
                h = {"ble": 868, "sav": 790, "wil": 460, "chb": 401}[site]
                records[key] = (day, r, d, h)
                ranges[site].append((r, key))
                tracks[file, key[1]].add(key[2])
            for records_by_site in ranges.values():
                records_by_site.sort()
            tables.append((records, ranges, tracks))

        def donors(table, key, local=False):
            rec, index, _ = table
            day, r, *_ = rec[key]
            ordered = index[day[:3]]
            start = bisect_left(ordered, (0.9 * r,))
            end = bisect_right(ordered, (1.1 * r, ("~",)))
            return [
                k
                for _, k in ordered[start:end]
                if rec[k][0] != day and (not local or k[0].split(".")[0] == key[0].split(".")[0])
            ]

        old, new = tables
        track = old[-1]
        rows = new[0]
        for pair in read(base / (pairs + "-pairs.csv")):
            if float(pair["degrees_apart"]) < 20:
                continue
            f, a, b = (pair[k] for k in ("recording", "whale_a", "whale_b"))
            for m in track[f, a] & track[f, b]:
                ends = [(f, a, m), (f, b, m)]
                total["complete"] += 1
                if any(len(donors(old, k)) < 20 for k in ends):
                    continue
                total["legacy"] += 1
                if not all(k in rows for k in ends):
                    continue
                pools = [donors(new, k) for k in ends]
                if min(map(len, pools)) < 20:
                    continue

                def flag(keys, rows=rows):
                    return any(not 0 <= rows[k][2] <= rows[k][3] for k in keys)

                real, other = flag(ends), flag(pools[0] + pools[1])
                total.update({"count": 1, "real": real, "donor": other, "either": real or other})
                if rows[ends[0]][0][:3] not in ("ble", "sav"):
                    continue
                cell = cohort[f[4:7]]
                cell[0] += 1
                pools = [donors(new, k, True) for k in ends]
                if min(map(len, pools)) < 20:
                    continue
                cell[1] += 1
                group = ends + pools[0] + pools[1]
                h = rows[ends[0]][3]
                x, z = np.array([rows[k][1:3] for k in group]).T
                lag = 4 * h * z / 1500 / (np.hypot(h - z, x) + np.hypot(h + z, x))
                floor = 4 * h * h / (np.hypot(2 * h, x) + x)
                limits = np.array(
                    [floor / 1500, floor / 1530]
                    + [np.interp(x, X, q, left=np.nan, right=np.nan) for q in edges[h]]
                )
                if not np.isfinite(limits).all():
                    continue
                out = (lag > limits) | (lag < 0)
                cell[2] += 1
                for i, subset in enumerate((out[:, :2], out[:, 2:], out)):
                    cell[3 + i * 4 : 7 + i * 4] += np.any(subset, axis=1)
    print("historical", total)
    for name, v in cohort.items():
        print(name, v)


if __name__ == "__main__":
    historical(run())
