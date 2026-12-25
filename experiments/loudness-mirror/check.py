#!/usr/bin/env python3
"""Independent implementation of the frozen loudness-mirror plan.

This file intentionally imports no repository experiment code.  It reads only the
frozen input workbooks/audio and their SHA-256 manifests.  Run development first,
then later; each invocation prints its split report to stdout.
"""

import argparse
import hashlib
import math
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import scipy.signal
import soundfile as sf
import xlrd

DATA = None
REPO = Path(__file__).resolve().parents[2]
DEVELOPMENT_CLIPS = [
    "sw140a_Coda_2", "sw140a_Coda_3", "sw140a_Coda_15", "sw140a_Coda_16",
    "sw140b_Coda_11", "sw140b_Coda_12", "sw140b_Coda_13",
    "sw140b_Coda_14", "sw140b_Coda_25",
]
LATER_CLIPS = [f"sw143a_Coda_{i}" for i in range(1, 10)]
PRIMARY_CLIPS = DEVELOPMENT_CLIPS + LATER_CLIPS
FLOOR = 1e-12
CLIP_LIMIT = 0.999


@dataclass
class Record:
    clip: str
    excel_row: int
    declared_size: object
    focal: object
    clicks: list
    count: int
    flagged_double: bool = False
    level: object = None
    peak_level: object = None
    overlap: list = field(default_factory=list)

    @property
    def start(self):
        return min(self.clicks)

    @property
    def end(self):
        return max(self.clicks)

    @property
    def role(self):
        if self.focal == 1:
            return "focal"
        if self.focal == 0:
            return "nonfocal"
        return "blank"

    @property
    def locator(self):
        return f"{self.clip}:ExcelRow{self.excel_row}"


def read_manifest(path):
    entries = {}
    for line in path.read_text().splitlines():
        if not line.strip():
            continue
        digest, name = line.split(None, 1)
        entries[name.strip()] = digest
    return entries


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def verify_hashes():
    inputs = read_manifest(REPO / "experiments/inputs.sha256")
    audio = read_manifest(REPO / "experiments/may-audio.sha256")
    sensor = read_manifest(REPO / "experiments/sensor-shape.sha256")
    xls_names = sorted(p.name for p in (DATA / "S04").glob("*.xls"))
    if len(xls_names) != 30:
        raise RuntimeError(f"Expected 30 worksheets, found {len(xls_names)}")
    sensor_checks = 0
    for name in xls_names:
        path = DATA / "S04" / name
        key = f"S04/{name}"
        digest = sha256(path)
        expected = inputs.get(key, sensor.get(name))
        if expected is None or digest != expected:
            raise RuntimeError(f"Worksheet hash failure or missing manifest entry: {name}")
        if name in sensor:
            if digest != sensor[name]:
                raise RuntimeError(f"Sensor-shape worksheet hash failure: {name}")
            sensor_checks += 1
    for name in PRIMARY_CLIPS:
        filename = name + ".flac"
        path = DATA / "S04" / filename
        key = f"S04/{filename}"
        if not path.is_file():
            raise RuntimeError(f"Missing primary audio: {filename}")
        digest = sha256(path)
        if key not in audio or digest != audio[key]:
            raise RuntimeError(f"Primary audio hash failure: {filename}")
        if filename in sensor:
            if digest != sensor[filename]:
                raise RuntimeError(f"Sensor-shape audio hash failure: {filename}")
            sensor_checks += 1
    return {
        "worksheets_verified": len(xls_names),
        "primary_audio_verified": len(PRIMARY_CLIPS),
        "sensor_shape_crosschecks": sensor_checks,
    }


def number(value):
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return float(value) if math.isfinite(float(value)) else None
    text = str(value).strip()
    if not text:
        return None
    try:
        result = float(text)
    except ValueError:
        return None
    return result if math.isfinite(result) else None


