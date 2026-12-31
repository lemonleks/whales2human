"""Does flipping the sign of whole weeks keep a 5% level for H2 with a state and with 25 weeks?

    python3 -I -B experiments/onset-flip/flip.py --design         print the design; nothing computed
    python3 -I -B experiments/onset-flip/flip.py --quick --jobs 8 trial run (1% null, 2% sight; no Check 3, no reference reading)
    python3 -I -B experiments/onset-flip/flip.py --jobs 8         full run: 720,000 new studies + Check 3 (~12 to 18 min on 8 cores)

Standard library only. Plan: experiments/onset-flip/plan.md. Imports level.py (T-5134), lean.py (T-5080),
planted.py (T-5027), state.py (T-4582) and tools/onset_bench.py (T-4217). Reads the nine tables of T-2038 in
experiments/slow-listeners/, unchanged, and stops unless it reproduces 15 kept counts of T-5134 first.
"""
import argparse
import importlib.util
import itertools
import math
import os
import random
import re
import sys
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
for folder in ("onset-level", "onset-lean", "onset-planted-state", "onset-shared-state", "onset-bench"):
    sys.path.insert(0, str(HERE.parent / folder))
sys.path.insert(0, str(HERE.parents[1] / "tools"))
import onset_bench as ob
import state
import planted
import lean
import level


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


shared_state_extra = _load("shared_state_extra", HERE.parent / "onset-shared-state" / "extra.py")
level_extra = _load("level_extra", HERE.parent / "onset-level" / "extra.py")

RECORD_SETS = ("test", "development")
SET_LABEL = {"test": "2022 with 2024 (~55 weeks)", "development": "2023 (~25 weeks)"}
WORLD_NAMES = ("R", "U", "M-", "M+", "Q-", "Q+", "M-1", "M+1")
ENDS = ("M-", "M+", "Q-", "Q+")
SILENCES = (("silence at 5%", 0.05), ("silence at 10%", 0.10))

FLIPS = 19_999
CHECK_FLIPS = level.FLIPS             # 999, for Check 3 against T-5134
N_NULL = 35_000
N_SIGHT = 5_000
QUICK_NULL = 350
QUICK_SIGHT = 100
Z995 = 2.8070337683438                # 99.5% Wilson interval (two-sided alpha = 0.005)
CUT = 0.05
ZERO = lean.ZERO                      # 1e-9

SEED_BLOCK = {
    ("test", None): 10_000_000,
    ("development", None): 11_000_000,
    ("test", 0.05): 12_000_000,
    ("development", 0.05): 13_000_000,
    ("test", 0.10): 14_000_000,
    ("development", 0.10): 15_000_000,
}
WORLD_STRIDE = 100_000

EXPECTED_BETAS = {
    "test": {"M-": "-0.596", "M+": "+0.511", "Q-": "-0.396", "Q+": "+0.411"},
    "development": {"M-": "-0.508", "M+": "+1.078", "Q-": "-0.542", "Q+": "+0.304"},
}

SIGHT_FLOOR = {
    "test": {0.05: 35, 0.10: 85},
    "development": {0.05: 18, 0.10: 55},
}
SIGHT_BAND = {
    "test": {0.05: (37, 43), 0.10: (86, 92)},
    "development": {0.05: (19, 26), 0.10: (57, 65)},
}

# Check 3: 15 kept study counts of T-5134 (H2, FLIPS=999), from output.txt and extra.txt
CHECK3_CELLS = (
    ("test", "R", None, range(2_000_000, 2_004_000), {"P": 282, "J": 223, "F": 222}),
    ("test", "M-", None, range(2_000_000, 2_004_000), {"P": 239, "J": 202, "F": 194}),
    ("test", "U", 0.05, range(10_000, 15_000), {"P": 2183, "J": 2060, "F": 1994}),
    ("development", "R", None, range(4_000_000, 4_004_000), {"P": 343, "J": 254, "F": 197}),
    ("development", "U", None, range(4_000_000, 4_004_000), {"P": 290, "J": 202, "F": 176}),
)
CHECK3_REAL = {
    "test": ("-0.66", "0.156", "0.227", "0.201"),
    "development": ("-0.85", "0.124", "0.126", "0.185"),
}

