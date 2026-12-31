"""Independently rebuild the date, label and noise joins and check forecast losses."""
import argparse
import csv
import gzip
import math
import runpy
import subprocess
from collections import Counter, defaultdict
from datetime import date, timedelta
from io import StringIO
from pathlib import Path
from statistics import median

SCORE = Path(__file__).with_name("score.py")
SOURCE = "4033bfba6c847cfc287581e8d2bbcbb09cbef33b:experiments/whale-minutes"
DEPLOYMENTS = (
    (("CHB2018-507", "SAV2018-509"), "20181109", "20191025"),
    (("CHB2019-706", "SAV2019-679"), "20191101", "20201128"),
)


def read(kind, name):
    raw = subprocess.check_output(["git", "show", f"{SOURCE}/{kind}/{name}.csv.gz"])
    return list(csv.DictReader(StringIO(gzip.decompress(raw).decode("utf-8"))))


def by_station(name, completed_only):
    active = {r["hour"] for r in read("hours", name) if int(r["recordings"]) > 0}
    days = Counter(hour[:8] for hour in active)
    records = set()
    noise = defaultdict(list)
    for r in read("recordings", name):
        stamp = r["recording"]
        if stamp[:11] not in active:
            continue
        if completed_only:
            h, m, s = (int(stamp[i:i + 2]) for i in (9, 11, 13))
            length = int(r["seconds"] or 0)
            if length <= 0 or h * 3600 + m * 60 + s + length > 86400:
                continue
        if r["noise"]:
            noise[stamp[:8]].append(float(r["noise"]))
            if r["fit"] and float(r["fit"]) >= 70 and float(r["noise"]) <= -40:
                records.add(stamp)
    found = set()
    pulsed = set()
    for r in read("whales", name):
        if r["recording"] not in records or not all(r[k] for k in ("steady", "uneven", "interval")):
            continue
        if not (float(r["steady"]) >= 60 and 0.5 <= float(r["uneven"]) < 10 and 0.35 <= float(r["interval"]) < 1.4):
            continue
        found.add(r["recording"][:8])
        if float(r["pulses"] or 0) > 0:
            pulsed.add(r["recording"][:8])
    return days, found, pulsed, {day: median(levels) for day, levels in noise.items()}


def expected(sites, strict):
    labels = {}
    for (left, right), first, last in DEPLOYMENTS:
        for key in sites[left][0].keys() & sites[right][0].keys():
            day = date(int(key[:4]), int(key[4:6]), int(key[6:]))
            keys = [(day - timedelta(days=k)).strftime("%Y%m%d") for k in (0, 1, 2, 8)]
            if keys[-1] < first or key > last:
                continue
            if min(sites[station][0][k] for station in (left, right) for k in keys) >= (22 if strict else 20):
                for station in (left, right):
                    labels[day, station] = int(key in sites[station][2 if strict else 1])
    return labels


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--completed-only", action="store_true", help="check the UTC day-close replay")
    completed_only = parser.parse_args().completed_only
    sites = {name: by_station(name, completed_only) for stations, _, _ in DEPLOYMENTS for name in stations}
    neighbors = {site: neighbor for (left, right), _, _ in DEPLOYMENTS
                 for site, neighbor in ((left, right), (right, left))}
    panels, predictions, results, verdict = runpy.run_path(str(SCORE))["run"](completed_only)
    assert sites["CHB2018-507"][3]["20190515"] == (-65.8 if completed_only else -72.15)
    for strict, (panel, predicted, summary) in enumerate(zip(panels, predictions, results)):
        labels = expected(sites, strict)
        assert len(panel) == len(labels)
        assert {(d, s): y for d, s, y, _ in panel} == labels
        label_index = 2 if strict else 1
        for day, station, _, features in panel:
            neighbor = neighbors[station]
            prev, lag2, lag8 = [(day - timedelta(days=k)).strftime("%Y%m%d") for k in (1, 2, 8)]
            assert features[4:6] == [key in sites[station][label_index] for key in (prev, lag2)]
            assert features[-2:] == [key in sites[neighbor][label_index] for key in (prev, lag8)]
            for start, site in ((6, station), (9, neighbor)):
                noise = sites[site][3].get(prev)
                scaled = 0 if noise is None else (max(-110, min(noise, -40)) + 70) / 20
                assert features[start:start + 3] == [sites[site][0][prev] / 24, scaled, noise is None]
        epoch = date(1970, 1, 1)
        dates = {day for day, _ in labels}
        wanted = {
            (d, s): y for (d, s), y in labels.items()
            if sum((v - epoch).days <= ((d - epoch).days // 28) * 28 - 8 for v in dates) >= 56
        }
        assert len(predicted) == len(wanted) == summary["n"]
        assert {(d, s): y for _, d, s, y, _ in predicted} == wanted
        losses = [math.fsum((y - p[i]) ** 2 for _, _, _, y, p in predicted) / len(predicted)
                  for i in range(3)] if predicted else []
        assert all(abs(a - b) < 1e-13 for a, b in zip(losses, summary["loss"]))
        assert len({(d - epoch).days // 28 for d, _ in wanted}) == summary["blocks"]
        for site, totals in summary["counts"].items():
            assert totals == [sum(s.startswith(site) and y == k for (_, s), y in wanted.items()) for k in (0, 1)]
        print(f"{'strict' if strict else 'primary'}: {len(labels)} eligible, {len(wanted)} scored, Brier "
              + ", ".join(f"{value:.8f}" for value in losses))
    print(f"CHECK PASS {verdict}")


if __name__ == "__main__":
    main()
