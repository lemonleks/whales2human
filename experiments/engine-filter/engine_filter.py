#!/usr/bin/env python3
"""Takes the sound of a ship's engine out BEFORE anything looks for whale clicks and echoes.

    python3 engine_filter.py            the self-check: made-up engines of known speed, ticks, and noise alone

What goes in: L, the loudness curve in dB over the noise (FB = 4,167 values a second), and the sounds found on it (time t, loudness s).
What comes out: the same sounds without those of the engine, and `up`, how far the engine lifts the loudness at every moment.

1. beat()    In blocks of 6 s (a new one every 3 s): which steady turn explains the loudness best? Its overtones are added up. The turn may speed up a little.
2. said()    The whole turn of the shaft, not only the beat of its blades: the one that best foretells one half of the turns from the other half.
3. steady()  It is an engine only if about a minute around it beats strongly at the same turn. Quick rows of a hunting whale last seconds.
4. follow()  Inside a block the turn is followed as it wanders.
5. lift()    What comes back at the same place of every turn is the engine, and also the engine's own echo. A sound must stand 6 dB over it.
6. even()    No place of the turn may hold more sounds than its quiet places, but for chance.
Ticks of the recorder (exactly 50 a second and the like) are taken out last, by no_ticks2.py.
"""
import numpy as np

FB = 25000 / 6                                      # loudness values a second
BLOCK, HOP = 6., 3.                                 # s
CUT = 12.                                           # dB: louder than this counts as this much, so a few loud clicks make no beat
LOW, HIGH, OVERTONES, BINS = 4., 130., 8, 1 << 16   # turns a second; overtones added up; size of the Fourier transform
SPEEDS = np.linspace(-.006, .006, 7)                # change of the speed in one second, as a part of it
ASK, SURE = 9., 12.                                 # strength of a beat: from here on the whole turn is looked for; a sure beat
AROUND, NEED, SAME = 10, .7, .03                    # blocks to each side; the part of them that must beat alike; how far the turn may drift in five blocks
LOUD, QUIET, SLACK, PLACE = .95, .25, 1., .001      # of the loudness at one place of the turn; of the places; dB; s
LEAST = 6.                                          # dB a sound must stand over noise and engine
N, STEP = int(BLOCK * FB), int(HOP * FB)


def turned(n, v, r):
    """How many turns have passed at each value, at v a second and a change r."""
    t = np.arange(n) / FB
    return v * (t + .5 * r * (t * t - t * n / FB))


