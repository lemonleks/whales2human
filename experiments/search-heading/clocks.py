"""T-480 post hoc clock replay. Keep the frozen scorer and source files intact."""
import argparse
import runpy
from collections import Counter
from copy import copy
from pathlib import Path

compass = runpy.run_path(str(Path(__file__).with_name('compass.py')))
score = compass['score']
S = score['S']
# Local times in centiseconds. T-429's 078c split and the 091a pressure step.
STEP = {'078c': 1634625, '091a': 643240}


def shifted(tag, duration_cs):
    """Insert a hole into the movement record and, only on 078c, the click list."""
    start = tag.offset + STEP[tag.name] * (S//100)
    jump = duration_cs * (S//100)
    fixed = copy(tag)
    fixed.stop += jump

    def state(t):
        if t < start:
            return tag.state(t)
        # The oldest sample used by Tag.state is 159 ticks before the cutoff.
        tick = S//10
        oldest = (t - jump - tag.offset)//tick - 159
        if tag.offset + oldest*tick < start:
            return None
        return tag.state(t - jump)

    fixed.state = state
    if tag.name == '078c':
        # The sole gap crossing this step already exceeds the 1.5 s limit.
        # Its length increases, so all retained gaps and line numbers survive.
        i = tag.times.searchsorted(start)
        if not 0 < i < len(tag.times) or tag.times[i] - tag.times[i-1] <= 15*S//10:
            raise ValueError('Recompute regular gaps across the 078c step')
        fixed.times = tag.times + jump * (tag.times >= start)
        fixed.at = tag.at + jump * (tag.at >= start)
    return fixed


def compare(before, after):
    def outcomes(rows):
        return {(r.a, r.t): r.change > 0 for r in rows}

    old, new = outcomes(before), outcomes(after)
    common = old.keys() & new.keys()
    print('dropped, added, shared, outcomes reversed:', len(old)-len(common),
          len(new)-len(common), len(common), sum(old[k] != new[k] for k in common))


def main(root, out):
    if out:
        if out.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
            raise ValueError('Keep forecast rows outside the repository')
        out.mkdir(exist_ok=True, parents=True)
    samples, records = compass['collect'](root)
    a, b = records['091']
    april = score['sample']([shifted(a, 1123), b], report=True)
    compare(samples['091'], april)
    a, c = records['078']
    cut = c.offset + STEP[c.name] * (S//100)
    early = [r for r in samples['078'] if (r.t+10)*S < cut]
    for label, jump in [('april', None), ('early', None), ('9', 900),
                        ('both', 1123), ('17', 1700)]:
        print('clock check', label)
        if label == 'april':
            march19 = samples['078']
        elif label == 'early':
            march19 = early
        else:
            march19 = score['sample']([a, shifted(c, jump)], report=True)
        compare(samples['078'], march19)
        for axis in ('119', 'mag', 'acc', 'omit'):
            dev = samples.get(axis, []) + samples['061'] + march19 + samples['090']
            for later in (False, True):
                rows = dev + april if later else dev
                part = '091' if later else 'dev'
                print(axis, part, end=' ')
                path = out / f'{label}-{part}.csv' if out and axis == '119' else None
                detailed = axis == '119' and label in ('early', 'both', 'april')
                score['summary'](score['score'](rows, later), details=detailed, path=path)
            if axis == '119':
                largest = Counter(r.day for r in dev).most_common(1)[0][0]
                print('omit', largest, 'and refit', end=' ')
                score['summary'](score['score']([r for r in dev if r.day != largest]))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--out', type=Path, help='external folder for published-heading CSVs')
    args = parser.parse_args()
    main(args.root, args.out)
