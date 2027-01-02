"""Count contaminated blocks by explicit overlap, using the reference waveform. MIT."""
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reference


def audit(split, first, n):
    saved = (HERE / f"spread-{split}.txt").read_text().splitlines()
    changes = {}
    for index, m in enumerate((1, 4, 9, 16)):
        delta, counts = [], []
        for seed in range(first, first+n):
            spec = reference.source(seed)
            # Blank A by setting its high amplitude to zero. The direct null has no echoes.
            clean, _, t = reference.waveform((spec[0], 0, *spec[2:]), "direct", True)
            template = np.zeros((2, 4096), dtype=int)
            blocks = set(range(33-m, 33))
            for k in blocks:
                template[0, 64*k:64*k+2] = [1, -1]
                template[1, 64*k+4:64*k+6] = [1, -1]
            occupied = [len(set(range(v//64-16, v//64)) & blocks) for v in t]
            scores = []
            for magnitude in (24, 144):
                wave = clean + round(magnitude/np.sqrt(m))*template
                scores.append((reference.detect(wave, False) >= 0).astype(int))
            delta.append(scores[0]-scores[1])
            counts.append(occupied)
        difference = np.stack(delta).transpose(1, 0, 2)
        changes[m] = difference[1].mean(1)
        occupied = np.array(counts)
        for i, reader in enumerate(("mean", "median", "fixed")):
            d = difference[i]
            summary = [str(m), reader, str(n*24), str(d.sum()), f"{d.mean():+.7f}"]
            for mask in (occupied < 8, occupied == 8, occupied > 8):
                summary.extend((str(mask.sum()), str(d[mask].sum())))
            assert saved[1+index*3+i].split() == summary
    point = changes[9]-changes[1]
    rng = np.random.default_rng(721999)
    draws = [point[rng.integers(n, size=n)].mean() for _ in range(4000)]
    lo, hi = np.quantile(draws, [.025, .975])
    np.testing.assert_allclose(np.array(saved[-1].split()[4:7], float),
                               [point.mean(), lo, hi], rtol=0, atol=5.1e-8)
    print(split, "all 12 energy and occupancy rows and the paired interval agree")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    audit("dev", 721000, 24)
    audit("check", 722000, 80)
