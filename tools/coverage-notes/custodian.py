"""W2H custodian-side v1. Explicit group aggregates in, local draft out.
Uses only Python's standard library. See GUIDE.md for scientific assumptions.
"""
import argparse
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import json
import math
import os
from pathlib import Path
import random
import re
import sys

VERSION = "w2h-groups-1.0"
REPS = 5000
SEED = 29122026
MIN_CELL = 5
MIN_GROUPS = 10
SCORE_TOL = Fraction(1, 10**12)  # per-window squared loss, well below displayed precision
MAX_N = 10_000_000
MAX_ROWS = 10000
MAX_BYTES = 16_000_000
VERSIONS = {
    "P3": "protocol reference detector_A detector_B",
    "P4": "protocol reference geometry clock localizer",
    "P5": "protocol clock attribution M0 M1 M2",
}
MODES = {
    "P3": "mixed clean weak overlap echo gap noise drift combined",
    "P4": "mixed buoy bottom planar nonplanar moving",
    "P5": "mixed primary transfer",
}
ASSURE = {
    "P3": "independent_reference paired_windows reviewed_without_trigger",
    "P4": "known_source independent_test known_clock",
    "P5": "paired_tags verified_quiet frozen_predictions future_excluded identical_masks",
}
LIMITS = {
    "position_m": [0.5, 2, 5, 10, 50],
    "direction_deg": [1, 5, 10, 20, 45],
    "clock_ms": [0.001, 0.1, 1, 3, 7, 10],
}
COMMON = "approved_aggregates independent_groups disjoint_slices no_personal_data"
P5COUNTS = "candidates synced assigned covered quiet early_triples early_windows surface_lost retained n_all n_sound dives_all dives_sound".split()
SSE = "sse_0_all sse_1_all sse_1_sound sse_2_sound".split()


class Invalid(ValueError):
    pass


def need(ok):
    if not ok:
        raise Invalid("invalid aggregate")


def exact(obj, fields):
    need(type(obj) is dict and set(obj) == set(fields.split()))


def attest(obj, fields):
    exact(obj, fields)
    need(all(x is True for x in obj.values()))


def count(n):
    need(type(n) is int and 0 <= n <= MAX_N)
    return n


def vector(row, n):
    need(type(row) is list and len(row) == n)
    return [count(k) for k in row]


def matrix(a):
    need(type(a) is list and len(a) == 3)
    return [x for row in a for x in vector(row, 3)]


def colsum(rows):
    return [sum(col) for col in zip(*rows)]


def protected(rows):
    # All primitive count cells, including complements, have zero or >=5
    # contributing independent groups. One failure hides the WHOLE slice.
    return len(rows) >= MIN_GROUPS and all(
        sum(bool(v) for v in column) not in range(1, MIN_CELL)
        for column in zip(*rows)
    )


def divide(a, b):
    return round(a / b, 8) if b else None


def dp3(flat, err):
    # 0 = call, 1 = no call, 2 = defer
    a = [flat[i:i+3] for i in range(0, 9, 3)]
    both_n = sum(a[i][j] for i in (0, 1) for j in (0, 1))
    both_wrong = a[err][err]
    wa = sum(a[err][:2])
    wb = a[0][err] + a[1][err]
    n = sum(flat)
    return dict(matrix=a, windows=n, jointly_decided=both_n,
                coverage_A=divide(n-sum(a[2]), n),
                coverage_B=divide(n-sum(x[2] for x in a), n),
                coverage_both=divide(both_n, n),
                jointly_wrong=both_wrong,
                risk_both_given_decided=divide(both_wrong, both_n),
                risk_A_given_decided=divide(wa, both_n),
                risk_B_given_decided=divide(wb, both_n),
                risk_B_given_A_wrong_and_both_decided=divide(both_wrong, wa),
                risk_A_given_B_wrong_and_both_decided=divide(both_wrong, wb))


def p3(block):
    rows = []
    need(block["truth"] in ("natural", "insertion"))
    for r in block["groups"]:
        exact(r, "group present absent")
        positive, negative = matrix(r["present"]), matrix(r["absent"])
        need(MIN_CELL <= sum(positive + negative) <= MAX_N)
        rows.append(positive + negative)
    total = colsum(rows)
    if not (protected(rows) and sum(total[:9]) and sum(total[9:])):
        return None
    return dict(truth=block["truth"], axis_order=["yes", "no", "defer"],
                rows="A", columns="B", present=dp3(total[:9], 1),
                absent=dp3(total[9:], 0))


