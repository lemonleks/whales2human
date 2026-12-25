"""Could another whale seem to add something only because a whale's own course is measured badly? After the score.   python3 way_noise.py NAME [...]

The own earlier drift is split in two halves of its track. How well one half foretells the other says how much of a drift is noise. Then it is worked out what the fit would show if a course came from the true own past alone."""
import csv
import gzip
import sys

import numpy as np

import way as Y
import who as W
from way import F


def halves(name):
    """z of the first and of the second half of every track with eight windows or more"""
    paths = {}
    for r in csv.DictReader(gzip.open(W.HERE.parent / "aeon" / Y.TRACKS[W.PACE[name][0]], "rt")):
        if r["tilt"] == "0" and r["station_day"][:-8] == W.PACE[name][1]:
            paths.setdefault((r["recording"], r["whale"]), []).append((float(r["second"]), float(r["bearing"])))
    p = [np.array(v) for v in paths.values() if len(v) >= 8]
    return np.array([(F.drift(v[:len(v) // 2])[0], F.drift(v[len(v) // 2:])[0]) for v in p])


def main(names):
    D = [Y.load(n) for n in names]
    S = Y.strict(D, [W.relate(d) for d in D])
    h = np.concatenate([halves(n) for n in names])
    r = (h[:, 0] @ h[:, 1]) / np.sqrt((h[:, 0] @ h[:, 0]) * (h[:, 1] @ h[:, 1]))
    whole = 2 * r / (1 + r)
    T, week = Y.rows(D, S)
    T = T[np.isfinite(T).all(1)]
    y, a, b = T.T
    rho = (a @ b) / np.sqrt((a @ a) * (b @ b))
    print(" and ".join(names))
    print(f"  halves of one track agree by {r:.2f}, so {whole:.0%} of a drift is course and the rest noise. {len(h)} tracks")
    sa, sb = np.sqrt((a @ a) / len(a)), np.sqrt((b @ b) / len(b))
    true = min(1, abs(rho) / np.sqrt(whole))                                  # likeness of another whale to the true own past
    beta = (a @ y) / (a @ a) / whole                                          # what the true own past would foretell
    got = np.linalg.solve([[sa * sa, rho * sa * sb], [rho * sa * sb, sb * sb]], [beta * whole * sa * sa, beta * true * np.sqrt(whole) * sa * sb * np.sign(rho)])
    print(f"  noise alone would give another whale {got[1]:+.2f} beside its own {got[0]:+.2f}, seen {np.linalg.lstsq(T[:, 1:], y, rcond=None)[0][1]:+.2f}")


if __name__ == "__main__":
    main(sys.argv[1:])
