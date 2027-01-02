"""T-480. Rebuild the sample and both fits after the published 119b sign check."""
import runpy
import sys
from copy import copy
from pathlib import Path

from scipy.io import loadmat


HERE = Path(__file__).resolve().parent
score = runpy.run_path(str(HERE / 'score.py'))
repair = runpy.run_path(str(HERE.parent / 'compass-repair' / 'repair.py'))['repair']


def collect(root):
    """Keep the published tag records available for the clock replay."""
    pairs = score['PAIRS']
    clicks = score['clicks'](root, pairs)
    samples, records = {}, {}
    for year, day, names, lag in pairs:
        tags = [score['Tag'](root, year, day+k, clicks[day+k], shift)
                for k, shift in zip(names, [0, lag*10**7])]
        records[day] = tags
        samples[day] = score['sample'](tags)
        if day == '119':
            first, second = tags
            if second.name != '119b':
                raise ValueError('Check April 29 deployment order')
            path = score['checked'](root, 'S06/sw14_119bprh10.mat')
            for axis in ('mag', 'acc'):
                data = loadmat(path)
                _, miss, angle = repair(data, axis)
                print(axis, 'frame residual and original angle error (rad)', miss, angle)
                # Keep the same release buffer. Both signs give the same pitch.
                repaired = copy(second)
                repaired.head = data['head'].ravel()[:len(second.z)]
                samples[axis] = score['sample']([first, repaired])
    return samples, records


def main(root):
    samples, _ = collect(root)
    original = {(r.a, r.b, r.t): r.change > 0 for r in samples['119']}
    march = [r for day in ('061', '078', '090') for r in samples[day]]
    for key in ('119', 'mag', 'acc', 'omit'):
        april = samples.get(key, [])
        labels = {(r.a, r.b, r.t): r.change > 0 for r in april}
        shared = labels.keys() & original.keys()
        flipped = sum(labels[k] != original[k] for k in shared)
        print(key, 'April 29 scored, common, changed outcomes', len(april), len(shared), flipped)
        dev = april + march
        for later in (False, True):
            rows = dev + samples['091'] if later else dev
            result = score['score'](rows, later)
            score['summary'](result)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
