"""Run the frozen rule first on tags and then on another recorder."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blocks
import picks
import recordings
import rotations
import tags
from transfer import encode, score


def primary(s04, s130, log=print):
    a, b = recordings.checked(s04, s130)
    for iterator in [tags.dominica(a, log), blocks.mauritius(b, log)]:
        for panel in iterator:
            name, ms, qc, candidates = picks.screen(panel)
            scored, unused = encode(ms, candidates)
            summary = rotations.estimates(scored)
            log(name, 'screen', *[f'{k}={qc[k]}' for k in
                ('boundary', 'crowded', 'clipped', 'weak', 'accepted')], 'unused', unused)
            assert qc['accepted'] == unused + sum(len(s.d) for s in scored)
            yield name, ms, candidates, scored, summary


def numbers(row):
    return ' '.join(f'{v:.5f}' for v in row)


def describe(stats, log=print):
    if not stats:
        log('no score')
        return
    log('series/targets', stats['n'], stats['later'])
    for j, width in enumerate((3.5, 2)):
        log(width, 'ms raw corrected gain', numbers(stats['medians'][j]), 'wins', stats['wins'][j])
        if 'range' in stats:
            log('leave-one gain', numbers(stats['range'][j]))
        if 'excess' in stats:
            log('borrowed gain, excess', numbers([stats['placebo'][j], stats['excess'][j]]),
                'as good incl zero', f"{stats['as_good'][j]}/{stats['n']}")


def run(s04, s130):
    other = []
    for name, ms, candidates, scored, summary in primary(s04, s130):
        print(name, 'scene series kept_positions raw corrected gain short_gain')
        for s in scored:
            values = score(s, s.d[0])
            print(s.scene, s.key, ','.join(map(str, s.positions)),
                  numbers(values[0]), numbers([values[1, 2]]))
        describe(summary)
        if ms == 256:
            other.append(summary)
    assert len(other) == 2
    print('Mauritius transfer', rotations.verdict(other))


if __name__ == '__main__':
    run(*sys.argv[1:])
