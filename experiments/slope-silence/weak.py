"""Does the damaged hydrophone at 250 m lose clicks? The first 40 minutes of five Slope files and one of Canyon, read with it and without it.

    python weak.py TMP      fetches the first 160 MB of each file into TMP, checks their SHA-256 (ranges.tsv) and keeps them

Prints the clicks found with four and with three hydrophones, the number of clicks compared, and the level of these clicks and of the noise at
175, 200, 250 and 275 m against the hydrophone at 200 m. The clicks compared are chosen without the one at 250 m."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pinned
import three
import vla

FILES = [("slope", n) for n in ("2018_0525_052229", "2018_0614_022158", "2018_0615_163237", "2018_0717_034026", "2018_0726_093349")] + [("canyon", "2018_0707_065929")]


def one(a):
    tmp, site, name = a
    p = f"{tmp}/{site}_{name}.flac"
    pinned.get(p, site, name, 160_000_000)
    plain, out, N, four, less = vla.sweep, [], [], 0, 0
    for t in range(0, 2400, 60):
        x = vla.read(p, t, 60)
        if not x.any():
            break
        d, noise = three.clicks(x)
        vla.sweep = plain
        less += len(d)
        four += len(three.four(x)[0])
        N.append(np.median(noise, 0))
        e = np.stack([vla.envelope(x[:, c]) for c in range(4)], 1)
        for r in d[d[:, 6:10].min(1) > 8][:300]:
            late = vla.DELAY[np.abs(vla.DELAY[:, 3] - r[3]).argmin()]
            q = int(r[0] * vla.FS)
            out.append([e[max(0, q + int(round(late[c])) - 6):q + int(round(late[c])) + 7, c].max() for c in range(4)])
    o, N = np.array(out), np.nanmedian(N, 0)
    db = lambda v: " ".join(f"{q:+.1f}" for q in 20 * np.log10(v))
    return f"{site} {name}: four {four}, three {less} ({less / four - 1:+.0%}); {len(o)} compared, clicks {db(np.median(o / o[:, 1:2], 0))} dB, noise {db(N / N[1])} dB"


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as pool:
        print(*pool.map(one, [(sys.argv[1], *f) for f in FILES]), sep="\n")
