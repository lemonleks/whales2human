"""Render paired two-sensor records without resampling the background. MIT."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scenes import ARMS, WORLDS, region


def render(group, world, arm):
    """Samples are integers. The first sensor is 0 for A and 1 for B."""
    present = group.present(world, arm)
    x = group.noise.copy()
    rows = np.arange(len(x))

    def insert(first, time, height):
        for channel in (0, 1):
            t = time + 4*(channel != first)
            x[rows, channel, t] += height
            x[rows, channel, t+1] -= height
            if world != "direct":
                x[rows, channel, t+group.echo] += height//4
                x[rows, channel, t+group.echo+1] -= height//4

    insert(1, 704, 24)
    insert(0, 2048, group.loud if arm == "loud" else 24)
    insert(int(world != "reverse"), group.times(world), group.amplitude*present)
    return x


def pair(group, world):
    if world not in WORLDS:
        raise ValueError(world)
    soft, loud = (render(group, world, arm) for arm in ARMS)
    # Check every future sample on all trials with equal planting.
    same = group.present(world, "soft") == group.present(world, "loud")
    assert np.array_equal(soft[:, :, :2048], loud[:, :, :2048])
    assert np.array_equal(soft[same, :, 2176:], loud[same, :, 2176:])
    begin, end = region(world)
    assert 2048 + group.echo + 5 < begin
    assert np.all(group.times(world) >= begin)
    assert np.all(group.times(world) + group.echo + 5 < end)
    assert np.array_equal(soft[:, :, end:], loud[:, :, end:])
    # No DC offset is introduced, even with both reflected paths.
    assert np.array_equal(soft.sum(2), group.noise.sum(2))
    assert np.array_equal(loud.sum(2), group.noise.sum(2))
    return soft, loud
