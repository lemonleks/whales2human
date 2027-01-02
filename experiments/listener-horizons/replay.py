"""Reproduce all tables, passing only when every line agrees."""
import difflib
from pathlib import Path
import subprocess as sp
import sys

HERE = Path(__file__).resolve().parent


def run(stem):
    return sp.check_output([sys.executable, '-IB', stem + '.py'], text=True, cwd=HERE)


if __name__ == '__main__':
    run('test_windows')
    for stem in ('curve', 'bands', 'influence', 'guards', 'dilution', 'recount', 'precision'):
        expected = (HERE / (stem + '.txt')).read_text()
        got = run(stem)
        if expected != got:
            changes = difflib.unified_diff(expected.splitlines(True), got.splitlines(True))
            raise ValueError(stem + ' mismatch\n' + ''.join(changes)[:1600])
        print(stem, 'OK')
