"""Second implementation. No imports from the main simulation. MIT."""
import numpy as np


def source(seed):
    # Rebuild a shared scene as individual trial specifications.
    rng = np.random.default_rng(seed)
    scale = rng.integers(1, 3)
    loud = rng.integers(16, 21)*8
    gap = rng.integers(48, 97)
    draws = rng.integers(0, 100, 24)
    lag = rng.integers(384, 768, 24)
    level = rng.integers(2, 6, 24)*8
    shared = rng.integers(-1, 2, 98304).reshape(24, 4096)
    own = rng.integers(-2, 3, 196608).reshape(24, 2, 4096)
    return scale, loud, gap, draws, lag, level, shared, own


def waveform(spec, case, high):
    scale, loud, gap, draws, lag, level, shared, own = spec
    signal = np.empty_like(own)
    scheduled = lag + (3072 if case == "late" else 2048)
    present = draws < (50 if high and case == "positive" else 80)
    if case == "empty":
        present[:] = False
    for i in range(24):
        events = [(704, 1, 24), (2048, 0, loud if high else 24)]
        if present[i]:
            events.append((scheduled[i], 0 if case == "reverse" else 1, level[i]))
        for c in range(2):
            # Sum all impulses, then take the first difference of the complete row.
            pulse = np.zeros(4096, dtype=np.int64)
            for pos, lead, amp in events:
                j = pos if lead == c else pos+4
                pulse[j] += amp
                if case != "direct":
                    pulse[j+gap] += amp//4
            signal[i, c] = shared[i]+scale*own[i, c]+np.diff(pulse, prepend=0)
    return signal, present & (case != "reverse"), scheduled


def detect(x, late):
    begin = 3200 if late else 2176
    end = begin+768
    # Start with initially missing readings. Work backwards, overwriting
    # later block decisions if an earlier block contains an admissible pair.
    found = np.full((3, 24), -1, dtype=int)
    for left in range(end-64, begin-1, -64):
        past = x[:, :, left-1024:left].reshape(24, 2, 16, 64)
        powers = np.square(past).mean((1, 3))
        thresholds = (powers.mean(1), np.median(powers, axis=1), np.full(24, 9.))
        candidates = np.arange(left, left+64)
        good = x[:, 0, candidates+4] > x[:, 0, candidates-4]
        limits = np.array(thresholds)[:, :, None]*25
        allowed = np.broadcast_to(good, (3, 24, 64)).copy()
        for c, t in ((0, candidates+4), (1, candidates)):
            y = x[:, c, t]
            admissible = (y > 0) & (x[:, c, t-1] < y) & (x[:, c, t+1] <= y)
            allowed &= admissible & (y*y > limits)
        earliest = np.where(allowed, candidates, end).min(2)
        found = np.where(earliest < end, earliest, found)
    return found
