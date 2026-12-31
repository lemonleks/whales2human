"""Independent recount using prefix counts and a Cholesky fit; optionally compare the private ledger."""
import argparse
from collections import defaultdict
import csv
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import io
from itertools import accumulate
import json
from math import fsum, sqrt
from pathlib import Path
import subprocess

BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
FOLDER = Path(__file__).resolve().parents[2]
WEEK = 604800
PINS = {
    2022: (
        "22ec33ad9579764df90b7f5d3177e659757175592b4c7417262e843241182fa0",
        "878f60ef1afe452a83ef5816ed780e85558904712715928db47b3d4b824498c4",
        "01e179d55243d1827a63ee76e056ce7fdfdd1058361b3facabc45f975d35ddc4",
    ),
    2023: (
        "fdcc87b1291b2166dc0f486262f3da84774782bb155b7d290681914793d95c4d",
        "173ab1419467840f841c5035e98b006350da9f2a594736bb25e9c401c1a4456b",
        "43efac6587e6ae61284d1f19120b24bb905b542831c3fabddf20fc2ed9d9a919",
    ),
    2024: (
        "62cef8f0a606af10ee9e07f8a38aafa64662bd86eb1b370f0af50131019fa5e9",
        "65db8ffbea482673b53457f2f982d5a8b177654b8b3011293566818ab83c1c31",
        "9c61016fb902dd0abf1f399e08a63284492d5b171a97932cc2da00efd3ee6e40",
    ),
}


def release(year):
    tables = []
    for kind, pin in zip(("recordings", "bouts", "listeners"), PINS[year]):
        blob = f"{BASE}:experiments/slow-listeners/{year}-{kind}.csv"
        raw = subprocess.check_output(["git", "show", blob], cwd=FOLDER)
        assert hashlib.sha256(raw).hexdigest() == pin, blob
        tables.append(list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))))
    return tables


def centiseconds(field):
    return int(100 * Decimal(field))


def clear(left, right, restricted):
    return all(max(left, start) >= min(right, stop) for start, stop in restricted)


def stats(cumulative, index, offset):
    x = cumulative
    recent = x[index] - x[index - 4]
    early = x[index - 4] - x[index - 8]
    imbalance = 2 * x[index - 2] - x[index] - x[index - 4]
    run = max(step for step in range(5) if x[index - step] == x[index])
    outcome = x[index + offset + 4] - x[index + offset]
    return recent, early, imbalance, run, outcome


def standardized(row, previous):
    ref = tuple(fsum(col) / len(previous) for col in zip(*previous))
    delta = tuple(u - v for u, v in zip(row, ref))
    return delta, ref[-1]


def select_placebo(real, pool, references):
    real_l, real_e, real_i, real_r, _ = real
    options = [
        h for h in sorted(references, reverse=True)
        if pool[h][0] > 0 and pool[h][3] == real_r
    ]
    matched = [h for h in options if abs(pool[h][0]-real_l) <= 5 and abs(pool[h][1]-real_e) <= 10]
    if matched:
        # Stable min preserves the later-first order under distance ties.
        h = min(matched, key=lambda k: (
            abs(pool[k][0]-real_l) + abs(pool[k][1]-real_e), abs(pool[k][2]-real_i),
        ))
        return h, None
    if options:
        return None, "E/L tolerance"
    if references:
        return None, "no same active run"
    if pool:
        return None, "no common refs"
    return None, "no earlier control"


