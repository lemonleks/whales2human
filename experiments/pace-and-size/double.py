"""Is a large whale a small one read double? Then its print has a peak at exactly half of its spacing

    python3 double.py NAME=FOLDER[,FOLDER ...] [...]        folders with what listen.py kept, one for each recorder"""

import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / f) for f in ("adeon", "start-stop")]
import length

Q = length.LAG[length.KEEP] * 1e3
WIDE = int(1.2 / (Q[1] - Q[0])) | 1


def prints(folder):
    """Clear spacings of a recorder, each with the curve in which it is the highest peak"""
    for path in sorted(pathlib.Path(folder).glob("*Z.npz")):
        with np.load(path) as z:
            for k in z.files:
                if k.startswith("pulses"):
                    c = z[k].astype(float)
                    s, _, clear = length.spacing(c)
                    if clear:
                        m = (c / np.median(c[..., Q > 5], axis=-1, keepdims=True)).mean((0, 1))
                        yield s, m - length.median_filter(m, WIDE)


if __name__ == "__main__":
    for word in sys.argv[1:]:
        name, folders = word.split("=")
        every = [r for f in folders.split(",") for r in prints(f)]
        for what, low, high, at in (("5 ms or more, looked at half", 5.0, 9.0, 0.5), ("2.4 to 4.4 ms, looked at the double", 2.4, 4.4, 2.0)):
            here = [(s, y) for s, y in every if low <= s < high]
            if len(here) >= 20:
                share = {k: np.array([np.interp(s * at * k, Q, y) / np.interp(s, Q, y) for s, y in here]) for k in (1.0, 0.93, 1.07)}
                beside = np.concatenate([share[0.93], share[1.07]])
                print(f"{name}, {what}: {len(here)} prints. Height there over that at the spacing: middle {np.median(share[1.0]):+.3f}, beside it {np.median(beside):+.3f}. Over a half: {np.mean(share[1.0] > 0.5):.1%}, beside it {np.mean(beside > 0.5):.1%}")
