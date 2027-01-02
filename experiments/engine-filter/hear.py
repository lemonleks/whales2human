"""The two versions that are compared, on a loudness curve L (dB over the noise, FB values a second):

    old     version 4 of our echo finder with its mends (T-4607, T-5021) and with the mend for wide ticks (wide_ticks.py)
    new     the same, but engine_filter.py goes first

look(L, engine)   -> the echo lines [(middle s, delay ms, drift)], the sounds listed, the blocks with an engine
mixed(A, B)       -> two loudness curves added and centred again. Each is over the noise of its own recording, so the recorded levels are not kept (review of #5337)
"""
import pathlib, sys
sys.modules["coverage"] = None                      # ../california-four has a program of that name, and numba would take it for the package
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / "california-four")]
import numpy as np
import read_both as b, no_ticks, finder4
import engine_filter as ef, wide_ticks

r, FB, CLICK, SOUNDS = b.r, ef.FB, b.r.w.CLICK_DB, no_ticks.SOUNDS
no_ticks.ticks = wide_ticks.ticks
ticks = lambda t, s: wide_ticks.ticks(t, s)[0]


def load(): r.w.PREFIX, r.w.BUCKET = b.places_here.ISLANDS; r.r4.load()


def level(L): return np.clip(np.round(L * 4), 0, 255).astype("u1")


def near(a, b, far=.002):
    if len(b) < 2: return np.zeros(len(a), bool)
    i = np.clip(np.searchsorted(b, a), 1, len(b) - 1); return np.minimum(abs(b[i] - a), abs(b[i - 1] - a)) < far


def heard(L):
    """The curve as the finder takes it, with the sounds that are loud enough to be clicks."""
    y = SOUNDS(dict(L=level(L), t=np.zeros(0), s=np.zeros(0))); k = y["s"] >= CLICK; return dict(L=level(L), t=y["t"][k], s=y["s"][k])


def filtered(L):
    """-> all sounds of the curve, which of them the engine filter keeps, the lift, the blocks with an engine"""
    y = SOUNDS(dict(L=level(L), t=np.zeros(0), s=np.zeros(0))); L4 = level(L) / 4.; keep, up, T = ef.without_engine(L4, y["t"], y["s"], ticks); return y, keep, up, T


def find(z): return [tuple(map(float, u[:3])) for u in r.early(b.find41(z, r.rs.find(z) if len(z["t"]) >= 8 else [], "i_mix_00")[0])]


def look(L, engine=False):
    z = heard(L)
    if not engine: return find(z), len(no_ticks.sounds(z)["t"]), 0
    y, keep, up, T = filtered(L)
    if not T: return find(z), int(keep.sum()), 0
    t = y["t"][keep]; L2 = level(np.maximum(z["L"] / 4. - up, 0)); k = near(z["t"], t); z = dict(L=L2, t=z["t"][k], s=z["s"][k]); s = L2[np.clip((t * FB).astype(int), 0, len(L2) - 1)] / 4.
    only = lambda z_, least=finder4.BASE: dict(L=L2, t=t[s >= least], s=s[s >= least]); no_ticks.SOUNDS = only; old, finder4.sounds = finder4.sounds, only
    try: return find(z), len(t), len(T)
    finally: no_ticks.SOUNDS, finder4.sounds = SOUNDS, old


def mixed(A, B):
    n = min(len(A), len(B)); L = 10 * np.log10(np.maximum(10 ** (A[:n] / 10) + 10 ** (B[:n] / 10) - 1, 1)); h = int(FB); at = np.arange(0, n, h)
    return np.maximum(L - np.interp(np.arange(n), at, [np.median(L[max(0, c - h):c + h:7]) for c in at]), 0)
