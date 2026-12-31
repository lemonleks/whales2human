"""Do graded tracks enter one another's source means? See results.md.

Apply @cheack's graded-target exclusion and a second exclusion defined
by the issue list. Keep the original models and the original counts.
"""

import argparse
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from identity import centered, interval, occasions
from minute import SPLIT, check_files, fit, predict, read, sample, verify
from score import average, blocks, summary, vector


def exclude(rows, files, model, mask):
    """Choose sources once per occasion, before dropping unsupported targets."""
    if mask not in ("graded", "issued"):
        raise ValueError("unknown source exclusion")
    out = []
    for group in occasions(rows):
        targets = {
            rows[i]["track"] for i in group if mask == "issued" or rows[i]["y"] is not None
        }
        for i in group:
            row = rows[i]
            file = files[row["file"]]
            depths = [file.depth(j, row["m"]) for j in row["ids"] if j not in targets]
            if depths:
                a = average(depths)
                # In particular, peers in H and P still counts the original set.
                p = predict(model, dict(row, A=a))
                out.append(dict(row, outside=a, changed=p))
    return out


def retained(rows):
    measured = [r for r in rows if r["y"] is not None]
    return [measured[i] for g in occasions(measured) if len(g) >= 2 for i in g]


def score_panel(rows, model):
    """Compare within errors on identical survivors. Positive change is worse."""
    groups = occasions(rows)
    a = vector(rows, "outside")
    y = vector(rows, "y")
    h, p, r = (vector(rows, key) - y for key in ("H", "P", "changed"))
    h2, p2, r2 = (centered(v, groups) ** 2 for v in (h, p, r))
    no_variation = centered(r - model[1]["A"] * a, groups) ** 2
    return dict(
        **summary(rows),
        moments=len(groups),
        varying=sum(len(set(a[g])) > 1 for g in groups),
        published=interval(rows, p2 - h2, h2),
        restricted=interval(rows, r2 - h2, h2),
        difference=interval(rows, p2 - r2, h2),
        direct=interval(rows, r2 - no_variation, h2),
        refit=interval(rows, no_variation - h2, h2),
        gain_published=interval(rows, h**2 - p**2, h**2),
        gain_restricted=interval(rows, h**2 - r**2, h**2),
    )


def study(repo):
    check_files(repo)
    files = read(repo)
    rows = sample(files)
    models = fit(rows)
    verify(rows, models)
    later = [r for r in rows if r["day"] >= SPLIT]
    labels = blocks(r["day"] for r in later)
    test = [dict(r, block=labels[r["day"]]) for r in later]
    result = {}
    for mask in ("graded", "issued"):
        sub = retained(exclude(test, files, models["P"], mask))
        panel = score_panel(sub, models["P"])

        def get(key):
            return panel[key]["pct"]

        np.testing.assert_allclose(
            [get("restricted"), get("published")],
            [get("direct") + get("refit"), get("restricted") + get("difference")],
            rtol=0,
            atol=1e-9,
        )
        result[mask] = panel
    return result


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Please enable assertions")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("repo", type=Path)
    print(json.dumps(study(cli.parse_args().repo), indent=1, sort_keys=True, allow_nan=False))
