"""Post-score exclusion of all 76 suspect lines from the pinned #4592 list."""
import csv
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score

if __name__ == '__main__':
    source = Path(sys.argv[2])
    if hashlib.sha256(source.read_bytes()).hexdigest() != 'cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494':
        raise ValueError('check the version of rows.csv from #4592')
    with source.open() as f:
        omit = {int(r['line']) for r in csv.DictReader(f)}
    assert len(omit) == 76
    score.main(Path(sys.argv[1]), omit)
