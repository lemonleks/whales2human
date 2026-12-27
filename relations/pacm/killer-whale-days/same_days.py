"""Killer whales in NOAA's Passive Acoustic Cetacean Map: on how many of their days does the same recorder have pilot whales too? python3 same_days.py > same-days.txt

Reads the twenty tables that the public map loads (160 MB, half a minute). Prints counts only, because copies of the days are given out on request"""

import collections
import csv
import datetime
import io
import itertools
import json
import urllib.request

SITE = "https://passiveacoustics.fisheries.noaa.gov/pacm/data"
THEMES = "narw blue humpback fin sei minke gray brwh beaked sperm kogia kiwh hapo nbhf dolphin risso bodo pwdo pilot unid".split()
PILOT = ("PIWH", "SFPW")  # pilot whales, and short-finned pilot whales


def tables():
    """code of the whale -> recorder -> day -> y, m, n or na. Two analyses of one recorder: the one that heard them"""
    out, order = collections.defaultdict(lambda: collections.defaultdict(dict)), "y m n na".split()
    for theme in THEMES:
        with urllib.request.urlopen(f"{SITE}/{theme}/detections.csv", timeout=120) as f:
            for r in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8")):
                days = out[r["species"]][r["deployment_id"]]
                days[r["date"]] = min(days.get(r["date"], "na"), r["presence"], key=order.index)
    return out


def recorded(recorder):
    """The days between the monitoring dates of a recorder"""
    a, b = (datetime.date.fromisoformat(recorder[k][:10]) for k in ("monitoring_start_datetime", "monitoring_end_datetime"))
    return {(a + datetime.timedelta(n)).isoformat() for n in range((b - a).days + 1)}


if __name__ == "__main__":
    whales = tables()
    with urllib.request.urlopen(f"{SITE}/kiwh/deployments.json", timeout=120) as f:
        recorders = {r["deployment_id"]: r for r in json.load(f)}
    say = collections.Counter()
    lines = []
    for k, days in sorted(whales["KIWH"].items()):
        killer = {d for d, x in days.items() if x == "y"}
        if not killer:
            continue
        pilot = {d: {whales[c].get(k, {}).get(d, "not listed") for c in PILOT} for d in days}
        for d in killer:
            say[next(x for x in ("y", "m", "n", "na", "not listed") if x in pilot[d])] += 1
        heard = {d for d, x in pilot.items() if "y" in x}
        lines.append((len(killer), k, f"killer whales on {len(killer)} of {len(recorded(recorders[k]) & set(days))} days recorded, pilot whales on {len(heard)}, both on {len(killer & heard)}, killer whales alone {len(killer - heard)}, pilot whales alone {len(heard - killer)}"))
    print(f"{sum(say.values())} days with killer whales at {len(lines)} of {len(whales['KIWH'])} recorders (one recorder, one day). What the same recorder has for pilot whales ({' or '.join(PILOT)}) on them:", dict(say))
    for _, k, text in sorted(lines, reverse=True):
        print(f"  {k}: {text}")
    print("\nPairs of codes that are heard together at the same recorder on at least 90% of the days of the first, with at least 20 such days:")
    heard = {c: {(k, d) for k, days in w.items() for d, x in days.items() if x == "y"} for c, w in whales.items()}
    for a, b in itertools.permutations(sorted(heard), 2):
        # Only recorders where both were looked for and heard at least once
        k = {k for k, _ in heard[a]} & {k for k, _ in heard[b]}
        first = {x for x in heard[a] if x[0] in k}
        if len(first) >= 20 and len(first & heard[b]) >= 0.9 * len(first):
            print(f"  {a} with {b}: {len(first & heard[b])} of {len(first)} days at {len(k)} recorders")
