"""Recount the primary folds and actual conditional changes for review."""
from collections import defaultdict
from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
import score

EMPTY = frozenset()


def mean(values):
    values = list(values)
    return sum(values, Fraction()) / len(values)


def main(path):
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    tracks = list(check.old.load(path))
    ref = check.Recount(tracks, True)
    with redirect_stdout(StringIO()):
        m, c = score.read(path)
        keys = sorted(set(m['Deploy']) - {'sw19_255d'})
        model = score.Forecast(score.roster(m, c, True), score.blocks(m), True)
    ix = {(str(model.r.tag[i]), int(model.r.a[i])+2): i for i in model.targets}
    assert set(ix) == {(keys[j], t) for j, t in ref.mark}
    losses, counts, changes = defaultdict(list), [], []
    print('held scored paired changed training cycles minutes training_IDs')
    for day in sorted(set(ref.days[j] for j, _ in ref.mark)):
        # Recover the supplying groups themselves, before averaging their residuals.
        residual = defaultdict(list)
        for v in ref.mark:
            other = ref.days[v[0]]
            if other == day:
                continue
            assert other not in ref.profile(v)
            mu = ref.base(v, frozenset([day]))
            if mu is not None:
                residual[other].append(ref.obs(v)-mu)
        shift = mean(mean(g) for g in residual.values())
        b, n = model.fold(day, EMPTY)
        assert n == len(residual) and abs(float(shift)-b) < 1e-12
        paired = changed = cycles = minutes = 0
        for v in ref.mark:
            j, t = v
            if ref.days[j] != day:
                continue
            i = ix[keys[j], t]
            assert model.group[i] == day and day not in ref.profile(v)
            p, base = ref.base(v, EMPTY), model.baseline(i, EMPTY)
            if p is None:
                assert base is None
                continue
            assert abs(float(p)-base) < 1e-12
            prev = ref.earlier(v, EMPTY, False)
            seen = model.previous(i, EMPTY)
            assert [[(keys[h], int(k)) for h, k in group] for group in prev] == [
                [(str(model.r.tag[u]), int(model.r.a[u])+2) for u in group] for group in seen]
            assert all(h == j and k+15 < t and k <= t-54 for group in prev for h, k in group)
            paired += bool(prev)
            cycles += len(prev)
            minutes += sum(map(len, prev))
            every = min(1, max(0, p+shift))
            q = every if prev else p
            policy = min(1., max(0., base+b)) if seen else base
            assert abs(float(q)-policy) < 1e-12 and (q != p) == (policy != base)
            if q != p:
                changed += 1
                changes.append((day, changed, p, shift, q))
            losses[day].append(tuple((ref.obs(v)-x)**2 for x in (p, every, q)))
        if day in losses:
            print(day, len(losses[day]), paired, changed, n, cycles, minutes, ','.join(sorted(residual)))
            counts.append((len(losses[day]), paired, changed, n))
        else:
            print(day, 'no supported target')
    print('held within_changed baseline offset conditional')
    for day, k, *values in changes:
        print(day, k, *(f'{float(v):.9f}' for v in values))
    result = score.summary(model.evaluate())
    assert len(losses) == 8 and len(changes) == result[3] == 6
    assert sum(c[1] > 0 for c in counts) == result[4] == 4
    assert min(c[3] for c in counts) == result[2] == 6
    exact = [mean(mean(x[i] for x in rows) for rows in losses.values()) for i in range(3)]
    assert all(abs(float(x)-y) < 1e-12 for x, y in zip(exact, result[5:8]))
    print('equal-block Brier', *(f'{float(v):.9f}' for v in exact))


if __name__ == '__main__':
    main(sys.argv[1])
