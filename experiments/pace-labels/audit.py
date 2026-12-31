"""A second reader and normal-equation calculation. Compare only after scoring."""
from collections import defaultdict
import csv
import datetime as dt
import gzip
import hashlib
from math import fsum, log, nan
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
W = HERE.parent / "whale-minutes"


def read(path):
    with (gzip.open(path, "rt") if path.suffix == ".gz" else path.open()) as stream:
        return list(csv.DictReader(stream))


def links():
    for line in (HERE/"inputs.sha256").read_text().splitlines():
        sha, path = line.split()
        if hashlib.sha256((W/path).read_bytes()).hexdigest() != sha:
            raise ValueError(path)
    invalid = {(r["recorder"], r["day"]) for r in read(W/"days.csv") if r["kind"] == "other"}
    panels = [{}, {}]
    for file in sorted((W/"whales").glob("*.csv.gz")):
        key = file.name.split(".")[0]
        if key.startswith("WIL2020"):
            continue
        gulf = key.startswith(("20", "AE2"))
        fit = {r["recording"] for r in read(W/"recordings"/file.name) if float(r["fit"] or 0) >= 70}
        all_rows, track = [], []
        for j, r in enumerate(read(file)):
            stamp = r["recording"]
            if (key, stamp[:8]) in invalid or stamp not in fit:
                continue
            if not r["interval"] or not r["steady"] or not r["uneven"]:
                continue
            if float(r["steady"]) < 60 or not (0.5 <= float(r["uneven"]) < 10):
                continue
            now = dt.datetime.fromisoformat(stamp)
            t = int(now.timestamp()) - 1483228800
            pace = log(float(r["interval"]))
            all_rows.append((t, pace))
            if r["pulses"]:
                track.append((t, float(r["pulses"]), float(r["bearing"]), pace, j))
        for t, p, b, y, j in track:
            own, groups = [], defaultdict(list)
            for u, q, c, z, _ in track:
                if not t-5400 < u < t-720:
                    continue
                gap = round(abs(p-q), 6)
                sep = abs(b-c) % 360
                if gap < .1 and min(sep, 360-sep) <= 10:
                    own.append(z)
                else:
                    groups[u].append((z, gap > .3))
            far = [z for items in groups.values() for z, f in items if f]
            if not own or not far:
                continue
            weighted, switch = [], False
            for items in groups.values():
                n = sum(f for _, f in items)
                if 0 < n < len(items):
                    switch = True
                # Inclusion probability for each row in the same file.
                weighted.extend(z * (n/len(items)) for z, _ in items)
            mean = lambda a: fsum(a)/len(a) if a else nan
            recent = mean([z for u, z in all_rows if t-5400 < u < t-720])
            past = mean([z for u, z in all_rows if t-10080 < u < t-5400])
            panels[gulf][key, j] = (t//86400, y, mean(own), mean(far), fsum(weighted)/len(far),
                                     switch, recent, past)
    return panels


def refit(data, transfer=None, subset=False):
    # One set of sufficient statistics per fit. Different column basis for full model.
    d = np.array(list(data.values()))
    if subset:
        d = d[np.isfinite(d[:, 7])]
    train = np.array(list(transfer.values())) if transfer is not None else d
    weeks = np.floor_divide(d[:, 0], 7)
    columns = [[2], [2,3], [2,4], [2,3,4], [2,6]]
    if subset:
        columns.append([2,7])
    out = np.zeros((len(d), len(columns)))
    for week in np.unique(weeks):
        keep = weeks == week
        w = train[:, 0]//7
        source = train if transfer is not None else train[(w <= week-2) | (w >= week+2)]
        for j, ix in enumerate(columns):
            a = source[:, ix]
            mu = a.mean(0)
            x, y = a-mu, source[:, 1]
            beta = np.linalg.solve(x.T@x, x.T@(y-y.mean()))
            error = d[keep, 1] - y.mean() - (d[keep][:, ix]-mu) @ beta
            out[keep, j] = 10000*error**2
    return out


def main():
    data = links()
    local_fits = [refit(rows) for rows in data]
    scores = [local_fits[0], refit(data[1], data[0])]
    partial = [refit(rows, subset=True) for rows in data]
    sys.path.insert(0, str(HERE))
    import rows
    import score
    import local
    panels, _ = rows.load()
    sets = [rows.prepare(p)[0] for p in panels]
    for i, cases in enumerate(sets):
        assert list(data[i]) == [(r.key, r.index) for r in cases]
        a = np.array(list(data[i].values()))
        np.testing.assert_allclose(a[:, :6], [r[2:8] for r in cases], atol=1e-12, rtol=0)
        np.testing.assert_allclose(a[:, 6:], local.background(panels[i], cases), atol=1e-12, rtol=0)
        expected = score.predict(sets[0], cases if i else None)
        np.testing.assert_allclose(scores[i][:, :4], expected[:, 1:5], rtol=0, atol=1e-7)
        np.testing.assert_allclose(local_fits[i][:, :4], score.predict(cases)[:, 1:5], rtol=0, atol=1e-7)
        print(("ADEON","AEON")[i], "all keys, primary features and individual losses agree", len(a))
        for label, values in (("primary", scores[i][:, :4]), ("local", local_fits[i]),
                              ("common", partial[i][:, [0,4,5]])):
            print(label, len(values), *(f"{m:.6f}" for m in values.mean(0)))


if __name__ == "__main__":
    main()
