#!/usr/bin/env python3
"""B1-A-B2 received-level mirror from frozen plan.md.

DATA/S04 holds the 30 public worksheets and 18 primary mono FLAC clips.
Requires numpy, scipy, soundfile and xlrd; no source audio is written out.
"""
import argparse
import hashlib
import itertools
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import scipy.signal
import soundfile as sf
import xlrd

EFFECT = 1.0
PRIMARY = (
    "sw140a_Coda_2", "sw140a_Coda_3", "sw140a_Coda_15", "sw140a_Coda_16",
    "sw140b_Coda_11", "sw140b_Coda_12", "sw140b_Coda_13", "sw140b_Coda_14",
    "sw140b_Coda_25", *(f"sw143a_Coda_{j}" for j in range(1, 10)),
)
MANIFESTS = ("inputs.sha256", "sensor-shape.sha256", "may-audio.sha256")


def expected_hashes():
    root = Path(__file__).resolve().parents[1]
    out = {}
    for name in MANIFESTS:
        for line in (root / name).read_text().splitlines():
            if line.strip():
                digest, path = line.split(maxsplit=1)
                path = path.strip()
                out[path if path.startswith("S04/") else "S04/" + path] = digest
    return out


def verify_inputs(root):
    expected = expected_hashes()
    required = [f"S04/{stem}.flac" for stem in PRIMARY]
    required += [f"S04/{p.stem}.xls" for p in (root / "S04").glob("*.xls")]
    if len(required) != 48:
        raise ValueError(f"Expected 30 worksheets and 18 FLACs, got {len(required) - 18} worksheets")
    for rel in required:
        path = root / rel
        got = hashlib.sha256(path.read_bytes()).hexdigest()
        if got != expected.get(rel):
            raise ValueError(f"Input hash mismatch: {rel}: {got}")


def read_sheet(path):
    sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
    rows = []
    for index in range(1, sheet.nrows):
        try:
            n = int(sheet.cell_value(index, 0))
        except (ValueError, TypeError):
            continue
        raw_focal = sheet.cell_value(index, 1)
        focal = 1 if raw_focal == 1 else 0 if raw_focal == 0 else None
        values = sheet.row_values(index, 4, 4 + n)
        try:
            times = [float(v) for v in values]
            valid_times = len(times) == n and all(math.isfinite(v) for v in times)
        except (ValueError, TypeError):
            valid_times = False
            times = []
        rows.append(dict(clip=path.stem, tag=path.stem[:6], row=index + 1,
                         date="2018-05-23" if path.stem.startswith("sw143") else "2018-05-20",
                         n=n, focal=focal, times=times, valid_times=valid_times,
                         start=times[0] if valid_times else None,
                         end=times[-1] if valid_times else None))
    return rows


def load_annotations(root):
    rows = []
    for path in sorted((root / "S04").glob("*.xls")):
        rows.extend(read_sheet(path))
    return rows


def dual_credits(rows):
    flagged = set()
    pairs = 0
    by_date = defaultdict(list)
    for row in rows:
        if row["focal"] == 1 and row["n"] >= 2 and row["valid_times"]:
            by_date[row["date"]].append(row)
    for group in by_date.values():
        for a, b in itertools.combinations(group, 2):
            if a["tag"] == b["tag"] or a["n"] != b["n"]:
                continue
            pairs += 1
            ga = np.diff(a["times"])
            gb = np.diff(b["times"])
            if np.all(np.abs(ga - gb) <= 0.002):
                flagged.update(((a["clip"], a["row"]), (b["clip"], b["row"])))
    return flagged, pairs


