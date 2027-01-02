"""Small synthetic checks of the selectors, cutoff and winning intervals."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import F, Tick, coefficients, count, interval, thin

ends = [10, 11, 20]
assert count(ends, 20) == count(ends + [20.0001, 21], 20) == 2
assert count(ends[:-1], 20) == 1
r = Tick('tag1a', 20, 0, 1, 0, F(3, 5), 2, 0)
s = r._replace(t=50, now=1)
assert r.forecast('R') == r.forecast('A') == F(12, 25)
assert s.forecast('R') == s.forecast('H') != s.forecast('A')
assert list(thin([r, r._replace(t=40), s])) == [r, s]
# A real joint win is possible after grouping. Single and empty bins rise.
sample = [r, s._replace(side=1), r._replace(tag='tag2a', now=0, lag=2, side=1)]
base, a, b = coefficients(sample)
assert base == F(21, 100)
assert interval([(a['R']-a[k], b['R']-b[k]) for k in 'HALG']) == '(0.00000000,1.00000000]'
assert interval([(F(1), F(2)), (F(-1), F(-2))]) == 'empty'
assert interval([(0, 0)]) == 'empty'
print('Synthetic checks passed')
