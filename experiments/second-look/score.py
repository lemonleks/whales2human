"""Recount the three nested detectors. No waveform or scipy required."""
from collections import Counter, defaultdict
import csv
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ARMS = ("pulse", "sham", "split", "stagger")
FIELDS = "files marks refits extras sites".split()
LABELS = [a + suffix for a in ARMS for suffix in ("", "_time" if a in ARMS[:2] else "_dir")]
COLUMNS = FIELDS + [s + "_" + k for s in LABELS for k in ("old", "retry", "guard")]


def read(path):
    with path.open(encoding="ascii") as f:
        return list(csv.DictReader(f))


def counts(folder):
    by_day = defaultdict(Counter)
    files = read(folder / "files.csv")
    views = {f["view"]: f for f in files}
    devices = {}
    refs = read(HERE.parent / "both-edges/v-audio.csv")
    assert len(files) == len(views) == 181 and list(views) == [r["view"] for r in refs]
    dates = {r["view"]: r["date"] for r in read(HERE.parent / "both-edges/views.csv")}
    for f, r in zip(files, refs):
        day, unit = f["date"], f["view"][1:4]
        assert devices.setdefault(day, unit) == unit and day == dates[f["view"]]
        assert f["marks"] == r["marks"] and 0 <= int(f["extras"]) <= int(f["refits"])
        by_day[day]["files"] += 1
        by_day[day].update({k: int(f[k]) for k in FIELDS[1:]})
    last, seen = {}, Counter()
    for r in read(folder / "trials.csv"):
        key, t = r["view"], int(r["t"])
        assert 8*16000 <= t < 172*16000 and t-last.get(key, 0) >= 48000
        last[key] = t
        seen[key] += 1
        row = by_day[dates[key]]
        for i, arm in enumerate(ARMS):
            a, b = r[arm]
            assert a in "0123" and b in "0123"
            assert b == "0" or a == "1" or a == b or (a == "3" and b == "2")
            # Primary outcome uses direction for pulse and sham only.
            for name, digit in zip(LABELS[2*i:2*i+2], (b, a) if i < 2 else (a, b)):
                row[name+"_old"] += digit == "1"
                row[name+"_retry"] += digit != "0"
                row[name+"_guard"] += digit in "13"
    assert all(seen[k] == int(r["sites"]) for k, r in views.items())
    assert len(by_day) == 49
    return [(d, devices[d], by_day[d]) for d in sorted(by_day)]


def effects(row):
    gain = [row[a+"_guard"]-row[a+"_old"] for a in ARMS]
    return [row["sites"], gain[0]-gain[1], gain[2], gain[3]]


def rates(arr):
    arr = arr[arr[:, 0] > 0]
    return 100*arr[:, 1:]/arr[:, :1]


def report(panel):
    for device in ("509", "679", "all"):
        block = [r for d, unit, r in panel if unit == device or device == "all"]
        total = sum(block, Counter())
        n, net, split, stagger = effects(total)
        print(device, "dates", len(block), "files marks refits extras sites", *(total[k] for k in FIELDS))
        print("old / with retry / with guard")
        for label in LABELS:
            print(label, *(total[label+"_"+k] for k in ("old", "retry", "guard")))
        print("net and two added errors", net, split, stagger, "per", n)
    arr = np.array([effects(r) for d, u, r in panel])
    draws = np.random.default_rng(5229).integers(len(arr), size=(20000, len(arr)))
    ci = np.percentile(rates(arr[draws].sum(axis=1)), [2.5, 97.5], axis=0)
    leave = rates(arr.sum(axis=0)-arr)
    print("95% pp", ci.round(4))
    print("deletions pp", leave.min(axis=0).round(4), leave.max(axis=0).round(4))
    ndays = (arr[:, 0] > 0).sum()
    if ndays < 20 or arr[:, 0].sum() < 500:
        return "insufficient"
    for j, arm in enumerate(ARMS[2:], 2):
        if arr[:, j].sum() == 0:
            print(arm, "upper day risk if independent", round(1-.05**(1/ndays), 5))
    instruments = [sum(effects(r)[1] for _, u, r in panel if u == k) for k in ("509", "679")]
    ok = (min(instruments) > 0 and ci[0, 0] > 0 and leave[:, 0].min() > 0
          and ci[1, 1:].max() <= .5 and leave[:, 1:].max() <= .5)
    return "held" if ok else "failed"


def development(folder):
    rows = read(folder / "blake.csv")
    assert len(rows) == 121 and len({(r["view"], r["center"]) for r in rows}) == 121
    for panel in "FR":
        for hit in "10":
            group = [r for r in rows if r["view"][0] == panel and r["hit"] == hit]
            print(panel, "hit", hit, "n retry guard strict peak-retry peak-guard peak-strict", len(group),
                  *[sum(int(r[k]) for r in group)
                   for k in ("all", "guarded", "strict", "peak_all", "peak_guarded", "peak_strict")])
            for stage in sorted({r["stage"] for r in group}):
                sub = [r for r in group if r["stage"] == stage]
                print(stage, sum(int(r["guarded"]) for r in sub), "/", len(sub))


if __name__ == "__main__":
    assert __debug__
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] != "--days" else HERE
    panel = counts(folder)
    if "--days" in sys.argv:
        w = csv.writer(sys.stdout, lineterminator="\n")
        w.writerow(["date", "unit", *COLUMNS])
        for d, unit, r in panel:
            w.writerow([d, unit, *(r[k] for k in COLUMNS)])
    else:
        print(report(panel))
        development(folder)
        extra = read(folder / "near.csv")
        assert len(extra) == sum(r["extras"] for _, _, r in panel)
        for radius in (320, 2400):
            print("within", radius, "samples of old / similar old / other extra",
                  *[sum(bool(r[k]) and int(r[k]) <= radius for r in extra)
                    for k in ("old", "same", "other")])
