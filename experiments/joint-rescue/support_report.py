"""Calibration, complete cell and pair reports for peak-support-plan.md."""
# SPDX-License-Identifier: MIT
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np

SPLITS = {"cal": (8500000, 2000), "dev": (8510000, 1000), "check": (8520000, 2000)}
CELLS = [p+a+str(k) for p in "NV" for a in "FD" for k in range(4)]


def read(root, split):
    n = SPLITS[split][1]
    with np.load(root/(split+".npz"), allow_pickle=False) as data:
        s, repl = data["scores"], data["replacement"]
        quiet = data["silent"] if split != "cal" else None
    assert s.shape == (2, 2, n, 1 if split == "cal" else 2, 4, 4)
    assert s.dtype == np.float64 and np.isfinite(s).all()
    assert repl.shape == (2, n) and repl.dtype == np.bool_
    if quiet is not None:
        assert quiet.shape == (2, 500, 4, 4) and np.isfinite(quiet).all()
    return s, repl, quiet


def calibration(root):
    scores, _, _ = read(root, "cal")
    cal = scores[:, :, :, 0]
    cuts = np.sort(cal, axis=2)[:, :, -6].max((0, 1, 2))
    mask = cal > cuts
    votes = np.concatenate((mask, mask[..., :1] | mask[..., 1:]), axis=-1)
    table = votes.sum(2).reshape(16, 7)
    assert table[:, :4].max() <= 5 and table[:, 4:].max() <= 10
    assert ((cal >= cuts).sum(2).max((0, 1, 2)) >= 6).all()
    print("cuts E U K J", *cuts)
    print("cal per 2000 E U K J B H R")
    for cell, row in zip(CELLS, table, strict=True):
        print(cell, *row)
    print("pooled per 32000", *table.sum(0))
    print("cal strict ties excluded", *(cal == cuts).sum((0, 1, 2, 3)))
    fixed = root/"cuts.npy"
    if not fixed.exists():
        with fixed.open("xb") as f:
            np.save(f, cuts, allow_pickle=False)
    np.testing.assert_array_equal(cuts, np.load(fixed, allow_pickle=False))
    return cuts


def tails(root, cuts):
    rows = ["cuts "+" ".join(map(str, cuts)), "split panel arm scene offset label replacement E U K J"]
    for split, (start, n) in SPLITS.items():
        s, flag, _ = read(root, split)
        for p, a, i, y, k in zip(*np.where((s >= cuts).any(-1))):
            values = " ".join(repr(float(x)) for x in s[p, a, i, y, k])
            rows.append(f"{split} {'NV'[p]} {'FD'[a]} {start+i} {k} {y} {int(flag[p,i])} {values}")
    (root/"support-tails.txt").write_text("\n".join(rows)+"\n", encoding="utf-8")


def size(x):
    return int(np.count_nonzero(x))


def cells(x):
    return x.sum(axis=2).reshape(16)


def delta(h, b):
    return [size(h & ~b), size(b & ~h)]


def parts(x):
    bg = x[:, :, :, 0]
    return x[:, :, ::2, 1], x[:, :, 1::2, 1], bg, bg[:, :, ::2]


def interval(b, h):
    rng = np.random.default_rng(1709)
    draws = np.zeros((2000, 2), dtype=np.int64)
    n = b.shape[2]
    for p in range(2):
        grouped = np.stack([x[p].sum((0, 2)) for x in (b, h)], axis=1)
        for i in range(0, 2000, 50):
            draws[i:i+50] += grouped[rng.integers(n, size=(50, n))].sum(1)
    den = b.size-size(b)
    pct = 100*(size(h)-size(b))/den if den else None
    denom = b.size-draws[:, 0]
    ci = [None, None]
    if denom.min() > 0:
        ci = np.percentile(100*(draws[:, 1]-draws[:, 0])/denom, [2.5, 97.5]).tolist()
    return [pct, *ci]


