"""Exact replay for the adjacency audit in T-4005. Standard library."""
from fractions import Fraction as F

MARKS = ((F(1, 2), F(1, 4), F(1, 4)), (F(1, 4), F(1, 2), F(1, 4)))


def dot(a, b):
    return sum(x*y for x, y in zip(a, b, strict=True))


def inv(m, y):
    (a, b), (c, d) = m
    det = a*d - b*c
    return ((d*y[0]-b*y[1])/det, (a*y[1]-c*y[0])/det)


def mass(t):
    a, b = t[0][1], t[1][0]
    return (b/(a+b), a/(a+b))


def fraction(t):
    return 2*mass(t)[0]*t[0][1]


def matrix(a, b):
    assert 0 < a <= 1 and 0 < b <= 1
    return ((1-a, a), (b, 1-b))


def recover(q, linked):
    # linked[j] is Pr(adjacent | preceding mark j).
    w = mass(q)
    z = [tuple(w[i]*MARKS[i][j] for i in range(2)) for j in range(3)]
    y = [sum(row)*p for row, p in zip(z, linked, strict=True)]
    h = inv(z[:2], y[:2])
    assert dot(z[2], h) == y[2]
    g = inv(q, h)
    r = tuple(t/(1+t-u) for t, u in zip(h, g))
    assert all(0 < v <= 1 for v in r)
    x, y = q[0][1]*r[0], q[1][0]*r[1]
    det = 1-q[0][1]-q[1][0]+x+y
    return matrix(x/det, y/det), r


def forward(p, r):
    # Solve two renewal equations for each destination.
    m = [tuple(int(i == j)-p[i][j]*(1-r[j]) for j in range(2)) for i in range(2)]
    q = tuple(zip(*(inv(m, [row[j]*r[j] for row in p]) for j in range(2))))
    adj = [dot(row, r) for row in p]
    w = [a*b for a, b in zip(mass(p), r)]
    assert mass(q) == tuple(x/sum(w) for x in w)
    linked = []
    for col in zip(*MARKS):
        v = [a*b for a, b in zip(w, col)]
        linked.append(dot(v, adj)/sum(v))
    assert recover(q, linked) == (p, r)
    return q, sum(w), dot(w, adj)/sum(w), tuple(linked)


def show(label, q, linked):
    p, r = recover(q, linked)
    actual, coverage, pooled, marks = forward(p, r)
    assert q == actual and linked == marks
    print(label, 'audit', *(str(x) for x in marks), 'coverage', coverage,
          'pooled', pooled, 'switch', fraction(p), f'{float(fraction(p)):.6f}')
    return pooled, fraction(p)


def main():
    q = matrix(F(3, 5), F(3, 5))
    for r in [(F(1, 2), F(1, 2)), (F(8, 9), F(8, 23))]:
        a, b = [F(3, 5)*x for x in r]
        d = a+b-F(1, 5)
        p = matrix(a/d, b/d)
        observed, coverage, _, linked = forward(p, r)
        assert coverage == F(1, 2) and observed == q
        show('endpoint', q, linked)
        swapped = forward(matrix(b/d, a/d), r[::-1])
        assert swapped[3] == (linked[1], linked[0], linked[2])
    base = show('symmetric', q, (F(1, 2),)*3)
    for v in (-1, 1):
        show('uniform', q, (F(50+v, 100),)*3)
    for v in (1, 2, 3):
        perturbed = (F(50+v, 100), F(50-v, 100), F(1, 2))
        other = show('opposite', q, perturbed)
        assert base[0] == other[0] and base[1] != other[1]
    count = 0
    for a in range(1, 10):
        for b in range(1, 10):
            if a+b != 10:
                for i in range(1, 10):
                    for j in range(1, 10):
                        forward(matrix(F(a, 10), F(b, 10)), (F(i, 10), F(j, 10)))
                        count += 1
    print('forward checks on tenths', count)
    # After the equal-Q example, ask if pooled coverage can help.
    q = matrix(F(3, 10), F(4, 5))
    for r, expected in [((F(4, 7), F(3, 8)), F(84, 143)),
                        ((F(103, 233), F(103, 134)), F(15611, 46332))]:
        a, b = q[0][1]*r[0], q[1][0]*r[1]
        p = matrix(a/(a+b-F(1, 10)), b/(a+b-F(1, 10)))
        observed, coverage, pooled, linked = forward(p, r)
        assert observed == q and coverage == F(1, 2) and pooled == F(103, 208)
        assert fraction(p) == expected
        assert all(F(1, 4) <= 2*(1-v)/v <= 4 for v in r)
        show('same two totals', q, linked)
    q = matrix(F(1, 3), F(4, 5))
    for p, r, expected in [
            (matrix(F(18, 91), F(90, 91)), (F(36, 85), F(15, 17)), F(30, 91)),
            (matrix(F(776, 1365), F(1843, 2275)), (F(194, 323), F(97, 272)), F(304, 455))]:
        observed, coverage, pooled, linked = forward(p, r)
        assert observed == q and coverage == F(1, 2) and pooled == F(291, 595)
        assert fraction(p) == expected
        assert all(F(1, 4) <= 2*(1-v)/v <= 4 for v in r)
        show('second example', q, linked)


if __name__ == '__main__':
    main()
