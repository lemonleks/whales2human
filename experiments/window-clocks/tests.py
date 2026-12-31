"""Synthetic edge cases for the bounds and the timing controls."""
from fractions import Fraction as F
from itertools import accumulate
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from controls import singles, trains
from supplement import clip, stationary
from windows import bound, depth, H, incompatible, lag, TICK


def geometry():
    for radius in (20, 50):
        h = F(radius, 1435)
        threshold = 1600*(F(1, 5)+h)+radius+15*h
        assert lag(0, radius) == -h
        assert lag(threshold-TICK, radius) < F(1, 5)
        assert lag(threshold, radius) == F(1, 5)
        assert lag(threshold+TICK, radius) > F(1, 5)
        assert lag(5000, radius) == H
    field = [50.0]*1000
    assert depth(field, (65, 85), (60, 90), 5, 20) is not None
    assert depth(field, (65-TICK, 85), (60, 90), 5, 20) is None
    assert depth(field, (65, 85+TICK), (60, 90), 5, 20) is None
    field[850] = float("nan")
    assert depth(field, (65, 85), (60, 90), 5, 20) is None
    assert bound((field, field), (100, 102)) is None
    field[850] = 60
    assert stationary(field, (84, 85), 0, (60, 90), 5) == (55, 55)
    field[850] += 1e-6
    assert stationary(field, (84, 85), 0, (60, 90), 5) is None


def marks():
    w = F(10), F(11)
    args = F(1, 5), (0, 0), (1, 1)
    # Equality at the far end of both 1 ms uncertainty intervals.
    assert incompatible(w, F("10.198"), *args) == (False, False)
    assert incompatible(w, F("10.1979"), *args) == (True, False)
    assert incompatible(w, F("10.802"), *args) == (False, False)
    assert incompatible(w, F("10.8021"), *args) == (False, True)
    assert incompatible((10, 10), F(10), *args) == (True, True)
    rectangle = [(F(i), F(j)) for i, j in [(0, 0), (2, 0), (2, 2), (0, 2)]]
    assert clip(rectangle, lambda p: sum(p)-4) == [(2, 2)]
    assert not clip(rectangle, lambda p: sum(p)-5)
    assert set(clip(rectangle, lambda p: p[0]-1)) == {(1, 0), (2, 0), (2, 2), (1, 2)}


def patterns():
    assert singles([(0, 0), (0, 1), (1, 1), (2, 2)]) == [(2, 2)]
    def keep(gaps, guard=()):
        times = list(accumulate(gaps, initial=0))
        return trains(times, 1000, guard)[1]
    assert keep([996, 1004]*4) == []  # exactly 4 ms population SD
    assert keep([995, 1005]*4) == [0]
    assert keep([995, 1005]*4, [(8000, 8001)]) == []
    assert keep([995, 1005]*4, [(8001, 8002)]) == [0]
    for endpoint in (200, 3000):
        assert keep([endpoint]+[500]*7) == []
    for interior in (201, 2999):
        assert keep([interior]+[500]*7) == [0]


if __name__ == "__main__":
    geometry()
    marks()
    patterns()
    print("Synthetic geometry, marks and timing checks passed")