def load_workbooks():
    records = {}
    anomalies = []
    for path in sorted((DATA / "S04").glob("*.xls")):
        clip = path.stem
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        header_row = None
        size_col = focal_col = None
        toa_cols = []
        for r in range(min(sheet.nrows, 30)):
            values = sheet.row_values(r)
            labels = [str(v).strip().lower() for v in values]
            if "coda size" in labels and "focal" in labels:
                candidate_toa = [i for i, label in enumerate(labels) if label.startswith("toa")]
                if candidate_toa:
                    header_row = r
                    size_col = labels.index("coda size")
                    focal_col = labels.index("focal")
                    # ToA [sec] is a merged heading over all trailing click columns;
                    # the merged follower cells have blank header labels in xlrd.
                    if any(labels[c] for c in range(candidate_toa[0] + 1, len(labels))):
                        raise RuntimeError(f"Unexpected non-ToA column after merged ToA heading: {clip}")
                    toa_cols = list(range(candidate_toa[0], len(labels)))
                    break
        if header_row is None:
            raise RuntimeError(f"No annotation header in first sheet: {clip}")
        clip_records = []
        for r in range(header_row + 1, sheet.nrows):
            row = sheet.row_values(r)
            raw_size = row[size_col] if size_col < len(row) else ""
            raw_focal = row[focal_col] if focal_col < len(row) else ""
            clicks = []
            for c in toa_cols:
                if c < len(row):
                    value = number(row[c])
                    if value is not None:
                        clicks.append(value)
            size = number(raw_size)
            if not clicks and size is None:
                continue
            if size is not None and (size < 0 or size != int(size)):
                anomalies.append(f"{clip}:ExcelRow{r + 1} nonintegral/negative Coda size={raw_size!r}")
            focal_num = number(raw_focal)
            if focal_num is None:
                focal = None
            elif focal_num in (0.0, 1.0):
                focal = int(focal_num)
            else:
                raise RuntimeError(f"Unexpected Focal value {raw_focal!r}: {clip} row {r + 1}")
            if size is not None and int(size) != len(clicks):
                anomalies.append(
                    f"{clip}:ExcelRow{r + 1} Coda size={int(size)} but reconstructed "
                    f"ToA count={len(clicks)}; reconstructed count used"
                )
            if any(b < a for a, b in zip(clicks, clicks[1:])):
                anomalies.append(f"{clip}:ExcelRow{r + 1} ToA columns are not nondecreasing")
            if not clicks:
                anomalies.append(f"{clip}:ExcelRow{r + 1} has Coda size but no numeric ToA; excluded")
                continue
            clip_records.append(Record(
                clip=clip, excel_row=r + 1, declared_size=raw_size,
                focal=focal, clicks=clicks, count=len(clicks),
            ))
        records[clip] = clip_records
    if len(records) != 30:
        raise RuntimeError(f"Reconstructed {len(records)} worksheets, expected 30")
    return records, anomalies


def date_of(clip):
    if clip.startswith("sw140"):
        return "May20"
    if clip.startswith("sw143"):
        return "May23"
    raise ValueError(clip)


def duplicate_screen(records):
    pairs = []
    flagged = set()
    by_date = {}
    for clip, rows in records.items():
        by_date.setdefault(date_of(clip), []).extend(rows)
    focal_compared = 0
    for date, rows in sorted(by_date.items()):
        focal = [r for r in rows if r.focal == 1 and r.count >= 2]
        focal_compared += len(focal)
        for i, left in enumerate(focal):
            for right in focal[i + 1:]:
                if left.clip == right.clip or left.count != right.count:
                    continue
                left_gaps = np.diff(left.clicks)
                right_gaps = np.diff(right.clicks)
                differences = np.abs(left_gaps - right_gaps)
                if len(differences) and np.all(differences <= 0.002):
                    left.flagged_double = True
                    right.flagged_double = True
                    flagged.add((left.clip, left.excel_row))
                    flagged.add((right.clip, right.excel_row))
                    pairs.append({
                        "date": date, "left": left.locator, "right": right.locator,
                        "clicks": left.count,
                        "max_abs_successive_gap_difference_seconds": float(max(differences)),
                    })
    pairs.sort(key=lambda p: (p["left"], p["right"]))
    return {
        "focal_rows_with_at_least_2_clicks": focal_compared,
        "flagged_rows": len(flagged), "pairs": pairs,
    }


def blank_click_stats():
    return {
        role: {"clicks": 0, "overlap": 0, "short": 0, "clipped": 0, "usable": 0}
        for role in ("focal", "nonfocal", "blank")
    }


def peak_in_window(filtered, center, radius):
    n = len(filtered)
    if center < 0 or center >= n:
        return None
    lo = max(0, center - radius)
    hi = min(n, center + radius + 1)
    if hi <= lo:
        return None
    return lo + int(np.argmax(np.abs(filtered[lo:hi])))


