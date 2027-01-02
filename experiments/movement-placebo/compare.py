"""Compare both transcripts. Reject missing rows and score changes above 1e-10."""
from pathlib import Path
import sys


def compare(first, second):
    a = first.read_text().splitlines()
    b = second.read_text().splitlines()
    ix = {line.split()[0]: line.split() for line in b if line and not line.startswith(' ')}
    mapped = {'primary': 'main', 'drop-repaired': 'no-repairs', 'hold-years': 'hold-year'}
    tests = set()
    for line in a:
        v = line.split()
        name = v[0]
        if name == 'block' and v[1].isdigit():
            q = ix['block-'+v[1]]
            assert v[2:8] == [q[j] for j in (1, 4, 2, 3, 5, 6)]
            values = v[8:]
            name = q[0]
        else:
            if name.startswith('pair-'):
                name = 'main' if name == 'pair-00' else 'choice-'+name[-2]+'-'+name[-1]
            name = mapped.get(name, name)
            name = name.replace('clean-omit-', 'no-repairs-omit-').replace(
                'rise-', 'threshold-').replace('grid-', 'phase-')
            if name not in ix or len(ix[name]) != 13:
                continue
            q = ix[name]
            assert v[1] == q[1]
            values = v[3:8]
        assert len(values) == 5
        for z, k in zip(values, (7, 8, 9, 10, 12), strict=True):
            assert abs(float(z)-float(q[k])) <= 1e-10, (name, z, q[k])
        tests.add(name)
    assert len(tests) == 36, sorted(tests)
    assert [l.split()[-2:] for l in a if l.startswith('full bounds')] == [
        l.split()[-2:] for l in b if l.startswith('full lower')][:1]
    for version in ('written', 'prior'):
        left, right = a.index(version), b.index(version)
        u = a[left+1].split()
        w, = [l.split() for l in b[right+1:right+5] if l.startswith('support cells')]
        assert u[1:4] + u[5:6] + u[7:8] == [w[i] for i in (2, 4, 6, 9, 10)]
        x = [r.split()[1:] for r in a[left+1:left+9] if r.startswith('sensitivity ')]
        y = [r.split()[1:] for r in b[right+1:right+10] if r.startswith('delta ')]
        assert x == y and len(x) == 6
    print('MATCH 29 panels, seven blocks, both support definitions and 12 bound pairs')


if __name__ == '__main__':
    compare(Path(sys.argv[1]), Path(sys.argv[2]))
