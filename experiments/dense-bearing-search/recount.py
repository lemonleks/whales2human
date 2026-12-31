"""Recount from peak traces alone. Pass the directory produced by run.py --trace."""
import argparse
from pathlib import Path

import numpy as np

F = 4096
OFFSETS = np.arange(4) * 1024
READERS = ("full", "three", "four", "five")


def rank(t, p):
    """Build right-closed frames and sort all eight frames together after each cap."""
    assert t.ndim == 1 and t.shape == p.shape and np.all(t[1:] >= t[:-1])
    assert np.isfinite(p).all() and (p >= 0).all()
    out = np.zeros((4, 4, 128))
    for g, offset in enumerate(OFFSETS):
        bins = (t.astype(np.int64) - offset - 1) // F
        keep = (bins >= 0) & (bins < 135)
        rows = bins[keep]
        sizes = np.bincount(rows, minlength=135)
        frames = np.zeros((135, max(5, sizes.max())))
        cols = np.arange(len(rows)) - (sizes.cumsum() - sizes)[rows]
        frames[rows, cols] = p[keep]
        frames.sort(axis=1)
        for r, k in enumerate((frames.shape[1], 3, 4, 5)):
            w = np.lib.stride_tricks.sliding_window_view(frames[:, -k:], 8, axis=0)
            out[r, g] = np.sort(w.reshape(128, -1), axis=1)[:, -5]
    assert np.array_equal(out[0], out[3])
    assert (out[1] <= out[2]).all() and (out[2] <= out[0]).all()
    return out


def read(root, split, n):
    views = range(4 if split else 1)
    scores = np.empty((4, len(views), n, 4, 128, 4))  # reader, view, stream, grid, tick, beam
    meta = []
    for i in range(n):
        with np.load(root / f"{split}-{i}.npz", allow_pickle=False) as z:
            for v in views:
                for b in range(4):
                    scores[:, v, i, :, :, b] = rank(z[f"t{v}_{b}"], z[f"p{v}_{b}"])
            if split:
                meta.append([z[key] for key in ("times", "labels", "target", "rival")])
    return scores, tuple(map(np.stack, zip(*meta)))


def suppress(raw):
    keep = raw.copy()
    for j in range(127):
        keep[..., j+1:j+8] &= ~keep[..., j:j+1]
    return keep


def calibrate(top):
    values = np.unique(top[top > 0])
    values = np.append(values, np.nextafter(values.max(initial=0.), np.inf))

    def count(i):
        return int(suppress(top >= values[i]).sum())

    lo, hi = -1, len(values) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if count(mid) <= 512:
            hi = mid
        else:
            lo = mid
    assert count(hi) <= 512 and (lo < 0 or count(lo) > 512)
    return values[hi], count(hi), count(lo) if lo >= 0 else None


