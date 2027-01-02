"""Test concentration by deployment, week and recording. No extra tests."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from archive import check
from panels import load
from windows import profile
from weeks import STEPS, totals


def summaries(cases):
    net = profile(cases)[2]
    for attr in ('file', 'block', 'unit'):
        labels, split, sizes = totals([getattr(c, attr) for c in cases], net)
        if attr != 'unit':
            yield 'equal_' + attr, (split / sizes[:, None]).mean(0) * 100 / STEPS
        if attr != 'file':
            left = (net.sum(0) - split) * 100 / ((len(net) - sizes)[:, None] * STEPS)
            yield 'omit_' + attr + '_min', left.min(0)
            yield 'omit_' + attr + '_max', left.max(0)
            print(attr, 'largest group', labels[np.argmax(sizes)], max(sizes))
            print(attr, 'low/high after deleting, 60s', labels[left[:, -1].argmin()],
                  labels[left[:, -1].argmax()])


if __name__ == '__main__':
    check()
    for name, cases in load()[0].items():
        print(name, 'net pp from 5 through 60 s')
        for label, series in summaries(cases):
            print(label, *(f'{x:+.3f}' for x in series))
