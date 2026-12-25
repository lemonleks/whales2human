"""The whole rule on real whales that made no slow click: some of them are called callers.

    python3 -I null.py WORK SEASON...

In every draw 56 recordings (or as many as there are) give one false caller each: another whale at a silence drawn from those of the real callers. Real callers are left out.
A sound rule then says yes in about 1 draw of 40."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import silence as s

work, seasons = Path(sys.argv[1]), sys.argv[2:]
t, _ = s.load(work, seasons, True)
silences = t[t[:, 3] == 1, 4]
t = t[(t[:, 3] == 0) & (t[:, 8] <= s.CROWD)]
print("Other whales of", ", ".join(seasons))
s.by_silence(t)
rng, words, diff, n = np.random.default_rng(5), [], [], []
for _ in range(400):
    x, false = t.copy(), []
    for r in rng.permutation(np.unique(t[:, 1])):
        k = np.flatnonzero((t[:, 1] == r) & (t[:, 4] == rng.choice(silences)))
        if len(k) and len(false) < 56:
            false.append(rng.choice(k))
    x[false, 3] = 1
    y = s.matched(x)[0]
    v = s.verdict(y, 1000)
    words.append(v["word"]); diff.append(v["diff"]); n.append(v["n"])
print(f"false callers, 400 draws of {np.median(n):.0f}: adds {words.count('THE CALL ADDS') / 4:.1f}%, not what the finding has {words.count('IT DOES NOT ADD WHAT THE FINDING HAS') / 4:.1f}%, "
      f"undecided {words.count('UNDECIDED') / 4:.1f}%. Difference {100 * np.mean(diff):+.1f} points on average, spread {100 * np.std(diff):.1f}")
