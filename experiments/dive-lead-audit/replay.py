"""Reconstruct every comparison and require agreement with the saved transcript."""
from contextlib import redirect_stdout
import difflib
from io import StringIO
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import benchmark
import clock
import contrast
import deletions
import direction
import influence
import panel
import recount
import votes


def run(folder):
    anchors = panel.inventory(folder)
    for path in sorted({r.path for r in anchors}):
        group = [r for r in anchors if r.path == path]
        print(group[0].date, path, len(group))
    primary = benchmark.replay(folder, anchors)
    benchmark.check(primary)
    cohorts, excluded = votes.paths(folder, anchors)
    print('excluded', excluded)
    rows = cohorts[0]
    contrast.describe(rows)
    print(influence.evaluate(rows, verbose=True))
    votes.persistence(rows)
    deletions.report(rows)
    offsets, rejected = votes.paths(folder, anchors, (-10, 0, 10))
    clock.report(offsets, rejected)
    direction.report(rows)
    recount.check(folder, primary, rows, offsets)


if __name__ == '__main__':
    if len(sys.argv) != 2 or not __debug__:
        raise SystemExit('Use python -IB replay.py DATA')
    subprocess.run([sys.executable, '-IB', str(HERE / 'test_leads.py')], check=True)
    stream = StringIO()
    with redirect_stdout(stream):
        run(Path(sys.argv[1]))
    actual = stream.getvalue()
    expected = (HERE / 'result.txt').read_text(encoding='utf-8')
    if actual != expected:
        delta = difflib.unified_diff(expected.splitlines(True), actual.splitlines(True))
        raise ValueError('Transcript differs\n' + ''.join(delta)[:1000])
    print(actual, end='')
    print('Transcript matched.')
