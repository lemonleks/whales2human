"""Run with python -I run.py DATA_ROOT [--audit path.csv] from any directory."""

import argparse
import csv
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import split
import windows


def credit(pred, truth):
    if pred is None or len(pred) != len(truth):
        return 0
    # Match at most two returned labels to two reference labels, even for
    # the gap rule with extra fragments. Surplus fragments receive no credit.
    n = int(pred.max()) + 1
    same = np.bincount(pred[truth == 0], minlength=n + 1)
    other = np.bincount(pred[truth == 1], minlength=n + 1)
    return int(
        max(same[i] + other[j] for i in range(n + 1) for j in range(n + 1) if i != j)
    )


def score(case, mode, exact=True):
    panel, day, key, x, fs, t, g = case
    y, e = split.prepare(x, fs)
    if mode == "marks":
        q = t
        p = split.center(e, t, fs)
    else:
        q = p = split.detect(e, fs)
    model = split.reconstruct(y, fs, q, p, exact)
    ok = len(q) == len(t) and np.all(abs(t - q) <= 0.002 * fs)
    r = round(0.002 * fs)
    clip = any(np.max(abs(x[j - r : j + r + 1, 0])) >= 0.999 for j in t)
    row = dict(
        panel=panel,
        day=day,
        key=key,
        mode=mode,
        pair=int(g.max()),
        marks=len(t),
        peaks=len(q),
        timing=int(ok),
        clip=int(clip),
        abstain=int(len(q) > 50),
    )
    for k, out in model.items():
        count = credit(out, g) if ok else 0
        row[k] = (
            int(count == len(t))
            if row["pair"]
            else int(out is not None and len(set(out)) > 1)
        )
        row[k + "good"] = count
    return row


def mixtures(snips):
    rng = np.random.default_rng(5529)
    fs = 60000
    r = 120
    for j in range(0, len(snips) - 1, 2):
        a, b = snips[j : j + 2]
        for kind, gap, lag in [
            ("apart", 30, 2),
            ("same", 30, 0),
            ("collision", 2, 2),
            ("echo", 22, 2),
        ]:
            x = rng.normal(0, 0.001, (48000, 2))
            t = []
            for i in range(5):
                m = 6000 + 7200 * i
                n = m + gap * 60
                t.extend([m, n])
                for ch in [0, 1]:
                    left = m + ch * lag
                    h = n - ch * lag
                    x[left - r : left + r, ch] += a[i]
                    x[h - r : h + r, ch] += a[i] * 0.5 if kind == "echo" else b[i]
            g = np.zeros(10, int) if kind == "echo" else np.tile([0, 1], 5)
            yield "mix", kind, str(j // 2 + 1), x, fs, np.array(t), g


def report(label, data, brief=False):
    for pair in (1, 0):
        rows = [a for a in data if a["pair"] == pair]
        if not rows:
            continue

        def total(k):
            return sum(a[k] for a in rows)

        methods = [k for k in "LSMDFPG" if k in rows[0]]
        print(
            label,
            "exact" if pair else "split",
            len(rows),
            "".join(methods),
            *(total(k) for k in methods),
            "timed",
            total("timing"),
            "skip",
            total("abstain"),
        )
        if brief:
            continue
        print(
            "  marks",
            total("marks"),
            "peaks",
            total("peaks"),
            "surplus windows",
            sum(a["peaks"] > a["marks"] for a in rows),
            "clip",
            total("clip"),
        )
        if pair and rows[0]["mode"] == "marks":
            print("  assigned", *(total(k + "good") for k in methods))
        if pair and "F" in methods:
            for k in "LMP":
                wins = [a["key"] for a in rows if a["F"] > a[k]]
                losses = [a["key"] for a in rows if a["F"] < a[k]]
                print(
                    "  F vs",
                    k,
                    "wins/losses",
                    len(wins),
                    len(losses),
                    "e.g.",
                    wins[:2],
                    losses[:2],
                )


def main(root, audit):
    data = []
    snips = []
    differences = []
    for case in windows.samples(root):
        panel, day, key, x, fs, t, g = case
        for mode in ("marks", "detector"):
            row = score(case, mode)
            data.append(row)
            alt = score(case, mode, False)
            for k in "LD":
                if row.get(k) != alt.get(k):
                    differences.append((panel, key, mode, k, row[k], alt[k]))
        if panel == "S04" and not np.any(g):
            p = split.center(split.prepare(x, fs)[1], t[:5], fs)
            a = np.array([x[i - 120 : i + 120, 0] for i in p])
            snips.append(a / np.max(abs(a)))
    print("Integer vs floating medoid objective (case changes)", differences)
    for panel in ["S07", "S130", "S04", "S62R"]:
        for mode in ("marks", "detector"):
            a = [r for r in data if r["panel"] == panel and r["mode"] == mode]
            report(panel + " " + mode, a)
            if any(r["clip"] for r in a):
                report("  no rails", [r for r in a if not r["clip"]], True)
            if panel == "S130":
                for scene in sorted({r["key"].split(".")[0] for r in a if r["pair"]}):
                    report(
                        "  omit " + scene,
                        [
                            r
                            for r in a
                            if r["pair"] and not r["key"].startswith(scene + ".")
                        ],
                        True,
                    )
            if panel == "S62R":
                report("  known", [r for r in a if r["day"] != "unknown"], True)
                report(
                    "  omit 037/224",
                    [r for r in a if r["key"][7:10] not in ("037", "224")],
                    True,
                )
                for d in sorted({r["day"] for r in a}):
                    report("  " + d, [r for r in a if r["day"] == d], True)
    extra = [score(case, "detector") for case in mixtures(snips)]
    for variant in ["apart", "same", "collision", "echo"]:
        report("mix " + variant, [r for r in extra if r["day"] == variant])
    if audit:
        with audit.open("w", newline="") as out:
            w = csv.DictWriter(out, fieldnames=data[0].keys())
            w.writeheader()
            w.writerows(data + extra)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--audit", type=Path)
    args = parser.parse_args()
    main(args.root, args.audit)
