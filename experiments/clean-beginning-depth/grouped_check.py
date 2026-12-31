"""Second count of the post-review grouped check, rebuilt from the source tables.

Imports neither score.py nor grouped.py and does not read cases.csv.
Enumerates label assignments with bit masks.

    python3 -I experiments/clean-beginning-depth/grouped_check.py
"""
import csv
import gzip
import hashlib
import math
from pathlib import Path

E = Path(__file__).resolve().parents[1]
PINS = {
    "turn-to-starter/results/marks.csv": "917958a3abb405f23b1df9bd96ca31a0e399636f89ddbced0296a758a053c9f9",
    "whale-minutes/minutes/BLE2018-384.csv.gz": "26b0f7f7fc9313a13c64df06d035a1c19152fd0970b50c1595fc77197136e377",
    "whale-minutes/recordings/BLE2018-384.csv.gz": "ed3d5357ed38a9100313ec22dde3f39a7c0fd5d3424cb21f1b5c4998a5c9052a",
    "whale-minutes/days.csv": "9a61e5c85bd87e064be5030c5e51b713e939624bb27d5ac643f7237a7854d308",
}


def rows(name):
    path = E / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != PINS[name]:
        raise SystemExit(f"checksum mismatch {name}")
    opener = gzip.open if name.endswith(".gz") else open
    with opener(path, "rt", newline="") as f:
        return list(csv.DictReader(f))


def num(text):
    try:
        v = float(text)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def sep(a, b):
    return abs(math.remainder(a - b, 360.0))


def label(r):
    loud = num(r["loud"])
    if r["after_noise"] != "no" or loud is None or loud < 18:
        return None
    if r["faint_train_before"] == "yes":
        return "faint"
    near, far = num(r["clicks_before"]), num(r["clicks_60_to_120"])
    if r["faint_train_before"] == "no" and far is not None and near <= 3 and far <= 3:
        return "clean"
    return None


other = {r["day"] for r in rows("whale-minutes/days.csv")
         if r["recorder"] == "BLE2018-384" and r["kind"] == "other"}
good = {r["recording"] for r in rows("whale-minutes/recordings/BLE2018-384.csv.gz")
        if num(r["fit"]) is not None and num(r["fit"]) >= 70}
tracks = {}
for r in rows("whale-minutes/minutes/BLE2018-384.csv.gz"):
    tracks.setdefault(r["recording"], {}).setdefault(r["whale"], {})[int(r["minute"])] = (
        num(r["bearing"]), num(r["depth"]))

days = {}
count = {"clean": 0, "faint": 0}
for r in rows("turn-to-starter/results/marks.csv"):
    arm, rec = label(r), r["recording"]
    if arm is None or rec[:8] in other or rec not in good:
        continue
    m, bearing = math.floor(float(r["begin"]) / 60), float(r["bearing"])
    herd = tracks.get(rec, {})
    beginner = None
    for t in (m - 1, m):
        near = [(sep(s[t][0], bearing), w) for w, s in herd.items()
                if t in s and s[t][0] is not None and sep(s[t][0], bearing) <= 6]
        if near:
            beginner = min(near)[1]
            break
    if beginner is None:
        continue
    b = herd[beginner]
    bb = (b.get(m - 1) or b.get(m))[0]
    group = []
    for w, s in herd.items():
        if w == beginner or m - 1 not in s or s[m - 1][0] is None:
            continue
        lb = s[m - 1][0]
        if sep(lb, bearing) < 15 or sep(lb, bb) <= 6:
            continue
        d = [s.get(t, (None, None))[1] for t in (m - 2, m - 1, m + 1)]
        if None in d:
            continue
        group.append(abs(d[2] - d[1]) - abs(d[1] - d[0]))
    if group:
        count[arm] += len(group)
        days.setdefault(rec[:8], []).append((arm == "clean", group))


def diff(groups, mask):
    a = [v for i, g in enumerate(groups) if mask >> i & 1 for v in g]
    b = [v for i, g in enumerate(groups) if not mask >> i & 1 for v in g]
    return sum(a) / len(a) - sum(b) / len(b)


def size(groups, mask):
    return (bin(mask).count("1"), sum(len(g) for i, g in enumerate(groups) if mask >> i & 1))


observed, sums, widths, loose = 0.0, [0.0], [], [0.0]
for day in sorted(days):
    groups = [g for _, g in days[day]]
    mask = sum(1 << i for i, (c, _) in enumerate(days[day]) if c)
    if mask in (0, (1 << len(groups)) - 1):
        continue
    observed += diff(groups, mask)
    opts = [diff(groups, k) for k in range(1 << len(groups)) if size(groups, k) == size(groups, mask)]
    widths.append(len(opts))
    sums = [s + o for s in sums for o in opts]
    wide = [diff(groups, k) for k in range(1 << len(groups)) if size(groups, k)[0] == size(groups, mask)[0]]
    loose = [s + o for s in loose for o in wide]

hits = sum(s >= observed - 1e-9 for s in sums)
print(f"excess cases clean {count['clean']} faint {count['faint']}")
print(f"primary contrast {observed / len(widths):.6f}")
print("assignments " + " x ".join(map(str, widths)) + f" = {len(sums)}")
print(f"at least as large {hits}/{len(sums)}")
print(f"grouped p {hits / len(sums):.4f}")
more = sum(s >= observed - 1e-9 for s in loose)
print(f"other reading, only beginning counts kept: {more}/{len(loose)} = {more / len(loose):.4f}")