def p4(block):
    rows = []
    with_order = block["with_order"]
    clock_mode = block.get("clock_mode","utc")
    need(clock_mode in ("utc","pair"))
    need(type(with_order) is bool)
    for r in block["groups"]:
        exact(r, "group single multiple empty inside position_m direction_deg clock_ms"
              + (" order" if with_order else ""))
        s, m, e, c = [count(r[k]) for k in ("single", "multiple", "empty", "inside")]
        n = s + m + e
        need(MIN_CELL <= n <= MAX_N and c <= s + m)
        cells = [s, m, e, c, s+m-c]
        for name, edges in LIMITS.items():
            hist = vector(r[name], len(edges)+1)
            need(sum(hist) == (n if name == "clock_ms" else s))
            cells.extend(hist)
        if with_order:
            order = vector(r["order"], 3)
            need(sum(order) == n and order[2] >= e)
            cells.extend(order + [order[2]-e])
        rows.append(cells)
    if not protected(rows):
        return None
    totals = colsum(rows)
    s, m, e, c, _ = totals[:5]
    n = s+m+e
    out = dict(clock_mode=clock_mode, trials=n, single=s, multiple=m, empty=e, inside=c,
               fraction_single=divide(s,n), fraction_multiple=divide(m,n),
               fraction_inside=divide(c,n), histograms={})
    offset = 5
    for name, edges in LIMITS.items():
        stop = offset+len(edges)+1
        hist = totals[offset:stop]
        out["histograms"][name] = dict(cutpoints=edges, counts=hist, n=sum(hist))
        offset = stop
    if with_order:
        ok, wrong, abstain = totals[offset:offset+3]
        out["order"] = dict(correct=ok, wrong=wrong, abstain=abstain,
                            coverage=divide(ok+wrong,n), risk=divide(wrong,ok+wrong))
    return out


def percentile(sorted_values, alpha):
    t = alpha * (len(sorted_values)-1)
    j = math.floor(t)
    return sorted_values[j]+(t-j)*(sorted_values[j+1]-sorted_values[j])


def estimates(scores):
    ordered = sorted(scores)
    n = len(ordered)
    columns = list(zip(*ordered))
    means = [math.fsum(c)/n for c in columns]
    rng = random.Random(SEED)
    # Form each paired contrast before conversion to binary floating point.
    gaps = [(float(a-b), float(c-d)) for a,b,c,d in ordered]
    gain = [math.fsum(x[j] for x in gaps)/n for j in (0,1)]
    samples = [[], []]
    for _ in range(REPS):
        draw = [gaps[rng.randrange(n)] for _ in range(n)]
        for j in (0, 1):
            samples[j].append(math.fsum(pair[j] for pair in draw)/n)
    result = {}
    for j, name in enumerate(("M0_minus_M1_all", "M1_minus_M2_sound")):
        v = sorted(samples[j])
        interval = [round(percentile(v, p),8) for p in (0.025,0.975)]
        if interval[0] == interval[1]:
            interval = None
        result[name] = dict(base=round(means[2*j],8), extended=round(means[2*j+1],8),
                            gain=round(gain[j],8), descriptive_interval_95=interval)
    return result


def p5(block):
    flow_only = block["flow_only"]
    need(type(flow_only) is bool)
    fields = P5COUNTS[:9] if flow_only else P5COUNTS
    rows, protected_cells, scores = [], [], []
    for r in block["groups"]:
        exact(r, "group " + " ".join(fields if flow_only else fields+SSE))
        row = [count(r[k]) for k in fields]
        a, b, c, d, q, h, w, lost, t = row[:9]
        need(a >= MIN_CELL and a >= b >= c >= d >= q)
        need(h <= w <= 3*h and t + lost + h == q)
        cells = [a-b,b-c,c-d,d-q,h,w-h,3*h-w,lost,t,bool(not t)]
        rows.append(row)
        if flow_only:
            protected_cells.append(cells)
            continue
        n,k,y,z = row[9:]
        need(n == 3*t and k == 2*t and z <= k and 0 <= y-z <= t)
        sums = []
        for field, lim in zip(SSE, (n,n,k,k)):
            x = r[field]
            need(type(x) in (int, float, Decimal) and math.isfinite(x))
            need(0 <= x <= lim)
            sums.append(Fraction(str(x)))
        # M1 on the quiet subset has exactly t binary outcomes.
        quiet = sums[1] - sums[2]
        need(0 <= quiet <= t)
        cells.extend([z,k-z,y-z,t-(y-z)])
        # Check both literal and material support. Four rounding differences
        # must not turn a single changed group into five contributors.
        for x, bound in zip([*sums, quiet], (n,n,k,k,t)):
            cells.extend([x>0, x<bound, x>SCORE_TOL*bound, bound-x>SCORE_TOL*bound])
        changed_all = abs(sums[0]-sums[1]) > SCORE_TOL*n
        changed_sound = abs(sums[2]-sums[3]) > SCORE_TOL*k
        cells.extend([sums[0]!=sums[1], sums[2]!=sums[3],
                      changed_all, changed_sound])
        protected_cells.append(cells)
        if t:
            # Keep M1 fixed in both contrasts. Treat numerical ties as ties
            # in both the group averages and the paired bootstrap.
            scores.append([(sums[0] if changed_all else sums[1])/n, sums[1]/n,
                           sums[2]/k, (sums[3] if changed_sound else sums[2])/k])
    if not protected(protected_cells) or (not flow_only and len(scores)<MIN_GROUPS):
        return None
    counts = dict(zip(fields, colsum(rows)))
    if flow_only:
        return dict(counts=counts, eligible_groups=sum(r[8]>0 for r in rows),
                    fraction_retained=divide(counts["retained"],counts["candidates"]))
    return dict(counts=counts, scored_groups=len(scores),
                fraction_retained=divide(counts["retained"],counts["candidates"]),
                brier=estimates(scores), bootstrap_repetitions=REPS)


