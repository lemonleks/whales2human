"""Independently reconstruct support and paired Brier gains."""
from collections import Counter, defaultdict
import csv
from datetime import date
from hashlib import sha256
from itertools import combinations
from math import comb, fsum, isclose
from pathlib import Path
import runpy
from statistics import mean
import sys


def groups(path):
    digest = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("S02 v2 digest mismatch")
    parent = {}
    sheet = defaultdict(set)
    uncertain = set()
    candidates = []

    def root(key):
        while parent[key] != key:
            key = parent[key]
        return key

    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line in csv.DictReader(stream):
            fields = {key: value.strip() for key, value in line.items()}
            rep = fields["grpvar"]
            try:
                stamp = date.fromisoformat(fields["date"])
                if stamp.isoformat() != fields["date"] or stamp.year != int(fields["year"]):
                    raise ValueError("date/year conflict")
            except ValueError:
                uncertain.add(rep)
                continue
            parent.setdefault(stamp, stamp)
            if rep not in {"", "#N/A"}:
                sheet[rep].add(stamp)
            candidates.append((stamp, fields))
    for matched in sheet.values():
        first, *others = sorted(matched)
        for other in others:
            parent[root(other)] = root(first)
    compromised = {root(stamp) for rep in uncertain for stamp in sheet.get(rep, ())}
    years = defaultdict(set)
    for stamp in parent:
        years[root(stamp)].add(stamp.year)

    def missing(s):
        return s in {"", "#N/A"}

    cells = defaultdict(list)
    keys = set()
    for stamp, f in candidates:
        if root(stamp) in compromised:
            continue
        site, family, kind, rep, mark = (f[k] for k in
                                         ("loc", "clan_name", "coda_type", "grpvar", "coda_number"))
        if any(map(missing, (site, kind, rep, mark))) or family not in "FP PALI PO REG RI SH SI".split():
            continue
        try:
            clicks = int(f["nclicks"])
        except ValueError:
            continue
        key = stamp, rep, mark
        if 3 <= clicks <= 10 and key not in keys:
            keys.add(key)
            cells[stamp, site, family, clicks].append(kind)
    ranges = {stamp: (min(years[root(stamp)]), max(years[root(stamp)])) for stamp in parent}
    return cells, ranges


def histograms(by_date, dates):
    h, profiles = [], []
    for stamp in dates:
        samples = by_date[stamp]
        hist = Counter()
        rates = []
        for types in samples:
            frequencies = Counter(types)
            n = len(types)
            rates.append(sum(comb(k, 2) for k in frequencies.values()) / comb(n, 2))
            for kind, count in frequencies.items():
                hist[kind] += count / n / len(samples)
        profiles.append(hist)
        h.append(mean(rates))

    def dot(first, second):
        return fsum(a * second[k] for k, a in first.items())

    cross = mean(dot(p, q) for p, q in combinations(profiles, 2))
    common = sum(dot(p, q) for p in profiles for q in profiles) / len(dates) ** 2
    return common, mean(h) - cross


def measure(cells, ranges, floor, coarse=False):
    panels = defaultdict(list)
    for (day, region, label, k), types in cells.items():
        if len(types) >= floor and (not coarse or not "1992-06" <= day.isoformat()[:7] <= "1993-04"):
            panels[k].append((day, region, label, types))
    support = []
    by_day = defaultdict(list)
    n_calls, n_pairs = 0, 0
    for k, batch in panels.items():
        for day, region, label, observed in batch:
            clan, place = defaultdict(list), defaultdict(list)
            for prior, site, group, vector in batch:
                if ranges[prior][1] < ranges[day][0]:
                    if site == region and group != label:
                        place[prior].append(vector)
                    if group == label and site != region:
                        clan[prior].append(vector)
            m = min(len(clan), len(place), 30)
            dates_c, dates_a = (sorted(pool)[-m:] for pool in (clan, place))
            if m < 4 or min(len({d.year for d in selected}) for selected in (dates_c, dates_a)) < 2:
                continue
            p, surplus_c = histograms(clan, dates_c)
            _, surplus_a = histograms(place, dates_a)
            fit_c, fit_a = (min(1, max(0, p + surplus)) for surplus in (surplus_c, surplus_a))
            counts = Counter(observed)
            pairs = comb(len(observed), 2)
            wins = sum(comb(n, 2) for n in counts.values())

            def loss(q):
                return (wins * (1 - q) ** 2 + (pairs - wins) * q ** 2) / pairs

            by_day[day].append((loss(p), loss(fit_c), loss(fit_a)))
            support.append((day, region, label, k))
            n_calls += len(observed)
            n_pairs += pairs
    if by_day:
        losses = tuple(mean(mean(row[i] for row in rows) for rows in by_day.values())
                       for i in range(3))
    else:
        losses = ()
    return set(support), (len(support), len(by_day), n_calls, n_pairs), losses


def check(path):
    module = runpy.run_path(str(Path(__file__).with_name("score.py")))
    raw, spans = groups(path)
    primary, cutoffs, links, _ = module["read"](path)
    assert {k: Counter(v) for k, v in raw.items()} == dict(primary)
    assert all(cutoffs[day] == ends for day, ends in spans.items())
    analyses = [("primary", 8, False), ("coarse_window_omitted", 8, True)]
    for name, floor, coarse in analyses:
        hits, counts, losses = measure(raw, spans, floor, coarse)
        scores, _ = module["cases"](primary, cutoffs, floor, coarse)
        result = module["analyze"](scores, links)
        assert hits == {s[:4] for s in scores}
        assert counts == tuple(result.get(key, 0) for key in ("cells", "dates", "codas", "pairs"))
        assert all(isclose(a, b, abs_tol=1e-12, rel_tol=0)
                   for a, b in zip(losses, result.get("losses", ()), strict=True))
        if losses:
            base, clan, local = losses
            print(f"{name}: {counts[0]} cells, {counts[1]} dates; "
                  f"Brier {base:.6f} / {clan:.6f} / {local:.6f}; "
                  f"gains {base-clan:+.6f}, {local-clan:+.6f}")
        else:
            print(f"{name}: 0 scored cells")
        if name == "primary" and result["verdict"] == "INSUFFICIENT_COVERAGE":
            analyses.append(("five_call_fallback", 5, False))
    print("Independent support and Brier gains agree.")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
