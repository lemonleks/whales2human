"""External recheck of pairwise training and completion. Standard library only.

For each file and a trial q, dynamic programming keeps the strongest total
at each number of restored pairs, rather than enumerating joint selections.
All arithmetic after the angular selection is rational or integral.
"""

import argparse
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction as F
from itertools import product
import hashlib
import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rebuild import source, independent_pairs, exact_predictions, dot, normal

HERE = Path(__file__).resolve().parent


def pack(rows):
    gaps = [k for k in sorted({who for r in rows for who, y in zip(r["ids"], r["y"]) if y is None})]

    def retained(available, r):
        return all(y is not None or i in available for i, y in zip(r["ids"], r["y"]))

    # Unknown coordinates are incidence columns, one per depth, never one per pair.
    def coefficients(chosen):
        n = len(chosen)
        if not n:
            return (0, F(0), F(0), F(0))
        e = [F((r["y"][0] or 0) - (r["y"][1] or 0)) - r["own_hat"] for r in chosen]
        d = [r["outside_hat"] - r["own_hat"] for r in chosen]
        columns = [
            [int(r["ids"][0] == who) - int(r["ids"][1] == who) for r in chosen] for who in gaps
        ]
        graph = [[dot(c, v) for c in columns] for v in columns]

        # The graph Laplacian can be singular on wholly missing components.
        def part(vector):
            b = normal(graph, [dot(c, vector) for c in columns])
            pr = [sum((x * c[i] for x, c in zip(b, columns)), F(0)) for i in range(n)]
            assert all(dot(v, pr) == dot(v, vector) for v in columns)
            return pr

        z = [a - b for a, b in zip(e, part(e))]
        p = part(d)
        assert dot(z, p) == 0 and dot(p, d) == dot(p, p)
        return n, 2 * dot(d, z) - dot(d, d), dot(z, z), dot(p, p)

    return [
        coefficients(
            [r for r in rows if retained({k for k, active in zip(gaps, mask) if active}, r)]
        )
        for mask in product((0, 1), repeat=len(gaps))
    ]


def exact_table(rows):
    nested = defaultdict(lambda: defaultdict(list))
    for row in rows:
        nested[row["file"]][row["slot"]].append(row)
    parts = {key: [pack(oc) for oc in days.values()] for key, days in sorted(nested.items())}
    maximum = max(sum(tbl[-1][0] for tbl in f) for f in parts.values())
    common = math.lcm(
        *(
            t.denominator
            for file in parts.values()
            for table in file
            for row in table
            for t in row[1:]
        )
    )
    file_lcm = math.lcm(*range(1, maximum + 1))
    # All files have a common unit; dynamic choices use the actual selected denominator.
    tables = []
    for key, selections in parts.items():
        tables.append(
            [
                [(n, int(a * common), int(b * common), int(c * common)) for n, a, b, c in choices]
                for choices in selections
            ]
        )
    return list(parts), tables, common, file_lcm


def margins(tables, numer, denom, file_lcm, mode):
    """Return a common integer multiple of q times each file's best signed margin."""
    qd = numer * denom
    qq = numer * numer
    dd = denom * denom

    def one(table):
        best = {0: 0}
        for m in table:
            nxt = {}
            for k, a, b, c in m if mode == "select" else m[-1:]:
                value = qd * a - qq * b + dd * c
                for n, previous in best.items():
                    total = k + n
                    if total not in nxt or previous + value > nxt[total]:
                        nxt[total] = previous + value
            best = nxt
        return max(x * (file_lcm // max(n, 1)) for n, x in best.items())

    return [one(f) for f in tables]


def rule(rows):
    graded = [r for r in rows if None not in r["y"]]
    counts = Counter(r["file"] for r in graded)

    def loss(key):
        return sum(
            (r["y"][0] - r["y"][1] - r[key + "_hat"]) ** 2 / counts[r["file"]] for r in graded
        )

    original = loss("own")
    out = dict(
        observed=len(graded),
        issued=len(rows),
        cross_gain=float(100 * (1 - loss("cross") / original)),
        disjoint_gain=float(100 * (1 - loss("outside") / original)),
    )
    fs, table, unit, scale = exact_table(rows)
    out.update(files=len(fs), subsets=sum(math.prod(map(len, g)) for g in table))
    # At least one measured contrast with nonzero base residual persists in all completions.
    # Its positive squared error, divided by the maximum file size, is a lower bound.
    assert original > 0
    for mode in ("all", "select"):
        bracket = {}
        for side in (-1, 1):
            lo, hi = 0, 10**9

            def sign(p):
                return sum(margins(table, p * side, 10**9, scale, mode))

            assert sign(hi) < 0 and sign(0) > 0
            while hi - lo > 1:
                half = (lo + hi) // 2
                if sign(half) >= 0:
                    lo = half
                else:
                    hi = half
            assert sign(lo) >= 0 > sign(hi)
            bracket["max" if side > 0 else "min"] = sorted([side * lo, side * hi])
        out[mode + "_billionths"] = bracket
    out["caps"] = []
    if len(rows) == 1466:
        values = margins(table, 131, 4000, scale, "select")
        bounds = [math.ceil(F(v, unit * scale)) for v in values]
        assert sum(bounds) < 0
        out["caps"] = sorted(bounds)
        out["cap_sum"] = sum(bounds)
    return fs, table, scale, out


def verify_inputs(repo):
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        h, k = line.split()
        if not k.startswith("parquet/"):
            assert hashlib.sha256((repo / k).read_bytes()).hexdigest() == h, k


def independent(repo):
    verify_inputs(repo)
    issues, _, _, margin = source(repo)
    all_pairs = independent_pairs(issues)
    dates = sorted({file[1][:8] for file, m, i in issues if file[1] >= "2019"})
    serial = [datetime.strptime(d, "%Y%m%d").toordinal() for d in dates]
    labels = {}
    for j, d in enumerate(dates):
        if not j or serial[j] > serial[j - 1] + 1:
            group = d
        labels[d] = group
    answer = dict(issued=len(issues), cosine_margin=margin)
    for label in ("measured", "history", "elevation"):
        rows = exact_predictions(all_pairs, label)
        fs, tab, scale, out = rule(rows)
        periods = [labels[f[1][:8]] for f in fs]
        # Verify that no one-block deletion crosses 3.5% on the measured roster.
        if label == "measured":
            assert len(rows) == 1466 and len(out["caps"]) == len(fs) == 167
            values = margins(tab, 7, 200, scale, "select")
            left = [
                sum(v for p, v in zip(periods, values) if p != drop)
                for drop in sorted(set(periods))
            ]
            assert max(left) < 0
            out["leave_below_3_5"] = len(left)
        answer[label] = out
    return answer


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Please enable assertions")
    cli = argparse.ArgumentParser()
    cli.add_argument("repo", type=Path)
    args = cli.parse_args()
    print(json.dumps(independent(args.repo), indent=1, sort_keys=True, allow_nan=False))
