"""Direct pair check of all verdicts and the conditions reported in README.md."""
from itertools import combinations, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ranks import load


def direct(rows, labels, condition):
    result = []
    for group in 'DM':
        ids = [i for i in labels if i.startswith(group)]
        fields = ['A','overlap'] + (['B'] if condition else [])
        pairs = [(i,j) for i,j in combinations(ids,2)
                 if all(rows[i][k] == rows[j][k] for k in fields)]
        for key in ('n25','n80'):
            prior, future = [], []
            for i,j in pairs:
                d = int(rows[i][key])-int(rows[j][key])
                sign = (d>0)-(d<0)
                prior.append(sign*(int(rows[i]['B'])-int(rows[j]['B'])))
                future.append(sign*(labels[i]-labels[j]))
            assert any(future) and (condition or any(prior))
            result.append((len(pairs),sum(prior),sum(future)))
    return result


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Checks require assertions')
    rows, agreed, single = load()
    assert direct(rows,agreed,False) == [(29,-12,1),(29,-5,1),(6,-1,4),(6,-1,4)]
    free = sorted(rows.keys()-agreed.keys())
    totals = [0,0]
    restricted = 0
    for values in product((0,1),repeat=7):
        f = agreed | dict(zip(free,values,strict=True))
        both_zero = not (f['D398.3'] or f['D468.5'])
        binding = all(f[i] == y for i,y in single.items())
        restricted += binding
        for k in (0,1):
            cells = direct(rows,f,k)
            assert all(next_score > prior for _,prior,next_score in direct(rows,f,0))
            passed = all(n > max(0,p) for _,p,n in cells)
            defeated = both_zero and (f['D765'] or (not k and f['D583']))
            assert passed != bool(defeated)
            assert not binding or passed
            totals[k] += passed
    assert totals == [104,112] and restricted == 4
    print('128 shared assignments verified, 104 parent and 112 fixed-B passes')
