"""Paired-background diagnostic for fixed synthetic decisions in T-4992."""
import argparse
from hashlib import sha256
from pathlib import Path
import numpy as np


RULES = "BHR"
CELLS = [p + a + str(k) for p in "NV" for a in "FD" for k in range(4)]
SIZES = {"dev": 1000, "check": 2000}
ALT_HASH = {
    "dev": "062bc7a7ebed6a34885b4a2b265231ad2a6f27dd04cb042a550c77c76c1b6ded",
    "check": "1d1c2101b21cf30a9b5af1766b110c2f79848d7a82f8084663f144385aebb30c",
}


def margins(split):
    """Read the original published counts, not a fresh summary of the scores."""
    path = Path(__file__).with_name("pulse-" + split + ".txt")
    table = {}
    hashes = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        words = line.split()
        if words[:2] in (["cal", "sha256"], [split, "sha256"]):
            hashes[words[0]] = words[2]
        if words[:2] == ["cuts", "E"]:
            cuts = np.array(words[-4:], dtype=float)
        if len(words) == 18 and words[0] in RULES and words[1] in CELLS:
            # First and last four-count blocks are weak targets and weak backgrounds.
            key = tuple(words[:2])
            assert key not in table
            table[key] = (int(words[5]), int(words[17]))
    assert len(table) == 48
    return table, hashes, cuts


def load(root, split):
    expected, hashes, cuts = margins(split)
    with np.load(root / "cal.npz", allow_pickle=False) as data:
        cal = data["scores"]
    with np.load(root / (split + ".npz"), allow_pickle=False) as data:
        scores, alt = data["scores"], data["alt"]
    assert cal.shape == (2, 2, 2000, 4, 4)
    assert scores.shape == (2, 2, SIZES[split], 2, 4, 4)
    assert alt.shape == scores.shape[:3] and alt.dtype == np.bool_
    assert scores.dtype == cal.dtype == np.float64
    assert np.isfinite(scores).all() and np.isfinite(cal).all()
    assert np.array_equal(alt[:, 0], alt[:, 1])
    for a, digest in [(cal, hashes["cal"]), (scores, hashes[split]), (alt, ALT_HASH[split])]:
        assert sha256(a.tobytes()).hexdigest() == digest
    np.testing.assert_array_equal(np.sort(cal, axis=2)[:, :, -6].max((0, 1, 2)), cuts)
    return scores[:, :, ::2], alt[:, :, ::2], expected, cuts


def set_tally(rows, keep, cuts):
    """Independent membership calculation on the original weak scores for one cell."""
    ids = set(np.flatnonzero(keep))
    hits = []
    counts = []
    for j in (1, 2, 3):
        bg, target = [{i for i in ids if rows[i, y, 0] > cuts[0] or rows[i, y, j] > cuts[j]}
                      for y in (0, 1)]
        counts.extend(map(len, (target & bg, target - bg, bg - target, ids - target - bg)))
        hits.append((bg, target))
    extra = hits[1][1] - hits[0][1]
    return counts + [len(extra - hits[1][0]), len(extra & hits[1][0])]


def summarize(bg, target, keep):
    cols = []
    for j in range(3):
        b, t = bg[..., j], target[..., j]
        cols.extend((t & b, t & ~b, ~t & b, ~t & ~b))
    extra = target[..., 1] & ~target[..., 0]
    cols.extend((extra & ~bg[..., 1], extra & bg[..., 1]))
    return np.stack(cols, axis=-1) & keep[..., None, None]


def bootstrap(counts):
    # All even indices eligible for resampling, including zero contributors.
    # Each row carries the two arms and four offsets for one panel-index.
    grouped = counts[..., -2:].sum((1, 3))
    rng = np.random.default_rng(518)
    draws = np.zeros((2000, 2), dtype=np.int64)
    for panel in grouped:
        for i in range(0, 2000, 50):
            pick = rng.integers(len(panel), size=(50, len(panel)))
            draws[i:i+50] += panel[pick].sum(1)
    denom = draws.sum(1)
    print("undefined bootstrap draws", np.count_nonzero(denom == 0), "of", len(denom))
    if denom.min() > 0:
        print("absent fraction 95% interval", *np.percentile(draws[:, 0] / denom, [2.5, 97.5]))
    else:
        print("interval withheld")


def run(root, split):
    scores, alt, expected, cuts = load(root, split)
    votes = scores > cuts
    calls = votes[..., :1] | votes[..., 1:]
    bg, target = calls[:, :, :, 0], calls[:, :, :, 1]
    print(split, "weak views", bg[..., 0].size, "refusals 0")
    print("cell n | B H R each: both target_only bg_only neither | H-only: absent present on H background")
    tables = []
    for flag, label in enumerate(("unchanged", "replacement")):
        keep = alt == flag
        counts = summarize(bg, target, keep)
        totals = counts.sum(2).reshape(16, 14)
        tables.append(totals)
        print(label)
        for ix, (cell, row) in enumerate(zip(CELLS, totals, strict=True)):
            p, a, k = ix//8, (ix//4) % 2, ix % 4
            mask = keep[p, a]
            other = set_tally(scores[p, a, :, :, k, :], mask, cuts)
            np.testing.assert_array_equal(row, other)
            assert all(sum(row[j:j+4]) == mask.sum() for j in (0, 4, 8))
            print(cell, mask.sum(), *row)
        summary = totals.sum(0)
        print("all", 4*keep.sum(), *summary)
        groups = counts[..., -2:].any(axis=(1, 3, 4))
        print("groups with extras", groups.sum(), "of", keep[:, 0].sum())
        if not flag:
            den = sum(summary[-2:])
            print("absent fraction", summary[-2], "of", den, summary[-2]/den if den else "undefined")
            bootstrap(counts)

    for cell, row in zip(CELLS, tables[0]+tables[1], strict=True):
        for j, rule in enumerate(RULES):
            both, t, b, neither = row[4*j:4*j+4]
            assert both+t+b+neither == SIZES[split]//2
            assert (both+t, both+b) == expected[rule, cell]
        # Here U never fires, so all B decisions are included in H.
        assert sum(row[-2:]) == expected["H", cell][0] - expected["B", cell][0]
    print("set checks 32/32, published weak hit and background margins 48/48")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("split", choices=SIZES)
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    run(args.directory, args.split)


if __name__ == "__main__":
    main()
