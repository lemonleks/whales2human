"""One-way May to March application, with a common stereo eligibility mask."""

import csv
import hashlib
import sys
from collections import Counter
from pathlib import Path

import forecast as f
import numpy as np
import soundfile as sf
from audio_ipi import sequence_map


def read(path):
    with path.open(encoding="utf-8-sig") as h:
        return list(csv.DictReader(h))


def stereo(root):
    for line in (f.ROOT / "stereo-caller-label.sha256").read_text().splitlines():
        digest, name = line.split()
        p = root / name
        if hashlib.sha256(p.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        if p.suffix == ".csv":
            table = read(p)
    clips = {ln: c for c, ln in sequence_map(root / "S07", table) if ln}
    bad = {int(x["line"]) for x in read(f.ROOT / "s19a-rows/rows.csv")}
    for ledger in ["shared-clicks", "coda-pairs"]:
        for x in read(f.ROOT.parent / "tools" / f"{ledger}.csv"):
            if x["table"] == "S19A":
                bad.update([int(x["line"]), int(x["other_line"])])
    calls = {}
    for line, c in clips.items():
        x = table[line - 2]
        assert x["Tag"] == "sw061b"
        if not x["Whale"] or not x["Bout"] or x["Focal"] not in ("0.0", "1.0"):
            bad.add(line)
        times = np.cumsum(
            [0.0] + [float(x["ICI" + str(i)]) for i in range(1, int(x["nClicks"]))]
        )
        calls[line] = (
            float(x["TsTo"]) + times,
            float(x["Focal"] or -1),
            x["Bout"],
            times + 0.5,
            c,
        )
    order = sorted(calls, key=lambda j: calls[j][0][0])
    out = [[], []]
    counts = Counter()
    for i, j in enumerate(order[:-1]):
        k = order[i + 1]
        t, r, b, offset, c = calls[j]
        u, s, b2, _, _ = calls[k]
        if j in bad or k in bad or b != b2:
            counts["assignment/bout"] += 1
        elif len(t) < 4 or u[0] - t[0] > 5 or u[0] - t[-1] < 0.15:
            counts["timing/count"] += 1
        else:
            raw, sr = sf.read(root / "S07" / f"{c}.wav")
            assert sr == 120000 and raw.shape[1] == 2
            sounds = [f.acoustic(channel, sr, offset) for channel in raw.T]
            if None in sounds:
                counts["audio"] += 1
                continue
            ev = [
                calls[p][:2] for p in order[:i] if p not in bad and calls[p][2] == b
            ] + [(t, r), (u, s)]
            for result, sound in zip(out, sounds):
                result.append(f.example(b, "march", ev, len(ev) - 2, sound))
            counts["kept"] += 1
    print(counts)
    return out


if __name__ == "__main__":
    root = Path(sys.argv[1])
    may = f.extract(root)
    for ch, rows in enumerate(stereo(root)):
        for target in ("switch", "delay", "rhythm"):
            ix = [
                np.array(
                    [
                        i
                        for i, x in enumerate(group)
                        if target == "switch" or x["switch"]
                    ]
                )
                for group in (may, rows)
            ]
            for arm in ("constant", "base", "four", "full"):
                loss, pred = f.score(may + rows, target, ix[0], ix[1] + len(may), arm)
                print(
                    ch,
                    target,
                    arm,
                    len(loss),
                    round(loss.mean(), 6),
                    sum(p == rows[i][target] for p, i in zip(pred, ix[1]))
                    if target != "delay"
                    else "-",
                )
