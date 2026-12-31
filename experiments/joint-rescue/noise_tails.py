"""Audit the two synthetic rules in noise-budget.md from their published score tails."""
# SPDX-License-Identifier: MIT
import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path

import numpy as np

SPLITS = {"cal": (322000, 2000), "dev": (400000, 1000), "check": (410000, 2000)}
HEADER = "split panel scene arm offset class C H"
HASHES = {
    "cal": "5ffca32681802ebd7704b8a89a0c4c92996cf3e5f2051f146d9f20a0de2c443c",
    "dev": "49f7959b168f98d80a63c011b3d0cfe7ece605bd4c9807789f6431bac2b5863c",
    "check": "ac9568b6be2204e5fe6ce9011acd95a5b5774f089e8f04a27867ee319c1c0cb2",
}


def pair_scores(x):
    return np.stack([np.maximum(x[..., i], x[..., j]) for i, j in [(0, 4), (6, 8)]], -1)


def rebuild(root):
    """Optional extraction from local standardized outputs after noise_budget.py passes CAL."""
    rows, meta = [], []
    for split, (start, n) in SPLITS.items():
        with np.load(root / (split+".npz"), allow_pickle=False) as f:
            raw, thresholds = f["s"], f["cuts"][[9, 12]]
            assert sha256(raw.tobytes()).hexdigest() == HASHES[split]
            vals = pair_scores(raw)
            if split == "cal":
                cuts = np.sort(vals, axis=2)[:, :, -11].max((0, 1, 2))
                meta.append("cuts " + " ".join(repr(float(x)) for x in cuts))
                vals = vals[:, :, :, None]
            assert np.array_equal(cuts, thresholds)
            meta.append(f"range {split} {start} {start+n-1}")
            for p, a, i, y, k in zip(*np.where((vals >= cuts).any(-1))):
                c, h = map(float, vals[p, a, i, y, k])
                label = ("weak" if i % 2 == 0 else "strong") if y else "bg"
                rows.append(f"{split} {'NV'[p]} {start+i} {'FD'[a]} {k} {label} {c!r} {h!r}")
            if split == "cal":
                continue
            silent, keep = pair_scores(f["silent"]), f["quiet"]
            for p, mask in enumerate(keep):
                bits = "".join("1" if x else "0" for x in mask)
                meta.append(f"silent {split} {'NV'[p]} {bits}")
            for p, i, k in zip(*np.where((silent >= cuts).any(-1) & keep[..., None])):
                c, h = map(float, silent[p, i, k])
                rows.append(f"{split} {'NV'[p]} {start+i} S {k} bg {c!r} {h!r}")
    return "\n".join([*meta, HEADER, *rows, ""])


def parse(text):
    lines = iter(text.splitlines())
    name, c, h = next(lines).split()
    assert name == "cuts"
    cuts = (float(c), float(h))
    quiet = {}
    tables = {split: {} for split in SPLITS}
    for split, (start, n) in SPLITS.items():
        assert next(lines) == f"range {split} {start} {start+n-1}"
        if split != "cal":
            for p in "NV":
                kind, code, tag, bits = next(lines).split()
                assert (kind, code, tag) == ("silent", split, p)
                assert len(bits) == 500 and set(bits) <= {"0", "1"}
                quiet[split, p] = bits
    assert next(lines) == HEADER
    for line in lines:
        split, p, scene, a, k, label, c, h = line.split()
        start, n = SPLITS[split]
        i, k = int(scene), int(k)
        assert p in ("N", "V") and a in ("F", "D", "S") and k in range(4)
        assert start <= i < start+n
        if a == "S":
            assert label == "bg" and quiet[split, p][i-start] == "1"
        if split == "cal":
            assert label == "bg" and a != "S"
        assert label in ("bg", "strong" if i % 2 else "weak")
        scores = (float(c), float(h))
        assert np.isfinite(scores).all() and any(x >= t for x, t in zip(scores, cuts))
        key = (p, i, a, k, label)
        assert key not in tables[split]
        tables[split][key] = scores
    return cuts, quiet, tables


