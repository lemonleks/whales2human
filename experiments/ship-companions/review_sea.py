"""Reviewer's small invented sea, no real data and a perfect camera. Can the ratio fall below 1 when friends come together and nobody follows?
A and B are friends, C is nobody's friend. Each is around for a whole visit of 4 hauls, or away (chance AROUND). One that is around and not at the ship comes with chance .12 per haul
and brings its friend, if around, in the SAME haul with chance BRING; one that is there leaves with chance .25. FOLLOW: a friend at the last haul makes a family come that many times as often.
Printed: among visits with A at the last haul, chance that absent B turns up over chance that absent C does, and how much likelier B is than C to come in the very haul in which A comes."""
import numpy as np
rng = np.random.default_rng(3); N = 400000
def sea(around, bring, follow, come=.12, leave=.25):
    ar = rng.random((N, 3)) < around; p = np.zeros((N, 3), bool); k = np.zeros((2, 2)); same = np.zeros((2, 2))
    for t in range(4):
        was = p; r = np.full((N, 3), come); r[was[:, 0], 1] *= follow; r[was[:, 1], 0] *= follow
        own = ~was & ar & (rng.random((N, 3)) < r); new = own.copy()
        for a, b in ((0, 1), (1, 0)): new[:, b] |= own[:, a] & ar[:, b] & ~was[:, b] & (rng.random(N) < bring)
        p = (was & (rng.random((N, 3)) >= leave)) | new
        for i, f in enumerate((1, 2)):
            if t: m = was[:, 0] & ~was[:, f]; k[i] += p[m, f].sum(), m.sum()
            m = new[:, 0] & ~was[:, f]; same[i] += p[m, f].sum(), m.sum()
    q = lambda z: z[0, 0]/z[0, 1]/(z[1, 0]/z[1, 1]); return q(k), q(same)
for around in (.3, .6):
    for bring in (.1, .3, .8):
        o = [sea(around, bring, f) for f in (1, 2, 3)]
        print(f'around in {around:.0%} of visits, friend brought with chance {bring}: ' + ', '.join(f'following {f} times {x[0]:.2f}' for f, x in zip((1, 2, 3), o)) + f' | same haul, nobody follows {o[0][1]:.1f}')
