"""What is the current label worth on the eligible minute grid?"""
from collections import defaultdict
from contextlib import redirect_stdout
from fractions import Fraction as F
from functools import lru_cache
from io import StringIO
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify
import score_entry as other

parent = other.parent
mean = verify.mean
empty = frozenset()


class Surface(parent.Forecast):
    """Reuse the original profile for identical surface matching states."""
    def __init__(self, rows, mapping):
        super().__init__(rows, mapping, True)
        assert all(rows.phase == 1)
        self.representatives = {}

    def profile(self, i):
        state = self.group[i], self.r.ship[i], self.r.trend[i], min(20, self.r.age[i])
        j = self.representatives.setdefault(state, i)
        return super().profile(j)


def grid(model, drop):
    fits = {g:model.fold(g, drop) for g in model.keys if g not in drop}
    rows = {}
    r = model.r
    for i, d in enumerate(model.group):
        if d in drop:
            continue
        b, n = fits[d]
        p = model.baseline(i, drop)
        if p is None or n < 1:
            continue
        key = str(r.tag[i]), int(r.a[i])+2
        rows[key] = (str(d), bool(r.marked[i]), int(r.y[i]),
                     bool(model.previous(i, drop)), p, b)
    model.baseline.cache_clear()
    model.previous.cache_clear()
    return rows


def second(ref, tags, drop):
    # Rebuild time and eligibility with the independent #4475 route. Match
    # directly by surface age, ship and trend, never via Forecast.matches.
    pool = defaultdict(list)
    for j, times in enumerate(ref.pool):
        f = ref.tracks[j].feature
        for t in times:
            pool[f.exposed[t], f.trend[t], f.age[t] >= 20].append((j, int(t)))

    @lru_cache(None)
    def candidates(ship, trend, age):
        by = defaultdict(list)
        for j, t in pool[ship, trend, age == 20]:
            f = ref.tracks[j].feature
            if age == 20 or abs(f.age[t]-age) <= 1:
                by[j, int(f.cycle[t])].append(t)
        return by

    def choose(j, slots, age):
        if age == 20:
            return slots
        return [min(slots, key=lambda u:(abs(ref.tracks[j].feature.age[u]-age), u))]

    def state(j, t):
        f = ref.tracks[j].feature
        return f.exposed[t], f.trend[t], min(20, int(f.age[t]))

    @lru_cache(None)
    def profile(ship, trend, age):
        data = defaultdict(list)
        for (j, _), times in candidates(ship, trend, age).items():
            data[ref.days[j]].append(mean(ref.obs((j,t)) for t in choose(j, times, age)))
        return {day:(len(x), mean(x)) for day, x in data.items()}

    @lru_cache(None)
    def baseline(key, day, held):
        allowed = [x for g,x in profile(*key).items() if g not in (day, held) and g not in drop]
        if len(allowed) >= 3 and sum(n for n, _ in allowed)>=10:
            return mean(p for _, p in allowed)

    def prior(j, t, key):
        cycle = ref.tracks[j].feature.cycle[t]
        for (h, c), tt in candidates(*key).items():
            if h != j or c == cycle:
                continue
            earlier = [u for u in tt if u+54<=t]
            if earlier and any(baseline(state(j,u), ref.days[j], None) is not None
                               for u in choose(j, earlier, key[2])):
                return True
        return False

    shifts = {}
    for d in set(ref.days)-drop:
        learn = defaultdict(list)
        for j, t in ref.mark:
            other_day = ref.days[j]
            if d == other_day or other_day in drop:
                continue
            p = baseline(state(j,t), other_day, d)
            if p is not None:
                learn[other_day].append(ref.obs((j,t))-p)
        if learn:
            shifts[d] = mean(mean(g) for g in learn.values())
    output = {}
    costs = [defaultdict(list) for _ in range(3)]
    targets = set(ref.mark)
    all_times = targets | {v for group in pool.values() for v in group}
    assert (len(targets), len(all_times)) == (19,9083)
    for j, t in sorted(all_times):
        d = ref.days[j]
        key = state(j, t)
        p = baseline(key, d, None)
        if p is None or d not in shifts:
            continue
        can = prior(j,t,key)
        actual = ref.obs((j,t))
        is_mark = (j,t) in targets
        output[tags[j], int(t)] = (d, is_mark, actual, can, p, shifts[d])
        for method, change in enumerate((False, is_mark, True)):
            update = min(1-p, max(-p, shifts[d])) if (can and change) else F(0)
            costs[method][d].append((actual-p-update)**2)
    return output, [mean(mean(x) for x in groups.values()) for groups in costs]


