"""Second implementation. Use #4475 features and exact fractions, then compare in memory."""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
import hashlib
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / 'before-dive'
if hashlib.sha256((PARENT/'reference.py').read_bytes().replace(b'\r\n', b'\n')).hexdigest() != (
        '3e2b9978d1695da6999457167c2c68708dcde8cb3484e0e4fd3104fc79ea0b02'):
    raise ValueError('Check #4475 reference version')
sys.path.insert(0, str(PARENT))
import reference as old

# Independent grouping from the pre-score UTC metadata, expressed as tag days.
IDS = ('05_196 05_199 08_152 09_141 09_142 09_153 09_160 10_147 10_149 '
       '10_150 16_126 16_130 16_131 16_134 16_135 16_136 17_179 17_180 17_182 '
       '17_184 17_186 17_188 17_191 19_241 19_243 19_244 19_245 19_248 19_250 '
       '19_253 19_254 19_255 19_259').split()
JOIN = {14: 13, 15: 13, 25: 24, 26: 24, 30: 29, 31: 29}
avg = old.average


class Recount:
    def __init__(self, tracks, entry, separate=False, pre=False):
        self.tracks, self.entry = tracks, entry
        self.labels = ['sw'+IDS[d if separate else JOIN.get(d, d)] for d in range(33)]
        self.days = [self.labels[x.day] for x in tracks]
        self.mark, self.pool = [], []
        for j, x in enumerate(tracks):
            # Candidate minute at the forecast clock. Check every coverage gap directly.
            last = len(x.p)
            if pre and any(x.ship):
                last = int(np.flatnonzero(x.ship)[0])
            controls = []
            for t in range(32, last-(15 if entry else 18)):
                if not x.feature.phase[t-2]:
                    continue
                if entry and x.feature.phase[t] != old.SURFACE:
                    continue
                if not np.all(np.isfinite(x.p[t-32:t+(16 if entry else 19)])):
                    continue
                if any(start < t-1 and end >= t-32 for start, end in x.events):
                    continue
                k = t if entry else t-2
                if any(t-1 <= start < t for start, end in x.events):
                    self.mark.append((j, k))
                else:
                    controls.append(k)
            self.pool.append(np.array(controls, int))

    @lru_cache(None)
    def obs(self, m):
        j, k = m
        if self.entry:
            return F(int(any(z >= 200 for z in self.tracks[j].p[k+1:k+16])))
        return self.tracks[j].net(k+2)

    @lru_cache(None)
    def candidates(self, m, prior):
        j, k = m
        result = []
        for h, row in enumerate(self.tracks):
            if (prior and j != h) or (not prior and self.days[h] == self.days[j]):
                continue
            grid = self.pool[h]
            if prior:
                grid = grid[(grid <= k-54) & (row.feature.cycle[grid] != row.feature.cycle[k])]
            keep, rest = old.match(self.tracks[j], k, row, grid, trend=True)
            selected = old.choose(row, grid[keep], self.tracks[j].feature.age[k], rest)
            for bunch in selected:
                result.append([(h, q) for q in bunch])
        return result

    @lru_cache(None)
    def profile(self, m):
        groups = defaultdict(list)
        for group in self.candidates(m, False):
            day = self.days[group[0][0]]
            groups[day].append(avg(self.obs(v) for v in group))
        return {d: (len(w), avg(w)) for d, w in groups.items()}

    @lru_cache(None)
    def base(self, m, excluded):
        eligible = [v for k, v in self.profile(m).items() if k not in excluded]
        if len(eligible) >= 3 and sum(n for n, val in eligible) >= 10:
            return avg(v for n, v in eligible)

    @lru_cache(None)
    def earlier(self, m, exclude, require):
        pooled = []
        for seq in self.candidates(m, True):
            keep = [u for u in seq if self.base(u, exclude) is not None and
                    (not require or self.earlier(u, exclude, False))]
            if keep:
                pooled.append(keep)
        return pooled

    @lru_cache(None)
    def learn(self, exclude):
        values = defaultdict(list)
        for m in self.mark:
            d = self.days[m[0]]
            if d in exclude:
                continue
            mu = self.base(m, exclude)
            if mu is not None:
                values[d].append(self.obs(m)-mu)
        if len(values) >= (1 if self.entry else 8):
            return avg(avg(x) for x in values.values()), len(values)

    def evaluate(self, omit=frozenset(), twice=False, calendar=False):
        if calendar:
            omit = frozenset(d for d in self.days if d.startswith('sw19'))
        records = []
        paired = defaultdict(list)
        for m in self.mark:
            d = self.days[m[0]]
            if (d in omit) != calendar:
                continue
            fit = self.learn(omit | {d})
            if fit is None or self.base(m, omit) is None:
                continue
            b, ntrain = fit

            def loss(v, change):
                mu = self.base(v, omit)
                if self.entry:
                    change = min(1-mu, max(-mu, change))
                delta = self.obs(v)-mu
                return delta*delta - change*(2*delta-change)

            a, z = loss(m, 0), loss(m, b)
            controls = self.earlier(m, omit, twice)
            c = None
            if controls:
                before, after = [avg(avg(loss(v, h) for v in seq) for seq in controls)
                                 for h in (0, b)]
                c = before-after
                paired[d].append(((a+before)/2, (z+before)/2, (a+after)/2))
            records.append((d, ntrain, self.obs(m), b, a, z, z if controls else a, c))
        return records, [avg(avg(x[j] for x in values) for values in paired.values())
                         for j in range(3)] if paired else []

    def clear(self):
        for f in (self.obs, self.candidates, self.profile, self.base, self.earlier, self.learn):
            f.cache_clear()


def main(path):
    tracks = list(old.load(path))
    # No import of the first program in the independent selection or scoring methods.
    sys.path.insert(0, str(HERE))
    import score
    m, c = score.read(path)
    mapping = score.blocks(m)
    count = 0
    for entry in (False, True):
        raw = score.roster(m, c, entry)
        for variant in (['utc', 'ship'] if entry else ['parent', 'utc', 'ship']):
            independent = Recount(tracks, entry, variant == 'parent', variant == 'ship')
            expected = raw[raw.pre] if variant == 'ship' else raw
            groups = {k:k for k in mapping} if variant == 'parent' else mapping
            first = score.Forecast(expected, groups, entry)
            assert len(independent.mark) == len(first.targets)
            assert sum(map(len, independent.pool)) == len(expected)-len(first.targets)
            checks = [(frozenset(), False, False)]
            if variant == 'utc':
                checks += [(frozenset(), False, True), (frozenset(), True, False)]
                checks += [(frozenset({day}), twice, False) for day in first.keys
                           for twice in (False, True)]
            n = 0
            for omit, twice, calendar in checks:
                x, paired = independent.evaluate(omit, twice, calendar)
                y = first.evaluate(omit, calendar, twice)
                assert len(x) == len(y)
                for left, right in zip(x, y):
                    assert left[:2] == right[:2]
                    for u, v in zip(left[2:], right[2:]):
                        assert (u is None and v is None) or abs(float(u)-v) < 1e-12
                n += len(x)
                if entry and variant == 'utc' and not omit and not calendar:
                    print('balanced exact scores', 1+int(twice), *(f'{float(u):.9f}' for u in paired))
            print('entry' if entry else 'movement', variant, 'fits', len(checks), 'target records', n)
            count += n
            independent.clear()
            first.clear()
    print('All', count, 'target records agree within 1e-12, including repeated refits.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    main(sys.argv[1])
