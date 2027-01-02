#!/usr/bin/env python3
"""Rerun four merged studies on S19A with its known faults put right, as plan.md says.

The repairs are those of tools/try_faults.py (T-5294, @sergey-nechaev). Every number comes from the study's own functions, seeds and constants.

    python3 -I experiments/s19a-faults-own-studies/score.py --data S19A.csv
    python3 -I experiments/s19a-faults-own-studies/score.py --data S19A.csv --check

Standard library only, Python 3.11 or later.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import os
import random
import sys
import tempfile
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RESULTS = HERE / "results.json"
PAIRS = ROOT / "tools/coda-pairs.csv"
DRAWS, SEED = 200, 20270101
SECOND = ("s19a-joined-codas", "coda-second-tag", "coda-two-wearers", "coda-after-tag-off")   # the tool has a second way


def module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def keep(rows, drop, key):
    return [r for r in rows if key(r) not in drop]


class Convergence:
    name, folder = "T-5001", "partner-click-count-convergence"
    columns = ("Tag", "TsTo", "Duration", "Focal", "nClicks", "Date", "Bout", "codaNUM2018")

    def __init__(self, s):
        self.s, self.end = s, s.load_s06_end(ROOT)

    def load(self, data, pairs):
        rows = self.s.read_s19a_rows(data)
        listed = self.s.load_coda_pairs_s19a(pairs, verify_sha=False)
        behind, both, _, _, second = self.s.extract_dual_focal_keys(rows, listed)
        return rows, dict(dual_behind_keys=behind, dual_both_keys=both), second

    def real(self, data, pairs):
        rows, keys, second = self.load(data, pairs)
        run = lambda **k: self.s.run_pipeline_on_rows(rows, self.end, include_sessions=False, all_second_lines=second, **keys, **k)
        return {"primary": run(), "S_DROP_BOTH_DUAL_FOCAL": run(dedup_mode="drop_both_dual_focal"), "S_DROP_ALL_SECOND_TAG": run(dedup_mode="drop_all_second_tag")}

    def published(self, r):
        return {"primary": {k: v for k, v in r["primary"].items() if k != "sessions"},
                **{k: r["sensitivities"][k] for k in ("S_DROP_BOTH_DUAL_FOCAL", "S_DROP_ALL_SECOND_TAG")}}

    def conditions(self, x):
        p = x["primary"]
        out = {"beta>0": p["fit"]["beta_conv"] > 0, "CI low>0": p["bootstrap"]["beta_conv_ci95"][0] > 0, "p<.025": p["permutation"]["p_perm_one"] < .025,
               "LODO gain>0": p["lodo"]["delta_mse"] > 0}
        for k, short in (("S_DROP_BOTH_DUAL_FOCAL", "drop both"), ("S_DROP_ALL_SECOND_TAG", "drop second tag")):
            out[short + " beta>0"], out[short + " p<.05"] = x[k]["fit"]["beta_conv"] > 0, x[k]["permutation"]["p_perm_one"] < .05
        return out

    def open(self, c):
        return all(c.values())

    def headline(self, x):
        p = x["primary"]
        return {"beta_conv": (p["fit"]["beta_conv"], p["permutation"]["p_perm_one"], p["bootstrap"]["beta_conv_ci95"])}

    def also(self, x):
        return {"lodo_delta_mse": x["primary"]["lodo"]["delta_mse"], "scored": x["primary"]["transition_counts"]["scored_transitions"]}

    def points(self, data, pairs):
        rows, keys, second = self.load(data, pairs)

        def at(drop):
            clean, _ = self.s.filter_and_dedup(keep(rows, drop, lambda r: r["line"]), self.end, dedup_mode="keep_one_dual_focal", all_second_lines=second, **keys)
            return {"beta_conv": self.s.fit_fe_ols(self.s.build_transitions(clean)[0])["beta_conv"]}
        return at


class Termination:
    name, folder = "T-4571", "partner-bout-termination"
    columns = ("Tag", "Date", "TsTo", "Duration", "Focal", "nClicks", "guy_coda_type", *(f"ICI{k}" for k in range(1, 41)))
    preds = ("ln_dur_partner", "type_match")

    def __init__(self, s):
        self.s = s

    def load(self, data, pairs):
        rows, _, cross = self.s.load_s19a_rows(data, second_lines=self.s.load_coda_pairs_second(pairs), normalize_dates=True)
        return rows, cross

    def fit(self, events, pred, boot, perm):
        records = self.s.make_predictor_records(events, pred, type_source="guy", extra_controls=False)
        return self.s.evaluate_fe_ols(records, seed_boot=self.s.SEEDS[pred]["boot"], seed_perm=self.s.SEEDS[pred]["perm"], n_boot=boot, n_perm=perm)

    def real(self, data, pairs):
        rows, cross = self.load(data, pairs)
        events, _ = self.s.build_events(rows, cross, t_stop=self.s.PRIMARY_T_STOP)
        return {p: self.fit(events, p, self.s.N_BOOT, self.s.N_PERM) for p in self.preds}

    def published(self, r):
        return r["real_primary"]

    def conditions(self, x):
        return {f"{p} {what}": v for p in self.preds for what, v in
                (("CI excl 0", x[p]["ci_excludes_zero"]), ("p<.025", x[p]["p_perm"] < .025), ("LODO sign", x[p]["lodo_same_sign"]))}

    def open(self, c):
        return any(all(v for k, v in c.items() if k.startswith(p + " ")) for p in self.preds)

    def headline(self, x):
        return {p: (x[p]["beta"], x[p]["p_perm"], x[p]["ci_95"]) for p in self.preds}

    def also(self, x):
        return {f"{p} n": x[p]["n_events"] for p in self.preds}

    def points(self, data, pairs):
        rows, cross = self.load(data, pairs)

        def at(drop):
            events, _ = self.s.build_events(keep(rows, drop, lambda r: r["line_no"]), cross, t_stop=self.s.PRIMARY_T_STOP)
            return {p: self.fit(events, p, 0, 0)["beta"] for p in self.preds}
        return at


class Overlap:
    name, folder = "T-4560", "post-overlap-perturbation"
    columns = ("Tag", "Date", "Bout", "Whale", "Focal", "TsTo", "Duration", "nClicks", "codaNUM2018", "guy_coda_type")

    def __init__(self, s):
        self.s = s

    def real(self, data, pairs):
        _, numbers = self.s.load_excluded_coda_nums(data, pairs)
        return self.s.score_table(data, numbers)

    def published(self, r):
        return r["real_s19a"]

    def conditions(self, x):
        out = {}
        for k in self.s.ESTIMANDS:
            short = k[:2]
            out[f"{short} p<.0167"] = x["permutation"]["p_perm"][k] < self.s.ALPHA_BONF
            out[f"{short} CI excl 0"] = self.s.ci_excludes_zero(x["bootstrap"]["ci95"][k])
            out[f"{short} LODO sign"] = x["lodo"]["summary"][k]["sign_preserved"]
        return out

    def open(self, c):
        return any(all(v for k, v in c.items() if k.startswith(e)) for e in ("P1 ", "P2 ", "P3 "))

    def headline(self, x):
        return {k: (x["estimates"][k], x["permutation"]["p_perm"][k], x["bootstrap"]["ci95"][k]) for k in self.s.ESTIMANDS}

    def also(self, x):
        return {"transitions": x["meta"]["eligible_transitions"], **{f"{k[:2]} LODO range": [x["lodo"]["summary"][k]["min"], x["lodo"]["summary"][k]["max"]] for k in self.s.ESTIMANDS}}

    def points(self, data, pairs):
        _, numbers = self.s.load_excluded_coda_nums(data, pairs)
        rows = self.s.parse_rows(data)

        def at(drop):
            transitions, _ = self.s.extract_transitions(keep(rows, drop, lambda r: r["orig_idx"] + 2), numbers)
            return self.s.compute_stratified_estimates(transitions)[0]
        return at


class Latency:
    name, folder = "T-4553", "match-response-latency"
    columns = ("codaNUM2018", "Tag", "REC", "Date", "TsTo", "Duration", "Focal", "Whale", "nClicks", "guy_coda_type", *(f"ICI{k}" for k in range(1, 41)))

    def __init__(self, s):
        self.s = s

    def load(self, data, pairs):
        second = self.s.load_second_lines(pairs)
        rows = self.s.load_s19a_rows(data)
        numbers = {r["coda_id"] for r in rows if r["line"] in second}
        if len(numbers) != len(second):
            raise AssertionError(f"{len(second)} second-tag lines but {len(numbers)} coda numbers")
        return rows, numbers

    def pairs_of(self, rows, numbers):
        return self.s.build_pairs(rows, numbers, max_lag=10.0, lag_mode="offset_to_onset")

    def real(self, data, pairs):
        return self.s.evaluate_pairs(self.pairs_of(*self.load(data, pairs)), run_inference=True)

    def published(self, r):
        return r["real_primary"]

    def conditions(self, x):
        b, ci = x["E3b_adj"], x["CI95_E3b"]
        return {"|E3b|>.05": abs(b) > .05, "CI excl 0": ci[0] > 0 if b > 0 else ci[1] < 0, "p<=.05": x["p_perm_E3b"] <= .05,
                "LODO sign": x["LODO_E3b_same_sign"], "E3a same sign": x["E3a_date_typeB"] * b > 0, "E4 same sign": x["E4_pace_adj"] * b > 0}

    def open(self, c):
        return all(c.values())

    def headline(self, x):
        return {"E3b_adj": (x["E3b_adj"], x["p_perm_E3b"], x["CI95_E3b"])}

    def also(self, x):
        return {"pairs": x["n_pairs"], "E3a": x["E3a_date_typeB"], "E4": x["E4_pace_adj"], "LODO range": [x["LODO_E3b_min"], x["LODO_E3b_max"]]}

    def points(self, data, pairs):
        rows, numbers = self.load(data, pairs)

        def at(drop):
            return {"E3b_adj": self.s.evaluate_pairs(self.pairs_of(keep(rows, drop, lambda r: r["line"]), numbers), run_inference=False)["E3b_adj"]}
        return at


STUDIES = (Convergence, Termination, Overlap, Latency)


def flat(x, way=""):
    if isinstance(x, dict):
        return {k2: v2 for k, v in x.items() for k2, v2 in flat(v, f"{way}.{k}").items()}
    if isinstance(x, list):
        return {k2: v2 for i, v in enumerate(x) for k2, v2 in flat(v, f"{way}[{i}]").items()}
    return {way[1:]: x}


def differences(a, b):
    """The ways at which two nested results differ by more than 1e-9"""
    a, b = (flat(json.loads(json.dumps(x))) for x in (a, b))
    number = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
    return sorted(k for k in {*a, *b} if k not in a or k not in b or
                  (abs(a[k] - b[k]) > 1e-9 if number(a[k]) and number(b[k]) else a[k] != b[k]))


def repairs(change):
    """{column name: faults and their way}, in the order of the plan"""
    tool_faults = ("s19a-click-twice", "s19a-joined-codas", "dialogue-lost-clicks", "coda-two-dates", "coda-second-tag", "s19a-hour-early",
                   "coda-two-wearers", "coda-after-tag-off", "coda-numbers-restart")
    out = {}
    for f in tool_faults:
        out[f] = [change[f][0]]
        if f in SECOND:
            out[f + " (2)"] = [change[f][1]]
    out["all"] = [change[f][0] for f in tool_faults]
    return out


def same(a, b):
    try:
        return abs(float(a) - float(b)) <= 1e-9
    except ValueError:
        return a == b


def touched(table, changes, columns):
    """How many published rows a repair removes, or changes in a column that the study reads"""
    rows = [dict(r) for r in table.rows]
    for change in changes:
        rows = change(rows) or rows
    now = {r["#"]: r for r in rows if r["#"]}
    day = lambda v: v.replace("מרץ", "03").replace("מאי", "05")
    return sum(r["#"] not in now or any(not same(*(map(day, (r[c], now[r["#"]][c])) if c == "Date" else (r[c], now[r["#"]][c]))) for c in columns)
               for r in table.rows)


def percentile(values, q):
    values = sorted(values)
    at = q * (len(values) - 1)
    low = int(at)
    return values[low] + (at - low) * (values[min(low + 1, len(values) - 1)] - values[low])


def control(points, lines, k):
    rng = random.Random(SEED + k)
    draws = [points(set(rng.sample(lines, k))) for _ in range(DRAWS)]
    return {name: [percentile([d[name] for d in draws], .025), percentile([d[name] for d in draws], .975)] for name in draws[0]}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--data", required=True, help="the published S19A table")
    p.add_argument("--check", action="store_true", help="compare with results.json and write nothing")
    a = p.parse_args()
    tool = module("t5294_try_faults", ROOT / "tools/try_faults.py")
    data = Path(a.data).resolve()
    import hashlib
    if hashlib.sha256(data.read_bytes()).hexdigest() != tool.SHA:
        sys.exit("This is not the pinned S19A table.")
    table = tool.Table([str(data)])
    change = tool.changes(table.rows)
    lines = [r["#"] for r in table.rows]
    out = {"draws": DRAWS, "seed": SEED, "studies": {}}
    for kind in STUDIES:
        study = kind(module(kind.folder.replace("-", "_"), ROOT / "experiments" / kind.folder / "score.py"))
        published = study.published(json.loads((ROOT / "experiments" / kind.folder / "results.json").read_text(encoding="utf-8")))
        base = json.loads(json.dumps(study.real(data, PAIRS)))
        wrong = differences(published, base)
        base_conditions = study.conditions(base)
        base_head = study.headline(base)
        entry = out["studies"][study.name] = {"folder": kind.folder, "not_reproduced": wrong, "numbers_compared": len(flat(base)),
                                              "published": {"headline": base_head, "conditions": base_conditions, "also": study.also(base)}, "repairs": {}}
        print(f"{study.name} published: {len(flat(base))} numbers, {len(wrong)} differ from results.json", flush=True)
        if wrong:
            continue
        points = study.points(data, PAIRS)
        ranges = {}
        for name, changes in repairs(change).items():
            row = entry["repairs"][name] = {"rows_touched": touched(table, changes, study.columns)}
            try:
                with tempfile.TemporaryDirectory() as folder:
                    swap, _ = table.write(changes, folder)
                    now = json.loads(json.dumps(study.real(Path(swap[str(data)]), Path(swap.get(os.path.realpath(PAIRS), PAIRS)))))
            except Exception as error:
                row.update(verdict_class="cannot run", error=f"{type(error).__name__}: {error}".replace(str(ROOT), "."))
                print(f"{study.name} {name}: cannot run: {row['error']}", flush=True)
                continue
            conditions, head, moved = study.conditions(now), study.headline(now), differences(base, now)
            flipped = [c for c in conditions if conditions[c] != base_conditions[c]]
            signs = [e for e in head if math.copysign(1, head[e][0]) != math.copysign(1, base_head[e][0])]
            row.update(verdict_class="verdict open" if study.open(conditions) else "crosses" if flipped or signs else "moves" if moved else "nothing",
                       numbers_moved=len(moved), flipped=flipped, sign_changed=signs, headline=head, conditions=conditions, also=study.also(now))
            k = row["rows_touched"]
            if k:
                if k not in ranges:
                    ranges[k] = control(points, lines, k)
                row["control"] = {e: {"range": r, "outside": not r[0] <= head[e][0] <= r[1]} for e, r in ranges[k].items()}
            if name == "all":                                   # post hoc: only the codas that the repair leaves out, see the README
                gone = table.rows
                for step in changes:
                    gone = step([dict(r) for r in gone]) if gone is table.rows else step(gone) or gone
                removed = len(set(lines) - {r["#"] for r in gone})
                if removed not in ranges:
                    ranges[removed] = control(points, lines, removed)
                row["post_hoc_control_removed"] = {"rows_removed": removed, "ranges": {e: {"range": r, "outside": not r[0] <= head[e][0] <= r[1]} for e, r in ranges[removed].items()}}
            print(f"{study.name} {name}: {row['verdict_class']}, k={k}, " + "; ".join(
                f"{e} {v[0]:+.5f} p={v[1]:.4f}" + (" OUTSIDE" if row.get("control", {}).get(e, {}).get("outside") else "") for e, v in head.items())
                + (f", flipped {flipped}" if flipped else "") + (f", sign {signs}" if signs else ""), flush=True)
    text = json.dumps(out, indent=1) + "\n"
    if a.check:
        if RESULTS.read_text(encoding="utf-8") != text:
            sys.exit("CHECK FAIL: results.json differs from this run")
        print("CHECK PASS")
    else:
        RESULTS.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