def measure_clip(clip, rows):
    samples, rate = sf.read(str(DATA / "S04" / f"{clip}.flac"), dtype="float64", always_2d=False)
    if samples.ndim != 1:
        raise RuntimeError(f"Expected mono audio: {clip}; shape={samples.shape}")
    if rate != 60000:
        raise RuntimeError(f"Expected 60 kHz audio: {clip}; rate={rate}")
    sos = scipy.signal.butter(4, [2000.0, 20000.0], btype="bandpass", fs=rate, output="sos")
    filtered = scipy.signal.sosfiltfilt(sos, samples)
    radius = int(round(0.003 * rate))
    tail_start = int(round(0.005 * rate))
    tail_end = int(round(0.014 * rate))
    stats = blank_click_stats()
    invalid_level = {"focal": 0, "nonfocal": 0, "blank": 0}
    peak_unavailable = {"focal": 0, "nonfocal": 0, "blank": 0}

    all_clicks = [np.asarray(r.clicks, dtype=float) for r in rows]
    for i, rec in enumerate(rows):
        rec.overlap = []
        for click in rec.clicks:
            overlap = False
            for j, other in enumerate(all_clicks):
                if i != j and len(other) and np.any(np.abs(other - click) <= 0.020):
                    overlap = True
                    break
            rec.overlap.append(overlap)

        usable_levels = []
        for click, overlap in zip(rec.clicks, rec.overlap):
            role_stats = stats[rec.role]
            role_stats["clicks"] += 1
            if overlap:
                role_stats["overlap"] += 1
                continue
            peak = peak_in_window(filtered, int(round(click * rate)), radius)
            if peak is None or peak + tail_start >= len(samples) or peak + tail_end > len(samples):
                role_stats["short"] += 1
                continue
            lo = peak + tail_start
            hi = peak + tail_end
            if hi <= lo:
                role_stats["short"] += 1
                continue
            if np.any(np.abs(samples[lo:hi]) >= CLIP_LIMIT):
                role_stats["clipped"] += 1
                continue
            energy = float(np.mean(np.square(filtered[lo:hi])))
            usable_levels.append(10.0 * math.log10(max(energy, FLOOR)))
            role_stats["usable"] += 1
        if len(usable_levels) >= 2:
            rec.level = float(np.median(usable_levels))
        else:
            invalid_level[rec.role] += 1

        # Frozen sensitivity only: the chronological first pulse, not a substitute
        # for a clipped or overlapped first pulse.  Peak energy is filtered peak^2.
        first = int(np.argmin(rec.clicks))
        if rec.overlap[first]:
            peak_unavailable[rec.role] += 1
        else:
            center = int(round(rec.clicks[first] * rate))
            peak = peak_in_window(filtered, center, radius)
            if peak is None:
                peak_unavailable[rec.role] += 1
            else:
                lo = max(0, center - radius)
                hi = min(len(samples), center + radius + 1)
                if np.any(np.abs(samples[lo:hi]) >= CLIP_LIMIT):
                    peak_unavailable[rec.role] += 1
                else:
                    energy = float(filtered[peak] ** 2)
                    rec.peak_level = 10.0 * math.log10(max(energy, FLOOR))
    return stats, invalid_level, peak_unavailable


def sequence_score(b1, actual, b2, decoys, attribute="level"):
    def improvement(other):
        return abs(getattr(b1, attribute) - getattr(other, attribute)) - abs(
            getattr(b2, attribute) - getattr(other, attribute)
        )
    raw = improvement(actual)
    decoy_values = [improvement(d) for d in decoys]
    decoy_median = float(np.median(decoy_values))
    return raw, decoy_median, raw - decoy_median


def wtl(values):
    return {
        "wins": int(sum(v > 0 for v in values)),
        "ties": int(sum(v == 0 for v in values)),
        "losses": int(sum(v < 0 for v in values)),
    }


def aggregate_sequences(sequences, peak=False):
    if peak:
        sequences = [s for s in sequences if s["peak_delta"] is not None]
        raw_key = "peak_raw"
        delta_key = "peak_delta"
    else:
        raw_key = "raw"
        delta_key = "delta"
    if not sequences:
        return {
            "n": 0, "raw_mean": None, "decoy_median_mean": None,
            "delta_mean": None, "raw_wtl": wtl([]), "delta_wtl": wtl([]),
        }
    raw = [s[raw_key] for s in sequences]
    delta = [s[delta_key] for s in sequences]
    decoy = [s["peak_decoy_median" if peak else "decoy_median"] for s in sequences]
    return {
        "n": len(sequences), "raw_mean": float(np.mean(raw)),
        "decoy_median_mean": float(np.mean(decoy)),
        "delta_mean": float(np.mean(delta)),
        "raw_wtl": wtl(raw), "delta_wtl": wtl(delta),
    }


