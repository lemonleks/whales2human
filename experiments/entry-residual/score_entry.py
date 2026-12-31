"""Paired, block-weighted entry forecasts on the spent #5279 population."""
from collections import defaultdict
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
PARENT = ROOT / 'experiments/norway-dive-forecast'
if sha256((PARENT/'score.py').read_bytes()).hexdigest() != (
        'c3e4539deba6e9aaf8d0dc3151b27188a86335a503f3bd4ccfb1f6a33aba10e0'):
    raise ValueError('Check #5279 at 9aa06a5d')
sys.path.insert(0, str(PARENT))
import score as parent


def avg(xs):
    xs = list(xs)
    return sum(xs)/len(xs)


def clip(x):
    return min(1., max(0., x))


def forecasts(p, b, earlier):
    if not earlier:
        return (p,)*5
    r = avg(avg(y-mu for y, mu in seq) for seq in earlier)
    copy = avg(avg(y for y, _ in seq) for seq in earlier)
    return p, clip(p+b), clip(p+r), clip(p+r+b), copy


def calculate(model, drop):
    raw = model.r
    result = {}
    for i in model.targets:
        day = str(model.group[i])
        if day in drop:
            continue
        p = model.baseline(i, drop)
        b, training = model.fold(day, drop)
        if p is None or training < 1:
            continue

        def predict(j, previous):
            history = []
            for seq in previous:
                assert all(raw.tag[h] == raw.tag[j] and raw.a[h]+15 <= raw.a[j]-39
                           and raw.cycle[h] != raw.cycle[j] and not raw.marked[h] for h in seq)
                history.append([(int(raw.y[h]), model.baseline(h, drop)) for h in seq])
            return forecasts(model.baseline(j, drop), b, history)

        def gain(j, previous):
            _, _, u, v, _ = predict(j, previous)
            return (v-u)*(2*raw.y[j]-u-v)

        def keys(prior):
            return tuple(tuple((str(raw.tag[h]), int(raw.a[h])+2) for h in seq) for seq in prior)

        first = model.previous(i, drop)
        both = model.previous(i, drop, True)
        forecast = predict(i, first)
        marked = placebo = None
        if both:
            marked = gain(i, both)
            placebo = avg(avg(gain(h, model.previous(h, drop)) for h in seq) for seq in both)
        key = str(raw.tag[i]), int(raw.a[i])+2
        result[key] = (day, training, int(raw.y[i]), keys(first), keys(both),
                       *forecast, marked, placebo)
    return result


def summarize(rows, detailed=False):
    by = defaultdict(list)
    for x in rows.values():
        by[x[0]].append(x)
    scores, contrast = [], []
    for day, obs in sorted(by.items()):
        losses = [avg((x[j]-x[2])**2 for x in obs) for j in range(5, 10)]
        scores.append(losses)
        both = [x for x in obs if x[4]]
        if both:
            contrast.append([avg(x[j] for x in both) for j in (10, 11)])
        if detailed:
            print(day, len(obs), sum(bool(x[3]) for x in obs), sum(x[7] != x[8] for x in obs),
                  obs[0][1], *fmt(losses), *fmt([losses[2]-losses[3]]), len(both),
                  *fmt([contrast[-1][0]-contrast[-1][1] if both else None]))
    loss = [avg(c) for c in zip(*scores)]
    a, b = [avg(c) for c in zip(*contrast)] if contrast else (None, None)
    if detailed:
        def tally(i, j):
            differences = [float(s[i])-float(s[j]) for s in scores]
            return (sum(x < 0 for x in differences), sum(x == 0 for x in differences),
                    sum(x > 0 for x in differences))
        print('D block wins ties losses', *tally(3, 2))
        print('offset-only vs transfer block wins ties losses', *tally(1, 2))
        print('paired ties after clipping', sum(bool(x[3]) and x[7] == x[8] for x in rows.values()))
        print('matched losses', *fmt(loss))
        print('symmetric marked and placebo gains', *fmt([a, b]))
    return (len(rows), len(by), min(x[1] for x in rows.values()),
            len({x[0] for x in rows.values() if x[3]}), len(contrast),
            loss[2]-loss[3], loss[1]-loss[2], a-b if contrast else None)


def fmt(seq):
    return ['NA' if x is None else f'{x:+.9f}' for x in seq]


def main(path):
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    assert forecasts(.4, .1, []) == (.4,)*5
    assert all(abs(a-b)<1e-12 for a,b in zip(
        forecasts(.4, .1, [[(1, .8)]])[2:4], (.6, .7)))
    assert forecasts(.4, .1, [[(1, .4)]])[2:4] == (1, 1)
    with redirect_stdout(StringIO()):
        m, c = parent.read(path)
        model = parent.Forecast(parent.roster(m, c, True), parent.blocks(m), True)
    assert (len(model.targets), len(model.r)-len(model.targets), len(model.keys)) == (19, 9064, 27)
    original = parent.summary(model.evaluate())
    assert original[:5] == (18, 8, 6, 6, 4)
    assert [round(v, 9) for v in original[5:8]] == [.198837673, .210503012, .183804761]
    rows = calculate(model, frozenset())
    assert len(rows) == 18 and sum(bool(x[3]) for x in rows.values()) == 6
    print('held scored paired changed train base offset transfer both copy D symmetric_n contrast')
    full = summarize(rows, True)
    print('dropped n blocks mintrain paired_blocks symmetric_blocks D offset_loss-transfer_loss contrast')
    print('none', *full[:5], *fmt(full[5:]))
    for day in model.keys:
        s = summarize(calculate(model, frozenset([day])))
        print(day, *s[:5], *fmt(s[5:]))


if __name__ == '__main__':
    main(sys.argv[1])
