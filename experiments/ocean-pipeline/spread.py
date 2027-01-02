"""Hold isolated cue energy constant and contaminate more history blocks. MIT."""
import argparse
from math import isqrt
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scenes import ARMS, SEEDS, generate
from detector import READERS, read
from groups import differences, draws
from render import render


def train(g, arm, m):
    # Subtract the old cue. The direct scene has no echoes to relocate.
    x = render(g, "direct", arm)
    old = 24 if arm == "soft" else g.loud
    for channel in (0, 1):
        pos = 2048+4*channel
        x[:, channel, pos] -= old
        x[:, channel, pos+1] += old
    cue = np.zeros_like(x[0])
    total = 24 if arm == "soft" else 144
    assert isqrt(m)**2 == m and total % isqrt(m) == 0
    amp = total//isqrt(m)
    for channel in (0, 1):
        starts = 2048 + 4*channel - 64*np.arange(m)
        cue[channel, starts] = amp
        cue[channel, starts+1] = -amp
    assert (cue**2).sum() == 4*total**2
    return x+cue


def measure(split):
    print(split, "pulses reader pairs difference D below8_n diff at8_n diff above8_n diff")
    paired = {}
    bases = {}
    for m in (1, 4, 9, 16):
        data = {reader: [] for reader in READERS}
        occupied = []
        for seed in SEEDS[split]:
            group = generate(seed)
            records = [train(group, arm, m) for arm in ARMS]
            assert np.array_equal(records[0][:, :, 2176:], records[1][:, :, 2176:])
            scans = [read(x, 2176, 2944) for x in records]
            for reader in READERS:
                data[reader].append(np.stack([s[reader] >= 0 for s in scans], axis=1))
            # The earliest block in memory starts at return_block - 16.
            blocks = np.minimum(m, 17-group.lag//64)
            occupied.append(blocks)
        bins = np.stack(occupied)
        for reader in READERS:
            hits = np.stack(data[reader])
            if reader == "fixed":
                assert np.array_equal(hits, bases.setdefault(reader, hits))
                assert np.array_equal(hits[:, :, 0], hits[:, :, 1])
            delta = hits[:, :, 0].astype(int)-hits[:, :, 1]
            parts = [(int(v.sum()), int(delta[v].sum())) for v in (bins < 8, bins == 8, bins > 8)]
            print(m, reader, delta.size, delta.sum(), f"{delta.mean():+.7f}",
                  *(n for pair in parts for n in pair))
            if reader == "median":
                paired[m] = differences(hits)
    change = paired[9]-paired[1]
    sampled = change[draws(len(change))].mean(1)/24
    lo, hi = np.percentile(sampled, (2.5, 97.5))
    print("median 9 minus 1", f"{change.mean()/24:+.7f}", f"{lo:+.7f}", f"{hi:+.7f}",
          "pass", int(10*change.sum() >= 24*len(change) and lo > 0))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=list(SEEDS))
    measure(parser.parse_args().split)