def build_clip_sequences(clip, rows):
    stats = {
        "annotations": len(rows), "valid_levels": 0, "focal_triples": 0,
        "overlap_failures": 0, "horizon_failures": 0,
        "overlap_or_horizon_failures": 0, "dual_credit_exclusions": 0,
        "insufficient_decoy_abstentions": 0, "scored_sequences": 0,
        "skipped_intervening_annotations": 0,
    }
    valid = sorted(
        [r for r in rows if r.focal in (0, 1) and r.level is not None],
        key=lambda r: (r.start, r.excel_row),
    )
    stats["valid_levels"] = len(valid)
    valid_ids = {(r.clip, r.excel_row) for r in valid}
    sequences = []
    for i in range(len(valid) - 2):
        b1, actual, b2 = valid[i:i + 3]
        if (b1.focal, actual.focal, b2.focal) != (1, 0, 1):
            continue
        stats["focal_triples"] += 1
        overlap_failure = not (b1.end < actual.start and actual.end < b2.start)
        horizon_failure = b2.start - b1.end > 60.0
        stats["overlap_failures"] += int(overlap_failure)
        stats["horizon_failures"] += int(horizon_failure)
        if overlap_failure or horizon_failure:
            stats["overlap_or_horizon_failures"] += 1
            continue
        if b1.flagged_double or b2.flagged_double:
            stats["dual_credit_exclusions"] += 1
            continue
        triple_ids = {(r.clip, r.excel_row) for r in (b1, actual, b2)}
        decoys = [
            r for r in valid
            if r.focal == 0 and (r.clip, r.excel_row) not in triple_ids
            and abs(r.count - actual.count) <= 1
        ]
        if len(decoys) < 3:
            stats["insufficient_decoy_abstentions"] += 1
            continue
        raw, decoy_median, delta = sequence_score(b1, actual, b2, decoys)
        skipped = [
            r for r in rows
            if b1.start < r.start < b2.start
            and (r.clip, r.excel_row) not in valid_ids
        ]
        skipped.sort(key=lambda r: (r.start, r.excel_row))
        stats["skipped_intervening_annotations"] += len(skipped)
        sequence = {
            "clip": clip,
            "locator": f"{clip}:B1Row{b1.excel_row}-ARow{actual.excel_row}-B2Row{b2.excel_row}",
            "rows": [b1.excel_row, actual.excel_row, b2.excel_row],
            "decoy_n": len(decoys), "raw": raw, "decoy_median": decoy_median,
            "delta": delta, "skipped_intervening": len(skipped),
            "skipped_intervening_locators": [r.locator for r in skipped],
            "peak_raw": None, "peak_decoy_median": None, "peak_delta": None,
            "peak_decoy_n": 0,
        }
        if all(r.peak_level is not None for r in (b1, actual, b2)):
            peak_decoys = [r for r in decoys if r.peak_level is not None]
            sequence["peak_decoy_n"] = len(peak_decoys)
            if len(peak_decoys) >= 3:
                praw, pmedian, pdelta = sequence_score(b1, actual, b2, peak_decoys, "peak_level")
                sequence["peak_raw"] = praw
                sequence["peak_decoy_median"] = pmedian
                sequence["peak_delta"] = pdelta
        sequences.append(sequence)
    stats["scored_sequences"] = len(sequences)
    return stats, sequences


def mean_or_none(values):
    return float(np.mean(values)) if values else None


def date_aggregate(clip_results, sequences, peak=False):
    aggregates = [c["peak_aggregate" if peak else "aggregate"] for c in clip_results.values()]
    aggregates = [a for a in aggregates if a["n"]]
    return {
        "n": sum(a["n"] for a in aggregates),
        "clips_with_sequences": len(aggregates),
        "raw_mean": mean_or_none([a["raw_mean"] for a in aggregates]),
        "decoy_median_mean": mean_or_none([a["decoy_median_mean"] for a in aggregates]),
        "delta_mean": mean_or_none([a["delta_mean"] for a in aggregates]),
        "raw_wtl": wtl([s["peak_raw" if peak else "raw"] for s in sequences
                        if not peak or s["peak_delta"] is not None]),
        "delta_wtl": wtl([s["peak_delta" if peak else "delta"] for s in sequences
                          if not peak or s["peak_delta"] is not None]),
    }


def leave_one_out(clip_results, peak=False):
    key = "peak_aggregate" if peak else "aggregate"
    output = []
    for deleted in sorted(clip_results):
        remaining = [c[key] for name, c in clip_results.items() if name != deleted and c[key]["n"]]
        output.append({
            "deleted_clip": deleted,
            "remaining_clips": len(remaining),
            "remaining_sequences": sum(a["n"] for a in remaining),
            "raw_mean": mean_or_none([a["raw_mean"] for a in remaining]),
            "delta_mean": mean_or_none([a["delta_mean"] for a in remaining]),
        })
    return output


def extremes(sequences):
    if not sequences:
        return {"largest_positive": None, "largest_negative": None}
    positives = [s for s in sequences if s["delta"] > 0]
    negatives = [s for s in sequences if s["delta"] < 0]
    def brief(s):
        if s is None:
            return None
        return {"locator": s["locator"], "delta": s["delta"], "raw": s["raw"]}
    return {
        "largest_positive": brief(max(positives, key=lambda s: (s["delta"], s["locator"])) if positives else None),
        "largest_negative": brief(min(negatives, key=lambda s: (s["delta"], s["locator"])) if negatives else None),
    }


