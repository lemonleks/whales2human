"""Independently clip the feasible polygon and trace each reflected ray."""

from fractions import Fraction
from math import hypot, sqrt
from pathlib import Path
from runpy import run_path
import subprocess


F = Fraction
DEPTHS = tuple(map(F, ("19.1", "19.4", "9.6")))
LEADS = tuple(map(F, ("61.8", "104.7", "0")))
ROUND_MS = F("0.0000000005")
SPEED = 1475
SCORER = Path(__file__).with_name("score.py")
BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"


def parent_rows():
    source = subprocess.check_output(
        ["git", "show", f"{BASE}:experiments/surface-depth-gap/gaps.tsv"],
        cwd=SCORER.resolve().parents[2], text=True,
    )
    header, *lines = source.splitlines()
    assert header.split() == ["band", "width", "anchor", "mode", "pair", "gmin", "gmax",
                              "fmin", "fmax", "lead"]
    groups = {}
    for line in lines:
        band, width, anchor, mode, pair, *values = line.split()
        key = (tuple(map(int, band.split("-"))), int(width), anchor, mode)
        groups.setdefault(key, {})[pair] = tuple(map(F, values))
    assert len(groups) == 24 and all(len(group) == 2 for group in groups.values())
    for (band, width, anchor, mode), pair in sorted(groups.items()):
        if mode == "own" and anchor == "A":
            assert pair == groups[band, width, "best", mode]
            continue
        bd, cd = pair["BD"], pair["CD"]
        assert bd[2:4] == cd[2:4]
        offsets = tuple(max(center, row[-1] - ROUND_MS) / 1000
                        for center, row in zip(LEADS, (bd, cd, (0,))))
        gaps = tuple(((lo - ROUND_MS) / 1000, (hi + ROUND_MS) / 1000)
                     for lo, hi in (bd[:2], cd[:2], bd[2:4]))
        yield (band, width, anchor, mode), offsets, gaps


def clip(polygon, residual):
    """Intersect polygon edges with the next constraint boundary."""
    if not polygon:
        return []
    result = []
    for previous, current in zip(polygon[-1:] + polygon[:-1], polygon):
        first, second = residual(*previous), residual(*current)
        if (first < 0 < second) or (second < 0 < first):
            proportion = first / (first - second)
            result.append(tuple(a + proportion * (b - a) for a, b in zip(previous, current)))
        if second <= 0:
            result.append(current)
    return result


def polygon_at(d, offsets, gaps, allowance):
    minimum_time = max(offsets) + F("0.000001")
    min_depth = max(25, d + F("0.1"))
    polygon = [(minimum_time, min_depth), (F(2), min_depth),
               (F(2), F(1000)), (minimum_time, F(1000))]
    for h, shift, (lo, hi) in zip(DEPTHS, offsets, gaps):
        polygon = clip(polygon, lambda t, H: H - d - h - SPEED * (t - shift))
        polygon = clip(polygon, lambda t, H: -(H - d - h) - SPEED * (t - shift))
        lo, hi = max(0, lo - allowance), hi + allowance
        polygon = clip(polygon, lambda t, H: SPEED**2 * lo * (2 * (t - shift) + lo)
                       - 4 * d * (H - h))
        polygon = clip(polygon, lambda t, H: 4 * d * (H - h)
                       - SPEED**2 * hi * (2 * (t - shift) + hi))
        if not polygon:
            break
    return polygon


def verify_rays(solution, offsets, gaps, allowance):
    d, t, H = solution
    z = H - d
    earlier_surface = 0
    assert 25 <= H <= 1000 and z >= F("0.1") and t <= 2
    for h, shift, (lo, hi) in zip(DEPTHS, offsets, gaps):
        direct_time = t - shift
        horizontal_squared = (SPEED * direct_time)**2 - (z - h)**2
        assert direct_time >= F("0.000001") and horizontal_squared >= 0
        horizontal = sqrt(horizontal_squared)
        direct_time = hypot(horizontal, z - h) / SPEED
        reflected_time = hypot(horizontal, 2 * H - z - h) / SPEED
        gap = reflected_time - direct_time
        assert float(lo - allowance) - 1e-12 <= gap <= float(hi + allowance) + 1e-12
        surface_time = hypot(horizontal, z + h) / SPEED
        assert (surface_time < reflected_time) == (d > h)
        earlier_surface += surface_time < reflected_time
    return earlier_surface > 0


def main():
    score = run_path(str(SCORER))
    surface_earlier = [0, 0]
    checked = 0
    independent_rows = tuple(parent_rows())
    assert independent_rows == tuple(score["recipes"]())
    for key, offsets, gaps in independent_rows:
        for n, allowance in enumerate((F(0), F("0.0005"))):
            independent = next(
                (d for d in range(1, 257) if polygon_at(d, offsets, gaps, allowance)),
                None,
            )
            solution = score["first_witness"](offsets, gaps, allowance)
            assert independent == (solution[0] if solution else None), (key, allowance)
            if solution:
                surface_earlier[n] += verify_rays(solution, offsets, gaps, allowance)
            checked += 1
    assert checked == 36
    print("Independent polygon and ray check agrees on all 36 recipe-allowance decisions.")
    print(f"Selected witnesses with an earlier surface path at any receiver: "
          f"{surface_earlier[0]} at zero allowance; {surface_earlier[1]} at 0.500 ms.")


if __name__ == "__main__":
    main()
