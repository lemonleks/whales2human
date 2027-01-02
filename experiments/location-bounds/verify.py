"""Offline checks for T-5580, including the twelve historical ties."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cartesian import check_ranges
from controls import controls
from reverse import reverse_check
from ties import boundary
from witness import check_angles


def main():
    for w in (30, 36):
        rows, edges = reverse_check(w)
        controls(rows, w)
        if w == 30:
            boundary(edges)
        else:
            assert not edges
        check_angles(rows, w)
        check_ranges(rows | edges, w)
    print("all checks passed")


if __name__ == "__main__":
    main()
