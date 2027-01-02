"""Run from this directory with one external archive directory."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cohort
import identify
import scores


def main(folder):
    data = cohort.build(cohort.read(folder))
    primary = cohort.select(data)
    scores.primary(primary)
    scores.pairs(data)
    scores.time_checks(primary)
    identify.endpoints(primary)
    identify.sensitivity(primary, 'written')
    identify.sensitivity(primary, 'prior')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
