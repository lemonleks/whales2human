"""Date-equal evaluation of hawaii_center.py --details and a separate post-score bound."""

from argparse import ArgumentParser
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path
from statistics import mean
import sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hawaii_center import manifest, check  # noqa:E402


def audit(files):
    expected = {r["filename"]: r for r in manifest()}
    assert len(expected) == len(files) and set(expected) == {f["file"] for f in files}
    for f in files:
        item = expected[f["file"]]
        assert f["group"] == item["group"] and f["day"] == item["filename"][5:13]
        score = Counter(f["score"])
        raw = Counter(f["flow"])
        assert raw["candidate"] == raw["no_match"] + raw["geometry"] + raw["same_bin"] + raw["issued"]
        assert raw["issued"] == len(f["calls"]) == len({r[0] // 25000 for r in f["calls"]})
        for pos, pre in ((8, ""), (9, "phone5_")):
            count = Counter(r[pos] for r in f["calls"])
            assert sum(count.values()) == raw["issued"]
            assert all(count[k] == score[pre + k] for k in ("line", "zero", "other", "unknown"))
        print(
            f["group"],
            f["file"],
            raw["issued"],
            score["zero"],
            score["line"],
            score["other"],
            score["unknown"],
            score["phone5_line"],
        )


def evaluate(files, group):
    if group not in ("july", "later", "extension"):
        raise ValueError("Unknown comparison")
    days = {}
    for f in files:
        if f["group"] == group:
            c = days.setdefault(f["day"], Counter())
            c.update(f["score"])
            c.update(f["flow"])

    def n(c):
        return c["issued"]

    def avg(rows, key):
        return mean(c[key] / n(c) for c in rows)

    kept = {d: c for d, c in days.items() if n(c) >= 25}
    for day in sorted(days):
        print(group, day, json.dumps(dict(days[day]), sort_keys=True))
    if not kept:
        return "inconclusive"
    rows = list(kept.values())
    pos, neg = ("line", "zero") if group == "later" else ("zero", "line")

    def delta(rows):
        return avg(rows, pos) - avg(rows, neg)

    fractions = {
        k: avg(rows, k)
        for k in (
            "zero",
            "line",
            "phone5_line",
            "shift3_-5000",
            "shift3_5000",
            "shift5_-5000",
            "shift5_5000",
        )
    }
    print("Qualifying dates", sorted(kept), "equal fractions", fractions)
    print(
        "Difference after date deletion",
        {d: delta([c for key, c in kept.items() if key != d]) if len(kept) > 1 else None for d in kept},
    )
    if len(kept) < 2 or (group == "july" and not {"20170714", "20170715"} & set(kept)):
        return "inconclusive"
    if group == "extension" and set(kept) != {"20170714", "20170715"}:
        return "inconclusive"
    # Decide at the exact boundaries even when a mean is not representable.
    if (
        mean(Fraction(c[pos] - c[neg], n(c)) for c in rows) >= Fraction(3, 10)
        and all(c[pos] > c[neg] and 5 * c["phone5_line"] >= 3 * n(c) for c in rows)
        and all(
            mean(Fraction(c[k], n(c)) for c in rows) < Fraction(1, 20)
            for k in fractions
            if k.startswith("shift")
        )
    ):
        return "within-file timing check passed"
    return "retire"


def checks():
    def example(group, n, zero, line, shifted=0):
        files = [
            dict(
                group=group,
                day=d,
                flow=dict(issued=n),
                score={"zero": zero, "line": line, "phone5_line": n, "shift3_5000": shifted},
            )
            for d in ("20170714", "20170715")
        ]
        with redirect_stdout(StringIO()):
            return evaluate(files, group)

    for group in ("extension", "july"):
        assert example(group, 25, 25, 0).endswith("passed")
        assert example(group, 25, 0, 25) == "retire"
        assert example(group, 24, 24, 0) == "inconclusive"
        assert example(group, 40, 25, 13).endswith("passed")
        assert example(group, 40, 25, 13, 2) == "retire"
    assert example("later", 25, 0, 25).endswith("passed")
    assert example("later", 25, 25, 0) == "retire"


def best(residuals, radius):
    # An arbitrary correction c can include exactly one closed window of width 2r.
    values = sorted(residuals)
    start = peak = 0
    for i, x in enumerate(values):
        while x - values[start] > 2 * radius:
            start += 1
        peak = max(peak, i + 1 - start)
    return peak


def bound(files):
    selected = [f for f in files if f["group"] == "july" and f["day"] == "20170716"]
    witness = []
    for f in selected:
        for a, b in combinations(f["calls"], 2):
            if a[1] == b[1] and {a[8], b[8]} == {"line", "zero"} and abs(a[6][0] - b[6][0]) > 16:
                witness.append((b[0] - a[0], a[0], f["file"], a, b))
    if witness:
        print("Same first lag, different arrivals", min(witness))
    for subset in [[f] for f in selected] + [selected]:
        events = [r for f in subset for r in f["calls"]]
        for phone in (3, 5):
            # Only the fixed July spacing row is used.
            if phone == 3:
                diff = [r[6][0] - Fraction(100 * r[1], 98) for r in events if r[6]]
            else:
                diff = [r[7][0] - Fraction(96 * r[3], 196) for r in events if r[7]]
            print(
                "Post-score fit",
                subset[0]["file"] if len(subset) == 1 else "pooled",
                phone,
                "total",
                len(events),
                "measured",
                len(diff),
                "min misses at 4,8,16 ticks",
                [len(diff) - best(diff, t) for t in (4, 8, 16)],
            )


def pressure(x, y, t, expected):
    if t < 1025 or t + 1175 > min(len(x), len(y)):
        raise ValueError("Native sensitivity exceeds the available samples")
    a = x[t - 125 : t + 275]
    window = y[t - 1025 : t + 1175]
    e = np.cumsum(np.r_[0.0, window * window])
    z = np.correlate(window, a, "valid") / np.sqrt(np.maximum(1e-20, (a @ a) * (e[400:] - e[:-400])))
    i = int(np.argmax(abs(z)))
    if abs(z[i]) < 0.60 or abs(z[i]) - abs(z[abs(np.arange(z.size) - i) > 50]).max() < 0.08:
        return "unknown"
    if abs(i - 900) <= 40:
        return "zero"
    return "line" if abs(i - 900 - 5 * expected) <= 40 else "other"


def native(files, folder):
    # Post-score. Same observations, original sampling rate, no RMS re-selection.
    original = {r["filename"]: r for r in manifest()}
    counts = Counter()
    for f in files:
        if f["group"] != "july" or f["day"] != "20170716":
            continue
        p = folder / f["file"]
        assert check(p, original[f["file"]]) == f["sha256"]
        with sf.SoundFile(p) as wav:
            for t, m, w, _, p3, p5, _, _, a, b in f["calls"]:
                wav.seek(5 * t - 10000)
                x = wav.read(30000, dtype="float64").T
                for name, band in [("raw", None), ("low", (3000, 20000)), ("high", (22000, 45000))]:
                    y = (
                        sosfilt(butter(3, band, btype="bandpass", fs=500000, output="sos"), x)
                        if band
                        else x
                    )
                    for k, ref, pred, chosen in ((2, m, p3, a), (4, w, p5, b)):
                        options = [
                            pressure(y[k - 1], y[k], 10000 + 5 * ref + offset, pred)
                            for offset in (0, 50, -50)
                        ]
                        counts[k + 1, name, chosen, options[0], "center"] += 1
                        if len(set(options)) == 1:
                            counts[k + 1, name, chosen, options[0], "stable"] += 1
    for k, v in sorted(counts.items()):
        print("Native", *k, v)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("details", type=Path)
    p.add_argument(
        "--native", type=Path, help="directory of original FLACs for native-rate sensitivity"
    )
    a = p.parse_args()
    if not __debug__:
        raise ValueError("Enable assertions")
    checks()
    assert best([], 8) == 0 and best([16, 0, 17], 8) == 2 and best([-8, 8], 8) == 2
    rows = json.loads(a.details.read_bytes())
    audit(rows)
    for group in ("july", "later"):
        print(group, evaluate(rows, group))
    bound(rows)
    if a.native:
        native(rows, a.native)
