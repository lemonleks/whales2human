"""Verify the documented transcripts, failing on any differing row."""
import difflib
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def replay(a, b):
    subprocess.run([sys.executable, '-IB', str(HERE / 'test_transfer.py')], check=True)
    for program, answer in [('study.py', 'results.txt'), ('controls.py', 'controls.txt'),
                            ('verify.py', 'verified.txt')]:
        out = subprocess.check_output([sys.executable, '-IB', str(HERE / program), a, b], text=True)
        reference = (HERE / answer).read_text()
        if out != reference:
            delta = difflib.unified_diff(reference.splitlines(True), out.splitlines(True))
            raise ValueError(f'{answer} changed\n' + ''.join(delta)[:1200])
        print(answer, 'matched', flush=True)


if __name__ == '__main__':
    replay(*sys.argv[1:])
