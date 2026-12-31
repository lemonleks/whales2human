"""Independent NumPy replay of cohort and weighted losses from the pinned CSVs."""
import csv
from datetime import datetime
import gzip
from hashlib import sha256
import io
from pathlib import Path
import subprocess
import warnings

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
PIN = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
DIGESTS = {
    "2018-2019": "68889e9ddad3e01be00f22817b2ff5504242648e23198a14a9b78940441da73c",
    "2017-2018": "06729f80ef6c5dec3c45b8c0662bc87da3d5834e38755fcf4b3bafbe293b8acf",
    "2019-2020": "b9ca061b65d40da193212dc7abe95c4c900007457bc58af1634baa7b7b4d91be",
}
EXPECTED_IDS = (
    "d686f4d821c34957a6afbba0f6bcabe90d2183eb6b0e1b2a7e1f58445e75a001",
    "8e01aa1c059c6667b847b569213851bed9c8a3f9465c6dd72b84687517b8b28f",
)


def read(season):
    path = f"experiments/forecast/{season}.csv.gz"
    if (ROOT / path).is_file():
        content = (ROOT / path).read_bytes()
    else:
        content = subprocess.run(["git", "cat-file", "blob", f"{PIN}:{path}"],
                                 cwd=ROOT, check=True, capture_output=True).stdout
    if sha256(content).hexdigest() != DIGESTS[season]:
        raise ValueError(f"Bad input version for {path}")
    with gzip.GzipFile(fileobj=io.BytesIO(content)) as compressed:
        return list(csv.DictReader(io.TextIOWrapper(compressed)))


def case_arrays(season, data, adjust):
    tracks = list(dict.fromkeys((row["recording"], row["whale"]) for row in data))
    indices = {key: i for i, key in enumerate(tracks)}
    dep, angle = np.full((2, len(tracks), 30), np.nan)
    places = [None] * len(tracks)
    for row in data:
        i = indices[row["recording"], row["whale"]]
        places[i] = (row["site"], row["recording"].split(".")[0])
        m = int(row["minute"])
        if m < 30 and row["depth"]:
            dep[i, m] = float(row["depth"])
            if row["site"] in adjust:
                dep[i, m] -= np.polyval(adjust[row["site"]], float(row["range"]) / 1000)
            angle[i, m] = float(row["bearing"])
    names = np.array([f"{rec}/{whale}" for rec, whale in tracks])
    rec = np.array([name for name, _ in tracks])
    stamp = [name.split(".")[1][:15] for name in rec]
    times = np.array([datetime.strptime(s, "%Y%m%dT%H%M%S") for s in stamp],
                     dtype="datetime64[s]").astype(np.int64)
    for values in angle:
        present = np.sort(values[np.isfinite(values)])
        if len(present) and present[-1] - present[0] > 180:
            cut = np.argmax(np.diff(np.append(present, present[0] + 360)))
            if cut + 1 < len(present):
                values[values <= present[cut]] += 360
    results = []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        central_bearing = np.nanmedian(angle, axis=1)
        for place in set(places):
            local = np.flatnonzero([value == place for value in places])
            all_means = np.nanmean(dep[local], axis=1)
            since = times[local, None] - times[local][None, :]
            background = (since > 0) & (since <= 720 * 3600) & np.isfinite(all_means)[None, :]
            for index, i in enumerate(local):
                if np.count_nonzero(background[index]) < 5:
                    dep[i, :] = np.nan
                else:
                    dep[i, :] -= np.mean(all_means[background[index]])
            averages = np.nanmean(dep[local], axis=1)
            usable = np.isfinite(averages)
            for index, i in enumerate(local):
                if not usable[index]:
                    continue
                longitude = (central_bearing[local] - central_bearing[i]) % 360
                available = usable & (longitude >= 15) & (longitude <= 345)
                hour = available & (since[index] >= 1200) & (since[index] <= 5400)
                if not hour.any():
                    continue
                companions = local[available & (rec[local] == rec[i])]
                for m in range(1, 29):
                    history = slice(max(0, m - 2), m)
                    target = np.nanmean(dep[i, m + 1:m + 3])
                    if not np.isfinite(target) or not np.isfinite(dep[i, history]).any():
                        continue
                    companion = np.nanmean(dep[companions, history], axis=1)
                    present = np.isfinite(companion)
                    if present.any():
                        key = (season, str(rec[i]), tracks[i][1], m)
                        donors = (tuple(sorted(map(str, names[companions[present]]))),
                                  tuple(sorted(map(str, names[local[hour]]))))
                        results.append((key, donors, target, companion[present], averages[hour]))
    return results


def arrays(rows):
    _, inverse, n = np.unique([(row[0][0] + ":" + row[0][1]) for row in rows],
                              return_inverse=True, return_counts=True)
    return (1 / n[inverse], np.array([row[2] for row in rows]),
            np.array([[a.mean(), b.mean()] for _, _, _, a, b in rows]),
            np.array([[(a ** 2).mean(), (b ** 2).mean()] for _, _, _, a, b in rows]))


def check(data, adjust, expected_gaps, label):
    fit = case_arrays("2018-2019", data["2018-2019"], adjust)
    test = sum((case_arrays(s, data[s], adjust) for s in ("2017-2018", "2019-2020")), [])
    assert (len(fit), len(test)) == (698, 1551)
    for rows, expected in zip((fit, test), EXPECTED_IDS):
        cohort = repr(sorted((row[0], row[1]) for row in rows)).encode()
        assert sha256(cohort).hexdigest() == expected, "Different opportunity or donor membership"
    w, y, x, x2 = arrays(fit)
    covariance = (w * y) @ x
    single = covariance / (w @ x2)
    pooled = covariance / (w @ (x ** 2))
    w, y, x, x2 = arrays(test)
    base = w @ (y ** 2)
    fixed = w @ ((y[:, None] - x * single) ** 2)
    penalties = w @ ((x2 - x ** 2) * single ** 2)
    direct = w @ np.array([[np.mean((y0 - slope * donor) ** 2)
                           for slope, donor in zip(single, row[3:])] for row, y0 in zip(test, y)])
    np.testing.assert_allclose(direct - fixed, penalties, rtol=0, atol=1e-7)
    refit = w @ ((y[:, None] - x * pooled) ** 2)
    gaps = np.array([100 * (hour - companion) / base
                     for companion, hour in (direct, fixed, refit)])
    np.testing.assert_allclose(gaps, expected_gaps, rtol=0, atol=0.0005)
    print(f"{label}: single {gaps[0]:+.3f} pp, pooled fixed {gaps[1]:+.3f} pp, "
          f"pooled refit {gaps[2]:+.3f} pp; variance identity agrees")


if __name__ == "__main__":
    data = {season: read(season) for season in DIGESTS}
    quadratic = {}
    for site in ("ble", "sav", "wil"):
        pairs = np.array([(float(row["range"]) / 1000, float(row["depth"]))
                          for row in data["2018-2019"] if row["site"] == site and row["depth"]])
        quadratic[site] = np.polyfit(pairs[:, 0], pairs[:, 1], 2)
    check(data, {}, (7.006, 6.915, -1.330), "Raw depth")
    check(data, quadratic, (4.448, 4.401, -4.158), "Distance adjusted")
    print("Independent match: 698 fit and 1551 evaluation opportunities and all donor memberships")