def policies(p, b, prior, mark):
    q = other.clip(p+b) if prior else p
    return (p, q if mark else p, q)


def stats(rows, details=False):
    by = defaultdict(list)
    for d, mark, y, prior, p, b in rows.values():
        ps = policies(p, b, prior, mark)
        by[d].append((mark, prior, ps[0]!=ps[2], *((y-u)**2 for u in ps)))
    scores = []
    for d, v in sorted(by.items()):
        s = [other.avg(x[i] for x in v) for i in range(3,6)]
        if details:
            counts = [sum(x[0]==m and x[i] for x in v) for i in (1,2) for m in (True, False)]
            print(d, len(v), sum(x[0] for x in v), *counts, *other.fmt([s[0]-s[1],s[2]-s[1]]))
        scores.append(s)
    return len(by), [other.avg(col) for col in zip(*scores)]


def main(path):
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    assert policies(.4,.1,True,False)==(.4,.4,.5)
    assert policies(.4,.1,True,True)==(.4,.5,.5)
    assert policies(.4,.1,False,True)==(.4,.4,.4)
    with redirect_stdout(StringIO()):
        m,c = parent.read(path)
        tags = sorted(set(m['Deploy'])-{'sw19_255d'})
        model = Surface(parent.roster(m,c,True),parent.blocks(m))
    del m,c
    assert (len(model.targets),len(model.r))==(19,9083)
    rows = grid(model,empty)
    marked = {k:v for k,v in rows.items() if v[1]}
    assert len(marked)==18 and [round(x,9) for x in stats(marked)[1][:2]]==[.198837673,.183804761]
    ref = verify.check.Recount(list(verify.check.old.load(path)), True)
    exact, costs = second(ref, tags, empty)
    assert exact.keys()==rows.keys()
    for k,x in exact.items():
        z = rows[k]
        assert x[:4]==z[:4] and max(abs(float(a)-b) for a,b in zip(x[4:],z[4:]))<1e-12
    print('held scored marked past_M past_U changed_M changed_U history-gated always-gated')
    n, s = stats(rows, True)
    assert max(abs(float(a)-b) for a,b in zip(costs,s))<1e-12
    print('matched keys and exact full scores, history gated always', *(f'{float(v):.12f}' for v in costs))
    print('excluded marked unmarked', 19-len(marked), 9064-len(rows)+len(marked))
    print('omit scored groups history-gated always-gated')
    print('none',len(rows),n,*other.fmt([s[0]-s[1],s[2]-s[1]]))
    margins = []
    for day in model.keys:
        drop = frozenset([day])
        reduced = grid(model, drop)
        check, values = second(ref, tags, drop)
        assert reduced.keys() == check.keys()
        for k, row in reduced.items():
            assert row[:4] == check[k][:4]
            assert max(abs(float(a)-b) for a,b in zip(check[k][4:], row[4:])) < 1e-12
        margins.append((values[0]-values[1],values[2]-values[1], day))
        n,s = stats(reduced)
        assert max(abs(float(a)-b) for a,b in zip(values,s)) < 1e-12
        print(day, len(reduced),n,*other.fmt([s[0]-s[1],s[2]-s[1]]))
    for j, name in enumerate(('history','always')):
        gap, day = min((m[j], m[2]) for m in margins)
        print(name, 'positive exact deletions', sum(m[j]>0 for m in margins),
              'of', len(margins), 'minimum', f'{float(gap):+.15f}', 'without', day)


if __name__ == '__main__':
    main(sys.argv[1])
