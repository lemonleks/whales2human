"""Independent contrasts and case ledger for the two published arrays."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from archive import check, stamp
from panels import load
from windows import profile
from weeks import STEPS, resample, totals, pass_at, frontier


def compute():
    check()
    panels, _ = load()
    ok = np.ones(12, dtype=bool)
    for name, cases in panels.items():
        ids = [c.block for c in cases]
        pre, post, net = profile(cases)
        weeks, change, count = totals(ids, net)
        ci, _ = resample(ids, net)
        print(name, 'units/files/days/onsets/weeks/cases',
              len({c.unit for c in cases}), len({c.file for c in cases}),
              len({stamp(c.file).date() for c in cases}),
              len({(c.file, c.start) for c in cases}), len(weeks), len(cases))
        print('seconds before% after% mean_pp p025 p975 margin_pp pass  lower/tie/higher')
        for k in STEPS[::-1]:
            j = k - 1
            keep = pass_at(ci[j], len(cases), len(weeks))
            ok[j] &= keep
            points = [100 * x[:, j].mean() / k for x in (pre, post, net)]
            values = [*points, *ci[j], max(abs(ci[j]))]
            print(f'{5*k:2}', *(f'{x:+.4f}' for x in values), int(keep),
                  *[int(np.count_nonzero(np.sign(net[:, j]) == v)) for v in (-1, 0, 1)])
        print('UTC week, cases, net active bins at 15/30/60 s')
        for label, n, row in zip(weeks, count, change):
            print(label, n, row[2], row[5], row[11])
    print('both through', frontier(ok), 'seconds')


if __name__ == '__main__':
    compute()
