"""Decompose differences between two equal-budget lists of HydroMoth peak times."""

import argparse
import csv
from fractions import Fraction
import hashlib
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
FIXED = {9: 5, 11: 6, 15: -304}
K, N = 29, 29 * 48000


def rows(path, digest):
    data = path.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"checksum mismatch: {path.name}")
    return csv.DictReader(data.decode().splitlines())


def load():
    manifest = rows(HERE.parent / "id-hydrohold-manifest.csv",
                    "b99c331d14f4d22fcd04aab55e610bb071e1f0248ce08b911101b39fe2079646")
    primary = {r["stamp"] for r in manifest if r["selected"] == "0"}
    minutes = {}
    for r in rows(HERE / "peaks.csv", "adb70d772bbab0f78addf7f97189acdc371427db1cee35786930b3515bae629c"):
        key = int(r["device"]), r["stamp"]
        bands = minutes.setdefault(key, {})
        band = int(r["low_khz"]), int(r["high_khz"])
        a, b = (tuple(map(int, r[side].split())) for side in "AB")
        for p in (a, b):
            if (len(p) != K or p[0] < 480 or p[-1] >= N - 480
                    or min(y - x for x, y in zip(p, p[1:] + (p[0] + N,))) < 9600):
                raise ValueError("invalid peak list")
        if band in bands:
            raise ValueError("duplicate list")
        bands[band] = int(r["local_ms"]), a, b
    if len(minutes) != 27 or len(primary) != 18 or not primary <= {s for _, s in minutes}:
        raise ValueError("unexpected panel")
    return minutes, primary


def nearby(first, second, tolerance):
    # Both lists are separated by 200 ms. At most one partner can qualify.
    return {x: y for x in first for y in second if abs(x - y) <= tolerance}


def classify(source, target, radius):
    a, b = source
    links = nearby(a, b, 144)
    moved_a, moved_b = nearby(a, target[0], radius), nearby(b, target[1], radius)
    retained = timing = missing_a = missing_b = missing_both = 0
    for x, y in links.items():
        if x not in moved_a and y not in moved_b:
            missing_both += 1
        elif x not in moved_a:
            missing_a += 1
        elif y not in moved_b:
            missing_b += 1
        elif abs(moved_a[x] - moved_b[y]) <= 144:
            retained += 1
        else:
            timing += 1
    return retained, timing, missing_a, missing_b, missing_both


def transition(device, bands, lower, clock, ms):
    def pair(upper):
        local, a, b = bands[lower, upper]
        shift = 48 * (local - FIXED[device]) if clock == "local" else 0
        return a, tuple(y - shift for y in b)

    wide, narrow = pair(20), pair(12)
    kept, *lost = classify(wide, narrow, 48 * ms)
    back, *gained = classify(narrow, wide, 48 * ms)
    counts = kept, *lost, *gained
    delta = len(nearby(*wide, 144)) - len(nearby(*narrow, 144))
    if kept != back or sum(net(counts)) != delta:
        raise ValueError("unbalanced links")
    return counts


def net(counts):
    # Each direction reports timing, A only missing, B only missing, both missing.
    return sum(counts[2:5]) - sum(counts[6:9]), counts[1] - counts[5]


def rates(panel):
    devices = {d for d, _ in panel}
    values = {k: net(v) for k, v in panel.items()}
    return tuple(mean(mean(Fraction(x[i], K) for (d, _), x in values.items() if d == device)
                      for device in devices) for i in (0, 1))


def margin(selection, timing):
    return min(selection + timing, selection - timing)


def verdict(primary, safeguards):
    if min(primary) <= 0:
        return "failed"
    return "supported here" if min(safeguards) > 0 else "unresolved"


def run(detail=False):
    minutes, main = load()
    primary, safeguards = [], []
    print("Counts - kept | lost timing A B both | gained timing A B both")
    print("Rates (pp) - net selection, net timing, total, selection minus timing")
    for sample in ("primary", "reused"):
        for date in ("20240512", "20240613"):
            subset = {k: v for k, v in minutes.items() if k[1].startswith(date)
                      and (k[1] in main) == (sample == "primary")}
            for lower in (3, 6):
                print(sample, date, "low", lower, "minutes", len(subset))
                for clock in ("fixed", "local"):
                    for ms in (10, 5, 20):
                        panel = {k: transition(k[0], bands, lower, clock, ms)
                                 for k, bands in subset.items()}
                        totals = [sum(col) for col in zip(*panel.values())]
                        s, t = rates(panel)
                        print(clock, ms, *totals, "|", *(f"{100 * x:+.4f}" for x in (s, t, s + t, s - t)))
                        if detail:
                            for (_, stamp), row in panel.items():
                                print(stamp, *row)
                        if sample != "primary":
                            continue
                        safeguards.append(margin(s, t))
                        if clock == "fixed" and ms == 10:
                            primary.append(margin(s, t))
                            drops = [rates({k: v for k, v in panel.items() if k != omit})
                                     for omit in panel]
                            safeguards.extend(margin(*pair) for pair in drops)
                            differences = [a - b for a, b in drops]
                            print("omit one, selection minus timing (pp)",
                                  f"{100 * min(differences):+.4f}", f"{100 * max(differences):+.4f}")
    print("Net selection majority", verdict(primary, safeguards))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--minutes", action="store_true", help="also print every paired minute")
    run(parser.parse_args().minutes)
