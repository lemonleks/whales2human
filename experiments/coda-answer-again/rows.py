"""The callers of the repeat: python3 rows.py FIRST.csv CALLS.csv WHALES.csv SCORED.csv.gz SECONDS.csv OUT.csv [with]

FIRST    rows.csv of T-3198, every row like a coda that it knows, asked or not
CALLS    every row that T-3213 finds without asking for a rhythm (company.csv for 2019 and 2020, company-open.csv for 2018), with a comma
WHALES   blake-whales.csv of T-3099, the hunting whales that its hear.py followed
SCORED   callers.csv.gz of T-3099, the rows at which it looked at listeners
SECONDS  recorder,recording,seconds of the recordings that are not in the tables of T-2986
with     both lists together, T-3198's rows asked again

The form is that of T-3198, so that its answer.py reads it. No listener is looked at."""

import bisect
import collections
import csv
import datetime
import gzip
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
MINUTES = HERE.parent / "whale-minutes"
PACE, APART, HOURS, SAME = (
    (0.06, 0.35),
    32.0,
    2.0,
    8.0,
)  # s, mean gap; s between a new row and one asked in T-3198; to the nearest recording with a sperm whale; degrees
TWIN = ("BLE2018-384", "20191028T143956Z")  # from then on BLE2019-705 lay 90 m away


def table(path):
    with (gzip.open if str(path).endswith(".gz") else open)(path, "rt") as f:
        return list(csv.DictReader(f))


def unit(bearing, height):
    b, h = np.radians(float(bearing)), np.radians(float(height))
    return np.array([np.cos(b) * np.cos(h), np.sin(b) * np.cos(h), np.sin(h)])


def over(q, a, z, bearing):
    """Is this row of a list the same call, or its echo from the surface? Both lie at one time in one direction along the horizon. The heights differ, for an echo by nature"""
    return float(q["first"]) < z and float(q["last"]) > a and abs((float(q["bearing"]) - float(bearing) + 180) % 360 - 180) < SAME


def main(first, found, heard, scored, lengths, out, both=False):
    old, by = table(first), collections.defaultdict(list)
    for r in old:
        by[r["recorder"], r["recording"]].append(r)
    names = ("BLE2018-384", "BLE2019-705")
    seconds = {(n, r["recording"]): r["seconds"] for n in names for r in table(MINUTES / f"recordings/{n}.csv.gz")}
    for r in table(lengths):
        seconds.setdefault((r["recorder"], r["recording"]), r["seconds"])
    when = lambda s: datetime.datetime.strptime(s, "%Y%m%dT%H%M%SZ").timestamp()
    whales = {n: {w["recording"] for w in table(MINUTES / f"whales/{n}.csv.gz") if w["pulses"] and int(w["clicks"]) >= 60} for n in names}
    for r in table(heard):
        whales[r["recorder"]].add(r["recording"])
    whales = {n: sorted(map(when, v)) for n, v in whales.items()}
    others = {(r["recorder"], r["day"]) for r in table(MINUTES / "days.csv") if r["kind"] == "other"}
    seen = collections.defaultdict(list)  # T-3099. Its bearings are 90 degrees less than those of the tables
    for r in table(scored):
        t = r["times"].split()
        seen[r["recorder"], r["recording"]].append((float(t[0]), float(t[-1]), unit(float(r["bearing"]) + 90, r["height"])))

    rows, gone = [], set()
    calls = sorted(
        (r for name in found.split(",") for r in table(name)), key=lambda r: (r["recorder"], r["recording"], float(r["times"].split()[0]), -int(r["clicks"]))
    )
    for r in calls:
        t = np.array(r["times"].split(), float)
        k, a, z, d, pace = (r["recorder"], r["recording"]), t[0], t[-1], unit(r["bearing"], r["height"]), np.diff(t).mean()
        if r["clear"] != "1" or not PACE[0] <= pace <= PACE[1]:
            continue
        if any(over(q, a, z, r["bearing"]) for q in rows if (q["recorder"], q["recording"]) == k):  # one call, found twice
            continue
        same = [q for q in by[k] if over(q, a, z, r["bearing"])]
        if any(not q["out"] for q in same):  # T-3198 asks it
            continue
        gone |= {id(q) for q in same}  # T-3198 had it without clear pulses, or for another reason not asked
        gap = min((max(float(q["first"]) - z, a - float(q["last"])) for q in by[k] if not q["out"]), default=np.inf)
        some, w = whales[k[0]], when(k[1])
        i = bisect.bisect_left(some, w)
        hours = min(abs(w - v) for v in some[max(0, i - 1) : i + 1]) / 3600
        why = (
            "second recorder"
            if k[0] == TWIN[0] and k[1] >= TWIN[1]
            else "day of other animals"
            if (k[0], k[1][:8]) in others
            else "no whale within 2 h"
            if hours > HOURS
            else "near a row of T-3198"
            if gap <= APART and not both
            else ""
        )
        looked = "+".join(
            sorted(
                {
                    *(s for q in same for s in q["seen"].split("+") if s),
                    *(["T-3099"] if any(x < z and y > a and d @ e > np.cos(np.radians(SAME)) for x, y, e in seen[k]) else []),
                }
            )
        )
        about = (*k, seconds.get(k, ""), f"{a:.3f}", f"{z:.3f}", len(t), r["bearing"], r["height"], "own pulses", "T-3213", "", looked, why)
        rows.append(dict(zip(old[0], about, strict=True)))
    kept = [r | ({} if both or r["out"] else {"out": "asked in T-3198"}) for r in old if id(r) not in gone]
    every = sorted(kept + rows, key=lambda r: (r["recorder"], r["recording"], float(r["first"])))
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, list(old[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(every)
    asked = [r for r in rows if not r["out"]]
    print(
        f"{len(rows)} new calls with the pulses of a sperm whale and a mean gap of {1000 * PACE[0]:.0f} to {1000 * PACE[1]:.0f} ms, {len(gone)} of them known to T-3198 but not asked there"
    )
    print("not asked here:", dict(collections.Counter(r["out"] for r in rows if r["out"])))
    print(
        f"asked: {len(asked)} in {len({(r['recorder'], r['recording']) for r in asked})} recordings on {len({r['recording'][:8] for r in asked})} days",
        dict(collections.Counter(r["recorder"] for r in asked)),
        "| looked at before:",
        dict(collections.Counter(r["seen"] or "nobody" for r in asked)),
    )
    print(f"{len(every)} rows in the list, {sum(not r['out'] for r in every)} asked")
    return sorted({(r["recorder"], r["recording"]) for r in every if not r["out"] and not r["seconds"]})


if __name__ == "__main__":
    if len(sys.argv) not in (7, 8):
        sys.exit(__doc__)
    lost = main(*sys.argv[1:7], len(sys.argv) == 8)
    if lost:
        print(len(lost), "recordings without a length:", lost[:3])
