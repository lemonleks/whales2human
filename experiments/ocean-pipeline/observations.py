"""Retain every planted and observed position, including unmatched arms. MIT."""
from dataclasses import dataclass
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from detector import read, READERS
from render import pair
from scenes import ARMS, WORLDS, SEEDS, generate, region


@dataclass(frozen=True)
class Observations:
    # Each array is indexed by group, trial and arm (soft, loud).
    truth: np.ndarray
    expected: np.ndarray
    when: np.ndarray
    echo: np.ndarray

    @property
    def hit(self):
        return self.when >= 0

    @property
    def exact(self):
        return self.truth & (self.when == self.expected)

    def partition(self):
        reflected = self.truth & (self.when == self.echo)
        parts = {"exact": self.exact, "echo": reflected,
                 "other": self.hit & ~(self.exact | reflected),
                 "miss": self.truth & ~self.hit, "empty": ~self.truth & ~self.hit}
        assert np.all(sum(x.astype(int) for x in parts.values()) == 1)
        return parts


def collect(split):
    records = {(world, r): [] for world in WORLDS for r in READERS}
    scales = []
    for seed in SEEDS[split]:
        g = generate(seed)
        scales.append(g.scale)
        for world in WORLDS:
            expected = np.repeat(g.times(world)[:, None], 2, axis=1)
            echo = expected+g.echo if world != "direct" else np.full_like(expected, -2)
            truth = np.stack([g.truth(world, a) for a in ARMS], axis=1)
            images = pair(g, world)
            scans = [read(x, *region(world)) for x in images]
            for reader in READERS:
                when = np.stack([s[reader] for s in scans], axis=1)
                records[world, reader].append((truth, expected, when, echo))
    out = {k: Observations(*(np.stack(v) for v in zip(*rows)))
           for k, rows in records.items()}
    for obs in out.values():
        obs.partition()
    return out, np.array(scales)