MASKS = {}


# ------------------------------------------------------------------ seeds and worlds
def seed_range(records, world, share, count):
    start = SEED_BLOCK[records, share] + WORLD_NAMES.index(world) * WORLD_STRIDE
    return range(start, start + count)


def worlds_for(records):
    """Build the 8 worlds for one record set, recomputing fitted state strengths from its tables."""
    study = state.own(records)
    minute = state.ranged(state.excess_rows(study, ob.MINUTE))
    quarter = state.ranged(state.excess_rows(study, 3))
    m = [state.fitted(study, "minute", v) for v in minute[1:3]]
    q = [shared_state_extra.fitted_quarter(study, v) for v in quarter[1:3]]
    betas = {"M-": m[0], "M+": m[1], "Q-": q[0], "Q+": q[1]}
    places = [
        ("R", "moved bouts at their own times", None),
        ("U", "every beginning at a second drawn evenly", ("minute", 0.0)),
        ("M-", f"minute, low end of range, strength {m[0]:+.3f}", ("minute", m[0])),
        ("M+", f"minute, high end of range, strength {m[1]:+.3f}", ("minute", m[1])),
        ("Q-", f"quarter, low end of range, strength {q[0]:+.3f}", ("quarter", q[0])),
        ("Q+", f"quarter, high end of range, strength {q[1]:+.3f}", ("quarter", q[1])),
        ("M-1", "minute, fixed strength -1", ("minute", -1.0)),
        ("M+1", "minute, fixed strength +1", ("minute", 1.0)),
    ]
    lines = [
        f"  excess of the minute before   {100 * minute[0]:+.2f} points ({100 * minute[1]:+.2f} to {100 * minute[2]:+.2f}), {minute[3]} weeks with a case",
        f"  excess of the quarter before  {100 * quarter[0]:+.2f} points ({100 * quarter[1]:+.2f} to {100 * quarter[2]:+.2f})",
    ]
    return places, lines, betas


# ------------------------------------------------------------------ F (sign flips) and Wilson limits
def masks(w, flips=FLIPS):
    """flips bit-masks of length w from a fresh random.Random(0), set after set and week after week."""
    key = (w, flips)
    if key not in MASKS:
        rng = random.Random(0)
        MASKS[key] = [bytes(rng.getrandbits(1) for _ in range(w)) for _ in range(flips)]
    return MASKS[key]


def p_flipped(num, flips=FLIPS):
    """Exact two-sided p of F with `flips` sign sets from random.Random(0) for len(num) weeks."""
    if not num:
        return 1.0
    total = sum(num)
    least = abs(total) - ZERO
    k = sum(abs(2.0 * sum(itertools.compress(num, m)) - total) >= least for m in masks(len(num), flips))
    return (k + 1) / (flips + 1)


def found_flipped(num, flips=FLIPS, cut=CUT):
    """Exact equivalent of p_flipped(num, flips) <= cut + 1e-12, stopping as soon as k exceeds the cut."""
    if not num:
        return False
    limit = math.floor((cut + 1e-12) * (flips + 1)) - 1
    if limit < 0:
        return False
    total = sum(num)
    least = abs(total) - ZERO
    k = 0
    for m in masks(len(num), flips):
        if abs(2.0 * sum(itertools.compress(num, m)) - total) >= least:
            k += 1
            if k > limit:
                return False
    return True


def wilson995(k, n):
    return level.wilson(k, n, z=Z995)


def level_flag(k, n):
    low, high = wilson995(k, n)
    return "generous" if low > 0.05 else "strict" if high < 0.05 else ""


