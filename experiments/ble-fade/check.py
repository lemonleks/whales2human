"""Recount with direct correlations. Then check time support and held channels."""

import csv
import gzip
import hashlib
import sys
from bisect import bisect_left, bisect_right
from collections import Counter
from pathlib import Path
from statistics import median

import numpy as np
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run


def delay(x, y):
    # Rebuild the clock using individual time differences in Python.
    d = sorted(
        int(b - a) for a in x if a < 0 for b in y if b < 0 and abs(b - a) < 32000
    )
    support = {a: bisect_left(d, a + 480) - bisect_left(d, a) for a in d}
    best = max(support, key=support.get)
    assert support[best] >= max(
        [12] + [2 * n for a, n in support.items() if abs(a - best) > 1600]
    )
    pairs = []
    j = 0
    for t in x[x < 0]:
        j = bisect_left(y, t + best, j)
        if j < len(y) and y[j] < 0 and y[j] - t < best + 480:
            pairs.append(int(y[j] - t))
            j += 1
    assert len(pairs) >= 12
    return round(median(pairs))


def scores(signal, refs):
    power = np.convolve((signal**2).sum(axis=1), np.ones(47), "valid")
    values = []
    for ref in refs:
        num = sum(np.correlate(c, r, "valid") for c, r in zip(signal.T, ref.T))
        values.append(abs(num) / np.sqrt(np.maximum(power * (ref**2).sum(), 1e-60)))
    return np.array(values)


def search(view, paths, centre, radius, split=False):
    _, audio, z, _, _ = view

    def cut(t, w=0):
        raw = audio[z + t - 24 - w : z + t + w + 24]
        return raw[1:] - raw[:-1]

    b, a = [np.array([cut(t) for t in path[path < 0][-3:]]) for path in paths]
    signal = cut(centre, radius)
    chans = 2 if split else 4
    s = scores(signal[:, :chans], b[:, :, :chans])
    pos = s.max(axis=0).argmax()
    template = s[:, pos].argmax()
    t = int(centre + pos - radius)
    if abs(audio[z + t - 24 : z + t + 24]).max() >= 0.999:
        return None
    for side in [slice(0, 2), slice(2, 4)] if split else [slice(None)]:
        target = scores(cut(t)[:, side], b[template : template + 1, :, side]).item()
        rival = scores(cut(t)[:, side], a[:, :, side]).max()
        if target < 0.5 or target - rival < 0.1:
            return None
    return t, 10 * np.log10((cut(t) ** 2).sum() / median((b**2).sum(axis=(1, 2))))


def cluster(data, offset, inside):
    residuals = {}
    for x, y in data:
        if (
            not x
            or not y
            or (inside and not (0 <= x[0] < 160000 and 0 <= y[0] < 160000))
        ):
            continue
        residuals.setdefault(y[0], (y[0] - x[0] - offset, x, y))
    ordered = sorted(residuals.values())
    diff = [r for r, _, _ in ordered]
    return max(
        (ordered[i : bisect_right(diff, r + 160)] for i, r in enumerate(diff)),
        key=len,
        default=[],
    )


def classifier(folder, name, track):
    table = pq.read_table(
        folder / "BLE2019-705.parquet",
        filters=[("recording", "=", name)],
        columns=["second", "whale", "echo"],
    )
    categories = {}
    for row in table.to_pylist():
        w = row["whale"]
        kind = 4 if row["echo"] else 1 if w == track else 2 if w >= 0 else 3
        t = round(row["second"] * 16000)
        categories[t] = min(kind, categories.get(t, 5))
    return lambda t: min(categories.get(i, 5) for i in range(t - 32, t + 33))


def main(folder):
    whales = HERE.parent / "whale-minutes/whales/BLE2019-705.csv.gz"
    assert (
        hashlib.sha256(whales.read_bytes()).hexdigest()
        == "db316cbfee1c328bfce056ba338da943fc9de7219ef532c56378b2973bc53f6e"
    )
    with gzip.open(whales, "rt") as f:
        ends = {
            (r["recording"], int(r["whale"])): int(r["last"]) + 30
            for r in csv.DictReader(f)
        }
    original = {
        r[0]: r
        for line in (HERE / "first.txt").read_text().splitlines()
        if (r := line.split())[0].endswith(("x", "y"))
    }
    counts = Counter()
    total = []
    seen = set()
    print(
        "track day room_s | in both after end after end+32 | split -120 +120 swap clear | labels before / after"
    )
    for key, file, _, ids, views, order in run.panel(folder):
        day = file[:8]
        name = (HERE / "panel.txt").read_text().splitlines()[int(key[:-1])].split()[1]
        z = views[1][0]
        if (name, z, ids[1]) in seen:
            continue
        seen.add((name, z, ids[1]))
        paths = [run.tracks(view, role) for view, role in zip(views, order)]
        b = paths[0][0]
        beats = b[b >= 0]
        lag = delay(b, paths[1][0])
        row = original[key]
        assert int(row[5]) == lag
        left = [search(views[0], paths[0], t, 16) for t in beats]

        def match(
            offset, split, swap=False, paths=paths, views=views, beats=beats, left=left
        ):
            targets = paths[1][::-1] if swap else paths[1]
            right = [search(views[1], targets, t + offset, 480, split) for t in beats]
            return cluster(zip(left, right), offset, split)

        found = match(lag, False)
        assert len(found) == int(row[9])
        if len(found) >= 3:
            level = median(y[1] for _, x, y in found)
            change = median(y[1] - x[1] for _, x, y in found)
            assert row[-2:] == [f"{level:.2f}", f"{change:.2f}"]
        if sum(paths[1][0] >= 0) >= 3:
            continue
        end = ends[name, ids[1]] * 16000 - z
        classify = classifier(folder, name, ids[1])
        times = [y[0] for _, x, y in found if 0 <= x[0] < 160000 and 0 <= y[0] < 160000]
        labels = Counter((t > end, classify(t + z)) for t in times)
        counts.update(labels)
        split = [len(match(lag + s, True)) for s in (0, -1920, 1920)]
        swap = len(match(lag, True, True))
        clear = (
            len(found) >= 3
            and split[0] >= 3
            and max(*map(int, row[10:14]), *split[1:], swap) < 3
        )
        after = sum(t > end for t in times)
        safe = sum(t > end + 32 for t in times)
        print(
            key,
            day,
            end // 16000,
            "|",
            len(times),
            after,
            safe,
            "|",
            *split,
            swap,
            int(clear),
            "|",
            *[tuple(labels[side, k] for k in range(1, 6)) for side in (False, True)],
        )
        total.append([len(times), after, safe, *split, swap, 3 * int(clear)])
    print("series", *(np.array(total) >= 3).sum(axis=0))
    print("beats", *np.array(total)[:, :3].sum(axis=0))
    for side in (False, True):
        print("after" if side else "through", *(counts[side, k] for k in range(1, 6)))
    print("original lag, cluster size and level checks passed", len(seen))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
