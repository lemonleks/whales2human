"""Design-only feasibility count for carrying the onset-level reading
(T-5080 / T-5134) from T-2038's recordings to other deployments using the
minute tables of T-2986 (experiments/whale-minutes/).

    python3 -I -B experiments/onset-elsewhere/design.py

Standard library only. Reads ONLY recording metadata, slow-row metadata,
whale metadata, minute row presence (never click counts), and T-2038
recording/bout/listener counts (never clicks_in_5s or pace_in_10s_ms).

A minute row exists only from about 30 s before a whale's steady clicking to
30 s after it (experiments/whale-minutes/tables.py), so its presence is a coarse
sign of activity. Presence is used only in counts that do not say on which side
of a beginning a row is missing. Never prints listener activity after a
beginning against activity before it.
"""

import csv
import gzip
import hashlib
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

# ------------------------------------------------------------------ paths
ROOT = Path(__file__).resolve().parents[2]
WM = ROOT / "experiments" / "whale-minutes"
SL = ROOT / "experiments" / "slow-listeners"

# ------------------------------------------------------------------ constants & origins
# T-2038 Northeast Channel deployments (SOURCES.md#s-aeonl-aeon-slow-clicks;
# experiments/slow-click-guide/supply.py KNOWN).
NEC = ("2022", "2023", "2024")
NEC_TEST = ("2022", "2024")
NEC_DEV = ("2023",)

# Gulf of Maine second site sharing dates with T-2038 2023 (SOURCES.md#s-aeon-aeon-recordings).
UNCERTAIN = ("AE22023-705",)

# Virginia Canyons 16 kHz deployments subject to T-3654 double-click screen
# (tools/whale-minutes.md#use-it; theories/current/virginia-ticks.md).
VAC_PLACE = "Virginia Canyons"
VAC_16K = ("VAC2018-510", "VAC2019-510")

# Slow-click beginning and separation rules (experiments/slow-listeners/slow.py:
# AWAY = 15, QUIET = 90, WINDOW = 60; experiments/slow-click-guide/supply.py:
# >= 15 deg, scatter < 0.06).
AWAY_DEG = 15.0
QUIET_S = 90.0
WINDOW_S = 60.0
STEADY_SCATTER = 0.06

# T-2986 likely-whale screen (tools/whale-minutes.md#use-it, #what-the-tables-cannot-say;
# tools/known-faults.csv lander-night-double-click, lander-lifted, lander-dead-stretches).
FIT_MIN = 70.0
NOISE_MAX = -40.0
VAC_DOUBLE_INTERVAL = 1.4
VAC_DOUBLE_LOW = 0.9
LIFTED = {
    "VAC2018-510": "20190711T134700Z",
    "VAC2019-510": "20200630T164700Z",
}

# Nearest whole-minute analogue of H: skip onset minute m0, compare m0 + 1
# against m0 - 1 over candidate minutes 1 .. M - 2. A 2-parameter OLS line
# (C = a + b * B) requires M - 2 >= 3 candidate minutes (M >= 5 full minutes).
MIN_FULL_MINUTES = 5

# full minutes = floor(seconds / 60), so a last minute of 53-59 s is dropped. The
# tables do hold it in recordings of 293-299 and 1,139 s; the second reading
# below keeps it there. No recording of 533-539 s has a row for its ninth minute.
SHORT_LAST_S = 53
NO_ROW_FOR_LAST = 8

# Complete (minute before, minute after) pairs a two-parameter line needs to
# keep one degree of freedom.
MIN_COMPLETE_PAIRS = 3

# Caller-side UTC night window off Virginia (23:00-11:59 UTC).
NIGHT_HOURS_UTC = frozenset({23, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11})

STAMP_RE = re.compile(r"^\d{8}T\d{6}Z$")


def hash_file(path, hashes):
    rel = path.relative_to(ROOT).as_posix()
    if rel not in hashes:
        hashes[rel] = hashlib.sha256(path.read_bytes()).hexdigest()
    return path


def read_csv(path, hashes):
    hash_file(path, hashes)
    with path.open("rt", newline="") as f:
        return list(csv.DictReader(f))


def read_gz(kind, name, hashes):
    path = WM / kind / f"{name}.csv.gz"
    hash_file(path, hashes)
    with gzip.open(path, "rt", newline="") as f:
        return list(csv.DictReader(f))