def beat(L):
    """The turn that explains this block best: (turns a second, change, strength over chance)."""
    x = np.minimum(L, CUT).astype("f8"); n = len(x); t = np.arange(n) / FB; best = (0., 0., 0.)
    v = np.arange(BINS // 2 + 1) * FB / BINS; i = np.flatnonzero((v >= LOW) & (v <= HIGH)); w = int(8 / (FB / BINS))
    for r in SPEEDS:
        u = turned(n, 1., r); y = np.interp(np.linspace(0, u[-1], n), u, x) if r else x
        S = np.abs(np.fft.rfft((y - y.mean()) * np.hanning(n), BINS)) ** 2
        around = np.convolve(np.pad(S, w // 2, mode="reflect"), np.ones(w + 1) / (w + 1), "same")[w // 2:w // 2 + len(S)]
        Z = np.minimum(S / np.maximum(around, 1e-12), 30); total = np.zeros(len(i)); top = np.full(len(i), -np.inf)
        for h in range(1, OVERTONES + 1):
            j = i * h; ok = j < len(Z); total[ok] += Z[j[ok]]; top = np.maximum(top, np.where(ok, (total - h) / np.sqrt(h), -np.inf))
        k = int(top.argmax())
        if top[k] > best[2]: best = (float(v[i[k]]), float(r), float(top[k]))
    return best


def said(L, v, r):
    """How much of the loudness one half of the turns foretells of the other half (1: all)."""
    p = turned(len(L), v, r); k = max(4, int(1 / v / .001)); b = (p % 1 * k).astype(int); x = np.minimum(L, CUT); o = 0.
    odd = (np.floor(p / (4 if v > 40 else 1)).astype(int) % 2).astype(bool)
    for u in (odd, ~odd):
        a = np.bincount(b[u], x[u], k) / np.maximum(np.bincount(b[u], minlength=k), 1); W = (a + np.roll(a, 1) + np.roll(a, -1)) / 3
        y = x[~u]; o += 1 - ((y - W[b[~u]]) ** 2).sum() / max(((y - y.mean()) ** 2).sum(), 1e-9)
    return o / 2


def beats(L):
    """For every block: (first value, beats a second, change, strength, beats in one whole turn)."""
    B = []
    for a in range(0, max(1, len(L) - N + 1), STEP):
        x = L[a:a + N]; v, r, s = beat(x); k = 1
        if s >= ASK:
            top = said(x, v, r)
            for j in range(2, 11):
                if v / j < LOW: break
                q = said(x, v / j, r)
                if q > 1.15 * top + .002: top, k = q, j
        B.append((a, v, r, s, k))
    return B


def steady(B):
    """The blocks with an engine: at least NEED of the blocks around beat strongly, at the same turn or a whole multiple of it."""
    def alike(x, y, far): q = max(x, y) / min(x, y); return abs(q - round(q)) <= far * q and round(q) <= 4
    sure = [b[3] >= SURE for b in B]; o = []
    for i, b in enumerate(B):
        if not sure[i]: continue
        a = max(0, min(i - AROUND, len(B) - 2 * AROUND - 1)); w = range(a, min(len(B), a + 2 * AROUND + 1))
        if sum(sure[j] and alike(b[1], B[j][1], SAME * (1 + abs(i - j) / 5)) for j in w) >= NEED * len(w): o.append(b)
    return o


def smooth(x, w):
    c = np.r_[0, np.cumsum(x)]; n = len(x); a = np.clip(np.arange(n) - w // 2, 0, n); b = np.clip(np.arange(n) - w // 2 + w, 0, n)
    return (c[b] - c[a]) / (b - a)


def follow(x, v, r, rounds=2):
    """Turns passed at each value, with what the engine wanders: read from the strongest overtone in windows of 40 of its beats (.4 s or more)."""
    n = len(x); p = turned(n, v, r); y = np.minimum(x, CUT); y = y - smooth(y, int(.25 * FB))
    for _ in range(rounds):
        h = int(np.argmax([abs((y * np.exp(-2j * np.pi * h * p)).mean()) for h in range(1, 13)])) + 1
        c = smooth(y * np.exp(-2j * np.pi * h * p), int(max(.4, 40 / (v * h)) * FB)); d = np.unwrap(np.angle(c[::50]))
        d = np.interp(np.arange(n), np.arange(len(d)) * 50, d); p = p + (d - d.mean()) / (2 * np.pi * h)
    return p


def lift(L, turns):
    """How far the engine lifts the loudness at every value, dB over the quiet part of the turn; 0 without an engine."""
    up = np.zeros(len(L), "f4")
    for a, p, v in turns:
        x = L[a:a + N]; n = max(6, int(round(1 / v / PLACE))); b = (p % 1 * n).astype(int) % n; o = np.argsort(b, kind="stable"); y = x[o]; c = np.searchsorted(b[o], np.arange(n + 1))
        C = np.array([np.quantile(y[c[i]:c[i + 1]], LOUD) if c[i + 1] > c[i] else 0. for i in range(n)]); C = np.maximum(C, (np.roll(C, 1) + np.roll(C, -1)) / 2)
        up[a:a + len(x)] = np.maximum(up[a:a + len(x)], np.maximum(C - np.quantile(C, QUIET) - SLACK, 0)[b])
    return up


def even(t, over, turns, most=80):
    """False for the sounds that are too many at one place of the turn; the loudest stay."""
    keep = np.ones(len(t), bool)
    for a, p, v in turns:
        i = np.flatnonzero((t >= a / FB) & (t < (a + len(p)) / FB) & (over >= 0))
        if len(i) < 20: continue
        q = p[np.minimum(((t[i] - a / FB) * FB).astype(int), len(p) - 1)]; m = int(np.clip(1 / v / PLACE, 6, most)); drop = np.zeros(len(i), bool)
        for shift in (0, .5):
            b = ((q % 1) * m + shift).astype(int) % m; n = np.bincount(b, minlength=m); g = np.quantile(n, QUIET); g = int(np.ceil(g + 2 * np.sqrt(g + .25)))
            for c in np.flatnonzero(n > g): j = np.flatnonzero(b == c); drop[j[np.argsort(-over[i[j]])[g:]]] = True
        keep[i[drop]] = False
    return keep


def without_engine(L, t, s, ticks=None):
    """Which of the sounds stay, the lift, and the blocks with an engine. ticks(t, s): which sounds are ticks of the recorder."""
    T = steady(beats(L)); turns = [(a, follow(L[a:a + N], v / k, r), v / k) for a, v, r, _, k in T]; up = lift(L, turns)
    over = s - LEAST - up[np.clip((t * FB).astype(int), 0, len(up) - 1)]; keep = over >= 0; keep &= even(t, over, turns)
    if ticks is not None: keep &= ~ticks(t, s)
    return keep, up, T


# ---- self-check ----------------------------------------------------------------------------------------------

def tops(L, least=LEAST, apart=16):
    """Peaks of the made loudness, `apart` values or more from a louder one."""
    i = np.flatnonzero((L[1:-1] >= L[:-2]) & (L[1:-1] > L[2:]) & (L[1:-1] >= least)) + 1; keep = np.zeros(len(L), bool)
    for j in i[np.argsort(-L[i], kind="stable")]:
        if not keep[max(0, j - apart + 1):j + apart].any(): keep[j] = True
    i = np.flatnonzero(keep); return (i + .5) / FB, L[i].astype(float)


def made(rng, seconds, turn=None, blades=1, drift=0., echo=None, height=9., clicks=True):
    """A loudness curve with noise, an engine of a known turn (and its own echo), and whale-like clicks with an echo 200 ms later. Returns L, times of the clicks and echoes."""
    n = int(seconds * FB); x = np.abs(rng.normal(size=n) + 1j * rng.normal(size=n)) ** 2; x = np.convolve(x, np.ones(4) / 4, "same"); own = []
    if turn:
        u = np.arange(n) / FB; f = turn * (1 + drift * np.sin(2 * np.pi * u / 37)); p = np.cumsum(f) / FB; strong = rng.uniform(.6, 1.4, blades)
        for late in [0.] + ([echo] if echo else []):
            q = np.interp(u - late, u, p); b = np.floor(q * blades).astype(int) % blades; w = (q * blades % 1) / (turn * blades)
            x = x * (1 + (10 ** (height / 10) - 1) * strong[b] * (w < .004) * (.5 if late else 1))
    if clicks:
        c = np.cumsum(rng.uniform(.7, 1.1, int(seconds))); c = c[c < seconds - 1]
        for t0, d in [(t, 20.) for t in c] + [(t + .2, 14.) for t in c]:
            i = int(t0 * FB); x[i:i + 3] += 10 ** (d / 10) * np.array([1, .5, .2]); own.append(t0)
    L = 10 * np.log10(np.maximum(x / np.median(x), 1)); return L.astype("f4"), np.sort(own)


def check():
    rng = np.random.default_rng(30122026); bad = 0
    near = lambda a, b: np.array([len(b) > 0 and np.abs(b - u).min() < .003 for u in a], bool)
    print("made sound                                   engine blocks  turn asked  turn found  engine sounds left  clicks and echoes left")
    for name, k in (("noise and clicks, no engine", {}), ("5.10 turns a second, 4 blades", dict(turn=5.1, blades=4)), ("8.33 turns, 3 blades, wandering 1 of 100", dict(turn=8.33, blades=3, drift=.01)), ("16.7 turns, own echo after 6 ms", dict(turn=16.7, echo=.006)), ("27.0 turns, wandering 1 of 100", dict(turn=27., drift=.01))):
        L, own = made(rng, 120, **k); t, s = tops(L); stay, up, T = without_engine(L, t, s); mine = near(t, own); v = float(np.median([b[1] / b[4] for b in T])) if T else 0.; was = near(own, t); now = near(own, t[stay]); blocks = len(beats(L)); w = k.get("turn", 0)
        r = v / w if w and v else 0; whole = bool(w and v) and min(abs(r - round(r)) / max(r, 1), abs(1 / r - round(1 / r)) * r) < .02 if r else False
        ok = (not T and stay.all()) if not w else (len(T) >= .8 * blocks and whole and (stay & ~mine).sum() <= .35 * (~mine).sum() and now.sum() >= .85 * was.sum()); bad += not ok
        print(f"{name:44s} {len(T):4d} of {blocks:3d}  {w:10.2f}  {v:10.2f}  {(stay & ~mine).sum():6d} of {(~mine).sum():6d}  {now.sum():6d} of {was.sum():6d}   {'ok' if ok else 'NOT AS ASKED'}")
    print("self-check", "passed" if not bad else f"FAILED in {bad}"); return bad


if __name__ == "__main__": raise SystemExit(check() > 0)
