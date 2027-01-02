"""Audit the archived cutoffs separately from native Linux calibration. MIT."""

import argparse
import json
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import held_pair as h
import held_pairs as paired


def frozen():
    prefix = "cuts E U K J "
    (row,) = [
        s
        for s in (HERE / "held-cal.txt").read_text().splitlines()
        if s.startswith(prefix)
    ]
    return np.array([float(v) for v in row[len(prefix) :].split()])


def verify(root):
    # The native cut certifies that omitted scores are strictly lower.
    # Check the whole evaluation arrays too when regenerating from the simulator.
    locked = frozen()
    print("Archived E U K J", *locked)
    native, rows, flags = paired.load(root / "held-tails.txt")
    if (root / "cal.npz").exists():
        for key in h.SPLITS:
            s, _, quiet = h.report.read(root, key)
            for name, a in [("primary", s), ("silent", quiet)]:
                if a is None:
                    continue
                changes = ((a > native) != (a > locked)).reshape(-1, 4).sum(0)
                print(key, name, "changed components", *changes)
                if key != "cal":
                    assert not changes.any()
                else:
                    votes = a > locked
                    print(
                        "native calibration under archived cuts B H R",
                        *(votes[..., 0:1] | votes[..., 1:]).reshape(-1, 3).sum(0),
                    )
    h.recount(root)
    _, tables = h.audit.read_tails(root / "held-tails.txt")
    for key in ("dev", "check"):
        # The saved tails include every equality and exceedance of native cuts.
        # Full-array equivalence, including below-tail rows, is a separate check.
        for group in rows[key]:
            for v in group.values():
                np.testing.assert_array_equal(
                    np.array(v) > locked, np.array(v) > native
                )
        got = h.audit.recount(key, locked, *tables[key])
        saved = json.loads(
            (root / ("held-" + key + ".txt")).read_text().split("results ")[1]
        )
        for rival in "BR":
            for j in (1, 2):
                # If an unchanged cutoff was used its *number* may differ.
                if got["equal"][rival][j] != saved["equal"][rival][j]:
                    k = 2 if j == 1 else (1 if rival == "B" else 3)
                    assert saved["equal"][rival][j] == native[k]
                    assert got["equal"][rival][j] == locked[k]
                    saved["equal"][rival][j] = locked[k]
        assert saved == got
        paired.report(key, locked, *rows[key], flags)
        print("frozen and matched reductions", got["reduction"])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    verify(parser.parse_args().directory)
