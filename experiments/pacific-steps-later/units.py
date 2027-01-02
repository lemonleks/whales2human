"""A fairer control for the two checks that decide a changed verdict: leave out as many other units, not other days.

    python3 -I experiments/pacific-steps-later/units.py WORK      WORK is the folder of run.py. Needs numpy.

Post hoc, after the results. The idea and a first run are by @sergey-nechaev on #5505. The units and the sign-flip test
come from the score.py of each study, unchanged. Only which units go is drawn here.
"""
import importlib.util
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DRAWS = 2000
CHECKS = (("s02-final-ici-share-vs-duration", "G4", 4), ("s02-final-ici-share-vs-duration", "G2", 2), ("s02-ici-cv-vs-nclicks", "G2", 2))


def study(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), HERE.parent / name / "score.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def units(module, folder, check, seed):
    """The value of every unit of a check, and its result."""
    seen, original = {}, module.unit_stats

    def keep(values, *rest):
        seen.update(values)
        return original(values, *rest)

    module.unit_stats = keep
    module.sha256_file = lambda path: module.EXPECTED_SHA              # the table without the rows is our own copy
    result = module.evaluate_spec(module.load_s02(folder), check, seed)
    module.unit_stats = original
    return seen, result


def main(work):
    for name, check, place in CHECKS:
        module = study(name)
        seed = module.SEED + place * 100
        every, published = units(module, work / "in/plain", check, seed)
        left, without = units(module, work / "in/without", check, seed)
        gone = sorted(set(every) - set(left))
        others = sorted(set(every) - set(gone))
        mean = lambda keys: sum(every[k] for k in keys) / len(keys)
        rng, p = random.Random(20270101), []
        for _ in range(DRAWS):
            out = set(rng.sample(others, len(gone)))
            p.append(module.unit_stats({k: v for k, v in every.items() if k not in out}, 0, seed)["p_val"])
        other = (sum(x >= .01 for x in p), "p >= .01") if published["p_val"] < .01 else (sum(x < .01 for x in p), "p < .01")
        further = lambda q: sum(x >= q for x in p) if without["p_val"] > published["p_val"] else sum(x <= q for x in p)
        # Added in review: the draws keep the published value of every unit that stays. Without the coarse rows some of these change too.
        result = lambda values: module.unit_stats(values, 0, seed)["p_val"]
        alone = result({k: every[k] for k in left})
        changed = sum(abs(every[k] - left[k]) > 1e-12 for k in left)
        print(f"{name} {check}: units {published['units']} -> {without['units']}, p {published['p_val']:.4f} -> {without['p_val']:.4f}")
        print(f"  mean of the {len(gone)} units that go {mean(gone):+.3f}, of the other {len(others)} {mean(others):+.3f}")
        print(f"  {len(gone)} other units out, {DRAWS} draws: {other[1]} in {other[0]}, p from {min(p):.4f} to {max(p):.4f}, as far as without the coarse rows in {further(without['p_val'])}")
        print(f"  the same {len(gone)} units out, published values kept: p {alone:.4f}, as far in {further(alone)} draws. Of the {len(left)} that stay {changed} change value")
        print("  coarse rows out, one unit put back: " + ", ".join(f"{k} {result({**left, k: every[k]}):.4f}" for k in gone))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(Path(sys.argv[1]))
