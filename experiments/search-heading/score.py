"""T-480. Forecast just B's turn. All shared times are integer nanoseconds."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.special import expit

S = 1_000_000_000
# Year, deployment, tag suffixes and centiseconds to add to the second clock.
PAIRS = [(14, '119', 'ab', 187017), (15, '061', 'bc', 383384),
         (15, '078', 'ac', 246684), (15, '090', 'ab', 144972),
         (15, '091', 'ab', 201147)]
RELEASE = {'119a': 33470, '119b': 31620, '061b': 26830, '078a': 35600,
           '090b': 32485}


def checked(root, name):
    manifest = Path(__file__).with_name('files.sha256')
    pins = {f: h for h, f in map(str.split, manifest.read_text().splitlines())}
    with (root / name).open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != pins[name]:
            raise ValueError(f'Unexpected input: {name}')
    return root / name


def clicks(root, pairs):
    data = {f'"sw{year}_{day}{tag}"'.encode(): []
            for year, day, tags, _ in pairs for tag in tags}
    with checked(root, 'clall.txt').open('rb') as stream:
        next(stream)
        for line, row in enumerate(stream, 2):
            _, t, key, z = row.split()
            if key in data:
                data[key].append((round(float(t)*S), line, float(z)))
    return {k.decode()[-5:-1]: v for k, v in data.items()}


def common_ends(a, b, tol=3_000_000):
    """Times by which both five-click runs are complete, even if lag changes."""
    ga, gb = np.diff(a), np.diff(b)
    ends = []
    left = b.searchsorted(a[:-4] - 3*S)
    right = b.searchsorted(a[:-4] + 3*S, 'right').clip(max=len(b)-4)
    for k in range(max(0, (right-left).max())):
        i = np.flatnonzero(left + k < right)
        j = left[i] + k
        for h in range(4):
            keep = np.abs(ga[i+h] - gb[j+h]) <= tol
            i, j = i[keep], j[keep]
        ends.extend(np.maximum(a[i+4], b[j+4]))
    return np.unique(np.array(ends, dtype=np.int64))


def wrap(x):
    return (x + 180) % 360 - 180


class Tag:
    def __init__(self, root, year, name, rows, offset):
        self.name, self.offset = name, offset
        m = loadmat(checked(root, f'S06/sw{year}_{name}prh10.mat'),
                    variable_names=['p', 'pitch', 'head', 'fs'], squeeze_me=True)
        end = (RELEASE[name]-30)*10 if name in RELEASE else None
        self.z, self.pitch, self.head = (m[k][:end] for k in ('p', 'pitch', 'head'))
        if m['fs'] != 10 or not np.isfinite([self.z, self.pitch, self.head]).all():
            raise ValueError(f'Check sensor coverage on {name}')
        times, lines, depths = map(np.array, zip(*rows))
        pos = times // (S//10)
        use = (pos >= 0) & (pos < len(self.z)) & np.isfinite(depths)
        error = np.median(abs(self.z[pos[use]] - depths[use]))
        if not error <= 2:
            raise ValueError(f'Check clock on {name}: depth discrepancy {error}')
        print(name, 'marks', len(rows), 'depth checks', use.sum(), 'median m', round(error, 4))
        self.times, inds = np.unique(times + offset, return_index=True)
        gap = np.diff(self.times, prepend=-10*S)
        ok = (gap >= 280_000_000) & (gap <= 1_500_000_000)
        self.at, self.gaps, self.lines = self.times[ok], gap[ok], lines[inds[ok]]
        print(name, 'duplicate times', len(rows)-len(inds), 'regular gaps', ok.sum())
        self.stop = offset + len(self.z)*(S//10)

    def pace(self, u):
        a, b, c = self.at.searchsorted([u-20*S, u-10*S, u], 'right')
        if b-a < 6 or c-b < 6 or self.at[b-1] < u-12*S or self.at[c-1] < u-2*S:
            return None
        return np.median(self.gaps[a:b])/S, np.median(self.gaps[b:c])/S, self.lines[c-1]

    def state(self, t):
        i = (t-self.offset) // (S//10)
        if i < 159 or i >= len(self.z):
            return None
        # Rows at cutoff and five and fifteen seconds earlier.
        ticks = i - np.array([0, 50, 150])[:, None] - np.arange(10)
        z = self.z[ticks].mean(axis=1)
        pitch = np.degrees(self.pitch[ticks[0]].mean())
        head = np.angle(np.exp(1j*self.head[ticks]).mean(axis=1), deg=True)
        return z, pitch, head


@dataclass
class Turn:
    day: str
    a: str
    b: str
    t: int
    line_a: int
    line_b: int
    pace_a: float
    pace_b: float
    gap: float
    prior: float
    change: float
    end_pitch: float
    features: tuple


def sample(tags, delay=5, error=0, wide=False, report=False):
    first, second = tags
    day = first.name[:3]
    ends = common_ends(first.times, second.times, 6_000_000 if wide else 3_000_000)
    audit, result = Counter(), []
    start = (second.offset + 10*S-1) // (10*S) * (10*S)
    for t in range(start, min(first.stop, second.stop), 10*S):
        u = t-delay*S
        audit['grid'] += 2
        lo, hi = (u-80*S, u+30*S) if wide else (u-50*S, u)
        if ends.searchsorted(lo) < ends.searchsorted(hi, 'right'):
            audit['shared'] += 2
            continue
        p1, p2 = first.pace(u), second.pace(u)
        if not p1 or not p2:
            audit['pace'] += 2
            continue
        for a, b, pa, pb in [(first, second, p1, p2), (second, first, p2, p1)]:
            sa, sb = a.state(u), b.state(t)
            if not sa or not sb:
                audit['history'] += 1
                continue
            za, pitch_a, ha = sa
            zb, pitch_b, hb = sb
            if min(za[0], zb[0]) < 100:
                audit['depth'] += 1
                continue
            if max(abs(pitch_a), abs(pitch_b)) > 45:
                audit['tilt'] += 1
                continue
            # Rotate one instrument consistently, whichever role it plays.
            ha += error if a is second else 0
            hb += error if b is second else 0
            delta = wrap(ha[0]-hb[0])
            gap, side = abs(delta), np.sign(delta)
            if not 20 <= gap <= 160:
                audit['gap'] += 1
                continue
            prior = abs(wrap(ha[0]-hb[1])) - gap
            x = [gap, prior, za[0], zb[0], abs(za[0]-zb[0]), pitch_a, pitch_b,
                 np.log(pa[0]), np.log(pb[0]), np.log(pb[1])]
            for z, head in [(za, ha), (zb, hb)]:
                x.extend(side*wrap(head[0]-head[1:]))
                x.extend((z[0]-z[1:]) / [5, 15])
            after = b.state(t+10*S)
            if not after:
                audit['missing'] += 1
                continue
            final = after[2][0] + (error if b is second else 0)
            change = gap - abs(wrap(ha[0]-final))
            result.append(Turn(day, a.name, b.name, t//S, pa[2], pb[2], pa[1],
                               pb[1], gap, prior, change, after[1], tuple(x)))
    if report:
        print(day, 'shared end times', len(ends), dict(audit), 'scored', len(result),
              'intervals', len({r.t for r in result}))
    assert 2*audit['grid'] == sum(audit.values()) + len(result)
    return result


def weights(days):
    _, ids, n = np.unique(days, return_inverse=True, return_counts=True)
    return 1 / (len(n)*n[ids])


def logistic(x, y, days, test):
    """Newton iteration. Mean training loss, with each date weighted equally."""
    w = weights(days)
    center = w @ x
    scale = np.sqrt(w @ (x-center)**2)
    scale[scale < 1e-12] = 1
    design = np.column_stack([np.ones(len(x)), (x-center)/scale])
    penalty = np.diag([0] + [0.02]*x.shape[1])
    beta = np.zeros(design.shape[1])
    for _ in range(50):
        p = expit(design @ beta)
        grad = design.T @ (w*(p-y)) + penalty @ beta
        if max(abs(grad)) < 1e-11:
            return expit(beta[0] + ((test-center)/scale) @ beta[1:])
        curvature = (design.T * (w*p*(1-p))) @ design + penalty
        beta -= np.linalg.solve(curvature, grad)
    raise ArithmeticError('Logistic model did not converge')


def match(a, b):
    # Medians are in seconds, with half-nanosecond resolution.
    a, b = (np.rint(g*2*S).astype(np.int64) for g in (a, b))
    return (10*np.maximum(a, b) <= 11*np.minimum(a, b)).astype(float)


def score(rows, later=False, plant=False):
    days = np.array([r.day for r in rows])
    x = np.array([r.features for r in rows])
    y = np.array([float(r.change > 0) for r in rows])
    a = np.array([r.pace_a for r in rows])
    b = np.array([r.pace_b for r in rows])
    m = match(a, b)
    if plant:
        # Replace 20% of answers with the match flag in expectation.
        y = .8*y + .2*m
    p, q = np.zeros_like(y), np.zeros_like(y)
    for d in (['091'] if later else np.unique(days)):
        test = days == d
        for target, out in [(y, p), (m, q)]:
            out[test] = logistic(x[~test], target[~test], days[~test], x[test])
    keep = days == '091' if later else np.ones(len(rows), bool)
    return ([r for r, k in zip(rows, keep) if k], days[keep], y[keep],
            a[keep], b[keep], m[keep], p[keep], q[keep])


def summary(scored, details=False, path=None, plant=False):
    rows, days, y, a, b, m, p, q = scored
    r = p*(1-p)*(m-q)
    updated = p + .4*r
    base = (y-p)**2
    if plant:
        base += y*(1-y)  # Expected binary loss under replacement.
    saving = .4*r*(2*(y-p) - .4*r)
    w = weights(days)
    gain = 100*(w @ saving)/(w @ base)
    print(f'n={len(y)} Brier {w@base:.9f} -> {w@(base-saving):.9f}, saved {gain:+.5f}%')
    if path:
        with path.open('w', newline='', encoding='utf8') as out:
            writer = csv.writer(out)
            writer.writerow([k for k in vars(rows[0]) if k != 'features'] +
                            ['closer', 'match', 'p', 'q', 'updated', 'base_loss', 'cue_loss'])
            for i, row in enumerate(rows):
                writer.writerow([v for k, v in vars(row).items() if k != 'features'] +
                                [int(y[i]), int(m[i]), p[i], q[i], updated[i],
                                 base[i], base[i]-saving[i]])
    if details:
        for day in np.unique(days):
            use = days == day
            print(day, 'n', use.sum(), 'closer/matched and closer/unmatched',
                  *[f'{int(y[g].sum())}/{g.sum()}' for g in (use & (m==1), use & (m==0))],
                  f'loss {base[use].mean():.9f} -> {(base-saving)[use].mean():.9f}',
                  'better', (saving[use] > 0).sum())
        print('better/worse/tie', (saving > 0).sum(), (saving < 0).sum(), (saving == 0).sum())
        print('steep endpoint', sum(abs(row.end_pitch)>45 for row in rows))
        subset = np.array([row.prior <= 0 for row in rows])
        v = weights(days[subset])
        print('not already closing', subset.sum(), 'saved %.5f%%' %
              (100*(v @ saving[subset])/(v @ base[subset])))
        slope, cost = w @ (r*(y-p)), w @ (r*r)
        best = np.clip(slope/cost, 0, 1)
        print(f'slope/2 {slope:.10f} cost {cost:.10f}, best weight {best:.6f}',
              'saves %.6f%%' % (100*best*(2*slope-best*cost)/(w @ base)))
        print('rotations as good', rotations(rows, a, b, p, q, y, w, w@saving), '/ 999')
    return gain


def rotations(rows, a, b, p, q, y, w, observed):
    groups = defaultdict(list)
    for i, row in enumerate(rows):
        groups[row.a, row.t//600].append(i)
    rng = np.random.default_rng(480)
    count = 0
    for _ in range(999):
        decoy = a.copy()
        for indices in groups.values():
            decoy[indices] = np.roll(a[indices], rng.integers(len(indices)))
        step = .4*p*(1-p)*(match(decoy, b)-q)
        count += w @ (step*(2*(y-p)-step)) >= observed-1e-15
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--later', action='store_true')
    parser.add_argument('--rows', type=Path)
    args = parser.parse_args()
    pairs = PAIRS if args.later else PAIRS[:-1]
    marks = clicks(args.root, pairs)
    variants = {'primary': {'report': True}, 'delay': {'delay': 10}, 'wide': {'wide': True},
                '-10 degrees': {'error': -10}, '+10 degrees': {'error': 10}}
    samples = defaultdict(list)
    for year, day, names, offset in pairs:
        tags = [Tag(args.root, year, day+n, marks[day+n], shift)
                for n, shift in zip(names, [0, offset*(S//100)])]
        for name, options in variants.items():
            samples[name].extend(sample(tags, **options))
    rows = samples.pop('primary')
    summary(score(rows, args.later), True, args.rows)
    if not args.later:
        for _, day, _, _ in pairs:
            print('omit', day, end=' ')
            summary(score([r for r in rows if r.day != day]))
        print('plant', end=' ')
        summary(score(rows, plant=True), plant=True)
    for name, data in samples.items():
        print(name, end=' ')
        summary(score(data, args.later))


if __name__ == '__main__':
    main()