def main(root):
    fits = [calibrate(x.max(-1)) for x in read(root, 0, 128)[0]]
    for name, (cut, alarms, lower) in zip(READERS, fits):
        print(name, "threshold", float(cut), "alarms", alarms, "next lower", lower)
    full_cut = fits[0][0]
    x, (centers, labels, target, rival) = read(root, 1, 256)
    assert centers.shape == (256, 8, 5) and (np.sort(labels, axis=1) == np.arange(8)).all()
    assert ((target >= 0) & (target < 4)).all()
    assert np.array_equal(rival >= 0, (labels & 2) != 0)
    frames = (centers[:, None] + 424 - OFFSETS[None, :, None, None]) // F
    packed = (frames[..., 3:] == frames[..., :-3]).any(-1)
    five_together = frames[..., 0] == frames[..., 4]
    dense_pair = np.broadcast_to((labels[:, None] & 6) == 6, packed.shape)
    assert (dense_pair.sum((1, 2)) == 8).all()
    # The first two grid cutoffs at or after the fifth center are exactly the timely ones.
    clock = OFFSETS[:, None] + F * np.arange(8, 136)
    lag = clock[None, :, None, :] - centers[:, None, :, -1, None]
    timely = (lag >= 0) & (lag < 2*F)
    assert (timely.sum(-1) == 2).all()
    tick = np.nonzero(timely)[-1].reshape(256, 4, 8, 2)
    i, g = np.ogrid[:256, :4]
    pos = (i[..., None, None], g[..., None, None], tick)
    truth = target[:, None, :, None]
    good, costs, lost = [], [], []
    for r, name in enumerate(READERS):
        top, winner = x[r].max(-1), x[r].argmax(-1)
        alarm = np.where(suppress(top >= fits[r][0]), winner, -1)
        hit, shadow = [(view[pos] == truth).any(-1) for view in alarm[:2]]
        good.append(hit & ~shadow)
        costs.append((alarm[2] >= 0).sum((1, 2)) / 4)
        print(name, "hits / paired", hit.sum(), good[-1].sum(), "dense overlap",
              hit[dense_pair].sum(), good[-1][dense_pair].sum(), "all-switched / noise alarms",
              (alarm[2:] >= 0).sum((1, 2, 3)), "mixed hits", (hit.any(1) != hit.all(1)).sum())

        shared = np.where(suppress(top >= full_cut), winner, -1)
        ph, sh = [(view[pos] == truth).any(-1) for view in shared[:2]]
        print(name, "dense overlap paired at full threshold", (ph & ~sh & dense_pair).sum())
        crosses = (x[r, 0][pos + (truth,)] >= full_cut).any(-1)
        if r == 0:
            base = shared
            full = crosses
            selection = full & ~((winner[0][pos] == truth) & (top[0][pos] >= full_cut)).any(-1)
        lost.append(full & ~crosses)
        print(name, "shared threshold, differing emission ticks / bearings by view",
              ((base >= 0) != (shared >= 0)).sum((1, 2, 3)),
              ((base >= 0) & (shared >= 0) & (base != shared)).sum((1, 2, 3)))
        for group, mask in (("all", np.ones_like(full)), ("dense overlap", dense_pair),
                            ("dense overlap with all five together", dense_pair & five_together)):
            print(group, "full crossing / full selection losses / storage losses / of which packed",
                  (full & mask).sum(), (selection & mask).sum(), (lost[r] & mask).sum(),
                  (lost[r] & packed & mask).sum())
        print("dense overlap storage and full selection both lost",
              (dense_pair & lost[r] & selection).sum())

    diff = (good[0].astype(int) - good[1]) * dense_pair
    print("full only / three only", (diff > 0).sum(), (diff < 0).sum())
    draws = np.random.default_rng(51883108).integers(256, size=(10000, 256))
    for metric, y in (("gain", diff.sum((1, 2)) / 8), ("alarm excess", costs[1] - costs[0])):
        loo = (y.sum() - y) / 255
        print(metric, y.mean(), "95% interval", np.percentile(y[draws].mean(1), (2.5, 97.5)),
              "leave-one-out", loo.min(), loo.max())

    # Descriptive checks added after the first recount. Indices are zero-based.
    for s, h, j in ((0, 0, 0), (7, 0, 3), (21, 2, 0), (191, 0, 1)):
        b = target[s, j]
        ticks = tick[s, h, j]
        ends = OFFSETS[h] + (ticks + 8) * F
        print("stream / offset / event", s, OFFSETS[h], j,
              "target / rival", b, rival[s, j], "centers", centers[s, j],
              "frames", frames[s, h, j], "cutoffs", ends)
        print("success by grid (rows) and reader (columns)", np.stack(good, -1)[s, :, j].astype(int))
        with np.load(root / f"1-{s}.npz", allow_pickle=False) as z:
            t, p = z[f"t0_{b}"], z[f"p0_{b}"]
        for k, end in zip(ticks, ends):
            above = (t > end - 8*F) & (t <= end) & (p >= full_cut)
            print("tick", end, "positive scores by bearing, full / three / four", x[:3, 0, s, h, k],
                  "target peaks above full threshold (center, frame, score)",
                  [(int(t0)-425, int(t0-OFFSETS[h]-1)//F, float(p0))
                   for t0, p0 in zip(t[above], p[above])])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path)
    main(parser.parse_args().trace)
