"""Time-ordered braking forecasts on reused minute archives."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter
from dataclasses import dataclass
from itertools import permutations
from pathlib import Path
import json
import math
import subprocess

import numpy as np

MINUTE = 60_000
GUARD = 65_000
PIN = "17a427defdd6b1d084c02b253203027dbef7eb91"


@dataclass(frozen=True)
class Case:
    key: tuple
    group: str
    features: tuple
    mark: float
    future: float
    target: float


def inputs(folder):
    # Reuse the reviewed reader at the plan revision, including in a sparse tree.
    path = "experiments/joint-feeding-state/loader.py"
    root = Path(__file__).resolve().parents[2]
    source = subprocess.check_output(["git", "show", f"{PIN}:{path}"], cwd=root)
    loader = {"__name__": "pinned_loader"}
    exec(compile(source, path, "exec"), loader)
    groups = [
        (group, tuple(prefix + tag for tag in tags if tag != "254a"))
        for group, prefix, tags in loader["GROUPS"]
    ]
    return loader["load"](folder), groups


def unique_near(times, target):
    left = bisect_left(times, target - 500)
    right = bisect_right(times, target + 500)
    return left if right == left + 1 else -1


def observed(tag, indices, floor, omit):
    return all(
        i >= 0 and tag["unique"][i] and tag["base"][i] and tag["pre"][i]
        and math.isfinite(tag["d"][i]) and tag["d"][i] >= floor
        and not (omit and tag["bad"][i])
        for i in indices
    )


def cases(tables, groups, shift=0, omit=False):
    result, flow = [], {}
    for group, names in groups:
        flow[group] = count = Counter()
        for donor, recipient in permutations(names, 2):
            a, b = tables[donor], tables[recipient]
            ta, tb = a["t"], b["t"]
            if donor < recipient:
                ta = ta + shift
            else:
                tb = tb + shift
            for issue_index, issue in enumerate(tb):
                count["candidates"] += 1
                ic = bisect_right(ta, issue - GUARD) - 1
                if ic < 0 or issue - GUARD - ta[ic] >= MINUTE:
                    count["donor boundary"] += 1
                    continue
                cue = ta[ic]
                ip = bisect_right(tb, cue) - 1
                if ip < 0 or cue - tb[ip] >= MINUTE:
                    count["pre-cue boundary"] += 1
                    continue
                aa = [unique_near(ta, cue - 2 * MINUTE), unique_near(ta, cue - MINUTE), ic]
                bb = [
                    unique_near(tb, tb[ip] - MINUTE), ip,
                    unique_near(tb, issue - 2 * MINUTE), unique_near(tb, issue - MINUTE),
                    issue_index,
                ]
                if not observed(a, aa, 100, omit) or not observed(b, bb, 100, omit):
                    count["prior coverage"] += 1
                    continue
                af, bf = a["flag"][aa], b["flag"][bb[2:4]]
                if (
                    not np.isfinite(af).all() or not np.isfinite(bf).all()
                    or any(tb[i] + MINUTE > issue for i in bb[2:4])
                ):
                    count["mark coverage"] += 1
                    continue
                a0, a1, a2 = a["d"][aa]
                b0, b1, b2, b3, b4 = b["d"][bb]
                gap = a2 - b1
                side = 1 if gap > 0 else -1
                pre_step = side * (b1 - b0)
                if abs(gap) < 30 or pre_step < 10:
                    count["no prior approach"] += 1
                    continue
                end = unique_near(tb, issue + MINUTE)
                if not observed(b, (end,), 0, omit):
                    count["outcome coverage"] += 1
                    continue
                jf = bisect_left(ta, issue + GUARD)
                future = math.nan
                if jf < len(ta) and ta[jf] - issue - GUARD < MINUTE and observed(a, (jf,), 100, omit):
                    future = a["flag"][jf]
                features = (
                    a2, b4, a2 - b4, abs(gap), side, pre_step, side * (b3 - b2),
                    side * (b4 - b3), a1 - a0, a2 - a1, af[:2].mean(), bf.mean(),
                    (issue - cue) / 1000,
                )
                key = (donor, recipient, int(b["t"][issue_index]), int(a["t"][ic]))
                target = side * (2 * b4 - b3 - b["d"][end])
                result.append(Case(key, group, features, af[2], future, target))
                count["eligible"] += 1
    return result, flow


def predict(x, y, weights, test, cue=False):
    mean = np.average(x, axis=0, weights=weights)
    constant = np.ptp(x, axis=0) == 0
    mean[constant] = x[0, constant]
    sd = np.sqrt(np.average((x - mean) ** 2, axis=0, weights=weights))
    sd[constant] = 1
    z = (x - mean) / sd
    center = np.average(y, weights=weights)
    coef = np.linalg.solve(
        z.T @ (weights[:, None] * z) + 20 * np.eye(x.shape[1]),
        z.T @ (weights * (y - center)),
    )
    if cue and coef[-1] < 0:
        return predict(x[:, :-1], y, weights, test[:, :-1])
    return center + ((test - mean) / sd) @ coef


def losses(rows, common=False, mark="mark", fit=predict):
    if common:
        rows = [row for row in rows if math.isfinite(row.future)]
    groups = sorted({row.group for row in rows})
    if len(groups) < 2:
        return []
    target = np.array([row.target for row in rows])
    x = np.array([row.features for row in rows])
    cues = np.array([getattr(row, mark) for row in rows])
    expanded = np.column_stack((x, cues))
    dates = np.array([row.group for row in rows])
    totals = Counter(dates)
    out = []
    for group in groups:
        held = dates == group
        train = ~held
        weights = np.array([1 / totals[label] for label in dates[train]])
        weights *= len(weights) / weights.sum()
        base = fit(x[train], target[train], weights, x[held])
        added = fit(expanded[train], target[train], weights, expanded[held], True)
        out.extend(
            (row.key, group, flag, y, b, a)
            for row, flag, y, b, a in zip(
                (row for row in rows if row.group == group), cues[held], target[held], base, added
            )
        )
    return out


def report(scored):
    groups = {}
    for _, date, flag, target, base, cue in scored:
        groups.setdefault(date, []).append((flag, target, base, cue))
    summary = {}
    for date, rows in groups.items():
        flags, target, base, cue = np.array(rows).T
        residuals = target - base
        both = flags.min() != flags.max()
        summary[date] = {
            "n": len(rows), "marked": int(flags.sum()),
            "mae": [float(np.abs(x).mean()) for x in (target, residuals, target - cue)],
            "contrast": float(residuals[flags == 1].mean() - residuals[flags == 0].mean())
            if both else None,
        }
    if not summary:
        return {"dates": {}, "n": 0, "supported_dates": 0, "gain": None}
    date_losses = np.array([date["mae"] for date in summary.values()])
    gains = date_losses[:, 1] - date_losses[:, 2]
    contrasts = [x["contrast"] for x in summary.values() if x["contrast"] is not None]
    return {
        "dates": summary, "n": len(scored), "mae": date_losses.mean(axis=0).tolist(),
        "gain": float(gains.mean()), "positive_dates": int((gains > 0).sum()),
        "supported_dates": sum(x["marked"] >= 5 and x["n"] - x["marked"] >= 5 for x in summary.values()),
        "contrast": float(np.mean(contrasts)) if contrasts else None,
        "omissions": {
            date: float(np.delete(gains, index).mean())
            for index, date in enumerate(summary) if len(summary) > 1
        },
    }


def run(tables, groups, build=cases, fit=predict):
    details = {}
    for name, shift, omit in (("primary", 0, False), ("omit", 0, True), ("minus", -2000, False), ("plus", 2000, False)):
        rows, flow = build(tables, groups, shift, omit)
        details[name] = losses(rows, fit=fit), flow
        if name == "primary":
            details["past_common"] = losses(rows, common=True, fit=fit), {}
            details["future_common"] = losses(rows, common=True, mark="future", fit=fit), {}
    return details


def summarize(details):
    result = {name: {**report(rows), "flow": flow} for name, (rows, flow) in details.items()}
    primary, past, future = (result[name] for name in ("primary", "past_common", "future_common"))
    if min(part["supported_dates"] for part in (primary, past, future)) < 4:
        verdict = "INCONCLUSIVE"
    elif (
        primary["gain"] >= 1 and primary["positive_dates"] >= 4
        and min(primary["omissions"].values()) > 0
        and all((result[name]["gain"] or 0) > 0 for name in ("omit", "minus", "plus"))
        and past["gain"] > future["gain"]
    ):
        verdict = "EXPLORATORY CANDIDATE"
    else:
        verdict = "NOT SUPPORTED"
    return {"verdict": verdict, **result}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("--private-cases", type=Path)
    args = parser.parse_args()
    details = run(*inputs(args.inputs))
    if args.private_cases:
        args.private_cases.write_text(json.dumps(details, indent=2), encoding="utf-8")
    print(json.dumps(summarize(details), indent=2, allow_nan=False))
