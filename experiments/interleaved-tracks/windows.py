"""Verify original bytes and form reference windows. No scoring here."""

import csv
import hashlib
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd

HERE = Path(__file__).resolve().parent
PINS = {
    r["path"]: r["sha256"]
    for r in csv.DictReader(
        (HERE.parent / "coda-in-progress/inputs.tsv").open(), delimiter="\t"
    )
}
for name in ("optical-times/inputs.sha256", "sparring-raw.sha256"):
    for line in (HERE.parent / name).read_text().splitlines():
        sha, path = line.split()
        PINS["S130/" + Path(path).name] = sha
BAD = {52, 106, 110, 129, 156, 161, 166, 169, 175, 176, 182}
DAYS = {
    key: f"2023-03-{day:02d}"
    for day, keys in [
        (1, [70]),
        (2, [86]),
        (3, [104]),
        (4, [109, 116]),
        (7, [157]),
        (10, [184, 192]),
        (13, [205, 221, 225]),
        (15, [232]),
    ]
    for key in keys
}
DAYS[27] = "2022-07-09"


def checked(root, key):
    path = root / key
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != PINS[key]:
            raise ValueError(key)
    return path


def components(intervals):
    group = []
    stop = -1
    for start, end, key in sorted(intervals):
        if group and start > stop:
            yield group
            group = []
        group.append(key)
        stop = max(stop, end)
    if group:
        yield group


def window(panel, day, key, tracks, wav, fs, counts):
    counts["candidates"] += 1

    def reject(why):
        counts[why] += 1
        return None

    if len(tracks) > 2:
        return reject("crowded")
    if min(map(len, tracks)) < 3 or sum(map(len, tracks)) < 6:
        return reject("short")
    if len(tracks) == 2 and max(a[0] for a in tracks) >= min(a[-1] for a in tracks):
        return reject("disjoint")
    events = sorted((int(t), k) for k, a in enumerate(tracks) for t in a)
    t, y = map(np.asarray, zip(*events))
    if np.min(np.diff(t)) < fs * 0.004:
        return reject("coincident")
    if panel != "S130" and any(np.min(np.diff(a)) < fs * 0.015 for a in tracks):
        return reject("tiny")
    left = t[0] - fs // 20
    right = t[-1] + fs // 20 + 1
    if left < 0 or right > len(wav):
        return reject("edge")
    counts["pairs" if len(tracks) == 2 else "singles"] += 1
    return panel, day, key, wav[left:right], fs, t - left, y


def tag(root, c):
    key = next(p for p in PINS if p.startswith("S19A/"))
    with checked(root, key).open() as f:
        rows = list(csv.DictReader(f))[:218]
    rec = {a: i for i, a in enumerate(dict.fromkeys(r["REC"] for r in rows))}
    rows = sorted(
        enumerate(rows, 2), key=lambda p: (rec[p[1]["REC"]], int(p[1]["Whale"]), p[0])
    )
    clips = {}
    fs = 120000
    spans = []
    for k, (line, r) in zip(
        sorted(int(Path(p).stem) for p in PINS if p.startswith("S07/")),
        rows,
        strict=True,
    ):
        x, s = sf.read(checked(root, f"S07/{k}.wav"), dtype="int16")
        if (
            s != fs
            or x.shape[1] != 2
            or r["Tag"] != "sw061b"
            or abs(len(x) - (float(r["Duration"]) + 1) * fs) > 2
        ):
            raise ValueError(k)
        marks = np.rint(
            (
                0.5
                + np.cumsum(
                    [0] + [float(r[f"ICI{j}"]) for j in range(1, int(r["nClicks"]))]
                )
            )
            * fs
        ).astype(int)
        at = float(r["TsTo"]) * fs
        clips[k] = line, r["Whale"], x, marks, at
        spans.append((at, at + len(x) - 1, k))
    for ids in components(spans):
        c["clip_components"] += 1
        z = [clips[k] for k in ids]
        if len(z) > 2:
            c["multi_clip"] += 1
            continue
        if any(a[0] in BAD for a in z):
            c["bad_line"] += 1
            continue
        if len(z) == 2 and z[0][1] == z[1][1]:
            c["same_role"] += 1
            continue
        x = z[0][2]
        times = [z[0][3]]
        if len(z) == 2:
            b = z[1][2]
            for shift in (0, -1, 1):
                start = round(z[1][4] - z[0][4]) + shift
                n = min(len(x) - start, len(b))
                if n > 0 and np.array_equal(x[start : start + n], b[:n]):
                    x = np.vstack((x, b[n:]))
                    times.append(z[1][3] + start)
                    c["joined"] += 1
                    break
            else:
                c["unverified"] += 1
                continue
        yield window(
            "S07", "2015-03-02", "+".join(map(str, ids)), times, x / 32768.0, fs, c
        )


