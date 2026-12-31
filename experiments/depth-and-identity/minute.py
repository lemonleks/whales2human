"""Reconstruct the four fixed table forecasts from the published fields and split."""

import csv
import gzip
import hashlib
import math
from collections import defaultdict, Counter
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
R38 = "BLE2018-384"
R70 = "BLE2019-705"
SPLIT = "2019"
FIRST, LAST = "20191028", "20191117"
H = ("i0", "i", "n0", "n", "l0", "l", "peers", "sin", "cos")
E = H + ("h0", "h")
FEATURES = {"H": H, "P": H + ("A",), "E": E, "Q": E + ("A",)}


def check_files(repo, parquet=None):
    checked = 0
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        expected, relative = line.split()
        if relative.startswith("parquet/"):
            if parquet is None:
                continue
            file = parquet / Path(relative).name
        else:
            file = repo / relative
        with file.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != expected:
                raise ValueError(f"input hash mismatch for {relative}")
        checked += 1
    if checked != (16 if parquet else 14):
        raise ValueError("incomplete manifest")


def rows(file):
    opener = gzip.open if file.suffix == ".gz" else open
    with opener(file, "rt", encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)


def stamp(x):
    return datetime.strptime(x, "%Y%m%dT%H%M%SZ")


def unit(row):
    az, h = map(math.radians, (float(row["bearing"]), float(row["height"])))
    return (math.cos(az) * math.cos(h), math.sin(az) * math.cos(h), math.sin(h))


def valid(row):
    return (
        row is not None
        and int(row["clicks"]) >= 15
        and all(row[k] for k in ("interval", "loud", "bearing", "height"))
    )


@dataclass
class File:
    length: int
    usable: bool
    ready: dict
    data: dict

    def depth(self, i, m):
        val = self.data.get(m, {}).get(i, {}).get("depth")
        return int(val) if val else None


def read(repo):
    root = repo / "experiments/whale-minutes"
    other = {(x["recorder"], x["day"]) for x in rows(root / "days.csv") if x["kind"] == "other"}
    out = {}
    for rec in sorted(
        d["recorder"] for d in rows(root / "recorders.csv") if d["recorder"].startswith("BLE")
    ):
        for row in rows(root / f"recordings/{rec}.csv.gz"):
            name = row["recording"]
            ok = (rec, name[:8]) not in other and float(row["fit"] or "-1") >= 70
            assert (rec, name) not in out
            out[rec, name] = File(int(row["seconds"]), ok, {}, defaultdict(dict))
        for row in rows(root / f"whales/{rec}.csv.gz"):
            if int(row["steady"]) >= 60 and 0.5 <= float(row["uneven"] or "-1") < 10:
                out[rec, row["recording"]].ready[int(row["whale"])] = 150 + int(row["first"])
        for row in rows(root / f"minutes/{rec}.csv.gz"):
            group = out[rec, row["recording"]].data[int(row["minute"])]
            i = int(row["whale"])
            assert i not in group
            group[i] = row
    return out


def propose(key, file, m):
    """Uses minutes through m only, conditional on the retrospective file/track tables."""
    rec, file_id = key
    t = 60 * (m + 1)
    if not file.usable or m < 1 or t + 60 > file.length:
        return []
    end = file.data.get(m, {})
    prior = file.data.get(m - 1, {})
    pos = {i: unit(z) for i, z in end.items() if file.ready.get(i, 10**9) <= t and valid(z)}
    boundary = 2 * math.sin(math.pi / 24)
    st = stamp(file_id)
    phase = math.tau * ((st.hour * 3600 + st.minute * 60 + st.second + t) % 86400) / 86400
    forecasts = []
    for i in sorted(pos):
        if not valid(prior.get(i)):
            continue
        adj = [
            j
            for j in sorted(pos)
            if j != i and end[j]["depth"] and math.dist(pos[i], pos[j]) >= boundary
        ]
        if not adj:
            continue
        b, c = prior[i], end[i]
        known = [(k, file.depth(i, k)) for k in range(m + 1) if file.depth(i, k) is not None]
        forecasts.append(
            dict(
                file=key,
                day=file_id[:8],
                m=m,
                track=i,
                peers=len(adj),
                ids=adj,
                sin=math.sin(phase),
                cos=math.cos(phase),
                i0=float(b["interval"]),
                i=float(c["interval"]),
                l0=float(b["loud"]),
                l=float(c["loud"]),
                n0=int(b["clicks"]),
                n=int(c["clicks"]),
                h0=float(b["height"]),
                h=float(c["height"]),
                A=math.fsum(float(end[j]["depth"]) for j in adj) / len(adj),
                now=file.depth(i, m),
                prev=file.depth(i, m - 1),
                last=known[-1][1] if known else None,
                age=m - known[-1][0] if known else None,
            )
        )
    return forecasts


