"""Independent track-centric enumeration, raw covariance fit and direct donor search."""
import csv
import gzip
import random
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
from hashlib import sha256
from math import cos, dist, fsum, radians, sin, sqrt, tau
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
DATA = BASE / "experiments/whale-minutes"
A384 = "BLE2018-384"
A705 = "BLE2019-705"


def validate():
    data = Path(__file__).with_name("plan.md").read_bytes()
    if sha256(data).hexdigest() != "aea3188d494576ea98ffefdf247e0062019053f18c636be638950594ec633d8c":
        raise ValueError("changed plan.md")
    pins = re.findall(r"^([a-f0-9]{64})  (experiments/\S+)$", data.decode(), re.M)
    if len(pins) != 16:
        raise ValueError("incomplete input list")
    for digest, rel in pins:
        with (BASE / rel).open("rb") as src:
            if sha256(src.read()).hexdigest() != digest:
                raise ValueError(rel)


def read(name, rec=None):
    with (gzip.open(DATA / name / (rec+".csv.gz"), "rt") if rec
          else (DATA / (name+".csv")).open()) as f:
        yield from csv.DictReader(f)


@dataclass
class Recording:
    start: datetime
    end: datetime
    d: float | None = None

    def clean(self):
        hour = self.start.replace(minute=52, second=0)
        return all(h >= self.end or h + timedelta(minutes=1) <= self.start
                   for h in (hour, hour+timedelta(hours=1)))


@dataclass
class Issue:
    key: tuple
    peers: tuple
    x: tuple
    y: int | None
    block: str = ""
    h: float = 0
    p: float = 0

    @property
    def file(self):
        return self.key[:2]


def vector(r):
    alt = radians(int(r["height"]))
    az = radians(float(r["bearing"]))
    return cos(alt)*cos(az), cos(alt)*sin(az), sin(alt)


def collect():
    exclude = {(r["recorder"], r["day"]) for r in read("days") if r["kind"] == "other"}
    catalog, issues = {}, []
    for station in read("recorders"):
        rec = station["recorder"]
        if rec[:3] != "BLE":
            continue
        for row in read("recordings", rec):
            f = row["recording"]
            if (rec, f[:8]) in exclude or not row["fit"] or float(row["fit"]) < 70:
                continue
            t = datetime.fromisoformat(f)
            catalog[rec, f] = Recording(t, t+timedelta(seconds=int(row["seconds"])))
        threshold, depth = {}, defaultdict(list)
        for row in read("whales", rec):
            f, i = row["recording"], int(row["whale"])
            if ((rec, f) not in catalog or int(row["steady"]) < 60
                    or not .5 <= float(row["uneven"] or 0) < 10):
                continue
            threshold[f, i] = int(row["first"])+150
            if row["depth"]:
                depth[f].append(int(row["depth"]))
        for f, ds in depth.items():
            catalog[rec, f].d = sum(ds)/len(ds)

        valid, targets, available = {}, {}, defaultdict(dict)
        for row in read("minutes", rec):
            f, i, m = row["recording"], int(row["whale"]), int(row["minute"])
            if (f, i) not in threshold:
                continue
            if row["depth"]:
                targets[f, i, m] = int(row["depth"])
            if int(row["clicks"]) < 15 or not all(row[k] for k in ("loud", "interval", "bearing", "height")):
                continue
            valid[f, i, m] = row
            if row["depth"] and threshold[f, i] <= 60*(m+1):
                available[f, m][i] = vector(row)
        for (f, i, m), now in valid.items():
            prev = valid.get((f, i, m-1))
            if not prev or m < 1 or threshold[f, i] > (m+1)*60:
                continue
            meta = catalog[rec, f]
            time = meta.start + timedelta(minutes=m+1)
            if time+timedelta(minutes=1) > meta.end:
                continue
            axis = vector(now)
            peers = tuple(sorted(j for j, direction in available[f, m].items()
                                 if j != i and dist(axis, direction) >= 2*sin(radians(7.5))))
            if not peers:
                continue
            a = sum(targets[f, j, m] for j in peers)/len(peers)
            angle = tau*(time.hour*3600+time.minute*60+time.second)/86400
            x = tuple(float(z[k]) for k in ("interval", "clicks", "loud") for z in (prev, now))
            issues.append(Issue((rec, f, m, i), peers, x+(len(peers), sin(angle), cos(angle), a),
                                targets.get((f, i, m+1))))
    return catalog, sorted(issues, key=lambda r: r.key)


