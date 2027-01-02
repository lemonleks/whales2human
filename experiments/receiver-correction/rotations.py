"""Series are the votes. Keep fixed targets when cycling the references."""
import numpy as np
from transfer import score


def estimates(samples):
    n = len(samples)
    if n == 0:
        return None
    own = np.stack([score(s, s.d[0]) for s in samples])
    out = {'n': n, 'later': sum(len(s.d) - 1 for s in samples),
           'medians': np.median(own, axis=0), 'wins': (own[:, :, 2] > 0).sum(axis=0)}
    if n > 1:
        omitted = np.stack([np.median(np.delete(own[:, :, 2], j, axis=0), axis=0)
                            for j in range(n)])
        out['range'] = np.stack([omitted.min(axis=0), omitted.max(axis=0)], axis=1)
    if n >= 3:
        rotations = []
        for r in range(1, n):
            gains = [score(s, samples[(i + r) % n].d[0])[:, 2] for i, s in enumerate(samples)]
            rotations.append(np.median(gains, axis=0))
        out['placebo'] = np.median(rotations, axis=0)
        out['excess'] = out['medians'][:, 2] - out['placebo']
        out['as_good'] = 1 + np.sum(np.array(rotations) >= out['medians'][:, 2], axis=0)
    return out


def verdict(panels):
    if any(p is None or 'excess' not in p for p in panels):
        return 'insufficient'
    return ('pass' if all(p['medians'][0, 2] > 0 and p['excess'][0] > 0 for p in panels)
            else 'fail')