def measure_clip(root, stem, rows):
    raw, fs = sf.read(root / "S04" / f"{stem}.flac", always_2d=True)
    raw = np.asarray(raw, dtype=float)
    filtered = scipy.signal.sosfiltfilt(
        scipy.signal.butter(4, (2000, 20000), "bandpass", fs=fs, output="sos"), raw, axis=0)
    all_times = [np.asarray(r["times"], dtype=float) for r in rows if r["valid_times"]]
    stats = Counter()
    for row in rows:
        row["level"] = None
        row["peak"] = None
        if not row["valid_times"]:
            stats["invalid_times"] += 1
            continue
        others = np.concatenate([t for r in rows if r is not row and r["valid_times"] for t in [r["times"]]] or [np.zeros(0)])
        tails, peaks = [], []
        for t in row["times"]:
            if len(others) and np.min(np.abs(others - t)) < 0.020:
                stats["overlap_click"] += 1
                continue
            i = int(t * fs)
            a, b = max(i - int(0.003 * fs), 0), min(i + int(0.003 * fs), len(raw))
            if b - a < 0.004 * fs:
                stats["short_click_window"] += 1
                continue
            top = a + int(np.argmax(np.abs(filtered[a:b]).max(axis=1)))
            s, e = top + int(0.005 * fs), min(top + int(0.014 * fs), len(raw))
            if e - s <= 0.005 * fs:
                stats["short_tail"] += 1
                continue
            if np.max(np.abs(raw[s:e])) >= 0.999:
                stats["clipped_tail"] += 1
            else:
                tails.append(10 * np.log10(np.mean(filtered[s:e] ** 2) + 1e-12))
            ps, pe = max(top - int(0.001 * fs), 0), min(top + int(0.004 * fs), len(raw))
            if pe - ps >= 0.004 * fs and np.max(np.abs(raw[ps:pe])) < 0.999:
                peaks.append(10 * np.log10(np.mean(filtered[ps:pe] ** 2) + 1e-12))
            else:
                stats["clipped_or_short_peak"] += 1
        if len(tails) >= 2:
            row["level"] = float(np.median(tails))
        else:
            stats["coda_without_two_tails"] += 1
        if len(peaks) >= 2:
            row["peak"] = float(np.median(peaks))
        stats["usable_tail_clicks"] += len(tails)
        stats["usable_peak_clicks"] += len(peaks)
    return stats


def mirror(b1, a, b2, key="level"):
    return abs(b1[key] - a[key]) - abs(b2[key] - a[key])


def build_sequences(rows, split, key="level", all_rows=None):
    flagged, comparisons = dual_credits(rows if all_rows is None else all_rows)
    dates = {"2018-05-20"} if split == "development" else {"2018-05-23"}
    clips = [stem for stem in PRIMARY if (stem.startswith("sw143") == (split == "later"))]
    sequences = []
    funnels = {}
    for stem in clips:
        clip_rows = [r for r in rows if r["clip"] == stem]
        valid = sorted([r for r in clip_rows if r["focal"] is not None and r[key] is not None],
                       key=lambda r: (r["start"], r["row"]))
        funnel = Counter(annotations=len(clip_rows), valid_levels=len(valid))
        for b1, a, b2 in zip(valid, valid[1:], valid[2:]):
            if (b1["focal"], a["focal"], b2["focal"]) != (1, 0, 1):
                continue
            funnel["focal_triples"] += 1
            skipped = sum(r not in (b1, a, b2) and b1["start"] < r["start"] < b2["start"]
                          for r in clip_rows if r["start"] is not None)
            funnel["skipped_intervening"] += skipped
            if not (b1["end"] < a["start"] and a["end"] < b2["start"]):
                funnel["overlap_or_tied_boundary"] += 1
                continue
            if b2["start"] - b1["end"] > 60:
                funnel["over_60_seconds"] += 1
                continue
            if (b1["clip"], b1["row"]) in flagged or (b2["clip"], b2["row"]) in flagged:
                funnel["dual_credit"] += 1
                continue
            decoys = [r for r in valid if r["focal"] == 0 and r not in (b1, a, b2)
                      and abs(r["n"] - a["n"]) <= 1]
            if len(decoys) < 3:
                funnel["insufficient_decoys"] += 1
                continue
            actual = mirror(b1, a, b2, key)
            decoy_values = [mirror(b1, d, b2, key) for d in decoys]
            med = float(np.median(decoy_values))
            sequences.append(dict(clip=stem, tag=b1["tag"], date=b1["date"],
                                  rows=[b1["row"], a["row"], b2["row"]], actual=actual,
                                  decoy_median=med, delta=actual - med,
                                  decoy_count=len(decoys), skipped_intervening=skipped))
            funnel["scored"] += 1
        funnels[stem] = dict(funnel)
    return sequences, funnels, dict(flagged_rows=len(flagged), cross_tag_comparisons=comparisons)


def aggregate(sequences):
    by_clip = defaultdict(list)
    for seq in sequences:
        by_clip[seq["clip"]].append(seq)
    clips = sorted(by_clip)
    actual = {c: float(np.mean([s["actual"] for s in by_clip[c]])) for c in clips}
    delta = {c: float(np.mean([s["delta"] for s in by_clip[c]])) for c in clips}
    dates = sorted({s["date"] for s in sequences})
    raw = float(np.mean(list(actual.values()))) if clips else None
    effect = float(np.mean(list(delta.values()))) if clips else None
    deletions = {}
    for omitted in clips:
        kept = [v for c, v in delta.items() if c != omitted]
        deletions[omitted] = float(np.mean(kept)) if kept else None
    return dict(clips=clips, clip_counts={c: len(by_clip[c]) for c in clips}, dates=dates,
                clip_raw=actual, clip_delta=delta, raw=raw, delta=effect, deletions=deletions)