def reconstruct():
    releases = {year: release(year) for year in PINS}
    coverage = {}
    covered = defaultdict(set)
    mixed = set()
    for year, (recordings, _, _) in releases.items():
        for row in recordings:
            name = row["recording"]
            dt = datetime.strptime(name.split(".")[1], "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
            count = int(row["seconds"])
            first = int(dt.timestamp()) // WEEK
            last = (int(dt.timestamp()) + count - 1) // WEEK
            if first != last:
                mixed.update(range(first, last + 1))
            for week in range(first, last + 1):
                covered[week].add(year)
            coverage[year, name] = count * 100, first
    mixed.update(week for week, years in covered.items() if len(years) > 1)

    training, selected, rejected = {}, {}, {}
    guards, false_rematched = 0, []
    for year, (_, calls, tracks) in releases.items():
        by_file = defaultdict(list)
        for n, row in enumerate(calls):
            by_file[row["recording"]].append((
                centiseconds(row["begin"]), n, centiseconds(row["end"]) + 3000,
                centiseconds(row["gap"]),
            ))
        for tid, row in enumerate(tracks):
            name = row["recording"]
            if row["who"] != "listener" or name not in by_file:
                continue
            duration, week = coverage[year, name]
            if week in mixed:
                continue
            marks = sorted(by_file[name])
            events = [(begin, end) for begin, _, end, _ in marks]
            counts = [int(value, 36) for value in row["clicks_in_5s"]][:duration // 500]
            cumulative = list(accumulate(counts, initial=0))
            for k, (time, bid, _, gap) in enumerate(marks):
                if not 6000 <= time <= duration - 6000:
                    continue
                if k and time <= marks[k - 1][0] + 9000:
                    continue
                cid = year, name, bid, tid
                j, phase = divmod(time, 500)
                cutoff = -(-(time + gap + 270) // 500)
                d = cutoff - j
                if len(counts) < cutoff + 4 or j < 8:
                    rejected[cid] = "incomplete real"
                    continue
                if not clear(500 * (j - 8), 500 * (cutoff + 4), events[:k] + events[k + 1:]):
                    rejected[cid] = "other bout"
                    continue
                real = stats(cumulative, j, d)
                if not real[0]:
                    rejected[cid] = "inactive real"
                    continue
                eligible = []
                for h in range(8, min(len(counts) - d - 4, j - 12 - d) + 1):
                    if 6000 <= h * 500 + phase <= duration - 6000:
                        if clear((h - 8) * 500, (h + d + 4) * 500, events):
                            eligible.append(h)
                pool = {h: stats(cumulative, h, d) for h in eligible}
                refs = {h: [r for r in eligible if r <= h - d - 12] for h in eligible}
                refs = {h: ref for h, ref in refs.items() if ref}
                if year == 2023:
                    samples = [
                        standardized(pool[h], [pool[r] for r in ref])
                        for h, ref in refs.items() if pool[h][0] > 0
                    ]
                    if samples:
                        training[cid] = samples
                h, failure = select_placebo(real, pool, refs)
                if failure:
                    rejected[cid] = failure
                    continue
                if year == 2023:
                    continue
                past = [pool[r] for r in refs[h]]
                sham = pool[h]
                r, f = (standardized(item, past) for item in (real, sham))
                selected[cid] = (week, h, j, d, real[-1], sham[-1], r, f)
                for chosen, expected in ((h, sham), (j, real)):
                    first_future = chosen + d
                    stop = len(counts) if chosen == j else first_future + 4
                    changed = (counts[:first_future]
                               + [(count+1) % 36 for count in counts[first_future:stop]]
                               + counts[stop:])
                    perturbed = list(accumulate(changed, initial=0))
                    assert stats(perturbed, chosen, d)[:4] == expected[:4], cid
                    assert all(stats(perturbed, r, d) == pool[r] for r in refs[h]), cid
                    altered_real = stats(perturbed, j, d)
                    altered_pool = {i: stats(perturbed, i, d) for i in eligible}
                    rematch = select_placebo(altered_real, altered_pool, refs)[0]
                    if chosen == j:
                        assert rematch == h, cid
                    elif rematch != h:
                        false_rematched.append((cid, h, rematch))
                    guards += 1
    return training, selected, rejected, guards, false_rematched


def cholesky(a, b):
    n = len(b)
    lower = [[0.0] * n for _ in b]
    for i in range(n):
        for j in range(i + 1):
            gap = a[i][j] - fsum(lower[i][k] * lower[j][k] for k in range(j))
            lower[i][j] = sqrt(gap) if i == j else gap / lower[j][j]
    temp = []
    for i in range(n):
        temp.append((b[i] - fsum(lower[i][j] * temp[j] for j in range(i))) / lower[i][i])
    result = [0.0] * n
    for i in reversed(range(n)):
        result[i] = (temp[i] - fsum(lower[j][i] * result[j] for j in range(i + 1, n))) / lower[i][i]
    return result


def weights(training, dimension):
    weighted = [(deltas, 1 / len(rows)) for rows in training.values() for deltas, _ in rows]
    mass = fsum(w for _, w in weighted)
    cov = [[fsum(row[i] * row[j] * w for row, w in weighted) / mass
            for j in range(dimension)] for i in range(dimension)]
    # In raw count units, standardized ridge penalizes each coefficient by its feature variance.
    for j in range(dimension):
        cov[j][j] += .01 * (cov[j][j] or 1)
    baseline = [fsum(row[j] * row[-1] * w for row, w in weighted) / mass for j in range(dimension)]
    return cholesky(cov, baseline)


def forecast(pair, beta):
    diff, mean = pair
    return max(0.0, mean + fsum(x * b for x, b in zip(diff, beta)))


def main(ledger_path):
    training, selected, rejected, guards, false_rematched = reconstruct()
    betas = [weights(training, size) for size in (2, 4)]
    forecasts = {}
    for cid, (_, _, _, _, y, z, real, fake) in selected.items():
        forecasts[cid] = tuple(forecast(target, beta) for beta in betas for target in (real, fake))
    errors = []
    for cid in sorted(selected):
        _, _, _, _, y, z, _, _ = selected[cid]
        b0r, b0f, b1r, b1f = forecasts[cid]
        real = (y-b1r)**2 - (y-.9*b1r)**2
        false = (z-b1f)**2 - (z-.9*b1f)**2
        errors.append((real, false, real-false, (z-b0f)**2 - (z-b1f)**2))
    print(f"independent pairs={len(selected)} training_cases={len(training)} cutoff_checks={guards}")
    print(f"false-target perturbations changing retrospective match={len(false_rematched)}")
    if false_rematched:
        print("first rematch", sorted(false_rematched)[0])
    print("M1 real false gap and false history gain", *(f"{fsum(x)/len(errors):+.6f}" for x in zip(*errors)))
    if ledger_path:
        ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
        assert {tuple(cid): reason for cid, _, _, reason in ledger["exclusions"]} == rejected
        assert {tuple(cid): size for cid, size in ledger["training"]} == {
            cid: len(rows) for cid, rows in training.items()
        }
        assert {tuple(row[0]) for row in ledger["rows"]} == selected.keys()
        discrepancies = []
        for row in ledger["rows"]:
            cid = tuple(row[0])
            assert tuple(row[i] for i in (1, 5, 6, 17, 7, 8)) == selected[cid][:6]
            discrepancies.extend(abs(x-y) for x, y in zip(row[9:13], forecasts[cid]))
        discrepancies.extend(abs(x-y) for a, b in zip(ledger["weights"], betas) for x, y in zip(a, b))
        max_diff = max(discrepancies)
        assert max_diff < 1e-9, max_diff
        print(f"CHECK_PASS max_diff={max_diff:.3g}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", type=Path)
    main(parser.parse_args().ledger)
