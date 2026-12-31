"""Audit T-2331 on its published minute estimates. See plan.md. Python 3.10+, NumPy."""
import argparse
import csv
import gzip
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from hashlib import sha256
from pathlib import Path
from statistics import fmean, median

import numpy as np

HERE = Path(__file__).resolve().parent
FIT = "2018-2019"


def inputs():
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        if sha256((HERE.parents[1] / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Input changed: {name}")
    with (HERE / "dates.csv").open() as f:
        inventory = {(r["season"], r["recorder"]): set(r["utc_start_dates"].split())
                     for r in csv.DictReader(f)}
    roles = {}
    for (season, _), days in inventory.items():
        for day in days:
            if roles.setdefault(day, season) != season:
                raise ValueError("Date crosses seasons")
    with (HERE.parent / "which-animal/kinds.csv").open() as f:
        exclude = {(r["recorder"][:3].lower() + "-AMAR" + r["recorder"].split("-")[-1],
                    r["day"]) for r in csv.DictReader(f) if r["kind"] == "other"}
    return inventory, exclude


def middle(track):
    angles = sorted(float(x["bearing"]) for x in track.values())
    if angles[-1] - angles[0] > 180:
        gaps = np.diff(angles + [angles[0] + 360])
        k = int(np.argmax(gaps))
        if k < len(angles) - 1:
            angles = angles[k+1:] + [v + 360 for v in angles[:k+1]]
    return median(angles)


def apart(a, b):
    return abs((a - b + 180) % 360 - 180) >= 15


@dataclass
class Case:
    season: str
    file: str
    day: date
    A: int
    B: int
    minute: int
    weight: float
    usual: float
    a: float
    b: float
    rate: float
    y: float
    first: int
    held: float

    def history(self):
        z = (self.b + self.usual) / 500
        r = self.rate
        return [1, self.b, r, z, min(z, 0.6), z*z, r*z]


def cases(season, inventory, exclude, strict):
    files = defaultdict(lambda: defaultdict(dict))
    dates = defaultdict(set)
    counts = Counter()
    with gzip.open(HERE.parent / f"forecast/{season}.csv.gz", "rt") as f:
        for row in csv.DictReader(f):
            counts["source_rows"] += 1
            name = row["recording"]
            device, stamp = name.split(".")
            site = row["site"] + "-" + device
            dates[site].add(stamp[:8])
            t = datetime.strptime(stamp, "%Y%m%dT%H%M%SZ")
            m = int(row["minute"])
            if not row["depth"] or not 0 <= m < 30:
                counts["no_in_scope_depth"] += 1
            elif strict and (site, stamp[:8]) in exclude:
                counts["other_depth_rows"] += 1
            else:
                track = files[t, site, name][int(row["whale"])]
                if m in track:
                    raise ValueError("Duplicate track minute")
                track[m] = row
    assert dates == {s: d for (yr, s), d in inventory.items() if yr == season}

    result = []
    earlier = defaultdict(list)
    for (t, site, name), tracks in sorted(files.items()):
        means = [z for start, z in earlier[site] if t - timedelta(hours=720) <= start < t]
        for rows in tracks.values():
            earlier[site].append((t, fmean(float(r["depth"]) for r in rows.values())))
        counts["tracks"] += len(tracks)
        mid = {i: middle(rows) for i, rows in tracks.items()}
        batch = []
        memory = {}
        for m in range(30):
            past = {i: [rows[k] for k in (m-2, m-1) if k in rows] for i, rows in tracks.items()}
            past = {i: p for i, p in past.items() if p}
            counts["B_past"] += len(past)
            if len(means) < 5:
                counts["no_usual"] += len(past)
                continue
            u = fmean(means)
            if strict:
                ok = {i: p for i, p in past.items()
                      if len(p) == 2 and all(float(x["range"]) <= 3500 for x in p)}
                counts["short_or_far_B"] += len(past) - len(ok)
                past = ok
            depth = {i: fmean(float(x["depth"]) for x in p) for i, p in past.items()}
            for b, p in past.items():
                def separated(a):
                    if not strict:
                        return apart(mid[a], mid[b])
                    return all(apart(float(x["bearing"]), float(y["bearing"]))
                               for x, y in zip(past[a], p))
                partners = [a for a in past if a != b and separated(a)]
                if not partners:
                    counts["no_A"] += 1
                    continue
                # No knowledge of B's follow-up when first remembering A.
                for a in partners:
                    memory.setdefault((a, b), (m, depth[a]-u))
                future = [float(tracks[b][k]["depth"]) for k in (m+1, m+2) if k in tracks[b]]
                if len(future) < (2 if strict else 1):
                    counts["insufficient_followup"] += 1
                    counts["lost_pair_rows"] += len(partners)
                    continue
                rates = [float(x["rate"]) for x in p if x["rate"]]
                counts["scored_B"] += 1
                batch.append([Case(season, name, t.date(), a, b, m, 1 / len(partners),
                                   u, depth[a]-u, depth[b]-u, fmean(rates) if rates else np.nan,
                                   fmean(future)-u, *memory[a, b]) for a in partners])
        for group in batch:
            for case in group:
                case.weight /= len(batch)
                result.append(case)
    print(season, dict(sorted(counts.items())), "pair_rows", len(result),
          "files", len({c.file for c in result}), "no_rate", sum(np.isnan(c.rate) for c in result))
    return result


def fits(train, test, conditional):
    def design(rows):
        return np.array([(c.history() if conditional else []) + [c.a] for c in rows])

    train = [c for c in train if not conditional or np.isfinite(c.rate)]
    X, Z = design(train), design(test)
    y = np.array([c.y for c in train])
    w = np.array([c.weight for c in train])

    def fit(matrix):
        weighted = matrix.T * w
        penalty = 1e-9 if conditional else 0
        return np.linalg.solve(weighted @ matrix + penalty * np.eye(matrix.shape[1]), weighted @ y)

    beta = fit(X)
    base = Z[:, :-1] @ fit(X[:, :-1]) if conditional else np.zeros(len(test))
    print("A coefficient", round(beta[-1].item(), 8))
    return base, Z[:, :-1] @ beta[:-1], Z[:, -1] * beta[-1], beta[-1]


def worst(x, residual, weights):
    """Maximum total squared loss with the two weighted marginals held fixed."""
    a = sorted(zip(x, weights))
    b = sorted(zip(residual, weights), reverse=True)
    i = j = 0
    left, right = a[0][1], b[0][1]
    loss = 0.0
    while True:
        mass = min(left, right)
        loss += mass * (a[i][0] - b[j][0])**2
        left -= mass
        right -= mass
        if left == 0:
            i += 1
            if i == len(a):
                break
            left = a[i][1]
        if right == 0:
            j += 1
            if j == len(b):
                break
            right = b[j][1]
    return loss


def scores(total):
    """Loss sums are for U, baseline, actual, independent and worst."""
    u, base, actual, independent, bad = np.moveaxis(total, -1, 0)
    s, ind, w = 100 * (base - np.array([actual, independent, bad])) / u
    return np.stack([s, ind, w, s-w, w-s/2, s-ind], axis=-1)


def fmt(values):
    return " ".join(f"{v:9.4f}" for v in values)


def block_totals(daily):
    blocks = []
    previous = None
    for d in sorted(daily):
        if previous is None or d - previous > timedelta(days=1):
            blocks.append(np.zeros_like(daily[d]))
        blocks[-1] += daily[d]
        previous = d
    return np.array(blocks)


def summarize(daily, equal=False):
    totals = block_totals(daily)
    n = len(totals)
    if equal:
        totals /= totals[:, 5:6]
    losses = totals[:, :5]
    full = losses.sum(axis=0)
    print("blocks", n, "S independent W S-W W-S/2 S-independent")
    print("  points", fmt(scores(full)))
    if n > 1:
        idx = np.random.default_rng(2331).integers(n, size=(10000, n))
        low, high = np.percentile(scores(losses[idx].sum(axis=1)), [2.5, 97.5], axis=0)
        dropped = scores(full - losses)
        print("  2.5%  ", fmt(low))
        print("  97.5% ", fmt(high))
        print("  minLOO", fmt(dropped.min(axis=0)))
        print("  maxLOO", fmt(dropped.max(axis=0)))
    return totals.sum(axis=0)


def memory_check(test, y, w, base, h, x, beta):
    """Post-score diagnostic specified separately in hold-plan.md."""
    for delay in (0, 2):
        daily = defaultdict(lambda: np.zeros(4))
        n = changed = 0
        for i, c in enumerate(test):
            if c.minute - c.first < delay:
                continue
            n += 1
            changed += int(c.a != c.held)
            err = y[i] - h[i]
            daily[c.day] += w[i] * np.array([
                y[i]**2, (y[i]-base[i])**2, (err-x[i])**2, (err-beta*c.held)**2,
            ])
        losses = block_totals(daily)
        k = len(losses)
        draws = np.random.default_rng(2331).integers(k, size=(10000, k))

        def points(sums):
            u, ref, actual, held = sums.T
            return 100 * np.stack([ref-actual, ref-held, held-actual], axis=-1) / np.asarray(u)[..., None]

        ci = np.percentile(points(losses[draws].sum(axis=1)), [2.5, 97.5], axis=0)
        print(f"memory lag>={delay} rows={n} changed={changed} blocks={k} actual/held/difference")
        print("  points", fmt(points(losses.sum(axis=0))))
        print("  2.5%  ", fmt(ci[0]))
        print("  97.5% ", fmt(ci[1]))


def audit(train, test, conditional, strict, writer):
    test = [c for c in test if not conditional or np.isfinite(c.rate)]
    print("with B history" if conditional else "A alone")
    base, h, x, beta = fits(train, test, conditional)
    y = np.array([c.y for c in test])
    w = np.array([c.weight for c in test])
    pairs = defaultdict(list)
    for i, c in enumerate(test):
        pairs[c.file, c.A, c.B].append(i)
        if writer:
            writer.writerow([int(strict), int(conditional), c.file, c.A, c.B, c.minute,
                             c.weight, c.y, y[i]-base[i], y[i]-h[i]-x[i]])

    daily = defaultdict(lambda: np.zeros(6))
    seasonal = defaultdict(lambda: np.zeros(6))
    long = defaultdict(lambda: np.zeros(6))
    support = defaultdict(lambda: np.zeros(3))
    nrows = Counter()
    for indices in pairs.values():
        c = test[indices[0]]
        r = y[indices] - h[indices]
        a, mass = x[indices], w[indices]
        losses = np.array([
            mass @ y[indices]**2,
            mass @ (y[indices]-base[indices])**2,
            mass @ (r-a)**2,
            mass @ (r[:, None]-a)**2 @ mass / mass.sum(),
            worst(a, r, mass),
            mass.sum(),
        ])
        assert losses[4] >= max(losses[2:4]) - 1e-7
        daily[c.day] += losses
        seasonal[c.season] += losses
        nrows[c.day] += len(indices)
        span = test[indices[-1]].minute - c.minute
        kind = "singleton" if len(indices) == 1 else "constant"
        if len({test[i].a for i in indices}) > 1:
            kind = "variable"
            if span >= 5:
                long[c.day] += losses
                kind = "variable_span5"
        support[kind] += [1, len(indices), mass.sum()]

    full = summarize(daily)
    if not strict and not conditional and (len(test) != 3439 or round(scores(full[:5])[0], 1) != 21.3):
        raise ValueError("Failed to reproduce the parent depth forecast")
    print("  RMSE m, U/base/actual/independent/worst", fmt(np.sqrt(full[:5] / full[5])))
    print("  % of baseline error saved, S/independent/W", fmt(100*(1-full[2:5]/full[1])))
    for season, values in sorted(seasonal.items()):
        print(season, fmt(scores(values[:5])))
    memory_check(test, y, w, base, h, x, beta)
    if conditional:
        return
    for label, values in sorted(support.items()):
        print(label, "pairs, rows, file weight", fmt(values))
    print("equal block weights")
    summarize(daily, equal=True)
    print("variable pairs spanning at least five minutes")
    if long:
        summarize(long)
    else:
        print("none")
    gain = y**2 - (y-h-x)**2
    print("wins/ties/losses vs U", *(np.count_nonzero(k) for k in (gain > 0, gain == 0, gain < 0)))
    for i in (np.argmax(gain), np.argmin(gain)):
        c = test[i]
        print(c.file, f"{c.A}->{c.B} m={c.minute} usual/predicted/outcome m",
              fmt(c.usual + np.array([0, h[i]+x[i], y[i]])))
    print("UTC start   rows files    S       independent W       S-W       W-S/2    S-independent")
    for d, loss in sorted(daily.items()):
        print(d, f"{nrows[d]:5d} {loss[5]:5.0f}", fmt(scores(loss[:5])))


def main(writer):
    inventory, exclude = inputs()
    for strict in (False, True):
        print("MEASUREMENT CHALLENGE" if strict else "PARENT")
        data = {s: cases(s, inventory, exclude, strict) for s in sorted({k[0] for k in inventory})}
        train = data.pop(FIT)
        test = [row for rows in data.values() for row in rows]
        for conditional in (False, True):
            audit(train, test, conditional, strict, writer)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--errors", type=argparse.FileType("x"), help="new local file outside repo")
    errors = parser.parse_args().errors
    if errors:
        with errors:
            output = csv.writer(errors)
            output.writerow("strict history recording A B m weight error_usual error_base error_model".split())
            main(output)
    else:
        main(None)
