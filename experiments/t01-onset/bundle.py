"""T01 coverage check. One stereo recorder, two motion files. No outcome scoring."""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter
import csv
from decimal import Decimal as D
import hashlib
from itertools import combinations
import json
from math import floor
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat, whosmat
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, sosfiltfilt
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import both  # noqa: E402
import recovery  # noqa: E402
import score  # noqa: E402

CLOCK = D("3833.84")
RATE = 120000
INVENTORY = "b5c303dbc9da2f1df1dab45c38594b1d78d19c08a35a6f6bf221c6e95dff401e"
BLOCK = "f5b5f3115fc07a30258fc2db369a1ea259a2339a428027b56fe818906e241348"


def inventory(root):
    for version in (1, 2):
        data = json.loads((root / "S06" / f"v{version}.json").read_bytes())
        pins = {r["filename"]: r["content_details"]["sha256_hash"] for r in data}
        canonical = "".join(f"{n}\t{h}\n" for n, h in sorted(pins.items()))
        if (
            len(pins) != len(data)
            or hashlib.sha256(canonical.encode()).hexdigest() != INVENTORY
        ):
            raise ValueError(f"S06 v{version}")
        wav = [name for name in pins if name.endswith(".wav")]
        print(
            "S06 version files bytes WAV dates",
            version,
            len(data),
            sum(r["size"] for r in data),
            len(wav),
            sorted({f.split("__")[1][:8] for f in wav}),
        )
    tags = []
    rates = Counter()
    for name in sorted(pins):
        if not name.endswith(".mat"):
            continue
        rel = "S06/" + name
        if score.PINS[rel] != pins[name]:
            raise ValueError(rel)
        f = score.checked(root / rel, pins[name])
        metadata = {k: shape for k, shape, _ in whosmat(f)}
        if set(metadata) != {"A", "M", "Aw", "Mw", "p", "pitch", "roll", "head", "fs"}:
            raise ValueError((name, metadata))
        m = loadmat(f, squeeze_me=True, variable_names=["p", "pitch", "fs"])
        if m["p"].ndim != 1 or m["pitch"].shape != m["p"].shape:
            raise ValueError(name)
        if not np.any(np.isfinite(m["p"]) & np.isfinite(m["pitch"])):
            raise ValueError("no overlapping samples")
        rates[float(m["fs"])] += 1
        tags.append(name[:9])
    print(
        "S06 movement files days rates",
        len(tags),
        len({t[:8] for t in tags}),
        sorted(rates.items()),
    )
    rows = score.rows(score.LINKS)
    print("same day nominal pair S01 S19A")
    counts = []
    for a, b in combinations(tags, 2):
        if a[:8] != b[:8]:
            continue
        key = {"sw" + t[-4:] for t in [a, b]}
        hits = Counter(r["table"] for r in rows if {r["tag"], r["other_tag"]} == key)
        counts.append([a[:8], hits["dialogues"], hits["S19A"]])
        print(a, b, *counts[-1][1:])
    print(
        "pairs days with_links linked_days",
        len(counts),
        len({t for t, _, _ in counts}),
        sum(bool(i or j) for _, i, j in counts),
        len({t for t, i, j in counts if i or j}),
    )


def clips(root):
    paths = {}
    digest = hashlib.sha256()
    for k in range(1204, 1423):
        path = root / "S07" / f"{k}.wav"
        digest.update(hashlib.sha256(path.read_bytes()).digest())
        if k != 1390:
            paths[k] = path
    if digest.hexdigest() != BLOCK:
        raise ValueError("219 WAV block")
    with both.audio.SOURCES.open() as f:
        pins = {r["path"]: r["sha256"] for r in csv.DictReader(f, delimiter="\t")}
    rows = recovery.read(root, "S19A")[:218]
    groups = {r: i for i, r in enumerate(dict.fromkeys(r["REC"] for r in rows))}
    order = sorted(
        enumerate(rows, 2),
        key=lambda x: (groups[x[1]["REC"]], int(x[1]["Whale"]), x[0]),
    )
    for (number, path), (line, r) in zip(paths.items(), order, strict=True):
        score.checked(path, pins["S07/" + path.name])
        info = sf.info(path)
        if (info.channels, info.samplerate, info.subtype) != (2, RATE, "PCM_16"):
            raise ValueError(number)
        if r["Tag"] != "sw061b" or abs(info.frames - (D(r["Duration"]) + 1) * RATE) > 2:
            raise ValueError((number, line))
        yield number, path, line, r


def pulse_check(power, steps):
    targets = RATE // 2 + np.cumsum(np.r_[0, steps])
    windows = power[targets[:, None] + np.arange(-240, 241)]
    mid = np.median(power)
    return bool(
        mid > 0
        and windows.max(axis=1).min() >= 100 * mid
        and np.ptp(windows.argmax(axis=1)) <= 120
    )


