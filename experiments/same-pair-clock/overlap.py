"""Recount the shared sampling frame with #5065 from the pinned T-2331 inputs."""
from pathlib import Path
import sys
import warnings

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify


def count(folder):
    meta, base, crosses = verify.pinned(folder)
    all_pairs, hour = set(), set()
    for season in ('2017-2018', '2019-2020'):
        rows = meta[season]
        hour.update(dict(verify.grid(rows, base, season, {}, crosses)))
        v, bearing, _, rec, site = base['table']('depth', season)
        ids = list(dict.fromkeys((r['recording'], int(r['whale'])) for r in rows))
        with warnings.catch_warnings():
            warnings.filterwarnings('ignore', message='Mean of empty slice|All-NaN slice encountered')
            v -= base['usual'](v, base['stamp'](rec), rec, site)[:, None]
            direction = np.nanmedian(bearing, axis=1)
        past = np.isfinite(base['window'](v, -2, -1))
        future = np.isfinite(base['window'](v, 1, 2))
        for i, (file, b) in enumerate(ids):
            eligible = (site == site[i]) & (rec == file)
            eligible &= abs(base['turn'](direction-direction[i])) >= 15
            for j in np.flatnonzero(eligible):
                for m in np.flatnonzero(past[i] & past[j] & future[i]):
                    all_pairs.add((season, file, b, int(m), ids[j][1]))
    assert hour <= all_pairs
    def totals(rows):
        return len(rows), len({r[:4] for r in rows}), len({r[:2] for r in rows})
    print('rows targets recordings')
    print('T-2331 rules', *totals(all_pairs))
    print('also T-4486', *totals(hour))
    print('outside T-4486', *totals(all_pairs-hour))


if __name__ == '__main__':
    count(Path(sys.argv[1]))
