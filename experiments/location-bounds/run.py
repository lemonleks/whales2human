"""One complete offline score of T-5580. See plan.md."""

from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))

from cohort import cohorts
from fixed import known
from free import profile, scan
from drop import missing
from stress import widen
from shift import displacement
from phase import phase_example
from ties import boundary


def main():
    primary, tied = cohorts(30)
    full, endpoints = scan(primary, 30)
    profile("w=0.5 strict", primary, full, endpoints)
    known(primary, 30)
    missing(primary, 30, full, endpoints)
    wide, _ = cohorts(36)
    widen(primary, full, wide)
    displacement(primary, full)
    boundary(tied)
    phase_example()


if __name__ == "__main__":
    main()
