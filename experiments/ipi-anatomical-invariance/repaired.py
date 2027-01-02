#!/usr/bin/env python3
"""Post-hoc rerun of T-4567 on S19A with its known faults repaired.

The repairs are those of tools/try_faults.py (T-5294). Tests, seeds, thresholds and
the decision rule are those of score.py. Nothing in the frozen plan changes.

    python3 -I experiments/ipi-anatomical-invariance/repaired.py --data S19A.csv
    python3 -I experiments/ipi-anatomical-invariance/repaired.py --data S19A.csv --check

Standard library only, Python 3.11 or later.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import operator
import random
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RESULTS = HERE / "repaired.json"
OFF, TWO = "coda-after-tag-off", "coda-two-wearers"


def module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def run(score, table, change, faults, folder):
    """The planned tests on a copy of the table with these faults repaired."""
    swap, _ = table.write([change[f][0] for f in faults], folder)
    data = Path(swap[table.paths[0]])
    pairs = Path(swap.get(str((ROOT / "tools/coda-pairs.csv").resolve()), ROOT / "tools/coda-pairs.csv"))
    score.EXPECTED_SHA256 = score.sha256_file(data)
    rows, _ = score.load_and_clean(data, pairs)
    keep, _ = score.filter_arm(rows, focal_val=1, require_named=True)
    clear, _ = score.filter_arm(rows, focal_val=1, require_named=True, exclude_overlap=True)
    mean = score.analyze_arm(keep, "mean_ipi", run_lodo=True, run_whales=False)
    median = score.analyze_arm(keep, "median_ipi", run_lodo=False, run_whales=False)
    apart = score.analyze_arm(clear, "mean_ipi", run_lodo=False, run_whales=False)
    decision = score.evaluate_verdict(mean, median, apart)
    return {"faults": list(faults), "verdict": decision["verdict"], "destination": decision["destination"],
            "per_test": decision["per_test"], "nclicks_more_draws": more_draws(score, keep), "mean_ipi": mean, "median_ipi": median, "non_overlap": apart}


def more_draws(score, rows, draws=50_000, seed=20270101):
    """The click-count p again with many more draws, as 1,999 leave a p near .05 uncertain."""
    rng, strata, seen = random.Random(seed), [], 0.0
    for _, part in score.group_rows_by_stratum(rows):
        middle = sum(r["n_clicks"] for r in part) / len(part)
        dx, y = [r["n_clicks"] - middle for r in part], [r["mean_ipi"] for r in part]
        strata.append((dx, y))
        seen += sum(map(operator.mul, dx, y))
    hits = 0
    for _ in range(draws):
        total = 0.0
        for dx, y in strata:
            rng.shuffle(y)
            total += sum(map(operator.mul, dx, y))
        hits += abs(total) >= abs(seen) - 1e-12
    return {"draws": draws, "seed": seed, "p_two_sided": (1 + hits) / (1 + draws)}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--data", required=True, help="the published S19A table")
    p.add_argument("--check", action="store_true", help="compare with repaired.json and write nothing")
    a = p.parse_args()
    score, tool = module("t4567_score", HERE / "score.py"), module("t5294_try_faults", ROOT / "tools/try_faults.py")
    if score.sha256_file(Path(a.data)) != score.EXPECTED_SHA256:
        sys.exit("This is not the pinned S19A table.")
    table = tool.Table([str(Path(a.data).resolve())])
    change = tool.changes(table.rows)
    runs = {"published": (), "tag_off": (OFF,), "tag_off_one_wearer": (OFF, TWO), "all_repairs": (*tool.RIGHT, *tool.CALLED)}
    out = {}
    for name, faults in runs.items():
        with tempfile.TemporaryDirectory() as folder:
            out[name] = run(score, table, change, faults, folder)
        m, t = out[name]["mean_ipi"], out[name]["mean_ipi"]["test1_nclicks"]
        print(f"{name}: n={m['n_codas']} dates={m['n_dates']} beta_nclicks={t['beta_ms_per_click']:+.6f} "
              f"CI=[{t['boot_ci95'][0]:+.6f}, {t['boot_ci95'][1]:+.6f}] p={t['p_perm_two_sided']:.4f} "
              f"(50,000 draws: {out[name]['nclicks_more_draws']['p_two_sided']:.4f}) non-overlap p={out[name]['non_overlap']['test1_nclicks']['p_perm_two_sided']:.4f} -> {out[name]['verdict']}")
    text = json.dumps(out, indent=1, sort_keys=True) + "\n"
    if a.check:
        if RESULTS.read_text(encoding="utf-8") != text:
            sys.exit("REPAIRED CHECK FAIL: repaired.json differs from this run")
        print("REPAIRED CHECK PASS")
    else:
        RESULTS.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
