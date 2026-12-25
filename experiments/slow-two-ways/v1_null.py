"""Is version 1 of ways.py centred on zero when nothing reacts? It is not.

    git show 506b1caac:experiments/slow-two-ways/ways.py > /tmp/v1/ways_v1.py
    python3 -I v1_null.py /tmp/v1 ../slow-listeners

Version 1 scores 200 rotations of the bouts of 2023, the null data of plan.md. Expect A +0.0069 (se 0.0009), B -0.1165 (se 0.0129)."""
import random
import sys

sys.path.insert(0, sys.argv[1])
import ways_v1 as V

R, B, L = V.read(sys.argv[2], ["2023"])


def rotated(seed):
    rng, out = random.Random(seed), {}
    for short in (False, True):
        names = sorted(n for n in B if (R[n] < 400) == short)
        k = rng.randrange(1, len(names))
        for j, n in enumerate(names):
            out[n] = B[names[(j + k) % len(names)]]
    return out


a, b = [], []
for seed in range(200):
    rows = V.measure(R, rotated(seed), L, True)
    for out, col in ((a, 1), (b, 2)):
        x = [r[col] for r in rows if r[col] is not None]
        out.append(sum(x) / len(x))
se = lambda v: (sum((u - sum(v) / len(v)) ** 2 for u in v) / (len(v) - 1) / len(v)) ** 0.5
print(f"  version 1 on 200 rotations of 2023: A {sum(a) / 200:+.4f} (se {se(a):.4f}), B {sum(b) / 200:+.4f} (se {se(b):.4f})")
