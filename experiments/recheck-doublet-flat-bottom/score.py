"""Construct flat-bottom timing witnesses for the published WhaleSonic doublet."""

import csv
from fractions import Fraction as F
from hashlib import sha1
from io import StringIO
from math import sqrt
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[2]
BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
TABLE = "experiments/surface-depth-gap/gaps.tsv"
BLOB = "f955997a357c4ff4e78719454445aaa075ac547e"
C = 1475
DEPTHS = (F("19.1"), F("19.4"), F("9.6"))
CENTER_LEADS = (F("0.0618"), F("0.1047"))
ROUND = F(1, 2 * 10**12)  # Half the final printed digit, in seconds.
MODES = {"own": 55, "aligned": 92}
ALLOWANCES = (F(0), F("0.0005"))


def input_bytes():
    local_table = ROOT / TABLE
    if local_table.is_file():
        data = local_table.read_bytes().replace(b"\r\n", b"\n")
    else:
        data = subprocess.check_output(["git", "show", f"{BASE}:{TABLE}"], cwd=ROOT)
    header = f"blob {len(data)}\0".encode("ascii")
    if sha1(header + data).hexdigest() != BLOB:
        raise ValueError("Unexpected parent table content")
    return data


def recipes():
    all_rows = {}
    for row in csv.DictReader(StringIO(input_bytes().decode("ascii")), delimiter="\t"):
        band = tuple(map(int, row["band"].split("-")))
        key = (band, int(row["width"]), row["anchor"], row["mode"], row["pair"])
        if key in all_rows:
            raise ValueError(f"Repeated row: {key}")
        all_rows[key] = tuple(F(row[col]) / 1000 for col in ("gmin", "gmax", "fmin", "fmax", "lead"))
    expected = {
        (band, width, anchor, mode, pair)
        for band in ((2, 24), (3, 15), (10, 24))
        for width in (51, 81)
        for anchor in ("A", "best")
        for mode in MODES
        for pair in ("BD", "CD")
    }
    if all_rows.keys() != expected:
        raise ValueError("Unexpected parent table roster")
    for band, width, anchor, mode in sorted({key[:4] for key in expected}):
        rows = [all_rows[band, width, anchor, mode, pair] for pair in ("BD", "CD")]
        if mode == "own" and anchor == "A":
            if rows != [all_rows[band, width, "best", mode, pair] for pair in ("BD", "CD")]:
                raise ValueError("Own-peak reference copies differ")
            continue
        if rows[0][2:4] != rows[1][2:4]:
            raise ValueError("Shallow receiver envelopes differ")
        bounds = [row[:2] for row in rows] + [rows[0][2:4]]
        if any(lo <= ROUND or lo > hi for lo, hi in bounds):
            raise ValueError("Invalid gap interval")
        bounds = tuple((lo - ROUND, hi + ROUND) for lo, hi in bounds)
        leads = tuple(max(center, row[4] - ROUND) for center, row in zip(CENTER_LEADS, rows))
        for lead, center in zip(leads, CENTER_LEADS):
            if lead > center + F(2 * MODES[mode], 100000):
                raise ValueError("Lead exceeds the recipe's upper bound")
        yield (band, width, anchor, mode), leads + (F(0),), bounds


def height_lines(distance, leads, gaps, allowance):
    """Return affine lower and upper bounds on seabed depth H, given D time T."""
    lower = [(0, max(25, distance + F(1, 10)))]
    upper = [(0, F(1000))]
    scale = F(C**2, 4 * distance)
    for depth, lead, (lo, hi) in zip(DEPTHS, leads, gaps):
        for line_set, gap in ((lower, max(F(0), lo - allowance)), (upper, hi + allowance)):
            line_set.append((2 * scale * gap, depth + scale * gap * (gap - 2 * lead)))
        lower.append((-C, depth + distance + C * lead))
        upper.append((C, depth + distance - C * lead))
    return lower, upper


def fit(distance, leads, gaps, allowance):
    lower, upper = height_lines(distance, leads, gaps, allowance)
    start, end = max(leads) + F(1, 1000000), F(2)
    for a, b in lower:
        for c, d in upper:
            coefficient = a - c
            remaining = d - b
            if coefficient > 0:
                end = min(end, remaining / coefficient)
            elif coefficient < 0:
                start = max(start, remaining / coefficient)
            elif remaining < 0:
                return None
            if start > end:
                return None
    direct = (start + end) / 2
    floor = max(slope * direct + offset for slope, offset in lower)
    ceiling = min(slope * direct + offset for slope, offset in upper)
    return direct, (floor + ceiling) / 2


def first_witness(leads, gaps, allowance):
    for distance in range(1, 257):
        match = fit(distance, leads, gaps, allowance)
        if match is not None:
            return distance, *match
    return None


def text(witness, leads, gaps, allowance):
    distance, direct, bottom = witness
    source = bottom - distance
    columns = [f"T_D={float(direct):.9f}s", f"H={float(bottom):.6f}m", f"z={float(source):.6f}m"]
    for name, h, lead, (lower, upper) in zip("BCD", DEPTHS, leads, gaps):
        time = direct - lead
        horizontal_sq = (C * time)**2 - (source - h)**2
        if horizontal_sq < 0:
            raise AssertionError("Invalid direct geometry")
        bottom_gap = sqrt(time**2 + 4 * distance * (bottom - h) / C**2) - float(time)
        surface_gap = sqrt(time**2 + 4 * source * h / C**2) - float(time)
        if not float(lower - allowance) - 1e-12 <= bottom_gap <= float(upper + allowance) + 1e-12:
            raise AssertionError("Invalid reconstructed gap")
        order = "before" if surface_gap < bottom_gap else "after" if surface_gap > bottom_gap else "tied"
        columns.append(f"{name} range={sqrt(horizontal_sq):.3f}m bottom={1000*bottom_gap:.6f}ms "
                       f"surface={1000*surface_gap:.6f}ms ({order})")
    return " | ".join(columns)


def main():
    counts = [0, 0]
    first = None
    for key, leads, gaps in recipes():
        matches = [first_witness(leads, gaps, allowance) for allowance in ALLOWANCES]
        label = f"{key[0][0]}-{key[0][1]} kHz {key[1]} samples {key[2]} {key[3]}"
        print(label)
        for index, (allowance, match) in enumerate(zip(ALLOWANCES, matches)):
            prefix = f"  {float(allowance*1000):.3f} ms late allowance"
            if match is None:
                print(f"{prefix} | no witness")
                continue
            counts[index] += 1
            print(f"{prefix} | {text(match, leads, gaps, allowance)}")
            if first is None:
                first = label, allowance, match
    print(f"Flat-bottom witnesses: {counts[0]}/18 at zero allowance; {counts[1]}/18 at 0.500 ms")
    print("Six duplicate own recipes omitted. One reused doublet.")
    if first is not None:
        label, allowance, match = first
        print(f"First joint witness: {label}, {float(allowance*1000):.3f} ms, d={match[0]} m")


if __name__ == "__main__":
    main()
