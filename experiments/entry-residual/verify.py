"""Second path from #4475 features and #5279 fraction matches. No fitted floats."""
from collections import defaultdict
from contextlib import redirect_stdout
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent/'norway-dive-forecast'
if sha256((PARENT/'check.py').read_bytes()).hexdigest() != (
        '954d2bdffdc1191a0e966a39e2e324ed9c19fcbd541f5d27b8d0c91b81b6ad3f'):
    raise ValueError('Check #5279 at 9aa06a5d')
sys.path.insert(0, str(PARENT))
import check

mean = check.old.average


def independent(ref, tags, drop):
    def identify(v):
        return tags[v[0]], int(v[1])

    def ids(groups):
        return tuple(tuple(map(identify, s)) for s in groups)

    def transfer(groups):
        return mean(mean(ref.obs(v) for v in s) for s in groups)

    def predict(v, groups, b):
        p = ref.base(v, drop)
        if not groups:
            return (p,)*5
        observed = transfer(groups)
        expected = mean(mean(ref.base(h, drop) for h in s) for s in groups)
        u = observed + (p-expected)
        return tuple(sorted([0, x, 1])[1] for x in (p, p+b, u, u+b, observed))

    def benefit(v, groups):
        delta = [ref.obs(v)-f for f in predict(v, groups, b)[2:4]]
        return delta[0]**2 - delta[1]**2

    rows = {}
    for v in ref.mark:
        d = ref.days[v[0]]
        if d in drop or ref.base(v, drop) is None:
            continue
        fit = ref.learn(drop | {d})
        if fit is None:
            continue
        b, n = fit
        first = ref.earlier(v, drop, False)
        nested = [[(h, ref.earlier(h, drop, False)) for h in seq] for seq in first]
        eligible = [[h for h, earlier in seq if earlier] for seq in nested]
        both = list(filter(bool, eligible))
        marked = control = None
        if both:
            marked = benefit(v, both)
            control = mean(mean(benefit(h, history) for h, history in seq if history)
                           for seq in nested if any(old for h, old in seq))
        rows[identify(v)] = (d, n, ref.obs(v), ids(first), ids(both),
                             *predict(v, first, b), marked, control)
    return rows


def recount(rows):
    by, test = defaultdict(list), defaultdict(list)
    for d, n, y, early, both, p, a, r, plus, copy, gain, placebo in rows.values():
        by[d].append([(v-y)**2 for v in (p, a, r, plus, copy)])
        if both:
            test[d].append(gain-placebo)
    scores = [mean(mean(v[j] for v in vs) for vs in by.values()) for j in range(5)]
    return scores, mean(mean(g) for g in test.values()) if test else None


def main(path):
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    ref = check.Recount(list(check.old.load(path)), True)
    sys.path.insert(0, str(HERE))
    import score_entry as other
    with redirect_stdout(StringIO()):
        m, c = other.parent.read(path)
        tags = sorted(set(m['Deploy'])-{'sw19_255d'})
        model = other.parent.Forecast(other.parent.roster(m, c, True),
                                      other.parent.blocks(m), True)
    assert [t[:8] for t in tags] == ['sw'+check.IDS[x.day] for x in ref.tracks]
    assert set(ref.days)==set(model.keys) and len(set(ref.days)) == 27
    count, checks = 0, []
    for omit in [None]+sorted(set(ref.days)):
        drop = frozenset([omit]) if omit else frozenset()
        exact = independent(ref, tags, drop)
        scores, placebo = recount(exact)
        if omit is None:
            assert [round(float(s), 9) for s in scores[:2]] == [.198837673, .183804761]
            print('full Brier', *(f'{float(s):.12f}' for s in scores))
        approx = other.calculate(model, drop)
        assert exact.keys()==approx.keys()
        for key, x in exact.items():
            z = approx[key]
            assert x[:5] == z[:5]
            for a, b in zip(x[5:], z[5:]):
                assert (a is None and b is None) or abs(float(a)-b) < 1e-12
            assert (x[7] == x[8]) == (z[7] == z[8])
        metrics = (scores[2]-scores[3], scores[1]-scores[2], placebo)
        for a,b in zip(metrics, other.summarize(approx)[5:]):
            assert (a is None and b is None) or abs(float(a)-b) < 1e-12
        if omit:
            checks.append(metrics)
        count += len(exact)
    for label, series in zip(('D', 'transfer advantage', 'specificity'), zip(*checks)):
        keep = [x for x in series if x is not None]
        print(label, 'positive', sum(x>0 for x in keep), 'of', len(keep),
              'undefined', len(series)-len(keep), 'range',
              *(f'{float(x):+.12f}' for x in (min(keep), max(keep))))
    print('matched keys, controls, estimates and gains within 1e-12 on', count,
          'records including refits')

    # Flip each target in turn and clear caches. Only earlier, complete
    # outcomes on that tag may affect its forecast in the held-out block.
    original = other.calculate(model, frozenset())
    for i in model.targets:
        key = str(model.r.tag[i]), int(model.r.a[i])+2
        if key not in original:
            continue
        model.r.y[i] = 1-model.r.y[i]
        model.clear()
        record = other.calculate(model, frozenset())[key]
        assert record[3:10] == original[key][3:10]
        model.r.y[i] = 1-model.r.y[i]
        model.clear()
    print('own-outcome flip left all 18 predictions unchanged')


if __name__ == '__main__':
    main(sys.argv[1])
