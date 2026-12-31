"""Audit the stricter candidate, retaining the original comparison beside it."""
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import HERE, read, rates, ARMS

CONDITIONS = (*ARMS, "common")


def check_days(folder):
    skip = {r["date"] for r in read(HERE / "files.csv")}
    keys = {}
    for r in read(HERE.parent / "neither-day/views.csv"):
        if r["view"][0] in "EF" and r["date"] not in skip:
            keys.setdefault(r["date"], (r["view"], r["device"]))
    rows = read(folder / "dates.csv")
    assert len(keys) == len(rows) == 79
    assert list(keys.items()) == [(r["date"], (r["view"], r["device"])) for r in rows]
    trials = defaultdict(list)
    for r in read(folder / "veto.csv"):
        trials[r["view"]].append(r)
    assert set(trials) <= {r["view"] for r in rows}
    days = []
    for r in rows:
        group = trials[r["view"]]
        assert len(group) == int(r["sites"]) and int(r["strict"]) <= int(r["guarded"])
        prev = 0
        counts = Counter()
        for t in group:
            p = int(t["t"])
            assert 8*16000 <= p < 172*16000 and p-prev >= 48000
            prev = p
            for i, arm in enumerate(CONDITIONS):
                a, b = t[arm]
                assert a in "0123" and b in "0123" and (b == "0" or a == b or a == "1" or a+b == "32")
                counts[arm, "primary", b if i < 2 else a] += 1
                counts[arm, "other", a if i < 2 else b] += 1
        days.append((r, counts))
    return days


def effect(day):
    r, c = day
    a, b, *errors = [c[k, "primary", "3"] for k in CONDITIONS]
    return [int(r["sites"]), a-b, *errors]


def report(days):
    good = True
    for unit in ("384", "705", "all"):
        part = [d for d in days if d[0]["device"] == unit or unit == "all"]
        c = sum((d[1] for d in part), Counter())
        sizes = [sum(int(r[k]) for r, _ in part) for k in ("marks", "guarded", "strict", "sites")]
        a = np.array([effect(d) for d in part])
        print(unit, "dates marks guarded strict sites", len(part), *sizes)
        print("old / with guard / with strict")
        for i, arm in enumerate(CONDITIONS):
            for kind in ("primary", "other"):
                n, g, s = [c[arm, kind, k] for k in "123"]
                label = "dir" if (kind == "primary") == (i < 2) else "time"
                print(arm, label, n, n+g+s, n+s)
        good &= sizes[2] < sizes[1] and a[:, 1].sum() > 0
        print("net and errors", *a.sum(axis=0)[1:])
    idx = np.random.default_rng(5229).integers(len(a), size=(20000, len(a)))
    ci = np.percentile(rates(a[idx].sum(axis=1)), [2.5, 97.5], axis=0)
    leave = rates(a.sum(axis=0)-a)
    print("95% pp", ci.round(4))
    print("deletions pp", leave.min(axis=0).round(4), leave.max(axis=0).round(4))
    n = (a[:, 0] > 0).sum()
    if n < 20 or a[:, 0].sum() < 500:
        return "insufficient"
    for i, arm in enumerate(CONDITIONS[2:], 2):
        if a[:, i].sum() == 0:
            print(arm, "upper day risk if independent", round(1-.05**(1/n), 5))
    ok = (good and ci[0, 0] > 0 and leave[:, 0].min() > 0 and
          ci[1, 1:].max() <= .5 and leave[:, 1:].max() <= .5)
    return "held" if ok else "failed"


if __name__ == "__main__":
    assert __debug__
    days = check_days(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE)
    print(report(days))
