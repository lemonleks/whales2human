"""Independent pulse assembly and scalar accounting for the fourth-click shift."""
from collections import Counter
from operator import index

import numpy as np
from scipy.signal import lfilter

import recount
import scenes


def _inject(x, packet, k, center):
    offsets, pulses = packet
    for ch, offset in enumerate(offsets):
        left = center + int(offset) - 18
        assert 512 <= left <= 4096 - 37
        x[ch, left:left + 37] += pulses[k, ch]


def rebuild(i, key, shift):
    """Make all 30 rows anew at 202 ms, with a 64-sample competing onset lag."""
    noise, target, jitter, cap, rival = (
        np.random.Generator(np.random.PCG64([key + j, i])) for j in range(5))
    sd = noise.uniform(.85, 1.15)
    a = noise.uniform(.12, .45)
    bg = lfilter([np.sqrt(1 - a*a)], [1., -a], noise.standard_normal((4, 4096)))
    amp, freq = noise.uniform(.06, .27), noise.uniform(.1, .45)
    bg += amp * np.sin(freq * np.arange(4096) + noise.uniform(-3, 3, (4, 1)))
    bg *= sd

    start = min(int(target.integers(620, 681)), 871 - int(cap.integers(62, 248)))
    pulse = scenes.waves(scenes.parameters(target, i))
    rival.integers(64, 129)  # Keep the original draw order under a fixed lag.
    other = scenes.waves(scenes.parameters(rival, int(rival.integers(2))))
    for k, offset in enumerate((64, 720, 1552, 2304 + index(shift), 3264)):
        _inject(bg, other, k, start + offset)

    # Direct schedules in milliseconds, including the four swaps.
    schedules = ((35, 80, 135), (65, 120, 165), (42, 90, 142), (58, 110, 158),
                 (35, 90, 135), (65, 110, 165), (42, 94, 142), (58, 106, 158))
    delta = jitter.integers(-16, 17, size=3)
    clocks = np.array([[start] + [start + round(ms*3232/200) + int(d)
                                 for ms, d in zip(row, delta)] + [start + 3232]
                       for row in schedules], dtype=np.int64)
    rows = np.empty((30, 4, 4096), dtype=np.float32)
    rows[0] = bg
    for r in range(1, 30):
        if r == 1:
            form, keep = 0, (0, 4)
        elif 6 <= r <= 25:
            form, omit = divmod(r - 6, 5)
            keep = [k for k in range(5) if k != omit]
        else:
            form, keep = r - (2 if r < 6 else 22), range(5)
        x = bg.copy()
        for k in keep:
            _inject(x, pulse, k, clocks[form, k])
        rows[r] = x
    return rows, clocks[:4].copy()


def check_rows(y, t, missing, truth):
    """Return two count dictionaries and the n by 2 mask of correct pairs."""
    n = len(y)
    assert y.shape == missing.shape == (n, 30)
    assert t.shape == (n, 30, 5) and truth.shape == (n, 4, 5)
    assert np.isin(y, (-2, -1, 0, 1, 2, 3)).all()
    assert np.isin(missing, range(6)).all() and np.array_equal(y == -2, missing > 0)
    paired = np.zeros((n, 2), dtype=bool)
    fields = [k for k in recount.HEADER[3:] if k not in ('lost', 'gained')]
    fields.extend(('partial_f4', 'partial_r4', 'partial_f', 'partial_r'))
    totals = []
    for family in range(2):
        counts = Counter()
        for b in range(n):
            labels = y[b].tolist()
            counts['background'] += int(labels[0] >= 0)
            counts['edges'] += int(labels[1] >= 0)
            state = ''
            for j, side in enumerate(('f', 'r')):
                form = 2*family + j
                state += recount.classify(form, side, labels, t[b], truth[b], counts)
                if labels[form + 2] == -2:
                    counts['partial_' + side] += 1
                    counts['partial_' + side + '4'] += int(missing[b, form + 2] == 4)
            counts[state] += 1
            counts[recount.CATEGORY.get(state, 'wrong')] += 1
            paired[b, family] = state == 'CC'
        assert sum(counts[k] for k in recount.HEADER[3:8]) == n
        assert counts['issued_f'] + counts['issued_r'] + counts['abstain'] == 2*n
        assert counts['pairs'] == paired[:, family].sum() == counts['CC']
        totals.append({k: int(counts[k]) for k in fields})
    return totals, paired


def audit_effects(y, t, missing, truth):
    """Paired B effects for P5 at +64 versus zero, expressed in points."""
    n = len(truth)
    assert n == 512 and y.shape == missing.shape == (2, n, 5, 30)
    assert t.shape == y.shape + (5,) and truth.shape == (n, 4, 5)

    def measures(k):
        labels = y[0, :, k]
        slots = missing[0, :, k]
        _, cc = check_rows(labels, t[0, :, k], slots, truth)
        partial = (labels[:, 4] == -2) & (slots[:, 4] == 4)
        false = (labels[:, [19, 24]] >= 0).sum(axis=1)
        return np.column_stack((partial, cc[:, 1], false)).astype(np.int8)

    # Orient the first effect as a reduction. Each group has two omission trials.
    delta = measures(4) - measures(0)
    delta[:, 0] *= -1
    scale = np.array([100., 100., 50.])
    rng = np.random.Generator(np.random.PCG64(72642101))
    totals = np.zeros((10000, 3), dtype=np.int64)
    for parity in (0, 1):
        block = delta[parity::2]
        ids = rng.integers(0, len(block), size=(10000, len(block)))
        totals += block[ids].sum(axis=1)

    ordered = np.sort(totals, axis=0)

    def limit(q):
        # Linear interpolation at q/40, keeping an integer numerator.
        left, part = divmod((len(ordered) - 1)*q, 40)
        num = (40 - part)*ordered[left] + part*ordered[left + 1]
        return num*scale/(40*n)

    omitted = np.array([np.delete(delta, i, axis=0).sum(axis=0) for i in range(n)])
    return np.column_stack((delta.sum(axis=0)*scale/n, limit(1), limit(39),
                            delta[::2].sum(axis=0)*scale/(n//2),
                            delta[1::2].sum(axis=0)*scale/(n//2),
                            omitted.min(axis=0)*scale/(n - 1),
                            omitted.max(axis=0)*scale/(n - 1)))