def report(root, split, cuts):
    scores, flag, quiet = read(root, split)
    n = scores.shape[2]
    print(split, "primary coverage", n*32, "of", n*32, "refusals 0")
    for name, x in [("scores", scores), ("replacement", flag), ("silent", quiet)]:
        print(name, hashlib.sha256(x.tobytes()).hexdigest())
    print("denominators per cell weak strong all-bg weak-bg", n//2, n//2, n, n//2)
    print("columns E second overlap union for each of the four denominators, then weak misses")
    first = scores[..., 0] > cuts[0]
    legal = {}
    tables = {}
    def rule(label, j, threshold):
        other = scores[..., j] > threshold
        tab = np.stack([np.stack([cells(z) for z in parts(v)], axis=1)
                        for v in (first, other, first & other, first | other)], axis=2)
        assert np.array_equal(tab[..., 0]+tab[..., 1]-tab[..., 2], tab[..., 3])
        tables[label] = tab[..., 3]
        for cell, row in zip(CELLS, tab, strict=True):
            print(label, cell, *row.ravel(), n//2-row[0, 3])
        weak, strong, bg, wb = parts(first | other)
        ok = 100*size(bg) <= bg.size and 100*max(cells(bg)) <= n and 200*max(cells(wb)) <= n
        print(label, "all", *tab.sum(0).ravel(), weak.size-size(weak))
        silent = (quiet[..., 0] > cuts[0]) | (quiet[..., j] > threshold)
        for p, tag in enumerate("NV"):
            retained = silent[p, ~flag[p, :500]]
            assert len(retained)
            hits = retained.sum(0)
            ok = ok and 100*max(hits) <= len(retained)
            print(label, "Silent", tag, *hits, "of", len(retained))
        legal[label] = bool(ok)
        return [weak, strong, bg, wb]

    def costs(j):
        bg = scores[:, :, :, 0, :, j]
        base = first[:, :, :, 0]
        extras = bg[(bg > cuts[j]) & ~base]
        x, freq = np.unique(extras, return_counts=True)
        count = size(base)+len(extras)
        return dict(zip(np.r_[count, count-freq.cumsum()].tolist(),
                        np.r_[cuts[j], x].tolist()))

    original = {name: rule(name, j, cuts[j]) for j, name in enumerate("BHR", 1)}
    data = dict(totals={key: list(map(size, value)) for key, value in original.items()})
    b, h = original["B"], original["H"]
    data["paired"] = [z for x, y in zip(h[:3], b[:3]) for z in delta(x, y)]
    extra = h[0] & ~b[0]
    for status in [False, True]:
        subset = flag[:, None, ::2, None] == status
        selected = extra & subset
        gone = selected & ~h[3]
        print("replacement", status, "eligible", 8*size(subset), "H-only", size(selected),
              "absent", size(gone), "groups with extras", size(selected.any((1, 3))))
        if not status:
            data["unchanged"] = [size(selected), size(gone)]
    data["equal"] = {}
    for key, j in [("B", 1), ("R", 3)]:
        a, d = costs(2), costs(j)
        cost = max(a.keys() & d.keys())
        h2 = rule("H"+key, 2, a[cost])
        alt = rule(key+"H", j, d[cost])
        assert size(h2[2]) == size(alt[2]) == cost
        data["equal"][key] = [cost, a[cost], d[cost], size(h2[0]), size(alt[0]), *delta(h2[0], alt[0])]
        if key == "B":
            hm, bm = h2, alt
    data["reduction"] = dict(frozen=interval(b[0], h[0]), matched=interval(bm[0], hm[0]))
    print("paired columns added removed for weak strong all-bg weak-bg")
    for label, left, right in [("fixed", h, b), ("equal", hm, bm), ("short", h2, alt)]:
        diff = np.stack([np.stack([cells(u & ~v), cells(v & ~u)], axis=1)
                         for u, v in zip(left, right)], axis=1)
        for cell, row in zip(CELLS, diff, strict=True):
            print(label, cell, *row.ravel())
        print(label, "all", *diff.sum(0).ravel())
    gates = {}
    for x, y in [("H","B"), ("HB","BH")]:
        gates[x+"-nonloss"] = bool(np.all(tables[x][:, :2] >= tables[y][:, :2]))
        gates[x+"-nonzero"] = bool(tables[x][:, 0].min() > 0)
        gates[x+"-alarms"] = legal[x] and legal[y]
    gates["effect"] = all(a is not None and a >= 30 and l is not None and l > 0
                          for a, l, r in data["reduction"].values())
    gates["active"] = size((scores[..., 1] > cuts[1]) & ~first) > 0
    gates["short"] = size(h2[0]) > size(alt[0])
    gates["background"] = 2*data["unchanged"][1] > data["unchanged"][0]
    print("alarm gates", legal)
    print("criteria", gates)
    print("pass", all(gates.values()))
    print("results", json.dumps(data, allow_nan=False))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("split", choices=SPLITS)
    args = parser.parse_args()
    cuts = calibration(args.root)
    if args.split != "cal":
        report(args.root, args.split, cuts)
    if args.split == "check":
        tails(args.root, cuts)