def run_split(split):
    if split == "development":
        selected = DEVELOPMENT_CLIPS
        date = "May20"
    else:
        selected = LATER_CLIPS
        date = "May23"
    hashes = verify_hashes()
    records, anomalies = load_workbooks()
    duplicates = duplicate_screen(records)
    clip_results = {}
    all_sequences = []
    for clip in selected:
        click_stats, invalid_level, peak_unavailable = measure_clip(clip, records[clip])
        sequence_stats, sequences = build_clip_sequences(clip, records[clip])
        all_sequences.extend(sequences)
        clip_results[clip] = {
            "click_stats": click_stats, "invalid_level": invalid_level,
            "peak_unavailable": peak_unavailable, "sequence_stats": sequence_stats,
            "aggregate": aggregate_sequences(sequences),
            "peak_aggregate": aggregate_sequences(sequences, peak=True),
        }
    result = {
        "split": split, "date": date, "selected_clips": selected, "hashes": hashes,
        "worksheet_annotations": sum(len(v) for v in records.values()),
        "all_worksheet_rows_by_clip": {k: len(v) for k, v in sorted(records.items())},
        "anomalies": sorted(set(anomalies)), "duplicates": duplicates,
        "clips": clip_results, "sequences": all_sequences,
        "date_aggregate": date_aggregate(clip_results, all_sequences),
        "peak_date_aggregate": date_aggregate(clip_results, all_sequences, peak=True),
        "leave_one_clip_out": leave_one_out(clip_results),
        "extremes": extremes(all_sequences),
    }
    text = render_split(result)
    print(text, end="")


def f(value):
    return "NA" if value is None else f"{value:.9f}"


def counts_wtl(value):
    return f"{value['wins']}/{value['ties']}/{value['losses']}"


def common_notes():
    return [
        "Ambiguity resolutions fixed before scoring (no outcome-dependent changes):",
        "- The merged ToA [sec] heading covers every trailing blank-labelled worksheet column; every numeric cell in that merged span is an annotated click.",
        "- Duplicate comparison uses successive within-row click gaps np.diff(ToA); corresponding gap differences between different worksheets on one date must all be <=2 ms.",
        "- Sample centers/radii/offsets use round(seconds*60000); peak search is inclusive at both ends and energy slices are half-open [5 ms,14 ms).",
        "- The strongest absolute sample is found in the zero-phase-filtered waveform; clipping checks use raw samples in the tail. Primary coda level is the median of click-tail dB values.",
        "- Sequence sorting is by first/minimum ToA. Skipped intervening annotations are invalid-level rows whose start lies strictly between B1 and B2; counts are summed over scored sequences.",
        "- Wins/ties/losses are reported separately for raw I and Delta using >0, ==0 and <0. Date means weight contributing clips equally; overall means weight dates equally.",
        "- First-pulse sensitivity retains the primary scored sequences and decoy row sets, uses filtered first-pulse peak^2, excludes an overlapped/clipped first pulse, and requires the triple plus at least three decoys to have sensitivity levels.",
    ]


def render_hash_line(result):
    h = result["hashes"]
    return (f"HASHES PASS: {h['worksheets_verified']}/30 worksheets; "
            f"{h['primary_audio_verified']}/18 primary FLAC; "
            f"{h['sensor_shape_crosschecks']} sensor-shape cross-checks")


