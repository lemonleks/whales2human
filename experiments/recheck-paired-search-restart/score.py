"""Frozen pressure forecast from paired Norwegian tag records."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime, timezone
import gzip
from hashlib import sha256
import json
from math import inf, isfinite
from pathlib import Path
from statistics import mean
import subprocess

import numpy as np


BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
MINUTE = 60_000
BLOCK = 30 * MINUTE
GROUPS = {
    "241": ("sw19_241a", "sw19_241b"),
    "182": ("sw17_182a", "sw17_182b"),
    "186": ("sw17_186a", "sw17_186b"),
    "259": ("sw19_259a", "sw19_259b"),
}
AUDIT = "experiments/dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz"
HEADINGS = "experiments/tagged-course/norway/headings.csv.gz"
DECODER = "experiments/buzz_rdx.py"
PINS = {
    AUDIT: "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d",
    HEADINGS: "40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b",
    DECODER: "eeef8d547b107c13b0052360e4b9e401fdaa4722a81a290ef91368ad9184664b",
}
MODELS = ("H", "C", "persistence", "F", "U", "mirror")


@dataclass(frozen=True)
class Depth:
    start: int
    available: int
    metres: float
    locator: int
    exposure_known: bool


@dataclass(frozen=True)
class Span:
    start: int
    end: int
    first_row: int
    last_row: int


def pinned(path):
    local = Path(path)
    raw = local.read_bytes() if local.is_file() else subprocess.check_output(
        ["git", "show", BASE + ":" + path]
    )
    if sha256(raw).hexdigest() != PINS[path]:
        raise ValueError(f"Wrong input bytes: {path}")
    return raw


def csv_rows(path):
    return csv.DictReader(gzip.decompress(pinned(path)).decode("utf-8").splitlines())


def number(value):
    return float(value) if value not in ("", "NA", "NaN") else float("nan")


def ms(number):
    return round(float(number) * 1000)


def load_sources(path):
    tags = {tag for pair in GROUPS.values() for tag in pair}
    marks = defaultdict(list)
    origins = defaultdict(list)
    depths = defaultdict(list)
    censors = defaultdict(list)
    for row_number, row in enumerate(csv_rows(AUDIT), 2):
        tag = row["ind"]
        if tag not in tags or row["label"] != "RC":
            continue
        event, duration, elapsed = map(number, (row["GMTtime"], row["duration"], row["sfromtot"]))
        if not all(map(isfinite, (event, duration, elapsed))) or duration < 0:
            raise ValueError(f"Invalid RC mark: {tag}, row {row_number}")
        origins[tag].append(ms(event) - ms(elapsed))
        marks[tag].append(Span(ms(event), ms(event + duration), row_number, row_number))
    for tag in tags:
        if not origins[tag] or max(origins[tag]) - min(origins[tag]) > 100:
            raise ValueError(f"RC origin mismatch: {tag}")
        marks[tag].sort(key=lambda span: (span.start, span.end, span.first_row))

    heading_tags = set()
    for row_number, row in enumerate(csv_rows(HEADINGS), 2):
        tag = row["tag"]
        if tag not in tags:
            continue
        heading_tags.add(tag)
        start = ms(datetime.fromisoformat(row["start_utc"]).replace(tzinfo=timezone.utc).timestamp())
        if row["sonar"] not in ("yes", "no") or not row["session"]:
            raise ValueError(f"Unknown session row: {tag}, {row_number}")
        if row["sonar"] == "yes" or row["session"] != "Baseline":
            censors[tag].append(start)
        if tag not in GROUPS["241"]:
            depths[tag].append(Depth(start, start + MINUTE, number(row["least_depth_m"]), row_number, True))
    if heading_tags != tags - {"sw19_241b"}:
        raise ValueError("Unexpected tag coverage in the minute extract")

    # The repository parser reads only the pinned RDX3 workspace, without evaluating R.
    namespace = {"__name__": __name__}
    exec(compile(pinned(DECODER), DECODER, "exec"), namespace)
    decoder = namespace["XDR"](path)
    root = decoder.pairs(decoder.parse())
    if decoder.i != len(decoder.data) or set(root) != {"mtab", "fitBool_baseline", "fitBool_exposures"}:
        raise ValueError("Unexpected S160W archive structure")
    frame = root["mtab"]
    cols = {name.val: value for name, value in zip(frame.attr["names"].val, frame.val)}
    if [a.val for a in cols["datetime"].attr["tzone"].val] != ["GMT"]:
        raise ValueError("Expected S160W GMT times")
    levels = [level.val for level in cols["ind"].attr["levels"].val]
    exposure = ("SEL_max_incr", "NS", "TS", "UPAS_2h")
    for index, level in enumerate(cols["ind"].val):
        tag = levels[int(level) - 1]
        if tag not in GROUPS["241"]:
            continue
        t = ms(cols["datetime"].val[index])
        fields = [float(cols[name].val[index]) for name in exposure]
        if any(isfinite(value) and value > 0 for value in fields):
            censors[tag].append(t)
        depths[tag].append(Depth(
            t, t, float(cols["depth_first"].val[index]),
            int(frame.attr["row.names"].val[index]), all(map(isfinite, fields)),
        ))
    for tag in tags:
        rows = depths[tag]
        rows.sort(key=lambda row: row.available)
        if not rows or len({row.available for row in rows}) != len(rows):
            raise ValueError(f"Missing or duplicate depth stamps: {tag}")
    return marks, depths, censors


def merged(marks):
    spans = []
    for span in marks:
        if not spans or span.start > spans[-1].end:
            spans.append(span)
        elif span.end > spans[-1].end:
            prior = spans[-1]
            spans[-1] = Span(prior.start, span.end, prior.first_row, span.last_row)
    return spans


def risk(spans, starts, q):
    index = bisect_left(starts, q)
    if index == 0 or not q - MINUTE <= spans[index - 1].end <= q:
        return "no_recent_pause", None, None
    prior = spans[index - 1]
    if index == len(spans) or spans[index].start >= q + MINUTE:
        return "continued", prior, None
    onset = spans[index]
    if not 20_000 <= onset.start - prior.end <= 120_000:
        return "short_gap", prior, onset
    return "restart", prior, onset


def own_context(spans, starts, q):
    index = bisect_right(starts, q)
    if not index:
        return 0, 120.0
    span = spans[index - 1]
    return int(span.start <= q < span.end), min(120_000, q - span.start) / 1000


def history(rows, index, lower):
    count = 0
    for k in range(index, max(index - 10, -1), -1):
        row = rows[k]
        if (row.start < lower or not row.exposure_known or not isfinite(row.metres)
                or row.metres < 100 or (k < index and abs(rows[k + 1].available - row.available - MINUTE) > 1)):
            break
        count += 1
    if count < 3:
        return None
    last, older, oldest = (rows[index - i].metres for i in range(3))
    return [last, last - older, older - oldest, count]


def covered(rows, times, start, stop):
    left = bisect_right(times, start) - 1
    right = bisect_right(times, stop) - 1
    if left < 0 or start - times[left] >= MINUTE or stop - times[right] >= MINUTE:
        return False
    return all(rows[k].exposure_known and abs(times[k + 1] - times[k] - MINUTE) <= 1
               for k in range(left, right)) and rows[right].exposure_known


def collect(source, shift=0, verify_prefix=False):
    raw_marks, raw_depths, raw_censors = source
    issued = []
    counts = {}
    for group, pair in GROUPS.items():
        moves = (0, shift)
        depths = {}
        spans = {}
        censor = inf
        for tag, change in zip(pair, moves):
            depths[tag] = [Depth(r.start + change, r.available + change, r.metres, r.locator,
                                 r.exposure_known) for r in raw_depths[tag]]
            spans[tag] = merged([Span(s.start + change, s.end + change, s.first_row, s.last_row)
                                 for s in raw_marks[tag]])
            censor = min(censor, min((t + change for t in raw_censors[tag]), default=inf))
        earliest = max(depths[tag][0].start for tag in pair) + 3 * MINUTE
        last = min(depths[tag][-1].available for tag in pair)
        limit = min(last, censor - 20_000)
        for a, b in (pair, pair[::-1]):
            a_rows, b_rows = depths[a], depths[b]
            a_depth_times = [row.available for row in a_rows]
            b_depth_times = [row.available for row in b_rows]
            a_starts = [span.start for span in spans[a]]
            b_starts = [span.start for span in spans[b]]
            flow = Counter()
            counts[b] = flow
            for bi, row in enumerate(b_rows):
                t = row.available
                q = t - 80_000
                flow["B_boundaries"] += 1
                if t < earliest or t > limit:
                    flow["before_common_or_after_censor"] += 1
                    continue
                ai = bisect_right(a_depth_times, q) - 1
                if ai < 0 or q - a_rows[ai].available >= MINUTE:
                    flow["no_A_anchor"] += 1
                    continue
                a_hist = history(a_rows, ai, earliest)
                b_hist = history(b_rows, bi, earliest)
                if a_hist is None or b_hist is None:
                    flow["depth_history"] += 1
                    continue
                sound, previous, restart = risk(spans[a], a_starts, q)
                flow[sound] += 1
                if sound not in ("restart", "continued"):
                    continue
                starts_at = min(a_rows[ai - 2].available, b_rows[bi - 2].available)
                if not (covered(a_rows, a_depth_times, starts_at, t)
                        and covered(b_rows, b_depth_times, starts_at, t)):
                    flow["history_clock_gap"] += 1
                    continue
                h = b_hist + list(own_context(spans[b], b_starts, q))
                c = h + a_hist + [(q - previous.end) / 1000, a_hist[0] - b_hist[0]]

                if verify_prefix:
                    short_a = merged([Span(s.start, min(s.end, t), s.first_row, s.last_row)
                                      for s in raw_marks[a] if s.start <= t])
                    short_b = merged([Span(s.start, min(s.end, t), s.first_row, s.last_row)
                                      for s in raw_marks[b] if s.start <= t])
                    prefix_kind, before, beginning = risk(short_a, [s.start for s in short_a], q)
                    assert prefix_kind == sound and before == previous
                    assert (beginning.start if beginning else None) == (restart.start if restart else None)
                    assert own_context(short_b, [s.start for s in short_b], q) == tuple(h[4:])
                    assert history(a_rows[:bisect_right(a_depth_times, t)], ai, earliest) == a_hist
                    assert history(b_rows[:bi + 1], bi, earliest) == b_hist

                future = None
                if t + 160_000 < limit:
                    later = risk(spans[a], a_starts, t + 100_000)[0]
                    if later in ("restart", "continued"):
                        future = later
                measured = bi + 1 < len(b_rows) and t + MINUTE <= limit
                if measured:
                    target = b_rows[bi + 1]
                    measured = (abs(target.available - t - MINUTE) <= 1 and isfinite(target.metres)
                                and covered(a_rows, a_depth_times, t, target.available)
                                and covered(b_rows, b_depth_times, t, target.available))
                if not measured:
                    flow["unavailable_" + sound] += 1
                else:
                    flow["measured_" + sound] += 1
                issued.append({
                    "group": group, "a": a, "b": b, "issue_ms": t,
                    "issue_row": row.locator, "a_depth_row": a_rows[ai].locator,
                    "b_outcome_row": target.locator if measured else None,
                    "a_previous_end_ms": previous.end, "a_previous_end_row": previous.last_row,
                    "a_restart_ms": restart.start if restart else None,
                    "a_restart_row": restart.first_row if restart else None,
                    "sound": sound, "later": future, "h": h, "c": c,
                    "step": target.metres - row.metres if measured else None,
                    "y": int(target.metres > row.metres) if measured else None,
                })
    return issued, counts


def fit(train, key):
    if not train:
        return None
    features = np.asarray([r[key] for r in train], dtype=float)
    response = np.asarray([r["y"] for r in train], dtype=float)
    center = features.mean(axis=0)
    scale = features.std(axis=0)
    scale[scale == 0] = 1
    x = (features - center) / scale
    coefficients = np.linalg.solve(x.T @ x + 10 * np.eye(x.shape[1]), x.T @ (response - response.mean()))
    return center, scale, coefficients, response.mean()


def predict(model, features):
    center, scale, coefficients, intercept = model
    return min(.95, max(.05, float(intercept + ((features - center) / scale) @ coefficients)))


def direction(step):
    return int(step > 0) - int(step < 0)


def update(probability, d):
    multiplier = 2 ** d
    return probability * multiplier / (1 - probability + probability * multiplier)


def forecast(issues):
    scored = [r for r in issues if r["y"] is not None]
    for group in GROUPS:
        train = [r for r in scored if r["group"] != "241" and r["group"] != group]
        h_model, c_model = (fit(train, key) for key in ("h", "c"))
        if h_model is None:
            continue
        for r in (entry for entry in scored if entry["group"] == group):
            c = predict(c_model, r["c"])
            d = direction(r["c"][7])
            gate = d if r["sound"] == "restart" else 0
            forecasts = {
                "H": predict(h_model, r["h"]), "C": c,
                "persistence": .5 + .25 * direction(r["h"][1]),
                "F": update(c, gate), "U": update(c, d), "mirror": update(c, -gate),
            }
            if r["later"] is not None:
                forecasts["future"] = update(c, d if r["later"] == "restart" else 0)
            r.update(direction=d, training=len(train), p=forecasts,
                     losses={k: (p - r["y"]) ** 2 for k, p in forecasts.items()})


def weighted(rows, models=MODELS):
    buckets = defaultdict(list)
    for r in rows:
        if "losses" in r:
            buckets[r["b"]].append(r["losses"])
    if not buckets:
        return {}
    return {k: mean(mean(item[k] for item in group) for group in buckets.values()) for k in models}


def key(r):
    return r["group"], r["b"], r["issue_row"]


def gain(loss):
    return loss["C"] - loss["F"] if loss else None


def summary(sets):
    results = {}
    for group in GROUPS:
        scoped = {shift: [r for r in rows if r["group"] == group and "losses" in r]
                  for shift, rows in sets.items()}
        rows = scoped[0]
        losses = weighted(rows)
        real = [r for r in rows if r["sound"] == "restart"]
        quiet = [r for r in rows if r["sound"] == "continued"]
        future = [r for r in rows if r["later"] is not None]
        blocks = {r["issue_ms"] // BLOCK for r in rows}
        deletion = [gain(weighted([r for r in rows if r["issue_ms"] // BLOCK != block]))
                    for block in sorted(blocks)]
        deletion = [g for g in deletion if g is not None]
        common = set.intersection(*({key(r) for r in lines} for lines in scoped.values()))
        shift_summary = {}
        for shift, lines in scoped.items():
            intersection = [r for r in lines if key(r) in common]
            shift_summary[shift] = {
                "all": len(lines), "gain_all": gain(weighted(lines)), "common": len(intersection),
                "gain_common": gain(weighted(intersection)),
                "common_restarts": sum(r["sound"] == "restart" for r in intersection),
            }
        signs = Counter(r["direction"] for r in real)
        changes = [r for r in real if (r["p"]["C"] >= .5) != (r["p"]["F"] >= .5)]
        comparisons = Counter(direction(r["losses"]["C"] - r["losses"]["F"]) for r in rows)
        directional_support = (len(real) >= 10 and len(quiet) >= 10 and signs[1] >= 3 and signs[-1] >= 3
                               and len({r["b"] for r in rows}) == 2 and len(changes) >= 5)
        future_restarts = (sum(r["sound"] == "restart" for r in future),
                           sum(r["later"] == "restart" for r in future))
        future_loss = weighted(future, ("C", "F", "future"))
        gates = {
            "directional_support": directional_support,
            "gain_at_least_.005": bool(losses and gain(losses) >= .005),
            "beats_H_persistence_U_mirror": bool(losses and all(
                losses["F"] < losses[model] for model in ("H", "persistence", "U", "mirror"))),
            "positive_block_omissions": bool(deletion and min(deletion) > 0),
            "positive_shift_common": all(v["gain_common"] is not None and v["gain_common"] > 0
                                         for shift, v in shift_summary.items() if shift != 0),
            "beats_future": bool(future_loss and min(future_restarts) >= 5 and future_loss["F"] < future_loss["future"]),
        }
        results[group] = {
            "n": len(rows), "n_real": len(real), "n_continued": len(quiet),
            "directions": dict(Counter(r["b"] for r in rows)), "signs_real": dict(signs),
            "deeper": sum(r["y"] for r in rows), "flat": sum(r["step"] == 0 for r in rows),
            "losses": losses, "gain": gain(losses), "loss_real": weighted(real), "loss_continued": weighted(quiet),
            "opposed": len(changes), "opposed_C_right": sum(int(r["p"]["C"] >= .5) == r["y"] for r in changes),
            "opposed_F_right": sum(int(r["p"]["F"] >= .5) == r["y"] for r in changes),
            "wins": comparisons[1], "loss_count": comparisons[-1], "ties": comparisons[0],
            "block_range": [min(deletion), max(deletion)] if deletion else [],
            "future_n": len(future), "future_marks": future_restarts, "future_losses": future_loss,
            "shifts": shift_summary, "gates": gates,
        }
    far = [results[g]["losses"] for g in GROUPS if g != "241" and results[g]["n"]]
    results["comparison_mean"] = {k: mean(r[k] for r in far) for k in MODELS} if far else {}
    results["comparison_omissions"] = {
        omitted: mean(results[g]["gain"] for g in GROUPS
                      if g not in {"241", omitted} and results[g]["gain"] is not None)
        for omitted in GROUPS if omitted != "241" and
        any(results[g]["gain"] is not None for g in GROUPS if g not in {"241", omitted})
    }
    p = results["241"]
    p["verdict"] = ("candidate" if all(p["gates"].values()) else
                    "rejected" if p["gates"]["directional_support"] and p["gain"] <= 0 else "unresolved")
    return results


def self_test():
    assert update(.45, 1) > .5 and .45 < .5
    assert update(.2, 1) < .5 and update(.45, 0) == .45
    spans = [Span(0, 20_000, 2, 2), Span(75_000, 100_000, 3, 3)]
    starts = [s.start for s in spans]
    assert risk(spans, starts, 40_000)[0] == "restart"
    assert risk(spans, starts, 105_000)[0] == "continued"
    assert risk(spans, starts, 90_000)[0] == "no_recent_pause"
    assert risk(spans, starts, 15_000)[0] == "no_recent_pause"
    assert risk(spans, starts, 15_000 + MINUTE)[0] == "restart"
    print("synthetic controls passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pressure", type=Path)
    parser.add_argument("cases", type=Path)
    args = parser.parse_args()
    self_test()
    source = load_sources(args.pressure)
    sets, flows = {}, {}
    for shift in (0, -20_000, 20_000):
        sets[shift], flows[shift] = collect(source, shift, verify_prefix=shift == 0)
        forecast(sets[shift])
    results = summary(sets)
    args.cases.write_text(json.dumps({"issues": sets, "flow": flows, "results": results},
                                    ensure_ascii=False, allow_nan=False, indent=2) + "\n", encoding="utf-8")
    for group in GROUPS:
        r = results[group]
        if r["losses"]:
            loss = r["losses"]
            print(f"{group}: {r['n']} scored ({r['n_real']} restarts, {r['n_continued']} continued)"
                  f" C {loss['C']:.6f} F {loss['F']:.6f} gain {r['gain']:+.6f}"
                  f" conflicts {r['opposed']}")
        else:
            print(f"{group}: no score")
    print("close verdict", results["241"]["verdict"])


if __name__ == "__main__":
    main()