def report(data):
    exact(data,"schema purpose attest studies")
    need(data["schema"] == VERSION and data["purpose"] in ("synthetic","authorized_aggregate"))
    attest(data["attest"], COMMON)
    studies = data["studies"]
    need(type(studies) is list and 1 <= len(studies) <= 64)
    results, seen, ids = [], set(), set()
    for block in studies:
        need(type(block) is dict)
        key = block.get("kind")
        need(type(key) is str and key in VERSIONS)
        extra = {"P3":" truth","P4":" with_order","P5":" flow_only"}[key]
        if key=="P4" and "clock_mode" in block:
            extra += " clock_mode"
        exact(block,"kind versions condition attest groups"+extra)
        versions = block["versions"]
        just_flow = key=="P5" and block["flow_only"] is True
        exact(versions, "protocol clock attribution" if just_flow else VERSIONS[key])
        need(all(type(v) is str and re.fullmatch("v[0-9]{4}",v) for v in versions.values()))
        mode = block["condition"]
        need(mode in MODES[key].split())
        clock_mode = block.get("clock_mode","utc")
        need(clock_mode in ("utc","pair"))
        sid = (key, mode, tuple(sorted(versions.items())), clock_mode)
        need(sid not in seen)
        seen.add(sid)
        attest(block["attest"], "paired_tags verified_quiet" if just_flow else ASSURE[key])
        groups = block["groups"]
        need(type(groups) is list and 0 < len(groups) <= MAX_ROWS)
        for r in groups:
            need(type(r) is dict and type(r.get("group")) is int and 1 <= r["group"] <= 9999999)
            need(r["group"] not in ids)
            ids.add(r["group"])
            need(len(ids)<=MAX_ROWS)
        metrics = {"P3":p3,"P4":p4,"P5":p5}[key](block)
        if metrics is not None:
            results.append(dict(kind=key,condition=mode,versions=versions,
                                independent_groups=len(groups),metrics=metrics))
    return dict(schema=VERSION,purpose=data["purpose"],status="LOCAL_DRAFT_REVIEW_REQUIRED",
                omission_policy="Small slices omitted. Never combine with overlapping releases.",
                studies=sorted(results,key=lambda x:json.dumps(x,sort_keys=True)))


def unique_pairs(items):
    result = {}
    for k,v in items:
        need(k not in result)
        result[k] = v
    return result


def score_literal(token):
    # Keep the decimal supplied by the custodian through the support checks.
    # Bound expansion before forming any exact rational denominator.
    need(len(token) <= 4096)
    try:
        value = Decimal(token)
    except InvalidOperation as exc:
        raise Invalid("invalid aggregate") from exc
    need(value.is_finite() and abs(value.as_tuple().exponent) <= 4096)
    return value


def load(path):
    need(path.is_file() and not path.is_symlink())
    with path.open("rb") as f:
        blob = f.read(MAX_BYTES+1)
    need(0<len(blob)<=MAX_BYTES)
    return json.loads(blob.decode("utf-8"), object_pairs_hook=unique_pairs, parse_float=score_literal,
                      parse_constant=lambda _: need(False))


def main():
    parser = argparse.ArgumentParser(description="Review-only group summaries, offline")
    parser.add_argument("input",type=Path)
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    try:
        result = report(load(args.input))
        body = json.dumps(result,sort_keys=True,allow_nan=False,indent=2)+"\n"
    except (ValueError,TypeError,KeyError,RecursionError,OverflowError,OSError):
        print("Input rejected. Check local schema, support and permissions.",file=sys.stderr)
        return 2
    try:
        with open(args.output,"x",encoding="utf-8",newline="\n",
                  opener=lambda p,flags:os.open(p,flags,0o600)) as f:
            f.write(body)
    except OSError:
        print("Cannot create a new local draft. Use an unused writable path.",file=sys.stderr)
        return 3
    print("Local draft only. Check omissions and disclosure risks before any release.")
    return 0


if __name__=="__main__":
    sys.exit(main())
