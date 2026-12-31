"""Synthetic replay checks for T-5072 and T-4259. No data files required."""
import ast
import io
import runpy
from contextlib import redirect_stdout
from itertools import combinations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def rank_check():
    # This script reads private inputs at module level. Load only its definitions.
    path = ROOT / "still-rank/score.py"
    module = ast.parse(path.read_text(encoding="utf-8"))
    module.body = [s for s in module.body if isinstance(s, (ast.Import, ast.ImportFrom, ast.FunctionDef))]
    namespace = {}
    exec(compile(module, str(path), "exec"), namespace)
    cases = [([2, 1], [1, 2]), ([1, 1, 3], [2, 1, 3]), ([1, 3, 1, 4], [4, 2, 3, 1])]
    groups = {}
    rotations = []
    for date, (counts, after) in enumerate(cases):
        n = len(counts)
        groups[str(date), "tag"] = [(i, i, counts[i], 0, after[i]) for i in range(n)]
        # Each pair earns 0, 1 or 2 half-credits. Express each date in twelfths.
        scores = []
        for shift in range(n):
            total = 0
            for i, j in combinations(range(n), 2):
                dx = counts[(i + shift) % n] - counts[(j + shift) % n]
                sign = dx * (after[i] - after[j])
                total += 1 + (sign > 0) - (sign < 0)
            scores.append(total * (12 // (n * (n - 1))))
        rotations.append(scores)
    observed = sum(row[0] for row in rotations)
    assert sum(sum(draw) >= observed for draw in product(*rotations)) == 20
    output = io.StringIO()
    with redirect_stdout(output):
        namespace["analyse"]("fixture", groups)
    assert output.getvalue().splitlines()[-1].split()[:3] == ["rotations", "20", "24"]
    print("T-5072: 20/24 rotations")


def bearing_check():
    path = ROOT / "recheck-pacific-bearing-bend/score.py"
    reconstruct = runpy.run_path(str(path))["reconstruct"]
    key = ("BACNH", "20261231T110000")
    pairs = [key + (1, 2)]

    def marks(angle, step):
        return [(60*m + 1 + i*step, angle + m) for m in range(10) for i in range(14)]

    clicks = {key + (1,): marks(0, 4), key + (2,): marks(50, 4.23)}
    assert len(reconstruct(pairs, clicks)[0]) == 4
    assert reconstruct(pairs, {})[1] == {"history": 4}
    original = reconstruct.__globals__["minutes"]

    def leaky(rows):
        bins = original(rows)
        if any(t >= 240 for t, _ in rows):
            bins[0] = None
        return bins

    reconstruct.__globals__["minutes"] = leaky
    try:
        reconstruct(pairs, clicks)
    except ValueError as error:
        if "Post-cutoff marks" not in str(error):
            raise
    else:
        raise AssertionError("Future-dependent rejection went unnoticed")
    finally:
        reconstruct.__globals__["minutes"] = original
    print("T-4259: 4 issued, 4 excluded, synthetic leak detected")


if __name__ == "__main__":
    rank_check()
    bearing_check()