def split(rows, train):
    chosen = [r for r in rows if (r.key[1][:4] <= "2018") == train]
    days = {r.key[1][:8] for r in chosen}
    for r in chosen:
        day = datetime.fromisoformat(r.key[1][:8])
        while (day-timedelta(days=1)).strftime("%Y%m%d") in days:
            day -= timedelta(days=1)
        r.block = day.strftime("%Y%m%d")
    return chosen, [r for r in chosen if r.y is not None]


def average(seq):
    return fsum(seq)/len(seq)


def by_file(rows):
    bins = defaultdict(list)
    for r in rows:
        bins[r.file].append(r)
    return bins


def fit(rows, width):
    # Center raw columns and double each diagonal for the variance penalty.
    counts = Counter(r.file for r in rows)
    w = [1/counts[r.file] for r in rows]
    cols = list(zip(*(r.x[:width]+(r.y,) for r in rows)))
    means = [fsum(a*b for a, b in zip(col, w))/len(counts) for col in cols]
    z = [[v-mu for v in col] for mu, col in zip(means, cols)]
    matrix = [[fsum(a*b*c for a, b, c in zip(col, other, w)) for other in z] for col in z[:-1]]
    for k in range(width):
        matrix[k][k] *= 2
    # Gauss-Jordan with partial pivoting, including the right hand side.
    for i in range(width):
        j = max(range(i, width), key=lambda j: abs(matrix[j][i]))
        matrix[i], matrix[j] = matrix[j], matrix[i]
        unit = matrix[i] = [v/matrix[i][i] for v in matrix[i]]
        for j, row in enumerate(matrix):
            if j != i:
                matrix[j] = [a-row[i]*b for a, b in zip(row, unit)]
    slopes = [row[-1] for row in matrix]

    def predict(x):
        return means[-1]+fsum((v-mu)*s for v, mu, s in zip(x, means, slopes))

    return predict, slopes[-1], means[-2]


def search(files, catalog, other=False, lower=10, upper=60, end=False, clean=False, adjust=True):
    possible = defaultdict(list)
    for key, record in catalog.items():
        if record.d is not None and (not clean or key[0] != A384 or record.clean()):
            possible[key[0]].append((record.start, record.end, key))
    found = {}
    for key in files:
        rec, stamp = key
        if clean and rec == A384 and not catalog[key].clean():
            continue
        donor = (A705 if rec == A384 else A384) if other else rec
        delta = (-51 if rec == A384 else 51) if other and adjust else 0
        at = catalog[key].start + timedelta(seconds=delta)
        candidates = []
        for start, stop, old in possible[donor]:
            if stop > at or (old[1] < "2019") != (stamp < "2019"):
                continue
            age = (at-(stop if end else start)).total_seconds()
            if lower*60 + int(lower != 10) <= age <= upper*60:
                candidates.append((start, old, int((at-stop).total_seconds())))
        if candidates:
            _, source, gap = max(candidates)
            found[key] = source, catalog[source].d, gap
    return found


def fmt(seq):
    return " ".join(format(x, ".4f") for x in seq)


def effects(totals):
    h, p, *d = totals
    out = [100*(h-p)/h]
    if d:
        lag = d[0]
        out.extend([100*(h-lag)/h, 100*(lag-p)/lag, 100*(lag-p)/h, 100*(h-lag)/(h-p)])
    return out