def render_split(result):
    lines = [
        f"LOUDNESS MIRROR INDEPENDENT {result['split'].upper()}",
        f"Date: {result['date']}",
        render_hash_line(result),
        f"All 30 worksheets reconstructed: {result['worksheet_annotations']} annotation rows",
        "",
        "ALL-WORKSHEET ROW COUNTS (duplicate-credit screening):",
    ]
    for clip, n in result["all_worksheet_rows_by_clip"].items():
        lines.append(f"{clip}: annotations={n}")
    d = result["duplicates"]
    lines += [
        "",
        f"DUPLICATE SCREEN: focal rows with >=2 clicks={d['focal_rows_with_at_least_2_clicks']}; "
        f"flagged rows={d['flagged_rows']}; matching worksheet pairs={len(d['pairs'])}",
    ]
    for p in d["pairs"]:
        lines.append(
            f"PAIR {p['left']} <> {p['right']}; clicks={p['clicks']}; "
            f"max_abs_successive_gap_diff={p['max_abs_successive_gap_difference_seconds']:.9f}s"
        )
    lines += ["", "PER-CLIP ACCOUNTING:"]
    for clip in result["selected_clips"]:
        c = result["clips"][clip]
        s = c["sequence_stats"]
        lines.append(
            f"{clip}: annotations={s['annotations']}; valid_levels={s['valid_levels']}; "
            f"focal_triples={s['focal_triples']}; overlap_failures={s['overlap_failures']}; "
            f"horizon_failures={s['horizon_failures']}; combined_overlap_or_horizon={s['overlap_or_horizon_failures']}; "
            f"dual_credit_exclusions={s['dual_credit_exclusions']}; "
            f"insufficient_decoy_abstentions={s['insufficient_decoy_abstentions']}; "
            f"scored={s['scored_sequences']}; skipped_intervening_scored_sum={s['skipped_intervening_annotations']}"
        )
        for role in ("focal", "nonfocal", "blank"):
            q = c["click_stats"][role]
            lines.append(
                f"  {role}: clicks={q['clicks']}; usable_tails={q['usable']}; "
                f"skipped_overlap={q['overlap']}; skipped_short={q['short']}; "
                f"skipped_clipped={q['clipped']}; coda_below_2_usable={c['invalid_level'][role]}; "
                f"first_peak_unavailable={c['peak_unavailable'][role]}"
            )
        for seq in result["sequences"]:
            if seq["clip"] == clip and seq["skipped_intervening"]:
                lines.append(
                    f"  SKIPPED {seq['locator']}: {seq['skipped_intervening']}: "
                    + ",".join(seq["skipped_intervening_locators"])
                )
    lines += [
        "",
        "CLIP AGGREGATES (dB; W/T/L=wins/ties/losses):",
        "clip n raw_I mean_decoy_median_I Delta raw_W/T/L Delta_W/T/L | peak_n peak_raw_I peak_Delta",
    ]
    for clip in result["selected_clips"]:
        c = result["clips"][clip]
        a = c["aggregate"]
        p = c["peak_aggregate"]
        lines.append(
            f"{clip} {a['n']} {f(a['raw_mean'])} {f(a['decoy_median_mean'])} {f(a['delta_mean'])} "
            f"{counts_wtl(a['raw_wtl'])} {counts_wtl(a['delta_wtl'])} | "
            f"{p['n']} {f(p['raw_mean'])} {f(p['delta_mean'])}"
        )
    a = result["date_aggregate"]
    p = result["peak_date_aggregate"]
    lines += [
        "",
        f"DATE AGGREGATE {result['date']}: sequences={a['n']}; contributing_clips={a['clips_with_sequences']}; "
        f"raw_I={f(a['raw_mean'])} dB; mean_decoy_median_I={f(a['decoy_median_mean'])} dB; "
        f"Delta={f(a['delta_mean'])} dB; raw_W/T/L={counts_wtl(a['raw_wtl'])}; "
        f"Delta_W/T/L={counts_wtl(a['delta_wtl'])}",
        f"REVERSE B1/B2 {result['date']}: raw_I={f(None if a['raw_mean'] is None else -a['raw_mean'])} dB; "
        f"Delta={f(None if a['delta_mean'] is None else -a['delta_mean'])} dB",
        f"FIRST-PULSE SENSITIVITY {result['date']}: sequences={p['n']}; contributing_clips={p['clips_with_sequences']}; "
        f"raw_I={f(p['raw_mean'])} dB; Delta={f(p['delta_mean'])} dB",
        "",
        "EVERY LEAVE-ONE-CLIP-OUT RESULT (within this date):",
    ]
    for deletion in result["leave_one_clip_out"]:
        lines.append(
            f"delete {deletion['deleted_clip']}: remaining_clips={deletion['remaining_clips']}; "
            f"remaining_sequences={deletion['remaining_sequences']}; raw_I={f(deletion['raw_mean'])}; "
            f"Delta={f(deletion['delta_mean'])} dB"
        )
    lines.append("EXTREME SEQUENCE LOCATORS BY DELTA (no coda levels):")
    for key in ("largest_positive", "largest_negative"):
        value = result["extremes"][key]
        lines.append(
            f"{key}: none" if value is None else
            f"{key}: {value['locator']}; Delta={f(value['delta'])} dB; raw_I={f(value['raw'])} dB"
        )
    lines += ["", *common_notes(), "", "WORKSHEET ANOMALIES / RECONSTRUCTION CORRECTIONS:"]
    if result["anomalies"]:
        lines.extend("- " + a for a in result["anomalies"])
    else:
        lines.append("- None: declared Coda size and reconstructed numeric ToA counts agreed in every included annotation row.")
    lines += [
        "",
        "This split report is not substituted for the frozen two-date decision.",
        "Individual sequence values are used for aggregation; this report publishes aggregates and extreme locators.",
        "",
    ]
    return "\n".join(lines)