def read_minute_presence(name, hashes):
    """Read ONLY (recording, whale, minute) presence; never read clicks or other outcome columns."""
    path = WM / "minutes" / f"{name}.csv.gz"
    hash_file(path, hashes)
    present = defaultdict(set)
    with gzip.open(path, "rt", newline="") as f:
        for r in csv.DictReader(f):
            present[(r["recording"], int(r["whale"]))].add(int(r["minute"]))
    return present


def apart(a, b):
    return abs((a - b + 180.0) % 360.0 - 180.0)


def utc_week(stamp):
    dt = datetime(
        int(stamp[:4]), int(stamp[4:6]), int(stamp[6:8]),
        int(stamp[9:11]), int(stamp[11:13]), tzinfo=timezone.utc,
    )
    return int((dt.timestamp() // 60) // 10080)


def empty_bucket():
    return {
        "deps": 0, "recs": 0, "slow": 0,
        "beg_any_90": 0,
        "raw_cases": 0, "raw_begs": set(), "raw_wks": set(),
        "raw_steady_cases": 0,
        "likm_cases": 0, "likm_begs": set(), "likm_wks": set(),
        "m_both_cases": 0, "m_both_wks": set(),
        "steady_cases": 0, "steady_wks": set(),
    }


def add_event(b, dep, rec, wk, t, n_raw, n_lik, is_beg60, is_beg_m, full_mins, n_mba, steady_s):
    if is_beg60 and n_raw:
        b["raw_cases"] += n_raw
        b["raw_begs"].add((dep, rec, t))
        b["raw_wks"].add(wk)
        if steady_s:
            b["raw_steady_cases"] += n_raw
    if is_beg_m and full_mins >= MIN_FULL_MINUTES and n_lik:
        b["likm_cases"] += n_lik
        b["likm_begs"].add((dep, rec, t))
        b["likm_wks"].add(wk)
        if n_mba:
            b["m_both_cases"] += n_mba
            b["m_both_wks"].add(wk)
        if steady_s:
            b["steady_cases"] += n_lik
            b["steady_wks"].add(wk)


def t2038_reference(hashes):
    """Count T-2038 recordings, dates, and listener-beginning cases without reading clicks_in_5s."""
    recs_by_y = {}
    dates_by_y = {}
    counts_by_y = {}
    for y in NEC:
        length = {}
        for r in read_csv(SL / f"{y}-recordings.csv", hashes):
            length[r["recording"]] = float(r["seconds"])
        recs_by_y[y] = {k.split(".")[1] for k in length}
        dates_by_y[y] = {s[:8] for s in recs_by_y[y]}

        heard = Counter()
        for r in read_csv(SL / f"{y}-listeners.csv", hashes):
            if r["who"] == "listener":
                heard[r["recording"]] += 1

        bouts = sorted(
            read_csv(SL / f"{y}-bouts.csv", hashes),
            key=lambda r: (r["recording"], float(r["begin"])),
        )
        last = {}
        cases = 0
        wks = set()
        for r in bouts:
            rec, t = r["recording"], float(r["begin"])
            if t - last.get(rec, -1e9) > QUIET_S and WINDOW_S <= t <= length[rec] - WINDOW_S:
                n = heard[rec]
                if n:
                    cases += n
                    wks.add(utc_week(rec.split(".")[1]))
            last[rec] = t
        counts_by_y[y] = {"recs": len(length), "cases": cases, "wks": wks}
    return recs_by_y, dates_by_y, counts_by_y


def main():
    hashes = {}
    recorders = read_csv(WM / "recorders.csv", hashes)
    days_raw = {(r["recorder"], r["day"]): r["kind"] for r in read_csv(WM / "days.csv", hashes)}
    t2038_recs, t2038_dates, t2038_counts = t2038_reference(hashes)
    all_t2038_dates = set().union(*t2038_dates.values())

    dep_dates = {}
    total_recs = 0
    bad_stamps = 0
    nec_only_wm = 0
    nec_only_sl = 0

    by_place = defaultdict(empty_bucket)
    groups = {
        k: empty_bucket()
        for k in (
            "NEC_3",
            "NON_NEC_29",
            "INDEP_28",
            "INDEP_NON_VAC_25",
            "INDEP_NON_VAC_16K_13",
            "VAC_ALL_3",
        )
    }

    exclusions = Counter()
    min_presence = Counter()
    kept_last = Counter()
    kept_last_begs = set()
    kept_last_wks = set()
    case_lengths = Counter()
    caller_meta = defaultdict(Counter)
    vac_cases_night = 0
    ae2_cases_on_t2038_date = 0
    ae2_cases_total = 0
    kept_indep_dates_by_dep = defaultdict(set)
    wil2020_raw_pairs = 0

    for rec_info in recorders:
        name = rec_info["recorder"]
        place = rec_info["place"]
        rate = int(rec_info["samples_per_s"])

        rec_rows = read_gz("recordings", name, hashes)
        recs = {r["recording"]: r for r in rec_rows}
        total_recs += len(rec_rows)
        dates = set()
        for r in rec_rows:
            s = r["recording"]
            if not STAMP_RE.match(s):
                bad_stamps += 1
            dates.add(s[:8])
        dep_dates[name] = dates

        if name in NEC:
            stamps = set(recs)
            nec_only_wm += len(stamps - t2038_recs[name])
            nec_only_sl += len(t2038_recs[name] - stamps)

        slow_rows = read_gz("slow", name, hashes)
        whale_rows = read_gz("whales", name, hashes)
        min_present = read_minute_presence(name, hashes)

        # T-2986 double-click exclusion
        is_double = {}
        for w in whale_rows:
            rec = w["recording"]
            wid = int(w["whale"])
            iv = float(w["interval"]) if w["interval"] else float("nan")
            lw = float(w["low"]) if w["low"] else float("nan")
            is_double[(rec, wid)] = (name in VAC_16K) and (iv >= VAC_DOUBLE_INTERVAL) and (lw >= VAC_DOUBLE_LOW)

        whales_by_rec = defaultdict(list)
        for w in whale_rows:
            whales_by_rec[w["recording"]].append(w)
        slow_by_rec = defaultdict(list)
        for s in slow_rows:
            slow_by_rec[s["recording"]].append(s)

        targets = []
        if name in NEC:
            targets.append(groups["NEC_3"])
        else:
            targets.append(by_place[place])
            targets.append(groups["NON_NEC_29"])
            if name not in UNCERTAIN:
                targets.append(groups["INDEP_28"])
                if place == VAC_PLACE:
                    targets.append(groups["VAC_ALL_3"])
                else:
                    targets.append(groups["INDEP_NON_VAC_25"])
                    if rate == 16000:
                        targets.append(groups["INDEP_NON_VAC_16K_13"])

        for tgt in targets:
            tgt["deps"] += 1
            tgt["recs"] += len(rec_rows)
            tgt["slow"] += len(slow_rows)

        cg = "NEC" if name in NEC else ("VAC_16K" if name in VAC_16K else None)

        for rec, srows in sorted(slow_by_rec.items()):
            rmeta = recs[rec]
            secs = int(float(rmeta["seconds"]))
            full_mins = secs // 60
            mins_kept = full_mins + int(secs % 60 >= SHORT_LAST_S and full_mins != NO_ROW_FOR_LAST)
            fit_val = float(rmeta["fit"]) if rmeta["fit"] else -1.0
            noise_val = float(rmeta["noise"]) if rmeta["noise"] else 0.0
            day = rec[:8]
            hr = int(rec[9:11])
            is_night = hr in NIGHT_HOURS_UTC
            dk = days_raw.get((name, day), "")
            lifted = (name in LIFTED) and (rec >= LIFTED[name])
            rec_ok = (dk != "other") and (fit_val >= FIT_MIN) and (noise_val <= NOISE_MAX) and (not lifted)

            if cg is not None:
                for s in srows:
                    caller_meta[cg]["rows"] += 1
                    caller_meta[cg]["night"] += int(is_night)
                    caller_meta[cg]["steady"] += int(float(s["scatter"]) < STEADY_SCATTER)

            s_bearings = [float(s["bearing"]) for s in srows]
            raw_whales = [
                w for w in whales_by_rec[rec]
                if all(apart(float(w["bearing"]), sb) >= AWAY_DEG for sb in s_bearings)
            ]
            lik_whales = [
                w for w in raw_whales
                if rec_ok and not is_double[(rec, int(w["whale"]))]
            ]

            last = -1e9
            for s in sorted(srows, key=lambda x: float(x["begin"])):
                t = float(s["begin"])
                steady_s = float(s["scatter"]) < STEADY_SCATTER
                spaced = (t - last) > QUIET_S
                is_beg60 = spaced and (WINDOW_S <= t <= secs - WINDOW_S)
                m0 = int(t // 60)
                is_beg_m = spaced and (1 <= m0 <= full_mins - 2)
                last = t
                wk = utc_week(rec)

                if spaced and raw_whales:
                    for tgt in targets:
                        tgt["beg_any_90"] += 1

                if name == "WIL2020-371" and is_beg60:
                    wil2020_raw_pairs += len(raw_whales)

                if name not in NEC and spaced and 1 <= m0 <= mins_kept - 2 and mins_kept >= MIN_FULL_MINUTES:
                    for w in lik_whales:
                        mp = min_present[(rec, int(w["whale"]))]
                        kept_last["all"] += 1
                        kept_last["both"] += int((m0 - 1) in mp and (m0 + 1) in mp)
                        if name not in UNCERTAIN:
                            kept_last["indep"] += 1
                            kept_last_begs.add((name, rec, t))
                            kept_last_wks.add(wk)
                            kept_last["indep_non_vac"] += int(place != VAC_PLACE)

                if name not in NEC and is_beg60:
                    for w in raw_whales:
                        wid = int(w["whale"])
                        exclusions["raw_pairs"] += 1
                        if not (rec_ok and not is_double[(rec, wid)]):
                            if is_double[(rec, wid)]:
                                exclusions["drop_vac_double"] += 1
                            else:
                                exclusions["drop_other_screen"] += 1
                            continue
                        exclusions["after_likely"] += 1
                        if not is_beg_m:
                            exclusions["drop_partial_after_min"] += 1
                            continue
                        exclusions["after_full_mins"] += 1
                        if full_mins < MIN_FULL_MINUTES:
                            exclusions["drop_m4_zero_df"] += 1
                            continue
                        exclusions["kept_minute_h"] += 1
                        case_lengths[full_mins] += 1
                        if name in VAC_16K and is_night:
                            vac_cases_night += 1
                        if name in UNCERTAIN:
                            ae2_cases_total += 1
                            if day in t2038_dates["2023"]:
                                ae2_cases_on_t2038_date += 1
                        else:
                            kept_indep_dates_by_dep[name].add(day)
                        mp = min_present[(rec, wid)]
                        both = (m0 - 1) in mp and (m0 + 1) in mp
                        min_presence["both" if both else "not_both"] += 1
                        if both:
                            pairs = sum((c - 1) in mp and (c + 1) in mp for c in range(1, full_mins - 1))
                            min_presence["both_fit" if pairs >= MIN_COMPLETE_PAIRS else "both_no_fit"] += 1

                n_mba = sum(
                    ((m0 - 1) in min_present[(rec, int(w["whale"]))] and (m0 + 1) in min_present[(rec, int(w["whale"]))])
                    for w in lik_whales
                ) if is_beg_m else 0

                for tgt in targets:
                    add_event(
                        tgt, name, rec, wk, t,
                        len(raw_whales), len(lik_whales),
                        is_beg60, is_beg_m, full_mins,
                        n_mba, steady_s,
                    )

    assert exclusions["kept_minute_h"] == groups["NON_NEC_29"]["likm_cases"]

    indep_by_place = defaultdict(list)
    for rec_info in recorders:
        n = rec_info["recorder"]
        if n not in NEC and n not in UNCERTAIN:
            indep_by_place[rec_info["place"]].append(n)
    internal_overlaps = []
    for place, names in sorted(indep_by_place.items()):
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                ov = sorted(dep_dates[a] & dep_dates[b])
                if ov:
                    case_hits = len(kept_indep_dates_by_dep[a] & set(ov)) + len(kept_indep_dates_by_dep[b] & set(ov))
                    internal_overlaps.append((place, a, b, len(ov), ov[0], ov[-1], case_hits))

    # ------------------------------------------------------------------ output
    print("=== RULES AND CONSTANTS ===")
    print(f"away_deg={AWAY_DEG:.1f}  quiet_s={QUIET_S:.1f}  window_s={WINDOW_S:.1f}  steady_scatter={STEADY_SCATTER:.2f}")
    print(f"fit_min={FIT_MIN:.1f}  noise_max={NOISE_MAX:.1f}  vac_double_interval={VAC_DOUBLE_INTERVAL:.1f}  vac_double_low={VAC_DOUBLE_LOW:.1f}")
    print(f"min_full_minutes={MIN_FULL_MINUTES}  m4_candidate_mins=2  m4_df=0  m8_candidate_mins=6  min_complete_pairs={MIN_COMPLETE_PAIRS}  night_utc=23:00-11:59")
    for dep, ts in sorted(LIFTED.items()):
        print(f"lifted_{dep}={ts}")

    print("\n=== INDEPENDENCE AND OVERLAP ===")
    print(f"deployments_total={len(recorders)}  recordings_total={total_recs}  malformed_dates={bad_stamps}")
    print(f"nec_same_sound: deps={groups['NEC_3']['deps']}  recs={groups['NEC_3']['recs']}  in_wm_only={nec_only_wm}  in_t2038_only={nec_only_sl}")
    ae2_ov = sorted(dep_dates["AE22023-705"] & t2038_dates["2023"])
    wil_ov = sorted(dep_dates["WIL2020-371"] & all_t2038_dates)
    print(f"uncertain_AE22023-705: deps=1  recs={by_place['Gulf of Maine, second site']['recs']}  shared_dates_with_t2038_2023={len(ae2_ov)}  cases_on_shared_dates={ae2_cases_on_t2038_date}/{ae2_cases_total}")
    print(f"independent: deps={groups['INDEP_28']['deps']} (27 ADEON + 1 WIL2020-371)  recs={groups['INDEP_28']['recs']}  WIL2020-371_shared_dates_with_t2038={len(wil_ov)}  WIL2020-371_raw_pairs={wil2020_raw_pairs}")
    single_day_ov = sum(1 for row in internal_overlaps if row[3] == 1)
    print(f"internal_adeon_same_place_overlaps={len(internal_overlaps)} (single_day={single_day_ov}):")
    for place, a, b, n_ov, d0, d1, hits in internal_overlaps:
        unit = "date" if n_ov == 1 else "dates"
        print(f"  {place}: {a} & {b} share {n_ov} {unit} ({d0}..{d1}), kept_cases_on_overlap={hits}")

    print("\n=== T-2038 REFERENCE (FROM experiments/slow-listeners/) ===")
    t_test_cases = sum(t2038_counts[y]["cases"] for y in NEC_TEST)
    t_test_wks = len(set().union(*(t2038_counts[y]["wks"] for y in NEC_TEST)))
    t_test_recs = sum(t2038_counts[y]["recs"] for y in NEC_TEST)
    t_dev_cases = sum(t2038_counts[y]["cases"] for y in NEC_DEV)
    t_dev_wks = len(set().union(*(t2038_counts[y]["wks"] for y in NEC_DEV)))
    t_dev_recs = sum(t2038_counts[y]["recs"] for y in NEC_DEV)
    t_all_cases = sum(t2038_counts[y]["cases"] for y in NEC)
    t_all_wks = len(set().union(*(t2038_counts[y]["wks"] for y in NEC)))
    t_all_recs = sum(t2038_counts[y]["recs"] for y in NEC)
    print(f"t2038_2022_2024_test: recs={t_test_recs}  cases={t_test_cases}  weeks={t_test_wks}")
    print(f"t2038_2023_dev:       recs={t_dev_recs}  cases={t_dev_cases}  weeks={t_dev_wks}")
    print(f"t2038_all_3_seasons:  recs={t_all_recs}  cases={t_all_cases}  weeks={t_all_wks}")

    print("\n=== EXCLUSION TRACE AND MINUTE PRESENCE (29 NON-NEC DEPLOYMENTS) ===")
    print(f"beg_spaced_90s_with_whale_15deg: non_nec={groups['NON_NEC_29']['beg_any_90']}  virginia_canyons={by_place[VAC_PLACE]['beg_any_90']}")
    print(
        f"raw_pairs={exclusions['raw_pairs']}  drop_vac_double={exclusions['drop_vac_double']}  "
        f"drop_other_screen={exclusions['drop_other_screen']}  after_likely={exclusions['after_likely']}  "
        f"drop_partial_after_min={exclusions['drop_partial_after_min']}  after_full_mins={exclusions['after_full_mins']}  "
        f"drop_m4_zero_df={exclusions['drop_m4_zero_df']}  kept_minute_h={exclusions['kept_minute_h']}"
    )
    print("kept_minute_h_by_full_minutes: " + ", ".join(f"M={m}:{c}" for m, c in sorted(case_lengths.items())))
    print(
        f"minute_presence_non_nec_70: both={min_presence['both']}  not_both={min_presence['not_both']}  "
        f"both_with_3_or_more_complete_pairs={min_presence['both_fit']}  both_with_fewer={min_presence['both_no_fit']}"
    )
    print(
        f"short_last_minute_kept_where_tables_hold_it: non_nec={kept_last['all']}  both={kept_last['both']}  "
        f"independent={kept_last['indep']} ({len(kept_last_begs)} beginnings, {len(kept_last_wks)} weeks)  "
        f"independent_non_vac={kept_last['indep_non_vac']}"
    )

    print("\n=== DESIGN COUNTS BY PLACE AND SUMMARY GROUP ===")
    hdr = f"{'Place / Group':40s} {'Deps':>4s} {'Recs':>6s} {'Slow':>5s} {'Raw (b, w)':>15s} {'Min-H (b, w)':>15s} {'Both (w)':>10s} {'Steady (w)':>10s}"
    print(hdr)

    def fmt_row(label, b):
        raw_s = f"{b['raw_cases']} ({len(b['raw_begs'])}, {len(b['raw_wks'])})"
        lik_s = f"{b['likm_cases']} ({len(b['likm_begs'])}, {len(b['likm_wks'])})"
        bth_s = f"{b['m_both_cases']} ({len(b['m_both_wks'])})"
        std_s = f"{b['steady_cases']} ({len(b['steady_wks'])})"
        return f"{label:40s} {b['deps']:4d} {b['recs']:6d} {b['slow']:5d} {raw_s:>15s} {lik_s:>15s} {bth_s:>10s} {std_s:>10s}"

    place_order = sorted(
        by_place,
        key=lambda p: (-by_place[p]["likm_cases"], -by_place[p]["raw_cases"], p),
    )
    for place in place_order:
        label = f"{place} (uncertain)" if place == "Gulf of Maine, second site" else place
        print(fmt_row(label, by_place[place]))
    print("-" * len(hdr))
    print(fmt_row("All 29 non-NEC", groups["NON_NEC_29"]))
    print(fmt_row("28 independent (excl. AE22023)", groups["INDEP_28"]))
    print(fmt_row("25 independent non-VAC", groups["INDEP_NON_VAC_25"]))
    print(fmt_row("13 independent non-VAC 16 kHz", groups["INDEP_NON_VAC_16K_13"]))
    print(fmt_row("3 NEC (spent, ref.)", groups["NEC_3"]))

    print("\n=== CALLER-SIDE SLOW-ROW METADATA (COUNTS ONLY, NO AUDIO CHECKED) ===")
    for cg, label in (("NEC", "NEC 3"), ("VAC_16K", "VAC2018-510 + VAC2019-510")):
        st = caller_meta[cg]
        n = st["rows"]
        print(
            f"{label:26s}: rows={n:4d}  night_23_11UTC={st['night']:3d} ({100*st['night']/n:4.1f}%)  "
            f"steady={st['steady']:3d} ({100*st['steady']/n:4.1f}%)"
        )
    print(f"vac_16k_minute_h_cases_night_23_11UTC={vac_cases_night}/{by_place[VAC_PLACE]['likm_cases']} ({100*vac_cases_night/by_place[VAC_PLACE]['likm_cases']:.1f}%)")

    print("\n=== SINGLE-CLICK PROJECTION (PROJECTION ONLY, NOT A COUNT) ===")
    nec_raw = groups["NEC_3"]["raw_cases"]
    ratio = t_all_cases / nec_raw
    print(f"nec_scale_ratio={t_all_cases}/{nec_raw}={ratio:.2f} ({ratio:.4f})")
    for label, b in (
        ("All 29 non-NEC", groups["NON_NEC_29"]),
        ("28 independent", groups["INDEP_28"]),
        ("Virginia Canyons (3 deps)", groups["VAC_ALL_3"]),
        ("25 independent non-VAC", groups["INDEP_NON_VAC_25"]),
    ):
        proj_all = round(b["raw_cases"] * ratio)
        proj_std = round(b["raw_steady_cases"] * ratio)
        print(
            f"{label:26s}: raw_pairs={b['raw_cases']:2d} -> proj_cases={proj_all:3d}  "
            f"steady_raw_pairs={b['raw_steady_cases']:2d} -> proj_steady_cases={proj_std:3d}"
        )

    print(f"\n=== INPUT TABLE SHA-256 ({len(hashes)} FILES) ===")
    for rel in sorted(hashes):
        print(f"{hashes[rel]}  {rel}")


if __name__ == "__main__":
    main()