def thresholds(n):
    """Smallest k called 'generous' and largest k called 'strict' of n studies under the 99.5% Wilson rule."""
    k_gen = next(k for k in range(n + 1) if wilson995(k, n)[0] > 0.05)
    k_str = max((k for k in range(n + 1) if wilson995(k, n)[1] < 0.05), default=-1)
    return k_gen, k_str


# ------------------------------------------------------------------ one study
def h2_weeks(study):
    """Week residual sums of H2 and week case counts, in the order of the weeks of the study."""
    rows = []
    for u in study.units:
        for i in u.marks.at:
            rows.append((u.week, lean.line(u.table).residuals(i)[1], u.table.cases))
    if not rows:
        return [], []
    return ob.by_weeks(study, rows)


def one(job):
    """Run one new study: returns (F_found, J_found, score_below_0, weeks_with_beginning)."""
    records, where, share, seed, flips = job
    rng = random.Random(seed)
    study = ob.make_study(ob.records_of(records), rng, "redrawn", state=where)
    if share is not None:
        ob.plant(study, "silence", rng, share)
    num, cases = h2_weeks(study)
    f_hit = found_flipped(num, flips)
    j_hit = level.is_found(level.p_left_out(num, cases), "J") if num else False
    neg = (sum(num) < 0) if num else False
    return f_hit, j_hit, neg, len(num)


def one_check(job):
    """Run one Check 3 study at FLIPS=999: returns (P_found, J_found, F_found) for H2."""
    records, where, share, seed = job
    rng = random.Random(seed)
    study = ob.make_study(ob.records_of(records), rng, "redrawn", state=where)
    if share is not None:
        ob.plant(study, "silence", rng, share)
    num, cases = h2_weeks(study)
    p_hit = level.is_found(lean.range0(num) if num else 1.0, "P")
    j_hit = level.is_found(level.p_left_out(num, cases), "J") if num else False
    f_hit = found_flipped(num, CHECK_FLIPS)
    return p_hit, j_hit, f_hit


# ------------------------------------------------------------------ summaries and verdicts
def summarize_null(res):
    n = len(res)
    k_f = sum(r[0] for r in res)
    k_j = sum(r[1] for r in res)
    below_f = sum(r[0] and r[2] for r in res)
    below_j = sum(r[1] and r[2] for r in res)
    both = sum(r[0] and r[1] for r in res)
    f_only = sum(r[0] and not r[1] for r in res)
    j_only = sum(r[1] and not r[0] for r in res)
    mean_w = sum(r[3] for r in res) / n if n else 0.0
    return {
        "n": n, "mean_w": mean_w,
        "k_f": k_f, "below_f": below_f, "flag_f": level_flag(k_f, n),
        "k_j": k_j, "below_j": below_j, "flag_j": level_flag(k_j, n),
        "both": both, "f_only": f_only, "j_only": j_only,
    }


def summarize_sight(res):
    n = len(res)
    return {"n": n, "k_f": sum(r[0] for r in res), "k_j": sum(r[1] for r in res)}


