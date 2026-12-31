"""Software checks on small invented inputs. These are not observations."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as s


def time_checks():
    days = dict(Deploy=np.array(['sw00_001a', 'sw00_001a', 'sw00_002a',
                                 'sw00_002a', 'sw00_003b', 'sw00_004a']),
                datetime=np.array([1, 2, 2, 3, 3, 4])*86400)
    with redirect_stdout(StringIO()):
        b = s.blocks(days)
    assert b['sw00_001'] == b['sw00_002'] == b['sw00_003'] != b['sw00_004']

    # An event in [t-1,t) and a crossing exactly at t+15. Move that crossing,
    # add a ship flag, then leave only events starting exactly at t. Earlier features must agree.
    n, t = 90, 50
    tag = 'sw00_001a'
    z = np.zeros(n)
    z[0] = z[t+15] = 200
    m = dict(Deploy=np.full(n, tag), sfromtot=np.arange(n)*60., Session=np.full(n, 'Baseline'),
             UPAS=np.full(n, 'None'), SON=np.zeros(n), depth_first=z, depth_min=z, depth_max=z)
    c = dict(ind=np.full(2, tag), sfromtot=np.array([t-1., t])*60, label=np.full(2, 'CODA'),
             label_orig=np.full(2, 'call'), duration=np.zeros(2))

    def case():
        with redirect_stdout(StringIO()):
            r = s.roster(m, c, True)
        return r[r.a == t-2][0]

    x = case()
    z[t+15], z[t+16] = 0, 200
    m['SON'][t] = 1
    y = case()
    assert x.marked and x.y == 1 and y.y == 0
    assert x.tolist()[:-2] == y.tolist()[:-2]
    c['sfromtot'][0] = 60*t
    assert not case().marked


def split_checks():
    # Held-out outcomes cannot enter an offset or a baseline in that fold.
    days = [f'sw{year:02}_001' for year in (5, 8, 9, 10, 16, 17, 19)]
    rows = []
    for i, d in enumerate(days):
        for j, a in enumerate((30, 60, 61, 114)):
            rows.append((d+'a', a, 1, 7, j, 1., 0, 0, j == 3, True, i % 2))
    r = np.rec.fromrecords(rows, names='tag,a,phase,age,cycle,z,ship,trend,marked,pre,y')

    def prediction(r):
        model = s.Forecast(r, {d:d for d in days}, True)
        target = model.targets[-1]
        previous = model.previous(target, frozenset())
        assert [r.a[h] for seq in previous for h in seq] == [30, 60]
        mu = model.baseline(target, frozenset())
        b, n = model.fold(days[-1], frozenset())
        assert mu == .5 and n == 6 and abs(b) < 1e-12
        model.clear()
        return mu, b

    first = prediction(r)
    r.y[-4:] = 1 - r.y[-4:]
    assert first == prediction(r)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    time_checks()
    split_checks()
    print('Passed UTC transitivity, onset and horizon boundaries, feature timing, '
          'past spacing and held-out outcome checks.')
