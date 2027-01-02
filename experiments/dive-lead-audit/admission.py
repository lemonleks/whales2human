"""Gate the entire history and future, including the pressure median support."""
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import panel
from pressure import depths, tracks


def limits():
    windows = {r['tag']: (10 * int(r['on_whale_s']), 10 * int(r['off_whale_s']))
               for r in panel.read(panel.ROOT / 'behaviour-labels/deployments.csv')}
    faults = defaultdict(list)
    for r in panel.read(panel.ROOT / 'pressure-faults/faults.csv'):
        faults[r['tag']].append((round(10 * float(r['start_s'])), round(10 * float(r['end_s']))))
    return windows, faults


def screen(call, p, shift, windows, faults):
    stem = call.anchor.stem
    start, stop = windows[stem]
    if call.anchor.tag == 'sw078c':
        stop = min(stop, 163460)
    first, last = call.end + shift - 654, call.fifth + shift + 12049
    if first < start or last >= min(len(p), stop):
        return 'coverage'
    if any(b >= first and a <= last for a, b in faults[stem]):
        return 'pressure fault'
    if not np.all(np.isfinite(p[first:last + 1])):
        return 'nonfinite'
    if depths(p, call.fifth + shift) <= 10:
        return 'shallow'
    return ''


if __name__ == '__main__':
    data = Path(sys.argv[1])
    bounds = limits()
    for calls, raw in tracks(data, panel.inventory(data)):
        for c in calls:
            for offset in (0, -10, 10):
                why = screen(c, raw, offset, *bounds)
                if why:
                    print(c.anchor.row, c.anchor.tag, 'offset', offset, why)