def array(root, c):
    for stem in ("20230504_081356", "20230504_085452"):
        bins = defaultdict(lambda: defaultdict(list))
        fs = 256000
        with checked(root, f"S130/{stem}_validated_clicks.csv").open() as f:
            for r in csv.DictReader(f):
                c["listed"] += 1
                if float(r["is_focal"]) != 1:
                    continue
                c["focal"] += 1
                t = float(r["T_H0"])
                bins[r["scene_id"], int(t)][r["track"]].append(round(t * fs))
        with sf.SoundFile(checked(root, f"S130/{stem}UTC_V12.wav")) as audio:
            if audio.samplerate != fs or audio.channels != 5:
                raise ValueError(stem)
            for (scene, sec), tracks in sorted(bins.items()):
                if (scene in ("scene1", "scene2", "scene7") and len(tracks) != 1) or (
                    scene in ("scene3", "scene4", "scene8", "scene9")
                    and len(tracks) != 2
                ):
                    c["other_bin"] += 1
                    continue
                start = max(0, (sec - 1) * fs)
                audio.seek(start)
                x = audio.read(3 * fs)[:, :2]
                times = [np.sort(a) - start for a in tracks.values()]
                yield window("S130", "2023-05-04", f"{scene}.{sec}", times, x, fs, c)


def mono(root, panel, c):
    may = panel == "S04"
    prefix = "S04/sw143a_" if may else "Remote/"
    for key in sorted(p for p in PINS if p.startswith(prefix) and p.endswith(".xls")):
        name = Path(key).stem
        ext = ".flac" if may else ".WAV"
        day = "2018-05-23" if may else DAYS.get(int(name[7:10]), "unknown")
        sheet = xlrd.open_workbook(str(checked(root, key))).sheet_by_index(0)
        x, fs = sf.read(checked(root, key[:-4] + ext), always_2d=True)
        if fs != (60000 if may else 96000):
            raise ValueError(name)
        rows = {}
        seen = set()
        c["files"] += 1
        for i in range(int(may), sheet.nrows):
            c["rows"] += 1
            row = sheet.row_values(i)
            times = [float(v) for v in row[4 if may else 0 :] if v != ""]
            if may and row[0] != len(times):
                raise ValueError((name, i))
            t = tuple(round(a * fs) for a in times)
            if not may and t in seen:
                c["duplicates"] += 1
                continue
            seen.add(t)
            rows[i + 1] = t
        for ids in components((a[0], a[-1], i) for i, a in rows.items()):
            tag = name + "." + "+".join(map(str, ids))
            yield window(panel, day, tag, [rows[i] for i in ids], x[:, :1], fs, c)


def samples(root):
    for panel in ["S07", "S130", "S04", "S62R"]:
        c = Counter()
        src = {"S07": tag, "S130": array}.get(panel)
        for case in src(root, c) if src else mono(root, panel, c):
            if case is not None:
                yield case
        print(panel, dict(sorted(c.items())))
