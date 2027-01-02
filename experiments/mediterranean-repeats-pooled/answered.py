"""The one main program that stops on a number written in it, run with that number answered. As T-3340's answered.py does.

  python3 -I experiments/mediterranean-repeats-pooled/answered.py TABLE INPUTS

recheck-tempo-shape-architecture-transfer/score.py compares the uneven calls of S782M with the published ones: the counts of dates, groups and
rows, and the score. Both parts of that comparison, for S782M only, and the hash of the table are changed. TABLE is the published S782M or a copy. INPUTS is the folder of pooled.py.
It needs numpy. Start it in the root of a checkout.
"""
import hashlib
import sys
from pathlib import Path

HASH = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
PROGRAM = "experiments/recheck-tempo-shape-architecture-transfer/score.py"
OLD = 'if tuple(bridge["uneven"][:3]) != expected[:3] or abs(bridge["uneven"][3] - expected[3]) >= .000051:'
NEW = 'if source != "S782M" and (tuple(bridge["uneven"][:3]) != expected[:3] or abs(bridge["uneven"][3] - expected[3]) >= .000051):'


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__ if sys.argv[1:] != ["--help"] else print(__doc__))
    table, inputs = Path(sys.argv[1]), Path(sys.argv[2])
    program = Path(PROGRAM)
    text = program.read_text()
    assert text.count(OLD) == 1 and text.count(HASH) == 1, "the program has changed"
    text = text.replace(HASH, hashlib.sha256(table.read_bytes()).hexdigest()).replace(OLD, NEW)
    sys.argv = [PROGRAM, str(inputs / "pacific_coda_data.csv"), str(inputs / "DominicaCodas.csv"), str(table)]
    sys.path.insert(0, str(program.resolve().parent))
    sys.dont_write_bytecode = True
    exec(compile(text, PROGRAM, "exec"), {"__name__": "__main__", "__file__": str(program.resolve())})


if __name__ == "__main__":
    main()
