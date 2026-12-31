"""Repeat the nine comparisons from borrow.py on the next 4,096 records."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import borrow


FIRST, SIZE = 10304, 4096


def main(mode):
    # The original generator, bootstrap seed and record labels share FIRST.
    previous = borrow.FIRST, borrow.SIZE
    try:
        borrow.FIRST, borrow.SIZE = FIRST, SIZE
        borrow.main(mode)
    finally:
        borrow.FIRST, borrow.SIZE = previous


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["continuous"], ["restart"]):
        raise SystemExit("usage: repeat.py [continuous|restart]")
    main(sys.argv[1] if len(sys.argv) > 1 else None)
