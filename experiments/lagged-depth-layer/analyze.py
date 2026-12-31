"""Replay T-4784, then substitute one completed file without changing its fit."""
import contextlib
import hashlib
import importlib.util
import io
import math
import random
from bisect import bisect_right
from collections import defaultdict
from datetime import datetime
from functools import partial
from pathlib import Path
from statistics import fmean

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PLAN = "aea3188d494576ea98ffefdf247e0062019053f18c636be638950594ec633d8c"
LEFT, RIGHT = "BLE2018-384", "BLE2019-705"
OTHER = {LEFT: RIGHT, RIGHT: LEFT}


def parent():
    plan = (HERE / "plan.md").read_bytes()
    if hashlib.sha256(plan).hexdigest() != PLAN:
        raise ValueError("plan.md")
    for line in plan.decode().split("```text\n")[1].split("```")[0].splitlines():
        expected, name = line.split()
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != expected:
            raise ValueError(name)
    path = HERE.parent / "depth-from-clicks" / "score.py"
    spec = importlib.util.spec_from_file_location("depth_from_clicks", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def timestamp(name):
    t = datetime.strptime(name, "%Y%m%dT%H%M%SZ")
    return t.toordinal()*86400 + t.hour*3600 + t.minute*60 + t.second


def index(src):
    kinds = {(x["recorder"], x["day"]): x["kind"] for x in src.table("days")}
    times, noisy, donors = {}, set(), defaultdict(list)
    for info in src.table("recorders"):
        rec = info["recorder"]
        if not rec.startswith("BLE"):
            continue
        tracks = defaultdict(list)
        for x in src.table("whales", rec):
            if x["depth"] and int(x["steady"]) >= 60 and .5 <= float(x["uneven"] or -1) < 10:
                tracks[x["recording"]].append(int(x["depth"]))
        for x in src.table("recordings", rec):
            file = x["recording"]
            a = times[rec, file] = timestamp(file)
            b = a + int(x["seconds"])
            minute52 = a - a % 3600 + 3120
            if minute52 + 60 <= a:
                minute52 += 3600
            if rec == LEFT and minute52 < b:
                noisy.add((rec, file))
            if (file in tracks and float(x["fit"] or -1) >= 70
                    and kinds[rec, file[:8]] != "other"):
                donors[rec, file < "2019"].append((a, b, file, fmean(tracks[file])))
    for items in donors.values():
        items.sort()
    return times, noisy, donors


def find(catalog, keys, cross, low=600, high=3600, gap=False, hum=False, clock=51):
    times, noisy, donors = catalog
    matches = {}
    for rec, file in keys:
        if hum and (rec, file) in noisy:
            continue
        donor = OTHER[rec] if cross else rec
        focal = times[rec, file] + clock*((donor == LEFT) - (rec == LEFT))
        options = donors[donor, file < "2019"]
        j = bisect_right(options, focal-low, key=lambda x: x[0])
        for i in range(j-1, -1, -1):
            a, b, f, depth = options[i]
            age = focal - (b if gap else a)
            if age > high:
                break  # Recorded ends, like starts, increase within a deployment.
            if age >= low and b <= focal and not (hum and (donor, f) in noisy):
                matches[rec, file] = (donor, f, depth, focal-b)
                break
    return matches


def identity(r):
    return r["rec"], r["file"], r["m"], r["B"]


def fingerprint(lines):
    return hashlib.sha256("".join(lines).encode()).hexdigest()


def errors(rows, matches=None, *, beta, shift=0, change=0, center=0):
    for r in rows:
        key = r["rec"], r["file"]
        if matches is not None and key not in matches:
            continue
        offset = shift if r["rec"] == RIGHT else 0
        y = r["y"] + offset
        h = (r["H"] - y)**2
        p = (r["P"] + beta*offset - y)**2
        losses = [h, p]
        if matches is not None:
            rec, _, d, _ = matches[key]
            d += shift if rec == RIGHT else 0
            lag = r["P"] + beta*(d-r["A"]) + change*(d-center)
            losses.append((lag-y)**2)
        yield r, losses


def group(pairs):
    files = defaultdict(list)
    for r, losses in pairs:
        files[r["block"], r["rec"], r["file"]].append(losses)
    blocks = defaultdict(list)
    for (block, _, _), values in files.items():
        blocks[block].append([fmean(v) for v in zip(*values)])
    return {b: (len(v), *(math.fsum(x) for x in zip(*v))) for b, v in sorted(blocks.items())}


def pool(blocks):
    n, *sums = map(math.fsum, zip(*blocks))
    return [s/n for s in sums]


def gains(h, p, *lag):
    if lag:
        return 100*(1-p/h), 100*(1-lag[0]/h), 100*(1-p/lag[0])
    return (100*(1-p/h),)


def numbers(values):
    return " ".join(f"{x:.4f}" for x in values)


def line(label, pairs, blocks):
    if not pairs:
        print(label, "empty")
        return
    mse = pool(blocks.values())
    vals = [*map(math.sqrt, mse), *gains(*mse)]
    if len(mse) == 3:
        h, p, l = mse
        vals.extend((100*(l-p)/h, 100*(h-l)/(h-p) if h != p else math.nan))
    print(label, len(pairs), sum(v[0] for v in blocks.values()), len(blocks), numbers(vals))


def uncertainty(blocks):
    units = list(blocks.values())
    n = len(units)
    if n < 2:
        print("insufficient blocks")
        return None
    rng = random.Random(2331)
    draws = []
    for _ in range(20000):
        mse = pool(rng.choices(units, k=n))
        row = gains(*mse)
        if len(mse) == 3:
            h, p, l = mse
            row += (100*(l-p)/h, 100*(h-l)/(h-p))
        draws.append(row)
    bounds = [(v[499], v[19499]) for v in map(sorted, zip(*draws))]
    leave = [gains(*pool(units[:i]+units[i+1:]))[-1] for i in range(n)]
    print("CI95", numbers(x for pair in bounds for x in pair))
    print("delete-one range", numbers([min(leave), max(leave)]))
    return bounds[2 if len(bounds) > 1 else 0][0], min(leave)


def inspect(name, rows, matches, primary, beta):
    selected = [r for r in rows if (r["rec"], r["file"]) in matches]
    scored = [r for r in selected if r["y"] is not None]
    used = {matches[r["rec"], r["file"]] for r in scored}
    print("\n"+name, "issued", len(selected), "missing", len(selected)-len(scored),
          "unmatched scores", 2085-len(scored), "donors", len({x[:2] for x in used}),
          "gap seconds", min(x[3] for x in used), max(x[3] for x in used))
    ages = []
    for rec, file in {(r["rec"], r["file"]) for r in scored}:
        donor, f, _, _ = matches[rec, file]
        ages.append(timestamp(file) - timestamp(f) + 51*((donor == LEFT) - (rec == LEFT)))
    print("dates times tracks", len({r["day"] for r in scored}),
          len({identity(r)[:3] for r in scored}), len({(r["rec"], r["file"], r["B"]) for r in scored}),
          "start age seconds", min(ages), max(ages))
    print("matches", fingerprint(f"{a} {b} {c} {d}\n"
                                 for (a, b), (c, d, _, _) in sorted(matches.items())))
    pairs = list(errors(scored, matches, beta=beta))
    blocks = group(pairs)
    line(name, pairs, blocks)
    guard = uncertainty(blocks)
    if primary:
        inc = gains(*pool(blocks.values()))[-1]
        verdict = "INCONCLUSIVE"
        if guard and math.isfinite(inc):
            if inc < 5:
                verdict = "FAIL"
            elif min(guard) > 0:
                verdict = "PASS"
        print("current vs previous", verdict)
    for b, sums in blocks.items():
        line(b, [pair for pair in pairs if pair[0]["block"] == b], {b: sums})
    for label, choose in [("harm", min), ("help", max)]:
        r, (_, p, l) = choose(pairs, key=lambda pair: pair[1][2] - pair[1][1])
        donor, f, d, _ = matches[r["rec"], r["file"]]
        print(label, *identity(r), donor, f, "y A D P lag delta_m2",
              numbers([r["y"], r["A"], d, r["P"], r["P"]+beta*(d-r["A"]), l-p]))


def describe_sample(label, rows, matched, **params):
    pairs = list(errors(rows, matched, **params))
    line(label, pairs, group(pairs))


def main():
    src = parent()
    with contextlib.redirect_stdout(io.StringIO()):
        early, later = src.sample(True), src.sample(False)
    train, test = src.observed(early), src.observed(later)
    for model in ("H", "P"):
        intercept, coef = src.fit(train, src.MODELS[model], 1)
        for r in early + later:
            r[model] = intercept + math.fsum(r[k]*v for k, v in coef.items())
        if model == "P":
            beta = coef["A"]
    base = list(errors(test, beta=beta))
    blocks = group(base)
    h, p = pool(blocks.values())
    counts = (len(early), len(train), len(later), len(test), len(set(map(src.recording, test))),
              len({r["day"] for r in test}), len(blocks))
    if counts != (2034, 1115, 3583, 2085, 334, 35, 23) or (
            round(math.sqrt(h), 2), round(math.sqrt(p), 2), round(100*(1-p/h), 2),
            round(beta, 8)) != (178.27, 155.77, 23.65, .22459852):
        raise ValueError("T-4784 reproduction failed")
    print("train issues scores, test issues scores files dates blocks", *counts)
    print(f"beta_P {beta:.8f}")
    print("issues", fingerprint(f"{r['rec']} {r['file']} {r['m']} {r['B']} {r['peers']} "
                                f"{r['y']} {r['H']:.6f} {r['P']:.6f}\n"
                                for r in sorted(early+later, key=identity)))
    print("sample rows files blocks RMSE_H P [lag] saving_P [saving_lag I diff_pp retained_pct]")
    print("CI95 pairs follow the same percentage order, delete-one uses I or baseline saving_P")
    line("T-4784", base, blocks)
    uncertainty(blocks)
    catalog = index(src)
    keys = set(map(src.recording, later))
    prev, cross = [find(catalog, keys, other) for other in (False, True)]
    inspect("P_prev", later, prev, True, beta)
    inspect("P_cross", later, cross, False, beta)

    print("\nSecondary comparisons")
    describe = partial(describe_sample, beta=beta)
    common = prev.keys() & cross.keys()
    for other, match in enumerate([prev, cross]):
        print("cross" if other else "same")
        for rec in OTHER:
            describe(rec, [r for r in test if r["rec"] == rec], match)
        describe("common", [r for r in test if src.recording(r) in common], match)
        describe("loud", [r for r in test if r["level"] >= 20], match)
        for tag, opts in [("10-30", dict(high=1800)), ("30-60", dict(low=1801)),
                          ("60-180", dict(low=3601, high=10800)), ("end-gap", dict(gap=True)),
                          ("no-hum", dict(hum=True))]:
            describe(tag, test, find(catalog, keys, other, **opts))
        if other:
            describe("raw-clock", test, find(catalog, keys, True, clock=0))
        for shift in (-1, 32):
            describe(f"bottom-{868+shift}", test, match, shift=shift)

    old = find(catalog, set(map(src.recording, train)), False)
    fit = [r for r in train if src.recording(r) in old]
    center = src.dot(src.weights(train), [r["A"] for r in train])
    x = [old[src.recording(r)][2]-center for r in fit]
    y = [r["y"]-r["P"]+beta*(r["A"]-center) for r in fit]
    wx = [w*v for w, v in zip(src.weights(fit), x)]
    slope = src.dot(wx, y)/src.dot(wx, x)
    print("free slope training rows files beta", len(fit), len(old), f"{slope:.8f}")
    describe("free-beta", test, prev, change=slope-beta, center=center)
    print("Extra interval check for cross end-gap")
    uncertainty(group(errors(test, find(catalog, keys, True, gap=True), beta=beta)))


if __name__ == "__main__":
    main()
