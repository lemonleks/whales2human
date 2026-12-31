"""Recheck both fifth marks and #14's release buffers. See link-plan.md."""
from itertools import product
from math import floor
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from link_bound import END, S01, VIEWS, openings, rows
from verify_links import recount

# Parent STOP minus its 30 s release buffer, intersected with published limits.
STOP = {'119a': 33470, '119b': 31620, '078a': 35600, '090b': 32485}
LIMIT = dict(END)
for tag, stop in STOP.items():
    LIMIT[tag] = min(LIMIT[tag], stop - 30)
LIMIT['078c'] = min(LIMIT['078c'], 16346)


def margins(panel, tags, decimal, binary, shifts):
    """Minimum ticks from the earliest allowed start and to the exclusive end."""
    left, right, lost = [], [], set()
    for a, b in panel:
        for i, shift, follow in ((a, shifts[0], 0), (b, shifts[1], 350)):
            start = floor(10 * (decimal[i][0] + shift)) - 154
            stop = 10 * LIMIT[tags[i]] - floor(10 * (decimal[i][4] + shift)) - follow
            t = binary[i][3]
            # In #14, integer sensor shifts enter after flooring.
            lo = floor(10 * t[0]) + 10 * shift
            hi = floor(10 * t[4]) + 10 * shift + follow
            if (start >= 0 and stop > 0) != (lo >= 154 and hi < 10 * LIMIT[tags[i]]):
                raise ValueError(f'Boundary decision differs for S01 line {i}')
            left.append(start)
            right.append(stop)
            if start < 0 or stop <= 0:
                lost.add((a, b))
    return min(left), min(right), lost


def main(source, pairs):
    panels, tags, times, _ = recount(source, pairs)
    binary, _ = openings(rows(source, S01))
    print('Limits in seconds', sorted(LIMIT.items()))
    for name, panel in zip(('14', '3074', 'union'), panels):
        print(name, len(panel), 'links')
        for shift in [(0, 0), *product((-5, 5), repeat=2)]:
            left, right, lost = margins(panel, tags, times, binary, shift)
            print('shift', shift, 'min ticks', left, right, 'removed', sorted(lost),
                  'forecasts', len(VIEWS & (panel - lost)))
            if lost or not VIEWS <= panel:
                raise ValueError('Recompute affected optima before quoting a ceiling')


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[2]
    main(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2
         else root / 'tools/coda-pairs.csv')
