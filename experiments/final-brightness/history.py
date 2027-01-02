"""Post-score March sanity check. Independently reconstruct last completed rhythms."""

import sys
from collections import Counter
from pathlib import Path

import forecast as f
import march
import numpy as np
import soundfile as sf


def bin_for(row):
    n = int(row["nClicks"])
    if n != 5:
        return {4: 1, 6: 5, 7: 6}.get(n, 0 if n < 4 else 7)
    g = [float(row[f"ICI{i}"]) for i in range(1, 5)]
    if max(g) <= 1.4 * min(g):
        return 2
    return 3 if min(g[:2]) > 1.4 * max(g[2:]) else 4


def recount(root):
    raw = march.read(
        next((root / "S19A").glob("dswp-2014-2016-retagged-maor-2025.csv"))
    )[:218]
    recs = list(dict.fromkeys(r["REC"] for r in raw))
    ordered = sorted(
        range(2, 220),
        key=lambda i: (recs.index(raw[i - 2]["REC"]), int(raw[i - 2]["Whale"]), i),
    )
    clips = dict(zip(ordered, [i for i in range(1204, 1423) if i != 1390], strict=True))
    bad = {int(x["line"]) for x in march.read(f.ROOT / "s19a-rows/rows.csv")}
    for name in ["shared-clicks", "coda-pairs"]:
        for x in march.read(f.ROOT.parent / "tools" / f"{name}.csv"):
            if x["table"] == "S19A":
                bad.update([int(x["line"]), int(x["other_line"])])
    events = []
    for i, x in enumerate(raw, 2):
        start = float(x["TsTo"])
        if x["Focal"] not in ("1.0", "0.0") or not x["Whale"] or not x["Bout"]:
            bad.add(i)
        events.append((start, start + float(x["Duration"]), x["Bout"], x["Focal"], i))
    events.sort()
    for j, (start, end, b, r, i) in enumerate(events[:-1]):
        t, _, group, s, k = events[j + 1]
        if b != group or r == s or {i, k} & bad or not end + 0.15 <= t <= start + 5:
            continue
        x = raw[i - 2]
        n = int(x["nClicks"])
        if n < 4:
            continue
        audio, sr = sf.read(root / "S07" / f"{clips[i]}.wav")
        marks = 0.5 + np.cumsum([0.0] + [float(x[f"ICI{h}"]) for h in range(1, n)])
        if any(f.acoustic(y, sr, marks) is None for y in audio.T):
            continue

        def latest(role, idx=j, at=start, bout=b):
            previous = [
                (e, p)
                for _, e, g, v, p in events[:idx]
                if e <= at and g == bout and v == role and p not in bad
            ]
            return bin_for(raw[max(previous)[1] - 2]) if previous else -1

        yield int(float(r)), latest(s), latest(r), bin_for(raw[k - 2])


def run(root):
    train = [x for x in f.extract(root) if x["switch"]]
    channels = march.stereo(root)
    check = np.array(list(recount(root)))
    r, last, own, y = check.T
    assert len(y) == 45
    mode = np.bincount([x["rhythm"] for x in train]).argmax()
    for channel, group in enumerate(channels):
        test = [x for x in group if x["switch"]]
        for x, (role, previous, sender, target) in zip(test, check, strict=True):
            assert (x["r"], x["rhythm"]) == (role, target)
            assert x["base"][24:32] == f.one(previous) and x["base"][14:22] == f.one(
                sender
            )
        tr = np.arange(len(train))
        te = len(train) + np.arange(len(test))
        pred = {
            a: f.score(train + test, "rhythm", tr, te, a)[1]
            for a in ("constant", "four", "full")
        }
        pred["last"] = np.where(last < 0, mode, last)
        top = Counter(x["file"] for x in test).most_common(1)[0][0]
        for label, mask in [
            ("all", r >= 0),
            ("to wearer", r == 0),
            ("to others", r == 1),
            ("both past", (last >= 0) & (own >= 0)),
            ("omit largest", np.array([x["file"] != top for x in test])),
        ]:
            print(
                channel,
                label,
                sum(mask),
                sum((last < 0) & mask),
                *[sum(p[mask] == y[mask]) for p in pred.values()],
            )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
