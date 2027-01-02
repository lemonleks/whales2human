#!/usr/bin/env python3
"""Frozen descriptive test of clock variation in Hawaii detector yield."""
import argparse
import csv
import hashlib
import sys
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from scipy.stats import f

HERE = Path(__file__).resolve().parent
DATA = HERE / "hawaii-codas-false-alarms-minutes.csv"
EXPECTED = "669f8d732e035f68fb097efb376e1d388f9719bd5a37a0a86a296e51590cbf28"
SPECIAL_START = datetime(2017, 11, 9, 0, 55)
SPECIAL_END = datetime(2017, 11, 9, 2, 55)
CLOCK_LABELS = ("00-06", "06-12", "12-18", "18-24")


def metadata(row, line):
    try:
        date = row["unit"][:10]
        timestamp = datetime.fromisoformat(date) + timedelta(seconds=float(row["start"]))
        place, other = row["place"], row["other_species"]
        if not place or other is None:
            raise ValueError
    except (ValueError, KeyError, TypeError, OverflowError) as exc:
        raise ValueError(f"invalid required metadata on CSV line {line}") from exc
    if SPECIAL_START <= timestamp <= SPECIAL_END:
        return None
    return place, date, int(bool(other)), timestamp.hour // 6


def load():
    digest = hashlib.sha256(DATA.read_bytes()).hexdigest()
    if digest != EXPECTED:
        raise ValueError(f"input SHA-256 mismatch: {digest}")
    records, eligible_rows = [], []
    excluded = 0
    with DATA.open(encoding="utf-8-sig", newline="") as fobj:
        for line, row in enumerate(csv.DictReader(fobj), 2):
            record = metadata(row, line)
            if record is None:
                excluded += 1
                continue
            records.append(record)
            eligible_rows.append((line, row))
    if not records:
        raise ValueError("no records remain")
    return records, eligible_rows, excluded


def outcomes(eligible_rows):
    counts = []
    for line, row in eligible_rows:
        try:
            value = int(row["rule"])
            if value < 0:
                raise ValueError
        except (ValueError, KeyError, TypeError) as exc:
            raise ValueError(f"invalid rule count on CSV line {line}") from exc
        counts.append(value)
    return np.asarray(counts, dtype=float)


def print_counts(records):
    counts = Counter(records)
    bins = Counter(item[3] for item in records)
    print("UTC bin minutes:", ", ".join(f"{label}={bins[bin_id]}"
                                        for bin_id, label in enumerate(CLOCK_LABELS)))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("place", "date", "other_species_flag", "utc_bin", "minutes"))
    for (place, date, flag, bin_id), count in sorted(counts.items()):
        writer.writerow((place, date, flag, CLOCK_LABELS[bin_id], count))


def design(records, clock=True):
    places = sorted({r[0] for r in records})
    dates = sorted({r[1] for r in records})
    columns = [np.ones(len(records))]
    # Reference-level treatment coding for each fixed factor.
    columns += [np.array([r[0] == x for r in records], float) for x in places[1:]]
    columns += [np.array([r[1] == x for r in records], float) for x in dates[1:]]
    columns += [np.array([r[2] == 1 for r in records], float)]
    if clock:
        columns += [np.array([r[3] == x for r in records], float) for x in (1, 2, 3)]
    return np.column_stack(columns), places


def fit(x, y):
    if np.linalg.matrix_rank(x) != x.shape[1]:
        raise ValueError("design matrix is rank deficient")
    beta = np.zeros(x.shape[1])
    for _ in range(100):
        eta = np.clip(x @ beta, -30, 30)
        mu = np.exp(eta)
        info = x.T @ (mu[:, None] * x)
        step = np.linalg.solve(info, x.T @ (y - mu))
        beta += step
        if np.max(np.abs(step)) < 1e-9:
            break
    else:
        raise ValueError("Poisson IRLS did not converge")
    mu = np.exp(np.clip(x @ beta, -30, 30))
    inv = np.linalg.inv(x.T @ (mu[:, None] * x))
    return beta, mu, inv


def clock_screen(base, full):
    rank0 = int(np.linalg.matrix_rank(base))
    rank1 = int(np.linalg.matrix_rank(full))
    return rank0, rank1, rank1 == full.shape[1] and rank1 - rank0 == 3


def self_test():
    def row(day, seconds, species=""):
        return {"unit": day + "-test", "start": str(seconds),
                "place": "synthetic", "other_species": species}

    assert metadata(row("2017-11-09", 3299), 2) == ("synthetic", "2017-11-09", 0, 0)
    assert metadata(row("2017-11-09", 3300), 3) is None
    assert metadata(row("2017-11-09", 10500), 4) is None
    assert metadata(row("2017-11-09", 10501), 5) == ("synthetic", "2017-11-09", 0, 0)
    samples = [metadata(row("2017-11-10", second, flag), 6)
               for second in (0, 21600, 43200, 64800) for flag in ("", "listed")]
    assert [sample[3] for sample in samples] == [0, 0, 1, 1, 2, 2, 3, 3]
    base, _ = design(samples, False)
    full, _ = design(samples)
    assert clock_screen(base, full) == (2, 5, True)

    split = [(place, date if bin_id < 2 else "2017-11-11", flag, bin_id)
             for place, date, flag, bin_id in samples]
    base, _ = design(split, False)
    full, _ = design(split)
    assert clock_screen(base, full) == (3, 5, False)
    print("PASS: UTC bin edges, inclusive oversample exclusion, and the frozen clock rank gate")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    if parser.parse_args().self_test:
        self_test()
        return
    records, eligible_rows, excluded = load()
    print(f"excluded={excluded} malformed_required_metadata=0")
    print_counts(records)
    x0, _ = design(records, False)
    x, places = design(records, True)
    rank0, rank1, estimable = clock_screen(x0, x)
    print(f"rows={len(records)} places={len(places)} reduced_columns={x0.shape[1]} reduced_rank={rank0}")
    print(f"full_columns={x.shape[1]} full_rank={rank1} clock_rank_increment={rank1-rank0}/3")
    if not estimable:
        print("UNRESOLVED: frozen three-degree-of-freedom clock test is not estimable; no estimates computed")
        return
    y = outcomes(eligible_rows)
    beta, mu, bread = fit(x, y)
    g, n, p = len(places), len(y), x.shape[1]
    if g < 2:
        raise ValueError("fewer than two place clusters")
    scores = np.zeros((g, p))
    place_ids = {v: i for i, v in enumerate(places)}
    for i, row in enumerate(records):
        scores[place_ids[row[0]]] += x[i] * (y[i] - mu[i])
    meat = scores.T @ scores
    cov = bread @ meat @ bread
    cov *= (g / (g - 1)) * ((n - 1) / (n - p))
    ix = np.arange(p - 3, p)
    b, v = beta[ix], cov[np.ix_(ix, ix)]
    statistic = float(b @ np.linalg.solve(v, b) / 3)
    prob = float(f.sf(statistic, 3, g - 1))
    print(f"rows={n} places={g} columns={p} alarms={int(y.sum())}")
    print(f"clock_wald_F={statistic:.8g} df=3,{g-1} p={prob:.8g}")
    print("bin,adjusted_rate_ratio,lower95,upper95")
    print("00-06,1,1,1")
    for j, name in enumerate(("06-12", "12-18", "18-24")):
        se = float(np.sqrt(max(0, cov[ix[j], ix[j]])))
        print(f"{name},{np.exp(b[j]):.8g},{np.exp(b[j]-1.96*se):.8g},{np.exp(b[j]+1.96*se):.8g}")


if __name__ == "__main__":
    main()