def summarize(sequences, funnels, screen, split, key="level"):
    result = aggregate(sequences)
    outcomes = Counter()
    for seq in sequences:
        for name in ("actual", "delta"):
            outcomes[f"{name}_positive"] += seq[name] > 1e-12
            outcomes[f"{name}_negative"] += seq[name] < -1e-12
            outcomes[f"{name}_zero"] += abs(seq[name]) <= 1e-12
    result.update(split=split, measurement=key, sequences=len(sequences), funnels=funnels,
                  dual_credit_screen=screen, outcomes=dict(outcomes), effect_threshold=EFFECT)
    result["largest_positive"] = [dict(clip=s["clip"], rows=s["rows"], delta=s["delta"])
                                  for s in sorted(sequences, key=lambda s: s["delta"], reverse=True)[:5]]
    result["largest_negative"] = [dict(clip=s["clip"], rows=s["rows"], delta=s["delta"])
                                  for s in sorted(sequences, key=lambda s: s["delta"])[:5]]
    return result


def evaluate(development, later):
    enough = development["sequences"] >= 10 and later["sequences"] >= 10 \
        and development["sequences"] + later["sequences"] >= 30
    raw = float(np.mean([development["raw"], later["raw"]])) if enough else None
    delta = float(np.mean([development["delta"], later["delta"]])) if enough else None
    deletions = {}
    if enough:
        clips = development["clips"] + later["clips"]
        for omitted in clips:
            date_means = []
            for part in (development, later):
                kept = [v for c, v in part["clip_delta"].items() if c != omitted]
                if kept:
                    date_means.append(float(np.mean(kept)))
            deletions[omitted] = float(np.mean(date_means))
    support = (enough and development["raw"] > 0 and later["raw"] > 0 and delta >= EFFECT
               and development["delta"] > 0 and later["delta"] > 0
               and all(v > 0 for v in deletions.values()))
    if support:
        verdict = "SUPPORTED_EXPLORATORY"
    elif not enough:
        verdict = "INCONCLUSIVE_UNDERPOWERED"
    elif raw <= 0 and delta <= 0:
        verdict = "FAILED_PREDICTION"
    else:
        verdict = "INCONCLUSIVE"
    return dict(enough=enough, raw=raw, delta=delta, deletions=deletions, verdict=verdict)


def run(root, split):
    verify_inputs(root)
    all_annotations = load_annotations(root)
    annotations = [r for r in all_annotations if r["clip"] in PRIMARY]
    stats = {}
    for stem in PRIMARY:
        rows = [r for r in annotations if r["clip"] == stem]
        stats[stem] = dict(measure_clip(root, stem, rows))
    if split in ("development", "later"):
        sequences, funnels, screen = build_sequences(annotations, split, all_rows=all_annotations)
        result = summarize(sequences, funnels, screen, split)
        result["measurement_funnels"] = stats
        reverse = [dict(s, actual=-s["actual"], delta=-s["actual"] + s["decoy_median"]) for s in sequences]
        result["reverse_control"] = aggregate(reverse)
        peak_sequences, peak_funnels, peak_screen = build_sequences(annotations, split, key="peak", all_rows=all_annotations)
        result["peak_sensitivity"] = summarize(peak_sequences, peak_funnels, peak_screen, split, key="peak")
        return result
    development = run(root, "development")
    later = run(root, "later")
    overall = evaluate(development, later)
    return dict(development=development, later=later, overall=overall)


def test():
    b1 = dict(level=-40.0)
    a = dict(level=-50.0)
    b2 = dict(level=-48.0)
    assert mirror(b1, a, b2) == 8.0
    assert mirror(b1, a, dict(level=-40.0)) == 0.0
    moved = dict(level=-41.0)
    decoys = [dict(level=-52.0), dict(level=-54.0), dict(level=-60.0)]
    cancelled = mirror(b1, a, moved) - float(np.median([mirror(b1, d, moved) for d in decoys]))
    assert cancelled == 0.0
    assert mirror(b1, a, moved) - 0.0 == 1.0
    x = [dict(clip="a", date="d", actual=1.0, delta=2.0), dict(clip="a", date="d", actual=3.0, delta=4.0)]
    assert aggregate(x)["raw"] == 2.0 and aggregate(x)["delta"] == 3.0
    print(json.dumps(dict(tests="passed", effect_threshold=EFFECT)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path, nargs="?")
    parser.add_argument("--split", choices=("development", "later", "all"), default="development")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    if args.test:
        test()
        return
    if not args.data:
        parser.error("supply DATA or --test")
    print(json.dumps(run(args.data, args.split), indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
