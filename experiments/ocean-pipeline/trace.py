"""Post hoc localization of the discordant null decisions. MIT."""
from collections import Counter
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from detector import DEN, READERS, history, read
from peaks import directional
from render import pair
from scenes import generate, region, SEEDS


def main():
    start, stop = region("null")
    counts = Counter()
    witnesses = {}
    for seed in SEEDS["check"]:
        g = generate(seed)
        soft, loud = pair(g, "null")
        # Include every sample read by the peak test, even just outside the gate.
        np.testing.assert_array_equal(soft[..., start-4:stop+5], loud[..., start-4:stop+5])
        a, b = [directional(x, start, stop) for x in (soft, loud)]
        np.testing.assert_array_equal(a, b)
        left, right = [history(x, start, stop) for x in (soft, loud)]
        soft_pos, loud_pos = [read(x, start, stop) for x in (soft, loud)]
        for reader in READERS:
            for i, t in enumerate(g.times("null")):
                if not g.truth("null", "soft")[i]:
                    assert soft_pos[reader][i] == loud_pos[reader][i] == -1
                    continue
                strength = int(a[i, t-start])
                q = (t-start)//64
                thresholds = [p[reader][i, q] for p in (left, right)]
                decisions = [DEN*strength**2 > 25*v for v in thresholds]
                assert all(pos[reader][i] == (t if passes else -1)
                           for pos, passes in zip((soft_pos, loud_pos), decisions))
                assert thresholds[1] >= thresholds[0]
                status = ("unpaired" if not strength else "both" if decisions[1] else
                          "soft_only" if decisions[0] else "below_both")
                counts[reader, status] += 1
                witnesses.setdefault((reader, status), (seed, i, int(t), g.scale,
                                     g.loud, g.echo, strength, *thresholds))
    print("reader both soft_only below_both no_directional_pair")
    for reader in READERS:
        print(reader, *(counts[reader, s] for s in ("both", "soft_only", "below_both", "unpaired")))
    print("first case seed trial onset scale cue echo strength soft_power_x2048 loud_power_x2048")
    for key, row in sorted(witnesses.items()):
        print(*key, *row)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    main()
