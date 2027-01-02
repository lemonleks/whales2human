"""One draw per synthetic group, reused in every paired comparison. MIT."""
from dataclasses import dataclass

import numpy as np


SEEDS = {"dev": range(721000, 721024), "check": range(722000, 722080)}
TRIALS, SAMPLES = 24, 4096
WORLDS = ("null", "positive", "empty", "late", "direct", "reverse")
ARMS = ("soft", "loud")
assert set(SEEDS["dev"]).isdisjoint(SEEDS["check"])


@dataclass(frozen=True)
class Group:
    seed: int
    scale: int
    loud: int
    echo: int
    assignment: np.ndarray
    lag: np.ndarray
    amplitude: np.ndarray
    noise: np.ndarray

    def present(self, world, arm):
        if world not in WORLDS or arm not in ARMS:
            raise ValueError((world, arm))
        limit = 50 if (world, arm) == ("positive", "loud") else 80
        return self.assignment < (0 if world == "empty" else limit)

    def truth(self, world, arm):
        # The reversed return is a real wave with the wrong delay for B.
        return self.present(world, arm) & (world != "reverse")

    def times(self, world):
        return 2048 + self.lag + (1024 if world == "late" else 0)


def generate(seed):
    if not any(seed in roster for roster in SEEDS.values()):
        raise ValueError("Seed outside both rosters")
    draw = np.random.Generator(np.random.PCG64(seed)).integers
    scale = int(draw(1, 3))
    loud = 8*int(draw(16, 21))
    echo = int(draw(48, 97))
    assignment = draw(0, 100, TRIALS)
    lag = draw(384, 768, TRIALS)
    amplitude = 8*draw(2, 6, TRIALS)
    common = draw(-1, 2, (TRIALS, SAMPLES))
    noise = common[:, None] + scale*draw(-2, 3, (TRIALS, 2, SAMPLES))
    for x in (assignment, lag, amplitude, noise):
        x.setflags(write=False)
    return Group(seed, scale, loud, echo, assignment, lag, amplitude, noise)


def region(world):
    if world not in WORLDS:
        raise ValueError(world)
    start = 2176 + (1024 if world == "late" else 0)
    return start, start + 768