def judge(null_stats, sight_stats, n_null, n_sight):
    """Apply every fixed rule of plan.md to aggregated null and sight summaries."""
    gen_f = {r: [w for w in WORLD_NAMES if null_stats[r, w]["flag_f"] == "generous"] for r in RECORD_SETS}
    str_f = {r: [w for w in WORLD_NAMES if null_stats[r, w]["flag_f"] == "strict"] for r in RECORD_SETS}
    gen_j = {r: [w for w in WORLD_NAMES if null_stats[r, w]["flag_j"] == "generous"] for r in RECORD_SETS}

    keeps_set = {r: not gen_f[r] for r in RECORD_SETS}
    keeps_all = all(keeps_set.values())

    far_ends = []
    for r in RECORD_SETS:
        for label, share in SILENCES:
            ku = sight_stats[r, share, "U"]["k_f"]
            for w in ENDS:
                kw = sight_stats[r, share, w]["k_f"]
                if planted.five_points(kw, ku, n_sight):
                    far_ends.append(f"{r} {w} {label} ({kw - ku:+d})")

    floor_misses = []
    for r in RECORD_SETS:
        for label, share in SILENCES:
            ku = sight_stats[r, share, "U"]["k_f"]
            pct = SIGHT_FLOOR[r][share]
            if 100 * ku < pct * n_sight:
                floor_misses.append(f"{r} U {label} ({100 * ku / n_sight:.1f}% < {pct}%)")

    keeps_sight = not far_ends and not floor_misses
    usable = keeps_all and keeps_sight

    # Expectations 1 to 5
    exp1 = not gen_f["test"] and not str_f["test"]
    exp1_text = (f"test: generous in {len(gen_f['test'])} ({', '.join(gen_f['test']) or 'none'}), "
                 f"strict in {len(str_f['test'])} ({', '.join(str_f['test']) or 'none'})")

    below_43 = [w for w in WORLD_NAMES if 1000 * null_stats["development", w]["k_f"] <= 43 * n_null]
    exp2 = not gen_f["development"] and not below_43
    exp2_text = (f"development: generous in {len(gen_f['development'])} ({', '.join(gen_f['development']) or 'none'}), "
                 f"at or below 4.3% in {len(below_43)} ({', '.join(below_43) or 'none'}); "
                 f"strict in {len(str_f['development'])} ({', '.join(str_f['development']) or 'none'})")

    tr = null_stats["test", "R"]
    tr_ok = tr["k_f"] > 0 and 2 * tr["below_f"] > tr["k_f"]
    sym_cells = [("test", "U"), ("development", "R"), ("development", "U")]
    sym_ok = []
    sym_notes = [f"test R {tr['below_f']}/{tr['k_f']} ({100 * tr['below_f'] / tr['k_f']:.1f}%)" if tr["k_f"] else "test R 0/0"]
    for r, w in sym_cells:
        st = null_stats[r, w]
        ok = st["k_f"] > 0 and 45 * st["k_f"] <= 100 * st["below_f"] <= 55 * st["k_f"]
        sym_ok.append(ok)
        sym_notes.append(f"{r} {w} {st['below_f']}/{st['k_f']} ({100 * st['below_f'] / st['k_f']:.1f}%)" if st["k_f"] else f"{r} {w} 0/0")
    exp3 = tr_ok and all(sym_ok)
    exp3_text = "below 0 of F found: " + ", ".join(sym_notes)

    exp4 = len(gen_j["test"]) >= 1 and len(gen_j["development"]) >= 4 and "R" in gen_j["development"]
    exp4_text = (f"J generous in test {len(gen_j['test'])} ({', '.join(gen_j['test']) or 'none'}), "
                 f"development {len(gen_j['development'])} ({', '.join(gen_j['development']) or 'none'})")

    band_misses = []
    band_notes = []
    for r in RECORD_SETS:
        for label, share in SILENCES:
            ku = sight_stats[r, share, "U"]["k_f"]
            lo, hi = SIGHT_BAND[r][share]
            pct = 100 * ku / n_sight
            band_notes.append(f"{r} U {label} {pct:.1f}%")
            if not (lo * n_sight <= 100 * ku <= hi * n_sight):
                band_misses.append(f"{r} U {label} ({pct:.1f}%, expected {lo} to {hi}%)")
    exp5 = not band_misses and not far_ends
    exp5_text = "; ".join(band_notes) + f"; ends 5 points or more from U: {', '.join(far_ends) or 'none'}"

    return {
        "gen_f": gen_f, "str_f": str_f, "gen_j": gen_j,
        "keeps_set": keeps_set, "keeps_all": keeps_all,
        "far_ends": far_ends, "floor_misses": floor_misses,
        "keeps_sight": keeps_sight, "usable": usable,
        "expectations": [
            (exp1, "F keeps its level on 2022 with 2024 and is too strict in none: " + exp1_text),
            (exp2, "F is too generous in no 2023 world and none falls to 4.3% or below: " + exp2_text),
            (exp3, "Side of F found: test R > 50% below 0; test U, dev R, dev U in 45 to 55%: " + exp3_text),
            (exp4, "Positive control, J caught in >= 1 test world and >= 4 dev worlds incl. R: " + exp4_text),
            (exp5, "Sight of F in expected U bands and all 16 fitted ends < 5 points from U: " + exp5_text),
        ],
    }


