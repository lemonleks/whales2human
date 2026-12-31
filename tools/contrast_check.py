"""Check planned forecasts on invented inputs. See contrast-check.md.

Use only trusted, deterministic callbacks. The CLI runs built-in examples only.
Python 3.9 or later, standard library only.
"""
import argparse
import math
from collections.abc import Mapping
from copy import deepcopy


def _label(name):
    if not isinstance(name, str) or not name.strip():
        raise ValueError("give the stage and each case a nonempty name")


def _kind(value):
    if type(value) is bool:
        return "decision"
    if type(value) is int or (type(value) is float and math.isfinite(value)):
        return "score"
    raise ValueError("return a finite built-in int or float, or a bool decision")


def contrast(stage, cases, left, right, eligible):
    """Compare two rules at one stage on (name, input, 'same' or 'different') cases.

    Each callback gets its own copy of the case. Equality is exact. Return both
    scores or both decisions, never a mix. Errors propagate. A witness can be
    unexpected, and an empty witness list says nothing about untried inputs.
    """
    _label(stage)
    comparisons = {}
    excluded, unexpected, witnesses = [], [], []
    missing = ["same", "different"]
    kind = None
    for name, example, expected in cases:
        _label(name)
        if name in comparisons or name in excluded:
            raise ValueError(f"duplicate case name {name!r}")
        if expected not in ("same", "different"):
            raise ValueError(f"{name} needs 'same' or 'different'")
        include = eligible(deepcopy(example))
        if type(include) is not bool:
            raise ValueError(f"eligibility of {name} must be True or False")
        if not include:
            excluded.append(name)
            continue
        a, b = left(deepcopy(example)), right(deepcopy(example))
        left_kind, right_kind = _kind(a), _kind(b)
        if kind is None:
            kind = left_kind
        if left_kind != kind or right_kind != kind:
            raise ValueError(f"{stage} mixes scores and decisions in or before {name}")
        comparisons[name] = (a, b)
        if a != b:
            witnesses.append(name)
        actual = "same" if a == b else "different"
        if actual != expected:
            unexpected.append(name)
        elif expected in missing:
            missing.remove(expected)
    return dict(stage=stage, comparisons=comparisons, excluded=excluded,
                unexpected=unexpected, missing=missing, witnesses=witnesses,
                checks_met=not missing and not unexpected)


def _count(value, minimum):
    if type(value) is not int or value < minimum:
        raise ValueError(f"expected an integer count of at least {minimum}")


def median_folds(group_sizes, k):
    """Training counts and constraints for each nonempty leave-one-group-out fold.

    Pass an iterable of counts. For counts keyed by group, use counts.values().
    Assumes the same rows and unweighted median of the first min(k, n)
    neighbors. Changing a feature can only reorder them. Return None for
    missing counts and an empty list when there are no test cases.
    """
    _count(k, 1)
    if group_sizes is None:
        return None
    if isinstance(group_sizes, Mapping):
        raise ValueError("pass counts.values() because iterating over a mapping yields group IDs")
    sizes = list(group_sizes)
    for n in sizes:
        if n is not None:
            _count(n, 0)
    if None in sizes:
        return None
    total = sum(sizes)
    folds = []
    for held in sizes:
        if held == 0:
            continue
        train = total - held
        status = "forced tie" if train <= k else "not ruled out"
        folds.append((train, status if train else "no training rows"))
    return folds


def paired_support(upper_bound, minimum):
    """Check one necessary floor on paired units. Enough rows cannot prove power."""
    _count(minimum, 1)
    if upper_bound is None:
        return "unknown"
    _count(upper_bound, 0)
    return "below floor" if upper_bound < minimum else "not ruled out"


def _fifth(example, cap):
    """#5190 peak-list fixture only. All five peaks fit inside the history."""
    gap_ms, grid_ms = example
    frames = {}
    for i in range(5):
        available = 16 * 4096 - (4 - i) * gap_ms * 16 + 425
        frame = (available - 16 * grid_ms - 1) // 4096
        frames.setdefault(frame, []).append(9 + i)
    kept = [p for row in frames.values() for p in sorted(row, reverse=True)[:cap]]
    return sorted(kept, reverse=True)[4] if len(kept) >= 5 else 0


def cases():
    print("#4698, nine-neighbor median (training rows, status)", median_folds([2, 5, 0, 4], 9))
    print("#4964, at most one paired cell against 20", paired_support(1, 20))
    print("#4964, without a bound", paired_support(None, 20))
    examples = [("4 + 1", (64, 0), "different"), ("2 + 3", (64, 128), "same")]
    for minimum_gap in (44, 104):
        result = contrast("fifth peak", examples,
                          lambda x: _fifth(x, None), lambda x: _fifth(x, 3),
                          lambda x: x[0] >= minimum_gap)
        print(f"#5190, minimum gap {minimum_gap} ms", result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["cases"])
    parser.parse_args()
    cases()
