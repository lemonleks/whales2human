"""T-2331. Predict the magnitude of depth change on published ADEON tracks."""
import argparse
import csv
import gzip
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path
from statistics import fmean

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "experiments/depth-order"
FIT = "2018-2019"
COUNTS = {"2017-2018": 626, FIT: 391, "2019-2020": 470}
MODELS = ["history", "context", "full", "memory", "rotation"]


def verify():
    for line in (SOURCE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        if sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(name)
    with (SOURCE / "dates.csv").open() as f:
        days = {(r["season"], r["recorder"], d) for r in csv.DictReader(f)
                for d in r["utc_start_dates"].split()}
    assert len({(s, d) for s, _, d in days}) == len({d for _, _, d in days})
    with (ROOT / "experiments/which-animal/kinds.csv").open() as f:
        other = {(r["recorder"][:3].lower() + "-AMAR" + r["recorder"].split("-")[-1],
                  r["day"]) for r in csv.DictReader(f) if r["kind"] == "other"}
    return days, other


def read(season, days, other, count):
    files = defaultdict(lambda: defaultdict(dict))
    seen = set()
    with gzip.open(ROOT / f"experiments/forecast/{season}.csv.gz", "rt") as f:
        for row in csv.DictReader(f):
            name = row["recording"]
            device, stamp = name.split(".")
            start = datetime.strptime(stamp, "%Y%m%dT%H%M%SZ")
            site = row["site"] + "-" + device
            seen.add((season, site, stamp[:8]))
            m = int(row["minute"])
            count["input"] += 1
            if not row["depth"] or not 0 <= m < 30:
                count["blank_or_outside"] += 1
            elif (site, stamp[:8]) in other:
                count["other"] += 1
            else:
                track = files[start, site, name][int(row["whale"])]
                if m in track or not row["rate"]:
                    raise ValueError((name, row["whale"], m))
                track[m] = tuple(float(row[k]) for k in ("depth", "rate", "range", "bearing"))
    assert seen == {v for v in days if v[0] == season}
    return files


def forecasts(tracks, usual, count):
    """Issue all ordered forecasts before checking follow-up."""
    memory = {}
    for m in range(30):
        past = {}
        for i, track in tracks.items():
            if not (m-2 in track or m-1 in track):
                continue
            count["B_past"] += 1
            if usual is None:
                count["no_U"] += 1
            elif not all(j in track and track[j][2] <= 3500 for j in (m-2, m-1)):
                count["short_or_far"] += 1
            else:
                past[i] = track[m-2], track[m-1]
        for b, (p, q) in past.items():
            partners = {}
            z, r, distance, _ = q
            db = round(z - p[0], 1)
            for a, (u, v) in past.items():
                if a == b or any(abs((i[3]-j[3]+180) % 360 - 180) < 15
                                 for i, j in ((u, p), (v, q))):
                    continue
                x = abs(round(v[0] - u[0], 1))
                mean = (u[0] + v[0]) / 2
                features = [1, usual, z, z*z, db, abs(db), r, abs(r),
                            mean, abs(mean - (p[0]+z)/2), distance, v[2], x]
                partners[a] = features, memory.setdefault((a, b), x)
            if partners:
                yield b, m, partners
            else:
                count["no_partner"] += 1


def sample(season, days, other):
    count = Counter()
    history = defaultdict(list)
    rows = []
    for (start, site, name), tracks in sorted(read(season, days, other, count).items()):
        earlier = [z for t, z in history[site] if start-timedelta(hours=720) <= t < start]
        history[site].extend((start, fmean(v[0] for v in track.values()))
                             for track in tracks.values())
        count["tracks"] += len(tracks)
        usual = fmean(earlier) if len(earlier) >= 5 else None
        batch = []
        for b, m, partners in forecasts(tracks, usual, count):
            ok = all(k in tracks[b] for k in (m+1, m+2))
            count["scored_B" if ok else "lost_B"] += 1
            for a, (x, first) in partners.items():
                label = "larger" if x[-1] > x[5] else "smaller_or_tied"
                count[("kept_" if ok else "lost_") + label] += 1
                if ok:
                    y = abs((tracks[b][m+1][0] + tracks[b][m+2][0])/2 - x[2])
                    batch.append(((name, a, b, m), start.date(), x, first, y, 1/len(partners)))
        if batch:
            size = len({(key[2], key[3]) for key, *_ in batch})
            count["files"] += 1
            rows.extend((k, d, x, first, y, w/size) for k, d, x, first, y, w in batch)
    assert len(rows) == COUNTS[season], (season, len(rows))
    print(season, len(rows), "rows, ordered pairs", len({k[:3] for k, *_ in rows}),
          "dates", len({r[1] for r in rows}), dict(sorted(count.items())))
    return rows


def predict(train, test):
    def arrays(rows):
        return [np.array([row[i] for row in rows]) for i in (2, 4, 5)]

    X, y, w = arrays(train)
    Z, _, _ = arrays(test)
    root = np.sqrt(w)
    predictions = []
    for n in (8, 12, 13):
        beta = np.linalg.lstsq(X[:, :n]*root[:, None], y*root, rcond=None)[0]
        predictions.append(Z[:, :n] @ beta)
    print("coefficient per metre", round(float(beta[-1]), 8))
    groups = defaultdict(list)
    for i, row in enumerate(test):
        groups[row[0][:3]].append(i)
    rotated = Z[:, -1].copy()
    for indices in groups.values():
        rotated[indices] = np.roll(rotated[indices], 1)
    for control in (np.array([r[3] for r in test]), rotated):
        print(MODELS[len(predictions)], "changed steps", np.count_nonzero(control != Z[:, -1]))
        alternate = Z.copy()
        alternate[:, -1] = control
        predictions.append(alternate @ beta)
    return np.maximum(0, np.column_stack(predictions))


def gains(totals):
    if np.any(totals[..., 1] <= 0):
        raise ValueError("Inconclusive: zero context loss")
    return 100*(totals[..., [1, 3, 4]] - totals[..., 2, None])/totals[..., 1, None]


def fmt(values):
    return " ".join(f"{v:.5f}" for v in values)


def report(test, pred, errors):
    y = np.array([r[4] for r in test])
    w = np.array([r[5] for r in test])
    residual = y[:, None] - pred
    if errors:
        out = csv.writer(errors)
        out.writerow(["file", "A", "B", "m", "weight", *MODELS])
        for row, e in zip(test, residual):
            out.writerow([*row[0], row[-1], *e])
    print("evaluation by recorder", dict(sorted(Counter(
        row[0][0].split(".")[0] for row in test).items())))
    loss = residual**2
    diff = loss[:, 1]-loss[:, 2]
    print("wins ties losses", *(np.count_nonzero(q) for q in (diff > 0, diff == 0, diff < 0)))
    for i in (diff.argmax(), diff.argmin()):
        print(*test[i][0], "observed and forecasts", fmt([y[i], *pred[i]]))
    vs_first = w*(loss[:, 3]-loss[:, 2])
    print("vs memory wins ties losses", *(np.count_nonzero(q) for q in
                                          (vs_first > 0, vs_first == 0, vs_first < 0)))
    for i in (vs_first.argmax(), vs_first.argmin()):
        print(*test[i][0], "observed full memory", fmt([y[i], *pred[i, 2:4]]))
    change = pred[:, 2] - pred[:, 3]
    totals = np.column_stack([loss*w[:, None], -2*w*residual[:, 3]*change,
                              w*change**2, w])
    print("RMSE", *MODELS, fmt(np.sqrt(totals.sum(0)[:5]/w.sum())))
    print("gain vs context, memory, rotation (points of context MSE)")
    print("pooled", fmt(gains(totals.sum(0))))
    block_dates = []
    daily = defaultdict(list)
    for i, row in enumerate(test):
        daily[row[1]].append(i)
    blocks = []
    previous = None
    for d, ids in sorted(daily.items()):
        if previous is None or d-previous > timedelta(days=1):
            blocks.append(np.zeros(totals.shape[1]))
            block_dates.append(d)
        part = totals[ids].sum(0)
        blocks[-1] += part
        previous = d
        print(d, len(ids), "rows", round(part[-1]), "files", fmt(gains(part)))
    blocks = np.array(blocks)
    if len(blocks) < 2:
        raise ValueError("Inconclusive: fewer than two blocks")
    cut = COUNTS["2017-2018"]
    for group in (totals[:cut], totals[cut:]):
        print("season", len(group), fmt(gains(group.sum(0))))
    print("blocks", len(blocks), "equal", fmt(gains((blocks/blocks[:, -1:]).sum(0))))
    draws = np.random.default_rng(2331).integers(len(blocks), size=(10000, len(blocks)))
    for label, values in [
        ("95%", np.percentile(gains(blocks[draws].sum(1)), [2.5, 97.5], axis=0)),
        ("delete", np.percentile(gains(blocks.sum(0)-blocks), [0, 100], axis=0)),
    ]:
        print(label, fmt(values[0]), "to", fmt(values[1]))

    print("After scoring: blend vs memory, linear and quadratic terms in m^2")
    def blend(label, total):
        a, b = total[5:7] / total[-1]
        region = "none" if a >= 0 else ("all" if a + b < 0 else f"t < {-a/b:.5f}")
        print(label, fmt([a, b]), "better fractions in (0,1]", region)

    blend("all", totals.sum(0))
    blend("2017-2018", totals[:cut].sum(0))
    blend("2019-2020", totals[cut:].sum(0))
    for d, part in zip(block_dates, blocks):
        blend(f"omit {d}", blocks.sum(0)-part)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--errors", type=argparse.FileType("x"))
    args = parser.parse_args()
    inputs = verify()
    rows = {s: sample(s, *inputs) for s in COUNTS}
    evaluation = rows["2017-2018"] + rows["2019-2020"]
    report(evaluation, predict(rows[FIT], evaluation), args.errors)
