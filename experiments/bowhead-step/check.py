"""Second reading of Figure 6(b), written apart from read_figures.py and lockstep.py. Input: the Figure 6 picture.

Every wrong day gets the same fault as the true day: red ink under the moved black dots is wiped out first.
"""
import sys
import numpy as np
from PIL import Image

im = np.array(Image.open(sys.argv[1]).convert("RGB"), dtype=np.int32)[545:862, 146:1606]
R, G, B = im[:, :, 0], im[:, :, 1], im[:, :, 2]
turn = np.exp(1j * np.pi * (703.5 - np.arange(545, 862)) / 136)[:, None]


def direction(ink, clear):
    n = ink.sum(0)
    z = (ink * turn).sum(0) / np.where(n, n, 1)
    return np.where(np.abs(z) > clear, np.exp(1j * np.angle(z)), np.nan)


def table(red, black, first, last, clear, wipe):
    res = []
    for k in range(-20, 21):
        i, j = first + 61 * k, last + 61 * k
        if i < 0 or j > 1460:
            continue
        bl = black[:, i:j]
        rd = red[:, first:last] & ~bl if wipe else red[:, first:last]
        q = direction(rd, clear) * np.conj(direction(bl, clear))
        res.append((k, abs(np.nanmean(q)), np.isfinite(q).mean()))
    true = [x for k, x, _ in res if k == 0][0]
    return true, sum(x >= true for _, x, _ in res), len(res), max(x for k, x, _ in res if k), [c for k, _, c in res if k == 0][0]


for name, red, black in (("ink limits of the plan", (R > 180) & (G < 120) & (B < 120), (R < 90) & (G < 90) & (B < 90)),
                         ("wider ink limits", (R > 150) & (G < 150) & (B < 150) & (R - G > 60), (R < 130) & (G < 130) & (B < 130))):
    for clear in (.3, .5, .8):
        for wipe in (False, True):
            t = [table(red, black, *w, clear, wipe) for w in ((0, 432), (1113, 1460))]
            print(f"{name}, clear above {clear}, cover {'copied to wrong days' if wipe else 'as printed'}: " +
                  " and ".join(f"{x[0]:.2f} place {x[1]} of {x[2]} (best wrong day {x[3]:.2f}, clear {x[4]:.0%})" for x in t))
