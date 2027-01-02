"""Replay each table, checking it against the committed transcript in place."""

from contextlib import redirect_stdout
from difflib import unified_diff
from io import StringIO
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import alignment
import archive
import finite
import folds
import graph
import linkage
import markers
import nearest
import omissions
import orientation
import primary
import quality
import resolution


def compare(name, method, *args):
    log = StringIO()
    with redirect_stdout(log):
        method(*args)
    expected = (HERE / f"{name}.txt").read_text()
    actual = log.getvalue()
    if expected != actual:
        print("".join(unified_diff(expected.splitlines(True), actual.splitlines(True),
                                   fromfile=f"{name}.txt", tofile="replayed")))
        raise ValueError(f"{name} transcript changed")
    print("verified", name, len(actual.splitlines()), "lines", flush=True)


def main(folder):
    finite.checks()
    rows = archive.inventory(folder)
    compare("archive", archive.report, rows)
    groups = graph.Groups(rows)
    compare("alignment", alignment.report, groups.rows)
    compare("graph", graph.report, groups)
    panel = folds.Panel(groups)
    compare("folds", folds.audit, panel)
    lookup = nearest.Lookup(panel)
    for module in (nearest, primary, markers, omissions):
        compare(module.__name__, module.report, lookup)
    compare("linkage", linkage.report, rows)
    compare("orientation", orientation.report, groups)
    compare("resolution", resolution.report, lookup)
    compare("quality", quality.report, folder, groups)


if __name__ == "__main__":
    main(sys.argv[1])
