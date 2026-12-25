"""Sufficient exclusion of every member of the ray family, with common bounded times."""

from fractions import Fraction as F
from itertools import product

g0 = F(1797, 9766)
lead = {25: F(-40, 9766), 75: F(-119, 9766), 100: F(-155, 9766)}


def limits(sm, lg, e):
    L = (F(9, 10) * lg) ** 2 - (1600 * (abs(lead[lg]) + 2 * e)) ** 2
    H = (F(51, 50) * sm) ** 2 - (1400 * max(0, abs(lead[sm]) - 2 * e)) ** 2
    assert min(H, L, g0 - 2 * e, -2 * lead[sm] - 4 * e) > 0
    return L, H


def vertices(us, sm, lg):
    e = F(us, 10**6)
    lower, upper = limits(sm, lg, e)
    values = []
    for h, k in product((250, 300), (0, 800)):
        for ex, ey, eu, ev, er, es in product((-e, e), repeat=6):
            x, y = ex, g0 + ey

            def A(p, z, t, du, dv):
                u, v = lead[p] + du, lead[p] + g0 + dv
                a, b = u - x, v - y
                assert a + b < 0
                return b - a + ((y - x) * z + k * t * (a + b)) / h

            near = A(sm, F(9 * sm, 10), g0 + 2 * e, eu, ev)
            far = A(lg, F(51 * lg, 50), g0 - 2 * e, er, es)
            values.append(lower * near - upper * far)
    assert len(values) == 256
    return min(values)


def coefficients(us, sm, lg):
    # Independently collect the affine terms for x, y, u, v in arrival errors.
    e = F(us, 10**6)
    lower, upper = limits(sm, lg, e)
    vals = []
    for h in (250, 300):
        for k in (0, 800):

            def parts(direction, weight, p, z):
                q = k * (g0 + direction * 2 * e)
                const = g0 * z + 2 * q * lead[p]
                vec = (const, h - z - q, z - h - q, q - h, q + h)
                return [weight * element / h for element in vec]

            a, x, y, u, v = parts(1, lower, sm, F(9 * sm, 10))
            b, w, z, r, s = parts(-1, -upper, lg, F(51 * lg, 50))
            vals.append(
                a
                + b
                - e * (abs(x + w) + abs(y + z) + abs(u) + abs(v) + abs(r) + abs(s))
            )
    return min(vals)


def main():
    for sm, lg in [(25, 100), (25, 75), (75, 100)]:
        sweep = [coefficients(us, sm, lg) for us in range(2001)]
        good = [us for us, n in enumerate(sweep) if n > 0]
        assert good == list(range(len(good)))
        print(sm, lg, "last strictly positive microsecond", max(good, default=None))
        cases = [1000] if (sm, lg) != (25, 100) else [0, 500, 1000, 1500, 2000]
        if good and max(good) < 2000:
            cases.extend([max(good), max(good) + 1])
        for us in sorted(set(cases)):
            z = vertices(us, sm, lg)
            assert z == sweep[us]
            print(us, f"{float(z):.9f}", "excluded" if z > 0 else "inconclusive")
            if us == 1000:
                print("exact", z)


if __name__ == "__main__":
    main()