def report(name, rows, losses, full=False, vote=False, interval_only=False):
    files = defaultdict(list)
    for issue, loss in zip(rows, losses, strict=True):
        files[issue.block, issue.file].append(loss)
    blocks = defaultdict(list)
    for (b, _), values in files.items():
        blocks[b].append(tuple(map(average, zip(*values))))

    def output(tag, n, vectors, k):
        means = list(map(average, zip(*vectors)))
        print(tag, n, len(vectors), k, fmt([*map(sqrt, means), *effects(means)]))
        return effects(means)

    if not rows:
        print(name, "empty")
        return
    file_means = [v for vs in blocks.values() for v in vs]
    if interval_only:
        observed = effects(list(map(average, zip(*file_means))))
    else:
        observed = output(name, len(rows), file_means, len(blocks))
    if not full:
        return
    ordered = sorted(blocks)
    sums = [tuple(map(fsum, zip(*blocks[b]))) for b in ordered]
    n = len(sums)
    if n < 2:
        print("insufficient blocks")
        if vote:
            print("current vs previous INCONCLUSIVE")
        return
    # Ratios cancel the common number of files in each resample.
    generator = random.Random(2331)
    distributions = [[] for _ in observed]
    for _ in range(20000):
        indices = [int(generator.random()*n) for _ in range(n)]
        totals = [fsum(col) for col in zip(*(sums[i] for i in indices))]
        for values, x in zip(distributions, effects(totals)):
            values.append(x)
    for values in distributions:
        values.sort()
    print("CI95", fmt(v[i] for v in distributions for i in (499, 19499)))
    which = 2 if len(observed) > 1 else 0
    leave = []
    for skip in ordered:
        remaining = [v for b in ordered if b != skip for v in blocks[b]]
        leave.append(effects(list(map(average, zip(*remaining))))[which])
    print("delete-one range", fmt((min(leave), max(leave))))
    if vote:
        outcome = "FAIL" if observed[2] < 5 else "INCONCLUSIVE"
        if observed[2] >= 5 and distributions[2][499] > 0 and min(leave) > 0:
            outcome = "PASS"
        print("current vs previous", outcome)
    if len(observed) > 1 and not interval_only:
        sizes = Counter(r.block for r in rows)
        for b in ordered:
            output(b, sizes[b], blocks[b], 1)