def sample(files):
    issues = []
    for key, file in sorted(files.items()):
        for m in range(1, file.length // 60 - 1):
            for row in propose(key, file, m):
                row["y"] = file.depth(row["track"], m + 1)
                issues.append(row)
    return issues


def weights(records):
    counts = Counter(r["file"] for r in records)
    return np.array([1 / (len(counts) * counts[r["file"]]) for r in records])


def ridge(records, keys):
    x = np.array([[r[c] for c in keys] for r in records], float)
    y = np.array([r["y"] for r in records], float)
    w = weights(records)
    mean = np.einsum("i,ij->j", w, x)
    centered = x - mean
    sd = np.sqrt(np.einsum("i,ij,ij->j", w, centered, centered))
    sd[np.ptp(x, axis=0) == 0] = 1.0
    anchor = math.fsum(w * y)
    a = np.vstack((np.sqrt(w[:, None]) * centered / sd, np.eye(len(keys))))
    b = np.concatenate((np.sqrt(w) * (y - anchor), np.zeros(len(keys))))
    coef = np.linalg.lstsq(a, b, rcond=None)[0] / sd
    return (anchor - math.fsum(mean * coef), dict(zip(keys, coef, strict=True)))


def predict(model, row):
    c, b = model
    return c + math.fsum(beta * row[k] for k, beta in b.items())


def fit(issues):
    training = [r for r in issues if r["day"] < SPLIT and r["y"] is not None]
    models = {key: ridge(training, c) for key, c in FEATURES.items()}
    for row in issues:
        for key, model in models.items():
            row[key] = predict(model, row)
    return models


def verify(issues, models):
    dev = [r for r in issues if r["day"] < SPLIT]
    test = [r for r in issues if r["day"] >= SPLIT]
    scored = [r for r in test if r["y"] is not None]
    counts = [
        len(dev),
        sum(r["y"] is not None for r in dev),
        len(test),
        len(scored),
        len(set(r["file"] for r in test)),
        len(set(r["file"] for r in scored)),
    ]
    assert counts == [2034, 1115, 3583, 2085, 470, 334], counts
    w = weights(scored)

    def error(row, key):
        return (row["y"] - row[key]) ** 2

    mse = {
        key: math.fsum(v * error(r, key) for r, v in zip(scored, w, strict=True))
        for key in FEATURES
    }
    root = {key: math.sqrt(mse[key]) for key in mse}
    expected = [178.27, 155.77, 155.98, 136.98]
    assert [round(x, 2) for x in root.values()] == expected, root
    pct = 100 * (1 - mse["P"] / mse["H"])
    assert round(pct, 2) == 23.65
    slopes = {k: float(models[k][1]["A"]) for k in ("P", "Q")}
    return dict(
        training=len(dev),
        train_scored=counts[1],
        issued=len(test),
        graded=len(scored),
        absent=len(test) - len(scored),
        files=counts[4],
        graded_files=counts[5],
        rmse=root,
        saving_pct=pct,
        other_slope=slopes,
    )