def openings(root):
    totals = Counter()
    outcomes = Counter()
    keep = []
    filt = butter(3, [2000, 30000], fs=RATE, btype="bandpass", output="sos")
    for number, path, line, r in clips(root):
        totals["length"] += 1
        t, gaps = recovery.clicks(r, "S19A")
        if len(t) < 5:
            totals["short"] += 1
            continue
        if min(gaps[:4]) < D(".015"):
            totals["tiny"] += 1
            continue
        x, _ = sf.read(path, dtype="int16")
        y = sosfiltfilt(filt, x, axis=0)
        power = uniform_filter1d((y * y).sum(axis=1), 24)
        steps = np.diff([round((v - t[0]) * RATE) for v in t[:5]])
        checks = [
            pulse_check(power, g) for g in [steps, steps[::-1], np.roll(steps, -1)]
        ]
        for key, val in zip(["target", "reverse", "rotate"], checks):
            totals[key] += val
        outcomes["".join(str(int(v)) for v in checks)] += 1
        if checks == [True, False, False]:
            keep.append((number, line, t[:5], int(t[4] - t[0] < D(".500"))))
    print(
        "length short tiny target reverse rotate",
        *[totals[k] for k in "length short tiny target reverse rotate".split()],
    )
    print("joint flags (target, reverse, rotate)", sorted(outcomes.items()))
    print(
        "kept fast slow",
        len(keep),
        sum(u[-1] for u in keep),
        sum(1 - u[-1] for u in keep),
    )
    return keep


def listed(root):
    h = hashlib.sha256()
    times = []
    with (root / "S429C/clall.txt").open("rb") as f:
        for line in f:
            h.update(line)
            if b'"sw15_061c"' in line:
                times.append(D(line.split()[1].decode()))
    if h.hexdigest() != both.PIN:
        raise ValueError("S429C input")
    return sorted(set(times))


def match(times, marks):
    for u in times[
        bisect_left(times, marks[0] - 1) : bisect_right(times, marks[0] + 1)
    ]:
        for t in marks[1:]:
            centre = u + (t - marks[0])
            k = bisect_left(times, centre - D(".005"))
            if k == len(times) or times[k] > centre + D(".005"):
                break
        else:
            return True
    return False


def status(tr, first, last, listener):
    reason = tr.status(first, last, True, listener)
    return reason not in ("prior", "pitch_gap", "followup"), reason is None


def project(root, keep):
    times = listed(root)
    b, c = (score.trace(root, tag) for tag in ("061b", "061c"))
    print("061c unique detection times", len(times))
    masks = []
    test = []
    for number, line, t, fast in keep:
        origin = [v - CLOCK for v in t]
        test.append(
            [match(times, [v + d for v in origin]) for d in (0, -10, 10)]
            + [match(origin, origin)]
        )
        bt = [floor(t[i] * 10) for i in [0, 4]]
        ct = [floor(origin[i] * 10) for i in [0, 4]]
        flags = []
        for offset in range(-10, 11):
            a, z = (v + offset for v in ct)
            bc = np.logical_and(status(b, *bt, False), status(c, a, z, True))
            cb = np.logical_and(status(c, a, z, False), status(b, *bt, True))
            flags.append([*bc, *cb])
        masks.append(flags)
    print("061c five-hit centre minus10 plus10 inserted", *np.sum(test, axis=0))
    print("B_is_recipient and C_is_recipient refer to scenarios only")
    for key, sel in (
        ("all", [True] * len(keep)),
        ("fast", [bool(x[-1]) for x in keep]),
        ("slow", [not x[-1] for x in keep]),
    ):
        m = np.asarray(masks, dtype=bool)[sel]
        print(key, "n", len(m), "coverage_C eligible_C coverage_B eligible_B")
        for label, valid in [
            ("zero", m[:, 10]),
            ("any", m.any(axis=1)),
            ("every", m.all(axis=1)),
        ]:
            print(label, *valid.sum(axis=0))
    print("clip S19A_line fast eligible_C_zero eligible_B_zero (any eligible shift)")
    for (number, line, t, fast), valid in zip(keep, np.asarray(masks)):
        if valid[:, 1::2].any():
            print(number, line, fast, *valid[10, 1::2].astype(int))

    spacing(root, keep, np.asarray(masks))


def spacing(root, keep, masks):
    # Post hoc. These are counts of possible retrieval windows, never outcomes.
    rows = recovery.read(root, "S19A")
    print("post hoc: subset recipient n fast spaced_count spaced_fast ordered_clips")
    for subset in ("all", "role", "role_clean"):
        for recipient, col in (("061c", 1), ("061b", 3)):
            windows = []
            for (number, line, t, fast), valid in zip(keep, masks):
                if not valid[10, col]:
                    continue
                role = int(rows[line - 2]["Whale"])
                if subset != "all" and not (role == 1 if col == 1 else role > 1):
                    continue
                if subset == "role_clean" and (
                    line in (52, 129) or number in (1301, 1326)
                ):
                    continue
                tick = floor((t[4] - (CLOCK if col == 1 else 0)) * 10)
                windows.append((tick, line, number, fast))
            picked = []
            for row in sorted(windows):
                if not picked or row[0] - picked[-1][0] >= 1800:
                    picked.append(row)
            print(
                subset,
                recipient,
                len(windows),
                sum(w[3] for w in windows),
                len(picked),
                sum(w[3] for w in picked),
                [w[2] for w in picked],
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    score.check_tables()
    inventory(args.root)
    keep = openings(args.root)
    project(args.root, keep)


if __name__ == "__main__":
    main()