def levels(rows, j, cut):
    # Remove entire tie groups at ascending scores above the strict cut.
    freq = Counter(s[j] for key, s in rows.items() if key[-1] == "bg" and s[j] > cut)
    n = freq.total()
    allowed = {n: cut}
    for score in sorted(freq):
        n -= freq[score]
        allowed[n] = score
    return allowed


def interval(start, n, hits):
    # All panel-indices enter the draw, including groups missing from the table.
    rng = np.random.default_rng(704)
    counts = np.zeros((2, n//2, 2), dtype=int)
    for j, ids in enumerate(hits):
        for p, i, a, k, label in ids:
            counts["NV".index(p), (i-start)//2, j] += 1
    out = np.zeros((2000, 2), dtype=int)
    for panel in counts:
        for parity in (0, 1):
            # Consume odd draws too, preserving noise_report.py's stream.
            for r in range(2000):
                pick = rng.integers(n//2, size=n//2)
                if parity == 0:
                    out[r] += panel[pick].sum(0)
    c, h = out.T
    assert max(c) < 8*n
    return np.percentile(100*(h-c)/(8*n-c), [2.5, 97.5]).round(5).tolist()


def report(text, show):
    cuts, quiet, tables = parse(text)
    print("strict cuts C H", *cuts)
    for j, cut in enumerate(cuts):
        # At most ten strictly above the cut per cell, >=11 at or above in at least one.
        for strict in (True, False):
            counts = Counter((p, a, k) for (p, i, a, k, y), s in tables["cal"].items()
                             if (s[j] > cut if strict else s[j] >= cut))
            assert (max(counts.values()) <= 10) == strict
            print("CH"[j], "cal", ">" if strict else ">=", sum(counts.values()), "max", max(counts.values()))
    for split in ("dev", "check"):
        start, n = SPLITS[split]
        rows = {key: s for key, s in tables[split].items() if key[2] != "S"}

        def fired(thresholds, label):
            return [{key for key, s in rows.items() if key[-1] == label and s[j] > cut}
                    for j, cut in enumerate(thresholds)]

        print(split, "weak and strong each", 8*n, "background", 16*n)
        for label in ("weak", "strong", "bg"):
            c, h = fired(cuts, label)
            print(label, "C H shared lost gained", len(c), len(h), len(c & h), len(c-h), len(h-c))
        for p in "NV":
            silent = [s for key, s in tables[split].items() if key[0] == p and key[2] == "S"]
            print("Silent", p, *[sum(s[j] > t for s in silent) for j, t in enumerate(cuts)],
                  "of", 4*quiet[split, p].count("1"))
        print("frozen miss reduction 95% interval (%)", interval(start, n, fired(cuts, "weak")))
        first, second = [levels(rows, j, cut) for j, cut in enumerate(cuts)]
        cap = max(first.keys() & second.keys())
        equal = first[cap], second[cap]
        assert all(len(keys) == cap for keys in fired(equal, "bg"))
        c, h = fired(equal, "weak")
        print("equal alarms", cap, "strict cuts", *equal)
        print("weak C H shared lost gained", len(c), len(h), len(c & h), len(c-h), len(h-c))
        if show:
            print("surviving H weak hits, C status at matched cost")
            for key in sorted(h):
                print(split, *key, *rows[key], "shared" if key in c else "gained")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--show", action="store_true", help="list surviving H weak hits at equal cost")
    parser.add_argument("--from-arrays", type=Path, help="also verify the table from local synthetic outputs")
    args = parser.parse_args()
    table = Path(__file__).with_name("noise-tails.txt").read_text(encoding="utf-8")
    if args.from_arrays:
        assert rebuild(args.from_arrays) == table
    report(table, args.show)