# ------------------------------------------------------------------ Check 3 against kept T-5134 outputs
def parse_extra_small(lines):
    """Parse the `small` section of experiments/onset-level/extra.txt: {(world, kind, key, way): count}."""
    out = {}
    in_small = False
    for line in lines:
        if line.startswith("small."):
            in_small = True
            continue
        if in_small and (line.startswith("  The same count") or line.startswith("equal.")):
            break
        if in_small:
            m = re.match(r"  ([RU])\s+(fresh|fresh 2|silence at 5%|silence at 10%)\s+of \d+.*?:(.*)$", line)
            if m:
                w, kind, tail = m.groups()
                for key, way, count in re.findall(r"(H2?)\s+([PCJF])\s+(\d+)\s+\(\d+\)", tail):
                    out[w, kind, key, way] = int(count)
    return out


def real_table_h2(records, flips):
    """Score (in points), p of P, p of J, p of F with `flips` sign sets, cases, beginnings, weeks on real tables."""
    study = state.own(records)
    num, cases = h2_weeks(study)
    beginnings = sum(len(u.marks.at) for u in study.units)
    score_pts = 100.0 * sum(num) / sum(cases) / ob.MINUTE
    p_p = lean.range0(num)
    p_j = level.p_left_out(num, cases)
    p_f = p_flipped(num, flips)
    return score_pts, p_p, p_j, p_f, sum(cases), beginnings, len(num)


def run_check3(pool, where_by_set):
    """Verify the 15 kept study counts of T-5134 against output.txt / extra.txt and by recomputation, plus real H2."""
    out_cells = level_extra.first((HERE.parent / "onset-level" / "output.txt").read_text().splitlines())
    small_cells = parse_extra_small((HERE.parent / "onset-level" / "extra.txt").read_text().splitlines())
    bad = []
    for records, w, share, seeds, want in CHECK3_CELLS:
        # 1) Verify the plan's constants match the kept files of T-5134
        for way, expected in want.items():
            if records == "test":
                kind = "fresh" if share is None else "silence at 5%"
                kept = out_cells.get((kind, "H2", way, w))
            else:
                kept = small_cells.get((w, "fresh", "H2", way))
            if kept != expected:
                bad.append(f"kept file mismatch for {records} {w} {share} H2 {way}: file {kept}, plan {expected}")
        # 2) Recompute with our own worker at FLIPS=999
        res = pool.map(one_check, [(records, where_by_set[records][w], share, s) for s in seeds], chunksize=50)
        got = {"P": sum(r[0] for r in res), "J": sum(r[1] for r in res), "F": sum(r[2] for r in res)}
        for way, expected in want.items():
            if got[way] != expected:
                bad.append(f"recomputed mismatch for {records} {w} {share} H2 {way}: here {got[way]}, T-5134 {expected}")
    # 3) Real-table H2 reading at 999 sign sets
    for records, want in CHECK3_REAL.items():
        score_pts, p_p, p_j, p_f, _, _, _ = real_table_h2(records, CHECK_FLIPS)
        got_real = (f"{score_pts:+.2f}", f"{p_p:.3f}", f"{p_j:.3f}", f"{p_f:.3f}")
        if got_real != want:
            bad.append(f"real-table H2 mismatch for {records}: here {got_real}, T-5134 {want}")
    return bad


