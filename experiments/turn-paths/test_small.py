"""Small exhaustive checks, including histories with crossing constraints."""
from itertools import product
from pathlib import Path
from random import Random
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent.resolve()))
import score


def cost(seq, labels):
    alphabet = set(labels) | {None}
    return min(sum(x != (a, b)[z] for x, z in zip(labels, seq))
               for a, b in product(alphabet, repeat=2) if a != b or a is None)


def brute(left, right, edges, queries):
    results = []
    for seq in product((0, 1), repeat=len(left)):
        if any(seq[i] == seq[j] for i, j in edges):
            continue
        paid = cost(seq, left)+cost(seq, right)
        hits = [0]*4
        for j, (cue, control) in queries:
            for k, guess in enumerate((cue, 1, -1, control)):
                hits[k] += seq[j] == seq[j-(2 if guess > 0 else 1)]
        results.append((paid, [hits[0]-h for h in hits[1:]]))
    return results


def test_search():
    rng = Random(3445)
    for _ in range(120):
        n = rng.randrange(3, 9)
        left, right = [tuple(rng.choices('123', k=n)) for _ in range(2)]
        truth = rng.choices([0, 1], k=n)
        edges = tuple((i, j) for j in range(n) for i in range(j)
                      if truth[i] != truth[j] and rng.random() < 0.35)
        queries = tuple((i, (rng.choice([-1, 1]), rng.choice([-1, 1])))
                        for i in range(2, n) if rng.random() < 0.8)
        answers = brute(left, right, edges, queries)
        for axis, sign in product(range(3), (-1, 1)):
            minimum, results = score.optimize(left, right, edges, queries, axis, sign)
            assert minimum == min(x for x, _ in answers)
            for extra in [0, 1, 2, None]:
                expected = max((sign*g[axis], g[1]) for x, g in answers
                               if extra is None or x <= minimum+extra)
                actual = max(v[:2] for k, v in results.items()
                             if k is None and extra is None or
                             k is not None and extra is not None and k <= extra)
                assert actual == expected


def test_boundary():
    for gap in (score.D('0.2'), score.D('0.4')):
        u = [score.D(0), score.D('0.3')]
        v = [score.D(1), 1+gap]
        for later in ([2, 3], [4, 10], []):
            prefix = [u, v+later]
            sign = score.guess(*prefix)
            for w in (v[1], v[1]+score.MS):
                result = score.windows.issues({2: ((sign, sign), w-v[1])})
                assert result == ({} if w == v[1] else {2: 1 if gap > u[1] else -1})


if __name__ == '__main__':
    test_search()
    test_boundary()
    print('120 exhaustive problems and cutoff checks passed')
