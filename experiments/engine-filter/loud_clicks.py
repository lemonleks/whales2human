#!/usr/bin/env python3
"""The engine filter with one mend: it hears the engine under loud whale clicks. python3 loud_clicks.py runs the self-check.

engine_filter.py found an engine in 45 of 98 ship recordings, but with a whale laid in only in 50 of 135 mixes of these same recordings (new/count.txt).
The clicks of the whale hide the beat. So here:

1. fill()    Only while the beat is looked for: a sound of 12 dB or more, 1 ms before to 5 ms after, gets the usual loudness of the quarter second around it, and nothing counts as more than 3 dB.
2. beats()   The strengths of five blocks, 6 s apart, are averaged for each speed, so a weak beat that stays shows up. A beat is sure from 8 on (12 before, for one block).
3. All else is engine_filter.py: the engine must stay for about a minute, and only what comes back at the same place of the turn is lifted or thinned.

fill() serves the search alone. The whole turn, the phase and the choice of the sounds that go all use the loudness as it was. (Tried and left: a filled loudness there, too. It took more clicks in the self-check.)
"""
import numpy as np
import engine_filter as ef

FB, N, STEP = ef.FB, ef.N, ef.STEP
LOUD, BEFORE, AFTER, CAP, AROUND = 12., .001, .005, 3., .25          # dB; s; s; dB; s
SURE, NEAR, SPEEDS, SAME = 8., (-4, -2, 0, 2, 4), (-.003, 0., .003), 2   # strength; blocks to weigh together; change of speed in one second; steps of the Fourier transform that count as one speed
V = np.arange(ef.BINS // 2 + 1) * FB / ef.BINS; AT = np.flatnonzero((V >= ef.LOW) & (V <= ef.HIGH)); WIDE = int(8 / (FB / ef.BINS)) // 2 * 2; V = V[AT]


def fill(L):
    i = np.flatnonzero(L > LOUD); d = np.zeros(len(L) + 1, int); np.add.at(d, np.maximum(i - int(BEFORE * FB), 0), 1); np.add.at(d, np.minimum(i + int(AFTER * FB), len(L)), -1); k = np.cumsum(d)[:-1] > 0
    y = np.minimum(L, CAP).astype("f8"); w = int(AROUND * FB); g = ef.smooth(np.where(k, 0, y), w); c = ef.smooth((~k).astype(float), w); m = y[~k].mean() if (~k).any() else 0
    y[k] = np.where(c > .1, g / np.maximum(c, 1e-9), m)[k]; return y


def strengths(x):
    """One row for each change of speed: the strength of every beat from 4 to 130 a second, as in engine_filter.beat()."""
    n = len(x); t = np.arange(n) / FB; o = []
    for r in SPEEDS:
        u = ef.turned(n, 1., r); y = np.interp(np.linspace(0, u[-1], n), u, x) if r else x; S = np.abs(np.fft.rfft((y - y.mean()) * np.hanning(n), ef.BINS)) ** 2
        c = np.cumsum(np.r_[0, np.pad(S, WIDE // 2, mode="reflect")]); Z = np.minimum(S / np.maximum((c[WIDE + 1:] - c[:-WIDE - 1]) / (WIDE + 1), 1e-12), 30); total = np.zeros(len(AT)); top = np.full(len(AT), -np.inf)
        for h in range(1, ef.OVERTONES + 1): j = AT * h; ok = j < len(Z); total[ok] += Z[j[ok]]; top = np.maximum(top, np.where(ok, (total - h) / np.sqrt(h), -np.inf))
        o.append(top)
    return np.array(o, "f4")


def beats(F, L):
    """F: the filled loudness, L: as it was. For every block: (first value, beats a second, change, strength, beats in one whole turn), as engine_filter.beats(), but five blocks weighed together."""
    A = list(range(0, max(1, len(F) - N + 1), STEP)); T = [strengths(F[a:a + N]) for a in A]; M = [t.max(0) for t in T]; M = [np.maximum.reduce([np.roll(m, s) for s in range(-SAME, SAME + 1)]) for m in M]; B = []
    for i, a in enumerate(A):
        g = np.mean([M[i + d] for d in NEAR if 0 <= i + d < len(A)], 0); j = int(g.argmax()); s = float(g[j]); near = np.flatnonzero(abs(V - V[j]) <= .003 * V[j] + .1); q = T[i][:, near]; ri, vi = np.unravel_index(q.argmax(), q.shape); v, r, k = float(V[near[vi]]), SPEEDS[ri], 1; x = L[a:a + N]
        if s >= SURE:
            top = ef.said(x, v, r)
            for m in range(2, 11):
                if v / m < ef.LOW: break
                p = ef.said(x, v / m, r)
                if p > 1.15 * top + .002: top, k = p, m
        B.append((a, v, r, s, k))
    return B


def without_engine(L, t, s, ticks=None):
    """Like engine_filter.without_engine: which of the sounds stay, the lift, and the blocks with an engine."""
    B = beats(fill(L), L); old, ef.SURE = ef.SURE, SURE
    try: T = ef.steady(B)
    finally: ef.SURE = old
    turns = [(a, ef.follow(L[a:a + N], v / k, r), v / k) for a, v, r, _, k in T]; up = ef.lift(L, turns); over = s - ef.LEAST - up[np.clip((t * FB).astype(int), 0, len(up) - 1)]; keep = over >= 0; keep &= ef.even(t, over, turns)
    if ticks is not None: keep &= ~ticks(t, s)
    return keep, up, T


def check():
    """The made-up engines of engine_filter.check(), and the same ones weaker and under many more clicks."""
    first, bad = ef.without_engine, 0
    try: ef.without_engine = without_engine; bad += ef.check()
    finally: ef.without_engine = first
    rng = np.random.default_rng(31122026); print("\nengine of 7.3 turns, 4 blades, 5 dB, under 12 clicks a second   blocks with an engine: first filter, mended")
    for name, k in (("no engine", {}), ("engine", dict(turn=7.3, blades=4, height=5.))):
        L, _ = ef.made(rng, 120, **k); i = rng.choice(len(L) - 40, 1440, replace=False)
        for q, h in enumerate((22., 18., 13.)): L[i + q] = np.maximum(L[i + q], h)
        t, s = ef.tops(L); a, b = (len(f(L, t, s)[2]) for f in (first, without_engine)); ok = b == 0 if not k else b >= 30; bad += not ok; print(f"  {name:12s}{a:4d}{b:4d}   {'ok' if ok else 'NOT AS ASKED'}")
    print("self-check", "passed" if not bad else "FAILED"); return bad


if __name__ == "__main__": raise SystemExit(check() > 0)