# ------------------------------------------------------------------ printing and CLI
def print_design(n_null, n_sight):
    k_gen, k_str = thresholds(n_null)
    lo_g, hi_g = wilson995(k_gen, n_null)
    lo_s, hi_s = wilson995(k_str, n_null)
    print("Design of onset-flip (H2 with F, flipping the sign of whole weeks)")
    print(f"  Sign sets for F: {FLIPS:,d} (p in steps of {1 / (FLIPS + 1):.5f}, found at k <= {math.floor((CUT + 1e-12) * (FLIPS + 1)) - 1})")
    print(f"  Null studies per world: {n_null:,d} across 16 independent worlds ({16 * n_null:,d} total)")
    print(f"  99.5% Wilson level rule (z = {Z995}): generous >= {k_gen:,d} ({100 * k_gen / n_null:.3f}%, {100 * lo_g:.3f} to {100 * hi_g:.3f}%), "
          f"strict <= {k_str:,d} ({100 * k_str / n_null:.3f}%, {100 * lo_s:.3f} to {100 * hi_s:.3f}%)")
    print(f"  Sight studies per world: {n_sight:,d} for each of 2 silences across 16 worlds ({32 * n_sight:,d} total)")
    print(f"  Total new studies: {16 * n_null + 32 * n_sight:,d} (all seeds disjoint across worlds and cells)")
    print("\nExpected fitted state strengths (3 decimals, verified from tables at run time):")
    for r in RECORD_SETS:
        b = EXPECTED_BETAS[r]
        print(f"  {r:11s} ({SET_LABEL[r]}): M- {b['M-']}, M+ {b['M+']}, Q- {b['Q-']}, Q+ {b['Q+']}")
    print("\nSeed ranges (none shared across worlds or cells; none used by any earlier onset study):")
    for r in RECORD_SETS:
        for label, share, n in (("nothing there", None, n_null), ("silence at 5%", 0.05, n_sight), ("silence at 10%", 0.10, n_sight)):
            parts = []
            for w in WORLD_NAMES:
                sr = seed_range(r, w, share, n)
                parts.append(f"{w} {sr.start:,d}..{sr.stop - 1:,d}")
            print(f"  {r:11s} {label:15s}: " + "; ".join(parts))
    print("\nCheck 3 targets (15 kept counts of T-5134 at 999 sign sets, reproduced before any new study):")
    for r, w, share, seeds, want in CHECK3_CELLS:
        kind = "null" if share is None else f"silence {int(100 * share)}%"
        print(f"  {r:11s} {w:3s} {kind:11s} seeds {seeds.start:,d}..{seeds.stop - 1:,d}: "
              + ", ".join(f"{way}={want[way]}" for way in ("P", "J", "F")))
    print("  Nothing computed (--design).")


def options(argv):
    a = argparse.ArgumentParser(description="Check the 5% level and sight of F (sign flips of whole weeks) for H2.", allow_abbrev=False)
    a.add_argument("--design", action="store_true", help="print worlds, seeds, counts and rules, and stop without reading tables or running studies")
    a.add_argument("--quick", action="store_true", help="trial run (350 null and 100 sight studies per world; Check 3 and reference reading skipped)")
    a.add_argument("--jobs", type=int, default=os.cpu_count(), help="processes to use (default: all cores)")
    got = a.parse_args(argv)
    if got.jobs < 1:
        a.error("--jobs must be 1 or more")
    return got