def combined_overall(development, later, deleted_clip=None, peak=False):
    date_means = []
    raw_means = []
    total_n = 0
    per_date = {}
    for result in (development, later):
        key = "peak_aggregate" if peak else "aggregate"
        clips = [
            c[key] for name, c in result["clips"].items()
            if name != deleted_clip and c[key]["n"]
        ]
        delta = mean_or_none([a["delta_mean"] for a in clips])
        raw = mean_or_none([a["raw_mean"] for a in clips])
        n = sum(a["n"] for a in clips)
        per_date[result["split"]] = {"n": n, "clips": len(clips), "raw": raw, "delta": delta}
        if delta is not None:
            date_means.append(delta)
            raw_means.append(raw)
        total_n += n
    return {
        "n": total_n, "raw": mean_or_none(raw_means), "delta": mean_or_none(date_means),
        "per_date": per_date,
    }


def render_summary(development, later):
    overall = combined_overall(development, later)
    dev = development["date_aggregate"]
    lat = later["date_aggregate"]
    count_gates = overall["n"] >= 30 and dev["n"] >= 10 and lat["n"] >= 10
    deletions = []
    for clip in PRIMARY_CLIPS:
        value = combined_overall(development, later, deleted_clip=clip)
        deletions.append({"clip": clip, **value})
    positive_deletions = all(d["delta"] is not None and d["delta"] > 0 for d in deletions)
    support = (
        count_gates and dev["raw_mean"] > 0 and lat["raw_mean"] > 0
        and overall["delta"] >= 1.0 and dev["delta_mean"] > 0
        and lat["delta_mean"] > 0 and positive_deletions
    )
    if not count_gates:
        verdict = "inconclusive/underpowered"
        reason = "The frozen overall or per-date sequence-count gate failed."
    elif overall["raw"] <= 0 and overall["delta"] <= 0:
        verdict = "failed level-matching prediction"
        reason = "There were enough sequences, and overall raw I and Delta were both <=0."
    elif support:
        verdict = "exploratory support"
        reason = "Every frozen count, sign, magnitude and leave-one-clip-out criterion passed."
    else:
        verdict = "inconclusive"
        reason = "There were enough sequences, but not all exploratory-support criteria passed and the joint failure criterion did not apply."
    dominant_n = max(c["aggregate"]["n"] for c in {**development["clips"], **later["clips"]}.values())
    dominant_clips = sorted(
        name for name, c in {**development["clips"], **later["clips"]}.items()
        if c["aggregate"]["n"] == dominant_n
    )
    # All deletion results are reported; this deterministic choice only labels the diagnostic.
    dominant = dominant_clips[0]
    dominant_removed = next(d for d in deletions if d["clip"] == dominant)
    peak = combined_overall(development, later, peak=True)

    lines = [
        "LOUDNESS MIRROR INDEPENDENT TWO-DATE SUMMARY",
        "Execution order: development first, later second, summary from saved results (no additional audio scoring).",
        f"Development {render_hash_line(development)}",
        f"Later {render_hash_line(later)}",
        "",
        "DATE AND OVERALL AGGREGATES (dB):",
        f"May20 development: sequences={dev['n']}; clips={dev['clips_with_sequences']}; raw_I={f(dev['raw_mean'])}; "
        f"mean_decoy_median_I={f(dev['decoy_median_mean'])}; Delta={f(dev['delta_mean'])}; "
        f"raw_W/T/L={counts_wtl(dev['raw_wtl'])}; Delta_W/T/L={counts_wtl(dev['delta_wtl'])}",
        f"May23 later: sequences={lat['n']}; clips={lat['clips_with_sequences']}; raw_I={f(lat['raw_mean'])}; "
        f"mean_decoy_median_I={f(lat['decoy_median_mean'])}; Delta={f(lat['delta_mean'])}; "
        f"raw_W/T/L={counts_wtl(lat['raw_wtl'])}; Delta_W/T/L={counts_wtl(lat['delta_wtl'])}",
        f"Overall, equal date weights: sequences={overall['n']}; raw_I={f(overall['raw'])}; Delta={f(overall['delta'])}",
        "",
        "ALL CLIP AGGREGATES (dB):",
        "date clip n raw_I mean_decoy_median_I Delta raw_W/T/L Delta_W/T/L",
    ]
    for result in (development, later):
        for clip in result["selected_clips"]:
            a = result["clips"][clip]["aggregate"]
            lines.append(
                f"{result['date']} {clip} {a['n']} {f(a['raw_mean'])} {f(a['decoy_median_mean'])} "
                f"{f(a['delta_mean'])} {counts_wtl(a['raw_wtl'])} {counts_wtl(a['delta_wtl'])}"
            )
    lines += ["", "EVERY TWO-DATE LEAVE-ONE-CLIP-OUT RESULT (remaining clip means within date, then equal dates):"]
    for d in deletions:
        lines.append(
            f"delete {d['clip']}: sequences={d['n']}; raw_I={f(d['raw'])}; Delta={f(d['delta'])} dB; "
            f"May20={f(d['per_date']['development']['delta'])}; May23={f(d['per_date']['later']['delta'])}"
        )
    lines += [
        "",
        f"DOMINANT CLIP DIAGNOSTIC: max_sequences={dominant_n}; tied_clips={','.join(dominant_clips)}; "
        f"reported_deletion={dominant}; remaining_raw_I={f(dominant_removed['raw'])} dB; "
        f"remaining_Delta={f(dominant_removed['delta'])} dB",
        f"REVERSE B1/B2: development_raw_I={f(None if dev['raw_mean'] is None else -dev['raw_mean'])}; "
        f"development_Delta={f(None if dev['delta_mean'] is None else -dev['delta_mean'])}; "
        f"later_raw_I={f(None if lat['raw_mean'] is None else -lat['raw_mean'])}; "
        f"later_Delta={f(None if lat['delta_mean'] is None else -lat['delta_mean'])}; "
        f"overall_raw_I={f(None if overall['raw'] is None else -overall['raw'])}; "
        f"overall_Delta={f(None if overall['delta'] is None else -overall['delta'])}",
        f"FIRST-PULSE PEAK SENSITIVITY: development_n={development['peak_date_aggregate']['n']}; "
        f"development_raw_I={f(development['peak_date_aggregate']['raw_mean'])}; "
        f"development_Delta={f(development['peak_date_aggregate']['delta_mean'])}; "
        f"later_n={later['peak_date_aggregate']['n']}; later_raw_I={f(later['peak_date_aggregate']['raw_mean'])}; "
        f"later_Delta={f(later['peak_date_aggregate']['delta_mean'])}; "
        f"overall_raw_I={f(peak['raw'])}; overall_Delta={f(peak['delta'])}",
        "",
        "EXTREME SEQUENCE LOCATORS BY DELTA:",
    ]
    for result in (development, later):
        for key in ("largest_positive", "largest_negative"):
            value = result["extremes"][key]
            lines.append(
                f"{result['split']} {key}: none" if value is None else
                f"{result['split']} {key}: {value['locator']}; Delta={f(value['delta'])} dB; raw_I={f(value['raw'])} dB"
            )
    lines += [
        "",
        "FROZEN DECISION GATES:",
        f"- Overall sequences >=30: {overall['n']} -> {overall['n'] >= 30}",
        f"- Development sequences >=10: {dev['n']} -> {dev['n'] >= 10}",
        f"- Later sequences >=10: {lat['n']} -> {lat['n'] >= 10}",
        f"- Raw I >0 on both dates: {f(dev['raw_mean'])}, {f(lat['raw_mean'])} -> {dev['raw_mean'] > 0 and lat['raw_mean'] > 0}",
        f"- Overall Delta >=1 dB: {f(overall['delta'])} -> {overall['delta'] >= 1.0}",
        f"- Delta >0 on both dates: {f(dev['delta_mean'])}, {f(lat['delta_mean'])} -> {dev['delta_mean'] > 0 and lat['delta_mean'] > 0}",
        f"- Delta >0 after every clip deletion: {positive_deletions}",
        f"VERDICT: {verdict}. {reason}",
        "",
    ]
    lines += ["", "POWER: withdrawn; adding 1 dB to Delta did not simulate moving B2 toward A.",
              *common_notes(), "", "WORKSHEET ANOMALIES / RECONSTRUCTION CORRECTIONS (all 30 worksheets):"]
    if development["anomalies"]:
        lines.extend("- " + a for a in development["anomalies"])
    else:
        lines.append("- None: declared Coda size and reconstructed numeric ToA counts agreed in every included annotation row.")
    lines += [
        "",
        "Duplicate-screen pair counts: development run=" + str(len(development["duplicates"]["pairs"]))
        + "; later run=" + str(len(later["duplicates"]["pairs"])) + " (the all-30-worksheet screen is repeated as an input check).",
        "No raw waveform values or coda levels are published in the text outputs.",
        "",
    ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("data", type=Path, help="Data root containing S04")
    parser.add_argument("--split", required=True, choices=("development", "later"))
    args = parser.parse_args()
    global DATA
    DATA = args.data
    run_split(args.split)


if __name__ == "__main__":
    main()
