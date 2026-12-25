"""Second, larger pools of made-up whales without a link, for the worlds in which the first pool looked biased.

    python3 -I pools.py WORK

The pools of silence.py hold some 400 callers. Chance alone moves their mean by a few points, and every study drawn from a pool shares that error. Here are new seeds, more
recordings and in three pools twice as many whales that call."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import silence as s

work = Path(sys.argv[1])
for name, share, seed, recordings in (("slow clicks run into the next hunt", .7, 11, 2500), ("slow clicks run into the next hunt", .35, 12, 3000),
                                      ("callers 6 dB louder", .7, 11, 2500), ("no link", .7, 11, 2500)):
    path = work / f"pool-{list(s.WORLDS).index(name)}-{seed}.npy"
    if not path.exists():
        rng, table = np.random.default_rng(seed), []
        for k in range(recordings):
            if k % s.IN_WEEK == 0:
                habit = np.exp(rng.normal(0, .4))
            r = s.made_up_recording(rng, s.BASE | dict(callers=share) | s.WORLDS[name], habit)
            table += [(2022, k, k // s.IN_WEEK, *m) for m in s.recording(*r[:3], r[4], s.slow_rows(*r), True)]
        np.save(path, np.array(table, float))
    t = np.load(path)
    x = s.matched(t)[0]
    v = s.verdict(x, 2000)
    t[:, 0] = 2022 + 2 * (t[:, 2] % 2)
    rng, words = np.random.default_rng(3), []
    for _ in range(400):
        y = t[np.isin(t[:, 2], rng.permutation(recordings // s.IN_WEEK)[:39])]
        c = rng.permutation(np.flatnonzero(y[:, 3] == 1))
        words.append(s.verdict(s.matched(np.delete(y, c[56:], 0))[0], 400)["word"])
    print(f"{name}, {share:.0%} call: {len(x)} callers with peers, hunt again {x[:, 2].mean():.3f}, expected {x[:, 3].mean():.3f}, difference {100 * v['diff']:+.1f} points ({100 * v['lo']:+.1f} to {100 * v['hi']:+.1f})\n"
          f"    studies of 56 callers: adds {words.count('THE CALL ADDS') / 4:.1f}%, not what the finding has {words.count('IT DOES NOT ADD WHAT THE FINDING HAS') / 4:.1f}%, undecided {words.count('UNDECIDED') / 4:.1f}%", flush=True)