def main(argv):
    asked = options(argv)
    full = not asked.quick
    n_null = N_NULL if full else QUICK_NULL
    n_sight = N_SIGHT if full else QUICK_SIGHT
    if asked.design:
        print_design(n_null, n_sight)
        return

    # ------------------------------------------------------------------ Check 1 and Check 2
    ok, lines = ob.published()
    print("Check 1. The tables as they are\n" + "\n".join(lines))
    if not ok:
        sys.exit("Check 1 failed: the counts of the pages do not come out. No table.")
    worst, off = level.check_t()
    print(f"\nCheck 2a. Student's t within {worst:.1e} at four known places; hand-worked J off by {off:.1e}")
    if worst > 1e-6 or off > 1e-9:
        sys.exit("Check 2a failed: Student's t or hand-worked J did not come out. No table.")

    where_by_set = {}
    beta_bad = []
    print("\nCheck 2b. Fitted state strengths and the 16 worlds")
    for r in RECORD_SETS:
        places, wlines, betas = worlds_for(r)
        where_by_set[r] = {w: st for w, _, st in places}
        print(f"  {r} ({SET_LABEL[r]})")
        print("\n".join("  " + line for line in wlines))
        for w, expected in EXPECTED_BETAS[r].items():
            got = f"{betas[w]:+.3f}"
            if got != expected:
                beta_bad.append(f"{r} {w}: got {got}, expected {expected}")
        print("    " + "; ".join(f"{w}: {what}" for w, what, _ in places))
    if beta_bad:
        sys.exit("Check 2b failed:\n  " + "\n  ".join(beta_bad))

    k_gen, k_str = thresholds(n_null)
    print(f"\nRules for this run: FLIPS = {FLIPS:,d}, N_null = {n_null:,d} (generous >= {k_gen:,d}, strict <= {k_str:,d} by 99.5% Wilson), N_sight = {n_sight:,d}")

    null_stats, sight_stats = {}, {}
    with Pool(asked.jobs) as pool:
        # ------------------------------------------------------------------ Check 3, before any new study
        if full:
            bad = run_check3(pool, where_by_set)
            print(f"\nCheck 3. Reproducing 15 kept study counts and real-table H2 of T-5134 (999 sign sets): mismatches = {len(bad)}")
            if bad:
                sys.exit("\n".join(bad) + "\nCheck 3 failed. No new study was run.")
        else:
            print("\nCheck 3 skipped (--quick).")

        # ------------------------------------------------------------------ Section 1: Level (nothing there)
        print(f"\n\nNothing there: {n_null:,d} studies per world, disjoint seeds, F ({FLIPS:,d} sign sets) and J beside it (reference only).")
        print("99.5% Wilson limits in brackets. 'generous': lower limit > 5%. 'strict': upper limit < 5%.")
        for r in RECORD_SETS:
            print(f"\n{r} ({SET_LABEL[r]})")
            for w in WORLD_NAMES:
                sr = seed_range(r, w, None, n_null)
                res = pool.map(one, [(r, where_by_set[r][w], None, s, FLIPS) for s in sr], chunksize=100)
                st = null_stats[r, w] = summarize_null(res)
                lf, hf = wilson995(st["k_f"], n_null)
                lj, hj = wilson995(st["k_j"], n_null)
                bf_pct = 100 * st["below_f"] / st["k_f"] if st["k_f"] else 0.0
                print(
                    f"  {w:4s} W={st['mean_w']:4.1f}  seeds {sr.start:8d}..{sr.stop - 1:8d} | "
                    f"F {st['k_f']:5d} {100 * st['k_f'] / n_null:5.2f}% ({100 * lf:4.2f} to {100 * hf:4.2f}) {st['flag_f']:8s} below0 {st['below_f']:4d} ({bf_pct:4.1f}%) | "
                    f"J {st['k_j']:5d} {100 * st['k_j'] / n_null:5.2f}% ({100 * lj:4.2f} to {100 * hj:4.2f}) {st['flag_j']:8s} | "
                    f"agree both {st['both']:4d} F-only {st['f_only']:3d} J-only {st['j_only']:3d}",
                    flush=True,
                )

        # ------------------------------------------------------------------ Section 2: Sight (planted silences)
        for label, share in SILENCES:
            print(f"\n\n{label}: {n_sight:,d} studies per world, disjoint seeds. F (95% Wilson limits), diff from U (unpaired z; * >= 5 points), and J beside it.")
            for r in RECORD_SETS:
                print(f"\n{r} ({SET_LABEL[r]}), {label}")
                for w in WORLD_NAMES:
                    sr = seed_range(r, w, share, n_sight)
                    res = pool.map(one, [(r, where_by_set[r][w], share, s, FLIPS) for s in sr], chunksize=50)
                    sight_stats[r, share, w] = summarize_sight(res)
                ku = sight_stats[r, share, "U"]["k_f"]
                for w in WORLD_NAMES:
                    sr = seed_range(r, w, share, n_sight)
                    st = sight_stats[r, share, w]
                    kf, kj = st["k_f"], st["k_j"]
                    lo, hi = ob.limits(kf, n_sight)
                    line = (
                        f"  {w:4s} seeds {sr.start:8d}..{sr.stop - 1:8d} | "
                        f"F {kf:4d} {100 * kf / n_sight:5.1f}% ({100 * lo:4.1f}-{100 * hi:4.1f})"
                    )
                    if w != "U":
                        z = planted.apart(kf, ku, n_sight)
                        mark = "*" if planted.five_points(kf, ku, n_sight) else " "
                        line += f"  vs U {kf - ku:+5d} ({100 * (kf - ku) / n_sight:+5.1f} pts, z={z:+5.1f}){mark}"
                    else:
                        line += "  (reference)                    "
                    line += f" | J {kj:4d} {100 * kj / n_sight:5.1f}% (F-J {kf - kj:+4d})"
                    print(line, flush=True)

    # ------------------------------------------------------------------ Section 3: Verdicts
    v = judge(null_stats, sight_stats, n_null, n_sight)
    print("\n\nSummary of the level (F, and J beside it for reference)")
    for r in RECORD_SETS:
        print(f"  {r:11s} F: generous in {len(v['gen_f'][r])} ({', '.join(v['gen_f'][r]) or 'none'}), "
              f"strict in {len(v['str_f'][r])} ({', '.join(v['str_f'][r]) or 'none'}) -> "
              f"{'KEEPS ITS LEVEL' if v['keeps_set'][r] else 'DOES NOT KEEP ITS LEVEL'}")
        print(f"  {'':11s} J: generous in {len(v['gen_j'][r])} ({', '.join(v['gen_j'][r]) or 'none'})")
    print(f"  Overall (all 16 worlds): F {'KEEPS ITS LEVEL' if v['keeps_all'] else 'DOES NOT KEEP ITS LEVEL'}")

    print("\nSummary of the sight (H2 with F)")
    print(f"  Fitted ends 5 points or more from U (of 16 cells): {', '.join(v['far_ends']) or 'none'}")
    print(f"  U non-blindness floor misses (of 4 cells): {', '.join(v['floor_misses']) or 'none'}")
    print(f"  Sight verdict: {'KEEPS ITS SIGHT' if v['keeps_sight'] else 'DOES NOT KEEP ITS SIGHT'}")
    print(f"  Overall verdict: H2 with F is {'USABLE' if v['usable'] else 'NOT USABLE'} on both sizes.")

    print("\nWhat the plan expected")
    for idx, (came, text) in enumerate(v["expectations"], 1):
        print(f"  {idx}. {'came out        ' if came else 'DID NOT COME OUT'}  {text}")

    # ------------------------------------------------------------------ Section 4: Reference reading (decides nothing)
    if not full:
        print("\nQuick run: Check 3 and the reference reading on the real tables were skipped. Verdicts above are from a trial only.")
        return
    print(f"\n\nReference reading of the real tables with F ({FLIPS:,d} sign sets). Already known from T-5134 (.201 and .185 with 999 sets; .201 and .177 with 200,000 sets). Decides nothing.")
    for r in RECORD_SETS:
        score_pts, p_p, p_j, p_f, cases, beginnings, weeks = real_table_h2(r, FLIPS)
        print(f"  {r:11s} H2 {score_pts:+.2f} points | F ({FLIPS:,d}): p = {p_f:.4f} | J: p = {p_j:.3f} | P: p = {p_p:.3f} | {cases} cases at {beginnings} beginnings in {weeks} weeks")


if __name__ == "__main__":
    main(sys.argv[1:])
