"""Retrospective fourth-buoy timing test using only pinned click and pose blobs."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from datetime import date, timedelta
import gzip
import hashlib
import io
import json
import math
import os
from pathlib import Path
import subprocess
from time import perf_counter

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"
import numpy as np
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parents[2]
PIN = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
PREFIX = "experiments/s09-wideband-rows/"
DIGESTS = {
    "dates_meta.json": "d5ddf77cef866ef14800209929520f9fafe1c29444ead4030496b0a35f622393",
    "buoy_tracks.csv.gz": "489ce5cc0271c3d04eb57cbd2c9e3f7526505184b3488dc190592afe1c47e315",
    "partner_timestamps.csv.gz": "3ede5c47eef0669ebd9e24e0cc9bce4d406be13783e323b5609ef1f9edd610c5",
    "sw_clicks_2023a.csv.gz": "31a40d56b32a11ebc5ddd476d45c10b73e4ae3c680e6e603ec7c4f770f1a5189",
    "sw_clicks_2023b.csv.gz": "4bb052023f6b64ec977fb8b0777435b62c541fde84ab25afa52dbb1a3b8d1d93",
    "sw_clicks_2023c.csv.gz": "9a1e52806febf5c70108b9288beb9cb9df9509664abb495e1dc3bff181ec2800",
    "sw_clicks_2024.csv.gz": "42aa383c59bb7dc1d8413824da18145d08c9ee5bf7e52dc33800495c1268ed93",
    "../s09-wideband-slices.sha256": "4094be0c3d6231a59c0778a4682636b7cda8e30a16ec647d3a93ae69e6c4653a",
}
FS = 100000
SPEED = 1474.5
RADII = (75., 400., 1000., 2500., 6000.)
DEPTHS = (5., 50., 150., 450.)
AZIMUTHS = tuple(i * math.pi / 2 for i in range(4))
EPS = 1e-10
WINDOW = .008


def verified(name):
    relative = PREFIX + name
    relative = relative.replace("s09-wideband-rows/../", "")
    path = ROOT / relative
    data = path.read_bytes() if path.is_file() else subprocess.check_output(
        ["git", "show", f"{PIN}:{relative}"], cwd=ROOT
    )
    if hashlib.sha256(data).hexdigest() != DIGESTS[name]:
        raise ValueError(f"Input digest mismatch: {name}")
    return data


def rows(data):
    return csv.DictReader(io.StringIO(gzip.decompress(data).decode("utf-8")))


def input_tables():
    data = {name: verified(name) for name in DIGESTS}
    meta = json.loads(data["dates_meta.json"])
    ref, pose = defaultdict(list), defaultdict(dict)
    if len(meta) != 19 or "2023-12-15" in meta:
        raise ValueError("Unexpected date roster")
    for name in DIGESTS:
        if not name.startswith("sw_clicks_"):
            continue
        for row in rows(data[name]):
            day = row["date"]
            if day not in meta:
                raise ValueError(f"Unexpected date {day}")
            c = int(row["c"])
            if not 0 <= c < 240 * FS:
                raise ValueError("Bad reference sample")
            ref[day].append((c, int(row["whale"])))
    for row in rows(data["buoy_tracks.csv.gz"]):
        key = row["date"], row["buoy"]
        sec = int(row["sec"])
        point = [float(row[k]) for k in "xyz"]
        if sec in pose[key] or not np.isfinite(point).all():
            raise ValueError("Duplicate or nonfinite navigation")
        pose[key][sec] = point
    active = {}
    for day, info in sorted(meta.items()):
        date.fromisoformat(day)
        if len(ref[day]) != info["n_sw_clicks"]:
            raise ValueError(f"{day}: source count mismatch")
        if info["ref_buoy"] != "B" or set(info["other_buoys"]) != set("ACD"):
            print(f"input {day} unavailable four-buoy roster")
        elif not ref[day]:
            print(f"input {day} no reference detections")
        else:
            active[day] = {}
            for buoy in "ABCD":
                samples = pose[day, buoy]
                if set(samples) != set(range(240)):
                    raise ValueError(f"{day} {buoy}: unexpected pose coverage")
                active[day][buoy] = np.array([samples[t] for t in range(240)])
    return active, ref, data["partner_timestamps.csv.gz"]


def partner_rows(payload, buoys, dates):
    result = defaultdict(set)
    for row in rows(payload):
        day, buoy = row["date"], row["buoy"]
        if buoy not in buoys or day not in dates:
            continue
        c = int(row["c"])
        if not 0 <= c < 240 * FS:
            raise ValueError("Bad partner sample")
        result[day, buoy].add(c)
    return {key: sorted(value) for key, value in result.items()}


def position(nav, t):
    if not 0 <= t <= 239:
        raise ValueError("Extrapolated navigation")
    left = min(int(t), 238)
    fraction = t - left
    return nav[left] + fraction * (nav[left + 1] - nav[left])


def sound_possible(first, second, first_xyz, second_xyz):
    return abs(first - second) / FS <= np.linalg.norm(first_xyz - second_xyz) / SPEED + WINDOW + EPS


def lag_links(times, partner, index, poses, b):
    records = []
    for t in times:
        low = max(t - 2 * FS, b * FS)
        high = min(t + 2 * FS, (b + 16) * FS - 1)
        for p in partner[bisect_left(partner, low):bisect_right(partner, high)]:
            if sound_possible(p, t, poses[index, p], poses["B", t]):
                records.append((p - t, t, p))
    records.sort()
    if not records:
        return {}, 0, 0
    offsets = [edge[0] for edge in records]
    counted = [(len({edge[1] for edge in records[i:bisect_right(offsets, offset + 400)]}), offset)
               for i, offset in enumerate(offsets) if i == 0 or offset != offsets[i - 1]]
    n, start = max(counted, key=lambda item: (item[0], -item[1]))
    if n < 8:
        return {}, len(records), 0
    center = start + 200
    viable = defaultdict(list)
    for offset, t, p in records:
        if abs(offset - center) <= 800:
            viable[t].append(p)
    return {t: members[0] for t, members in viable.items() if len(members) == 1}, len(records), sum(
        len(members) > 1 for members in viable.values()
    )


def opportunities(nav, reference, partner):
    chosen = []
    flow = Counter()
    for day, positions in nav.items():
        seen = defaultdict(set)
        for c, track in reference[day]:
            seen[c].add(track)
        tracks = defaultdict(list)
        for c, names in sorted(seen.items()):
            if len(names) == 1:
                tracks[next(iter(names))].append(c)
            else:
                flow["multi_track_reference_samples"] += 1
        flow["tracks"] += len(tracks)
        plots = {("B", c): position(positions["B"], c / FS)
                 for times in tracks.values() for c in times if c < 239 * FS}
        for name in "AC":
            plots.update({(name, c): position(positions[name], c / FS)
                          for c in partner.get((day, name), ()) if c < 239 * FS})
        taken = set()
        for b in range(0, 240, 30):
            fits = {track: [c for c in times if (b + 2) * FS <= c < (b + 14) * FS]
                    for track, times in tracks.items()}
            links = {}
            for name in "AC":
                reuse = Counter()
                for track, times in fits.items():
                    matches, offers, crowded = lag_links(times, partner.get((day, name), ()), name, plots, b)
                    reuse.update(matches.values())
                    links[name, track] = matches
                    flow["prefix_pair_offers"] += offers
                    flow["prefix_crowded"] += crowded
                for track in tracks:
                    candidates = links[name, track]
                    links[name, track] = {c: p for c, p in candidates.items() if reuse[p] == 1}
                    flow["prefix_reused_offers"] += len(candidates) - len(links[name, track])
            for track in sorted(tracks):
                if track in taken:
                    continue
                query = [c for c in tracks[track] if (b + 16) * FS <= c < (b + 26) * FS]
                if len(query) < 3:
                    flow["blocks_fewer_than_three_queries"] += 1
                    continue
                at_a, at_c = (links[name, track] for name in "AC")
                triples = [(at_a[c], c, at_c[c]) for c in sorted(at_a.keys() & at_c.keys())
                           if sound_possible(at_a[c], at_c[c], plots["A", at_a[c]], plots["C", at_c[c]])]
                if len(triples) < 8 or triples[-1][1] - triples[0][1] < 5 * FS:
                    flow["blocks_prefix_support"] += 1
                    continue
                taken.add(track)
                chosen.append(dict(day=day, track=track, block=b, triples=triples, query=query))
        flow["unselected_tracks"] += len(tracks) - len(taken)
    return chosen, flow


def source_point(origin, radius, azimuth, depth):
    return np.array([origin[0] + radius * math.cos(azimuth),
                     origin[1] + radius * math.sin(azimuth), -depth])


def direction(azimuth, depression):
    return np.array([math.cos(depression) * math.cos(azimuth),
                     math.cos(depression) * math.sin(azimuth), -math.sin(depression)])


def delays(model, coefficient, receivers, ref, speed):
    if model == "finite":
        return (np.linalg.norm(receivers - coefficient, axis=-1)
                - np.linalg.norm(ref - coefficient, axis=-1)) / speed
    return -np.dot(receivers - ref, np.array(coefficient)) / speed


def optimize(model, origin, receivers, ref, observed, speed, radii, depths, phase):
    estimates = []
    nonconverged = 0

    def fit(start, low, high, scale, unpack, cell):
        nonlocal nonconverged

        def residual(p):
            return ((delays(model, unpack(p), receivers, ref, speed) - observed) * 1000).ravel()

        result = least_squares(residual, start, bounds=(low, high), x_scale=scale,
                               ftol=1e-8, xtol=1e-8, gtol=1e-8, max_nfev=80)
        rms = math.sqrt(float(np.mean(result.fun ** 2)))
        if result.success and math.isfinite(rms):
            estimates.append([rms, unpack(result.x).tolist(), cell])
        else:
            nonconverged += 1

    azimuths = [a + phase for a in AZIMUTHS]
    if model == "finite":
        for r0, r1 in zip(radii, radii[1:]):
            for d0, d1 in zip(depths, depths[1:]):
                rmid, dmid = (r0 + r1) / 2, (d0 + d1) / 2
                cell = [r0, r1, d0, d1]
                for a in azimuths:
                    fit([rmid, a, dmid], [r0, -np.inf, d0], [r1, np.inf, d1], [1000., 1., 100.],
                        lambda p: source_point(origin, *p), cell)
                    fit([a], [-np.inf], [np.inf], [1.],
                        lambda p: source_point(origin, rmid, p[0], dmid), [rmid, rmid, dmid, dmid])
    else:
        for a in azimuths:
            for h in (math.pi / 6, math.pi / 3):
                fit([a, h], [-np.inf, 0.], [np.inf, math.pi / 2], [1., 1.],
                    lambda p: direction(*p), [0., math.pi / 2])
            for h in (0., math.pi / 6, math.pi / 3, math.pi / 2):
                fit([a], [-np.inf], [np.inf], [1.], lambda p: direction(p[0], h), [h, h])
    best = min((estimate[0] for estimate in estimates), default=None)
    support = [e for e in estimates if e[0] <= 3 and e[0] <= best + 1]
    return dict(best=best, support=support, nonconverged=nonconverged, converged=len(estimates))


def fixed_point(model, coefficient, t, pose, speed, frozen):
    ref = position(pose["B"], t if frozen is None else frozen)
    guess = t
    for _ in range(12):
        if not 0 <= guess <= 239:
            return None
        p = position(pose["D"], guess if frozen is None else frozen)
        predicted = t + float(delays(model, coefficient, p, ref, speed))
        if abs(predicted - guess) <= 1e-6:
            return predicted if 0 <= predicted <= 239 and abs(predicted - t) <= 2 + EPS else None
        guess = predicted
    return None


def predict(blocks, all_pose, *, speed=SPEED, wide=False, fixed=False, phase=0.):
    cases = []
    for block in blocks:
        day = block["day"]
        pose = all_pose[day]
        frozen = block["block"] + 8 if fixed else None
        fits = {}
        times = np.array(block["triples"]) / FS
        p = np.array([[position(pose[buoy], t if frozen is None else frozen)
                       for buoy, t in zip("ABC", triple)] for triple in times])
        origin = p[:, 1].mean(axis=0)
        radii = RADII + (12000.,) if wide else RADII
        depths = DEPTHS + (1000.,) if wide else DEPTHS
        for model in ("finite", "plane"):
            fits[model] = optimize(model, origin, p[:, [0, 2]], p[:, 1:2],
                                   times[:, [0, 2]] - times[:, 1:2], speed, radii, depths, phase)
        baseline = p[:, [0, 2]] - p[:, 1:2]
        leverage = float(np.max(np.linalg.norm(baseline - baseline[0], axis=-1)))
        query_results = []
        for c in block["query"]:
            t = c / FS
            envelopes = {}
            reasons = []
            for model, fit in fits.items():
                projections = [fixed_point(model, coef, t, pose, speed, frozen)
                               for _, coef, _ in fit["support"]]
                if not projections:
                    reasons.append(model + "_no_fit")
                elif None in projections:
                    reasons.append(model + "_failed_projection")
                else:
                    low, high = min(projections), max(projections)
                    envelopes[model] = [low, high]
                    if high - low > .004 + EPS:
                        reasons.append(model + "_wide")
                    elif low - WINDOW < 0 or high + WINDOW > 239:
                        reasons.append(model + "_edge")
            narrow = not reasons
            disjoint = narrow and (envelopes["finite"][1] + 2 * WINDOW + EPS < envelopes["plane"][0]
                                  or envelopes["plane"][1] + 2 * WINDOW + EPS < envelopes["finite"][0])
            if narrow and not disjoint:
                reasons.append("overlap")
            query_results.append(dict(sample=c, envelope=envelopes, narrow=narrow,
                                      disjoint=disjoint, reasons=reasons))
        cases.append({**block, "fits": fits, "leverage": leverage, "queries": query_results})
    return cases


def evaluate(cases, partner_d, *, shift=0, panel="disjoint", subset=None, offset=0.):
    windows = []
    key_counts = Counter()
    dates = sorted({case["day"] for case in cases})
    picks = {
        day: sorted((((c / FS + shift) % 240 if shift else c / FS) + offset, c)
                    for c in partner_d.get((day, "D"), ()))
        for day in dates
    }
    ts = {day: [t for t, _ in p] for day, p in picks.items()}
    for case in cases:
        day = case["day"]
        for query in case["queries"]:
            key = day, case["track"], case["block"], query["sample"]
            if subset is None and not query[panel] or subset is not None and key not in subset:
                continue
            if not query["narrow"]:
                continue
            choices = []
            for model in ("finite", "plane"):
                low, high = query["envelope"][model]
                mid = (low + high) / 2
                p, t = picks[day], ts[day]
                start = bisect_left(t, mid - WINDOW - EPS)
                stop = bisect_right(t, mid + WINDOW + EPS)
                found = p[start:stop]
                key_counts.update((day, sample, key) for _, sample in found)
                closer = bisect_left(t, mid)
                distance = min([.1] + [abs(peakt - mid) for peakt in t[max(closer - 1, 0):closer+1]])
                endpoint = len(found) == 1 and max(abs(found[0][0]-low), abs(found[0][0]-high)) <= WINDOW + EPS
                choices.append(dict(picks=[sample for _, sample in found], endpoint=endpoint, distance_ms=distance*1000))
            windows.append((key, choices))
    users = Counter((day, sample) for day, sample, _ in key_counts)
    for key, choices in windows:
        for choice in choices:
            if not choice["picks"]:
                status = "missing"
            elif len(choice["picks"]) > 1:
                status = "crowded"
            elif users[key[0], choice["picks"][0]] > 1:
                status = "reused"
            else:
                status = "hit"
            choice["status"] = status
    return windows


def summarize(windows):
    by_track = defaultdict(list)
    paired = Counter()
    for key, (finite, plane) in windows:
        ff, pp = finite["status"] == "hit", plane["status"] == "hit"
        by_track[key[:2]].append((ff, pp))
        paired["both" if ff and pp else "finite_only" if ff else "plane_only" if pp else "neither"] += 1
    by_day = defaultdict(list)
    for (day, _), scores in by_track.items():
        by_day[day].append(np.mean(scores, axis=0))
    date_means = {day: [float(x) for x in np.mean(s, axis=0)] for day, s in sorted(by_day.items())}
    means = np.mean(list(date_means.values()), axis=0).tolist() if date_means else [None, None]
    for key, choices in windows:
        for model, choice in zip(("finite", "plane"), choices):
            choice["weight"] = 1 / (len(by_day) * len(by_day[key[0]]) * len(by_track[key[:2]]))
    return dict(n=len(windows), blocks=len(by_track), dates=date_means, means=means,
                paired={k: paired[k] for k in ("both", "finite_only", "plane_only", "neither")})


def uncert(summary):
    differences = [v[0] - v[1] for v in summary["dates"].values()]
    if not differences:
        return dict(ci=None, omission={}, adjacent=None)
    dates = list(summary["dates"])
    rng = np.random.Generator(np.random.PCG64(2110))
    samples = rng.integers(len(differences), size=(10000, len(differences)))
    ci = np.quantile(np.array(differences)[samples].mean(axis=1), [.025, .975]).tolist()
    omission = {day: float(np.mean(differences[:i] + differences[i+1:])) if len(dates) > 1 else None
                for i, day in enumerate(dates)}
    groups = []
    previous = None
    for day, delta in zip(dates, differences):
        current = date.fromisoformat(day)
        if previous is None or current - previous != timedelta(days=1):
            groups.append([])
        groups[-1].append(delta)
        previous = current
    return dict(ci=ci, omission=omission, adjacent=float(np.mean([np.mean(g) for g in groups])))


def readout(cases, partner_d, variants):
    windows = evaluate(cases, partner_d)
    main = summarize(windows)
    shifts = {shift: summarize(evaluate(cases, partner_d, shift=shift)) for shift in (-15, -5, 5, 15)}
    uncertainty = uncert(main)
    sub = {key for key, _ in windows}
    stress = {name: dict(new=summarize(evaluate(other, partner_d)),
                         original=summarize(evaluate(other, partner_d, subset=sub)))
              for name, other in variants.items()}
    for offset in (-.002, .002):
        stress[f"D_offset_{offset:+.3f}"] = summarize(evaluate(cases, partner_d, offset=offset))
    return windows, dict(primary=main, uncertainty=uncertainty, shifts=shifts,
                         narrow=summarize(evaluate(cases, partner_d, panel="narrow")), stress=stress)


def verdict(reports):
    main = reports["primary"]
    paired = main["paired"]
    if (main["n"] < 30 or main["blocks"] < 10 or len(main["dates"]) < 4
            or paired["finite_only"] + paired["plane_only"] < 5):
        return "INCONCLUSIVE_COVERAGE"
    for i, label in enumerate(("FINITE_ADVANTAGE", "PLANE_ADVANTAGE")):
        val = main["means"][i]
        delta = val - main["means"][1-i]
        sign = 1 if i == 0 else -1
        omit = reports["uncertainty"]["omission"]
        shift_ceiling = max(s["means"][i] for s in reports["shifts"].values())
        if delta >= .1 and all(sign * d > 0 for d in omit.values()) and val - shift_ceiling >= .1:
            return label
    return "FINITE_ADVANTAGE_NOT_SUPPORTED" if main["means"][0] <= main["means"][1] else "UNRESOLVED"


def joint_output(case_file):
    start = perf_counter()
    pose, ref, partner_payload = input_tables()
    training = partner_rows(partner_payload, "AC", pose)
    blocks, flow = opportunities(pose, ref, training)
    primary = predict(blocks, pose)
    variants = dict(wide=predict(blocks, pose, wide=True), fixed=predict(blocks, pose, fixed=True),
                    c1450=predict(blocks, pose, speed=1450.), c1500=predict(blocks, pose, speed=1500.))
    frozen = json.dumps([primary, variants], sort_keys=True, separators=(",", ":"), allow_nan=False)
    frozen_sha = hashlib.sha256(frozen.encode("utf-8")).hexdigest()
    print(f"frozen predictions {frozen_sha}", flush=True)
    outcome = partner_rows(partner_payload, "D", pose)
    windows, report = readout(primary, outcome, variants)
    status = verdict(report)
    eligibility = Counter(reason for case in primary for query in case["queries"] for reason in query["reasons"])
    n_anchor = sum(len(case["triples"]) for case in primary)
    n_queries = sum(len(case["queries"]) for case in primary)
    fit_availability = {model: sum(bool(case["fits"][model]["support"]) for case in primary)
                        for model in ("finite", "plane")}
    print(f"selected blocks {len(blocks)}; fit triples {n_anchor}; query marks {n_queries}")
    print(f"supported models by block {fit_availability}; eligibility exclusions {dict(eligibility)}")
    for case in primary:
        print(f"block {case['day']} id={case['track']} t={case['block']} triples={len(case['triples'])} "
              f"queries={len(case['queries'])} geometry_change_m={case['leverage']:.6f} "
              f"fit_support={[len(fit['support']) for fit in case['fits'].values()]}")
    for name, values in report.items():
        print(f"{name} {json.dumps(values, sort_keys=True)}")
    print(f"verdict {status}")
    if case_file:
        blob = dict(cases=primary, variants=variants, outcomes=windows, report=report, verdict=status,
                    selection_flow=dict(flow), fit_availability=fit_availability, eligibility=dict(eligibility),
                    frozen_sha=frozen_sha)
        case_file.write_text(json.dumps(blob, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"wall_seconds {perf_counter() - start:.2f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, help="private JSON including model parameters, marks and weights")
    joint_output(parser.parse_args().cases)