def main():
    validate()
    catalog, all_rows = collect()
    dev, train = split(all_rows, True)
    issues, test = split(all_rows, False)
    h, _, _ = fit(train, 9)
    p, slope, mu = fit(train, 10)
    digest = sha256()
    for r in all_rows:
        r.h, r.p = h(r.x), p(r.x)
        prefix = " ".join(map(str, (*r.key, *r.peers, r.y)))
        digest.update(f"{prefix} {r.h:.6f} {r.p:.6f}\n".encode())
    counts = (len(dev), len(train), len(issues), len(test), len(by_file(test)),
              len({r.key[1][:8] for r in test}), len({r.block for r in test}))
    base = [average([average([(getattr(r, attr)-r.y)**2 for r in rs])
                     for rs in by_file(test).values()]) for attr in ("h", "p")]
    display = [f"{sqrt(x):.2f}" for x in base] + [f"{effects(base)[0]:.2f}", f"{slope:.8f}"]
    if counts != (2034, 1115, 3583, 2085, 334, 35, 23) or display != [
            "178.27", "155.77", "23.65", "0.22459852"]:
        raise ValueError((counts, display))
    print("train issues scores, test issues scores files dates blocks", *counts)
    print("beta_P", display[-1])
    print("issues", digest.hexdigest())
    print("sample rows files blocks RMSE_H P [lag] saving_P [saving_lag I diff_pp retained_pct]")
    print("CI95 pairs follow the same percentage order, delete-one uses I or baseline saving_P")
    report("T-4784", test, [((r.y-r.h)**2, (r.y-r.p)**2) for r in test], full=True)

    def compare(name, matched, subset=test, offset=0, free=None, primary=False, full=False, extra=False):
        chosen = [r for r in subset if r.file in matched]
        losses, forecasts = [], []
        for r in chosen:
            source, d, gap = matched[r.file]
            target_shift = offset if r.key[0] == A705 else 0
            y = r.y+target_shift
            current = p(r.x[:-1]+(r.x[-1]+target_shift,))
            if free is None:
                lag = p(r.x[:-1]+(d+(offset if source[0] == A705 else 0),))
            else:
                lag = p(r.x[:-1]+(mu,)) + free*(d-mu)
            forecasts.append(lag)
            losses.append(((y-r.h)**2, (y-current)**2, (y-lag)**2))
        if full:
            n = sum(r.file in matched for r in issues)
            gaps = [matched[r.file][2] for r in chosen]
            print("\n"+name, "issued", n, "missing", n-len(chosen),
                  "unmatched scores", len(test)-len(chosen),
                  "donors", len({matched[r.file][0] for r in chosen}), "gap seconds", min(gaps), max(gaps))
            ages = []
            for key in by_file(chosen):
                old, _, gap = matched[key]
                duration = catalog[old].end-catalog[old].start
                ages.append(int(duration.total_seconds())+gap)
            print("dates times tracks", len({r.key[1][:8] for r in chosen}),
                  len({r.key[:3] for r in chosen}), len({(r.file, r.key[3]) for r in chosen}),
                  "start age seconds", min(ages), max(ages))
            links = "".join(" ".join((*k, *matched[k][0]))+"\n" for k in sorted(matched))
            print("matches", sha256(links.encode()).hexdigest())
        report(name, chosen, losses, full or extra, primary, extra)
        if full:
            diffs = [l-c for _, c, l in losses]
            for tag, value in (("harm", min(diffs)), ("help", max(diffs))):
                k = diffs.index(value)
                r = chosen[k]
                src, d, _ = matched[r.file]
                print(tag, *r.key, *src, "y A D P lag delta_m2",
                      fmt([r.y, r.x[-1], d, r.p, forecasts[k], value]))

    files = by_file(issues)
    same = search(files, catalog)
    remote = search(files, catalog, other=True)
    compare("P_prev", same, primary=True, full=True)
    compare("P_cross", remote, full=True)
    print("\nSecondary comparisons")
    for other, matched in [(False, same), (True, remote)]:
        print("cross" if other else "same")
        for rec in (A384, A705):
            compare(rec, matched, [r for r in test if r.key[0] == rec])
        compare("common", matched, [r for r in test if r.file in same and r.file in remote])
        compare("loud", matched, [r for r in test if r.x[5] >= 20])
        for low, high in ((10, 30), (30, 60), (60, 180)):
            compare(f"{low}-{high}", search(files, catalog, other, low, high))
        compare("end-gap", search(files, catalog, other, end=True))
        compare("no-hum", search(files, catalog, other, clean=True))
        if other:
            compare("raw-clock", search(files, catalog, True, adjust=False))
        compare("bottom-867", matched, offset=-1)
        compare("bottom-900", matched, offset=32)

    groups = by_file(train)
    old = search(groups, catalog)
    xy, xx = [], []
    for key, (_, d, _) in old.items():
        xy.append((d-mu)*average([r.y-p(r.x[:-1]+(mu,)) for r in groups[key]]))
        xx.append((d-mu)**2)
    free = fsum(xy)/fsum(xx)
    print("free slope training rows files beta", sum(len(groups[k]) for k in old), len(old), f"{free:.8f}")
    compare("free-beta", same, free=free)
    print("Extra interval check for cross end-gap")
    compare("end-gap", search(files, catalog, other=True, end=True), extra=True)


if __name__ == "__main__":
    main()
