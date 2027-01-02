#!/usr/bin/env python3
"""Second route: its own reader and its own statistics for the numbers that decide, compared with results.json.

The repaired tables are written by tools/try_faults.py (T-5294). No study program is imported. The
score.py of this folder is, but only for its list of repairs.

    python3 -I experiments/s19a-faults-own-studies/check.py --data S19A.csv
"""
import argparse
import ast
import csv
import hashlib
import importlib.util
import json
import math
import os
import random
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PAIRS = ROOT / "tools/coda-pairs.csv"
SEED = 20270102


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def attached_until():
    """tag -> second at which it came off, from tools/s06.py END"""
    for node in ast.parse((ROOT / "tools/s06.py").read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "END":
            return {"sw" + k.split("_")[1]: v for k, v in ast.literal_eval(node.value).items()}
    raise SystemExit("no END in tools/s06.py")


def day(text):
    d, m, y = text.strip().replace("מרץ", "03").replace("מאי", "05").split("-")
    return f"{y}-{int(m):02d}-{int(d):02d}"


def read(data, pairs):
    """rows of the table, and the lines that repeat a coda of another tag"""
    rows = []
    with open(data, encoding="utf-8", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            n = int(float(r["nClicks"]))
            rows.append(dict(line=line, tag=r["Tag"], rec=r["REC"].strip(), date=day(r["Date"]), t=float(r["TsTo"]), d=float(r["Duration"]), n=n,
                             focal=int(float(r["Focal"])) if r["Focal"].strip() else None, whale=r["Whale"].strip(), bout=r["Bout"].strip(),
                             num=int(float(r["codaNUM2018"])), type=r["guy_coda_type"].strip(),
                             icis=[float(r[f"ICI{k}"] or 0) for k in range(1, min(n, 41))]))
    second = set()
    with open(pairs, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["table"] == "S19A":
                second.add(int(r["click_twice"] or 0) or max(int(r["line"]), int(r["other_line"])))
    listed = []
    with open(pairs, encoding="utf-8", newline="") as f:
        listed = [(int(r["line"]), int(r["other_line"]), int(r["click_twice"] or 0)) for r in csv.DictReader(f) if r["table"] == "S19A"]
    return rows, second, listed


def grouped(items, key):
    out = defaultdict(list)
    for x in items:
        out[key(x)].append(x)
    return out


def centred(values):
    mean = sum(values) / len(values)
    return [v - mean for v in values]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def without(column, others):
    """column minus its projection on the others (modified Gram-Schmidt, dependent columns dropped)"""
    basis = []
    for c in (*others, column):
        v = list(c)
        for q in basis:
            k = dot(q, v)
            v = [x - k * y for x, y in zip(v, q)]
        if c is column:
            return v
        size = math.sqrt(dot(v, v))
        if size > 1e-8:
            basis.append([x / size for x in v])


def convergence(rows, second, listed):
    """T-5001: slope and one-sided p in the primary and the two sensitivities"""
    end, at = attached_until(), {r["line"]: r for r in rows}
    key = lambda r: (r["tag"], round(r["t"], 6), r["n"], r["num"])
    behind, both = set(), set()
    for a, b, click in listed:
        gone = click or max(a, b)
        if at[a]["focal"] == 1 and at[b]["focal"] == 1:
            behind.add(key(at[gone]))
            both |= {key(at[a]), key(at[b])}
    drop = {"primary": lambda r: r["focal"] == 1 and key(r) in behind, "drop both": lambda r: r["focal"] == 1 and key(r) in both,
            "drop second tag": lambda r: r["line"] in second}
    out = {}
    for name, gone in drop.items():
        kept = []
        for r in sorted((r for r in rows if r["n"] >= 2 and r["d"] > 0 and r["bout"] and r["t"] < end.get(r["tag"], math.inf) and not gone(r)),
                        key=lambda r: (r["tag"], r["t"], r["line"])):
            if not any(k["tag"] == r["tag"] and r["t"] - k["t"] <= .002 and (k["n"], k["focal"]) == (r["n"], r["focal"]) for k in kept[-6:]):
                kept.append(r)
        mean = {t: sum(r["n"] for r in g) / len(g) for t, g in grouped((r for r in kept if r["focal"] == 1), lambda r: r["tag"]).items()}
        turns = []
        for (tag, _), bout in grouped(kept, lambda r: (r["tag"], r["bout"])).items():
            own = [r for r in bout if r["focal"] == 1]
            for a, b in zip(own, own[1:]):
                end_a = a["t"] + a["d"]
                between = [p for p in bout if p["focal"] == 0 and p["t"] > end_a and p["t"] + p["d"] < b["t"]]
                if 0 < b["t"] - end_a <= 20 and between:
                    p = max(between, key=lambda p: (p["t"] + p["d"], p["t"], p["line"]))
                    turns.append((tag, at[a["line"]]["date"], b["n"] - a["n"], p["n"], a["n"], a["n"] - mean[tag]))
        sessions = [g for g in grouped(turns, lambda t: t[0]).values() if len(g) > 1]
        parts = [(g[0][1], centred([t[2] for t in g]), centred([t[5] for t in g]), [t[3] for t in g], [t[4] for t in g]) for g in sessions]

        def solve(chosen, partners):
            s11 = s22 = s12 = s1y = s2y = 0.0
            for (_, y, x2, _, prev), p in zip(chosen, partners):
                x1 = centred([a - b for a, b in zip(p, prev)])
                s11, s12, s1y = s11 + dot(x1, x1), s12 + dot(x1, x2), s1y + dot(x1, y)
                s22, s2y = s22 + dot(x2, x2), s2y + dot(x2, y)
            det = s11 * s22 - s12 ** 2
            return (s22 * s1y - s12 * s2y) / det, (s11 * s2y - s12 * s1y) / det, s2y / s22

        beta = solve(parts, [p[3] for p in parts])[0]
        rng, shuffled, hits = random.Random(SEED), [list(p[3]) for p in parts], 0
        for _ in range(1000):
            for s in shuffled:
                rng.shuffle(s)
            hits += solve(parts, shuffled)[0] >= beta - 1e-15
        out[name] = (beta, (1 + hits) / 1001)
        if name == "primary":
            gains = []
            for date in sorted({p[0] for p in parts}):
                train = [p for p in parts if p[0] != date]
                b1, b2, alone = solve(train, [p[3] for p in train])
                errors = [((yy - alone * x2) ** 2, (yy - b1 * x1 - b2 * x2) ** 2) for p in parts if p[0] == date
                          for yy, x1, x2 in zip(p[1], centred([a - b for a, b in zip(p[3], p[4])]), p[2])]
                gains.append(sum(e0 - e1 for e0, e1 in errors) / len(errors))
            out["lodo"] = sum(gains) / len(gains)
    return out


def termination(rows, second, listed):
    """T-4571: both slopes, p, and whether leaving one date out keeps the sign"""
    focal_key = lambda r: (r["tag"], round(r["t"], 4), round(r["d"], 6), r["n"])
    copies = {focal_key(r) for r in rows if r["line"] in second and r["focal"] == 1}
    bad = {"", "NA", "N/A", "NAN", "NONE", "NOISE"}
    events = []
    for tag, g in grouped((r for r in rows if r["d"] > 0 and r["focal"] is not None), lambda r: r["tag"]).items():
        kept = []
        for r in sorted(g, key=lambda r: (r["t"], r["line"])):
            if kept:
                q = kept[-1]
                a, b = [x for x in r["icis"] if x > 0], [x for x in q["icis"] if x > 0]
                if r["n"] == q["n"] and (abs(r["t"] - q["t"]) <= 1e-9 and abs(r["d"] - q["d"]) <= 1e-9 or
                                         abs(r["t"] - q["t"]) <= .15 and a and len(a) == len(b) and all(abs(x - y) <= .005 for x, y in zip(a, b))):
                    continue
            kept.append(r)
        own, others = [r for r in kept if r["focal"] == 1], [r for r in kept if r["focal"] == 0]
        position = 0
        for i, r in enumerate(own):
            position = 1 if i == 0 or r["t"] - own[i - 1]["t"] > 30 else position + 1
            after = own[i + 1]["t"] if i + 1 < len(own) else math.inf
            p = next((p for p in others if p["t"] > r["t"]), None)
            if p and p["t"] - r["t"] <= 10 and p["t"] < after and focal_key(r) not in copies:
                match = None if r["type"].upper() in bad or p["type"].upper() in bad else float(r["type"] == p["type"])
                events.append((r["date"], tag, float(after - r["t"] > 30), math.log(position), {"ln_dur_partner": math.log(p["d"]), "type_match": match}))
    out = {}
    for pred in ("ln_dur_partner", "type_match"):
        strata = [g for g in grouped((e for e in events if e[4][pred] is not None), lambda e: e[1]).values() if len(g) > 1]
        parts = [(g[0][0], centred([e[2] for e in g]), centred([e[4][pred] for e in g]), centred([e[3] for e in g]), centred([e[3] ** 2 for e in g]))
                 for g in strata]

        def slope(chosen):
            y, x, a, b = ([v for p in chosen for v in p[k]] for k in (1, 2, 3, 4))
            return without(x, (a, b)), y

        resid, y = slope(parts)
        size = dot(resid, resid)
        beta = dot(resid, y) / size
        # the residual of x after the covariates, for a shuffled x: Frisch-Waugh with y residualised once
        a, b = ([v for p in parts for v in p[k]] for k in (3, 4))
        y_left = without(y, (a, b))
        q1 = [v / math.sqrt(dot(a, a)) for v in a]
        q2 = without(b, (a,))
        q2 = [v / math.sqrt(dot(q2, q2)) for v in q2]
        rng, xs, hits = random.Random(SEED), [list(p[2]) for p in parts], 0
        for _ in range(1000):
            for x in xs:
                rng.shuffle(x)
            x = [v for s in xs for v in s]
            left = dot(x, x) - dot(x, q1) ** 2 - dot(x, q2) ** 2
            hits += abs(dot(x, y_left) / left) >= abs(beta) - 1e-15
        signs = []
        for date in sorted({p[0] for p in parts}):
            r, yy = slope([p for p in parts if p[0] != date])
            signs.append(dot(r, yy) * beta > 0)
        out[pred] = (beta, (1 + hits) / 1001, all(signs))
    return out


def overlap(rows, second, listed):
    """T-4560: the three contrasts, p, and whether leaving one date out keeps the sign"""
    nums = {r["num"] for r in rows if r["line"] in second}
    kept = []
    for r in sorted(rows, key=lambda r: (r["tag"], r["t"], r["line"])):
        if not any(k["tag"] == r["tag"] and r["t"] - k["t"] < .05 and abs(r["d"] - k["d"]) < .05 and
                   (k["focal"], k["whale"], k["n"]) == (r["focal"], r["whale"], r["n"]) for k in kept[-6:]):
            kept.append(r)
    others = grouped((r for r in kept if r["focal"] != 1), lambda r: r["tag"])
    strata = defaultdict(list)
    for (date, tag, _, _), g in grouped((r for r in kept if r["focal"] == 1 and r["d"] > 0), lambda r: (r["date"], r["tag"], r["bout"], r["whale"])).items():
        for a, b in zip(g, g[1:]):
            if 0 < b["t"] - a["t"] - a["d"] <= 10 and a["type"] and b["type"] and a["num"] not in nums:
                over = any(o["t"] < a["t"] + a["d"] and o["t"] + o["d"] > a["t"] for o in others[tag])
                shift = math.log(b["d"]) - math.log(a["d"])
                strata[date, tag, a["type"]].append((over, (shift, abs(shift), float(a["type"] != b["type"]))))
    mixed = [(key[0], [y for _, y in g], sum(o for o, _ in g)) for key, g in sorted(strata.items()) if 0 < sum(o for o, _ in g) < len(g)]

    def contrast(chosen, picks):
        top, weight = [0.0] * 3, 0.0
        for (_, ys, n1), pick in zip(chosen, picks):
            weight += n1 * (len(ys) - n1) / len(ys)
            for k in range(3):
                top[k] += sum(ys[i][k] for i in pick) - n1 / len(ys) * sum(y[k] for y in ys)
        return [t / weight for t in top]

    ordered = [(key[0], g) for key, g in sorted(strata.items()) if 0 < sum(o for o, _ in g) < len(g)]
    real = [[i for i, (o, _) in enumerate(g) if o] for _, g in ordered]
    seen = contrast(mixed, real)
    rng, hits = random.Random(SEED), [0] * 3
    for _ in range(2000):
        now = contrast(mixed, [rng.sample(range(len(ys)), n1) for _, ys, n1 in mixed])
        hits = [h + (abs(now[k]) >= abs(seen[k]) - 1e-15) for k, h in enumerate(hits)]
    left = []
    for date in sorted({m[0] for m in mixed}):
        keep = [i for i, m in enumerate(mixed) if m[0] != date]
        left.append(contrast([mixed[i] for i in keep], [real[i] for i in keep]))
    return {name: (seen[k], (1 + hits[k]) / 2001, all(v[k] * seen[k] > 0 for v in left))
            for k, name in enumerate(("P1_Delta_tempo", "P2_Delta_abs_tempo", "P3_Delta_switch"))}


def latency(rows, second, listed):
    """T-4553: E3b, its p, its leave-one-date-out sign, E3a and E4"""
    nums = {r["num"] for r in rows if r["line"] in second}
    pairs = []
    for tag, g in grouped(rows, lambda r: r["tag"]).items():
        g.sort(key=lambda r: (r["t"], r["num"]))
        for i, (a, b) in enumerate(zip(g, g[1:]), 1):
            gap = b["t"] - a["t"] - a["d"]
            if (not a["rec"] or not b["rec"] or a["rec"] == b["rec"]) and {a["focal"], b["focal"]} == {0, 1} and a["whale"] != b["whale"] \
                    and b["num"] not in nums and 0 < gap <= 10:
                own = [x["t"] for x in g[:i] if (x["whale"], x["focal"]) == (b["whale"], b["focal"]) and x["t"] < a["t"]
                       and (not x["rec"] or not b["rec"] or x["rec"] == b["rec"])]
                pace = own[-1] - own[-2] if len(own) > 1 else 0
                pairs.append(dict(date=b["date"], a=a["type"], b=b["type"], m=float(a["type"] == b["type"]), y=math.log(gap),
                                  pace=math.log(pace) if 0 < pace <= 30 else None))

    def design(chosen, extra=()):
        columns = [[float(p[k] == v) for p in chosen] for k in ("date", "a", "b") for v in sorted({p[k] for p in chosen})]
        columns += [[p[k] for p in chosen] for k in extra]
        return columns

    def slope(chosen, extra=()):
        m = without([p["m"] for p in chosen], design(chosen, extra))
        return dot(m, [p["y"] for p in chosen]) / dot(m, m), m

    beta, m = slope(pairs)
    size = dot(m, m)
    rng, hits, y = random.Random(SEED), 0, [p["y"] for p in pairs]
    blocks = list(grouped(range(len(pairs)), lambda i: pairs[i]["date"]).values())
    for _ in range(2000):
        now = list(y)
        for block in blocks:
            values = [y[i] for i in block]
            rng.shuffle(values)
            for i, v in zip(block, values):
                now[i] = v
        hits += abs(dot(m, now) / size) >= abs(beta)
    left = [slope([p for p in pairs if p["date"] != d])[0] for d in sorted({p["date"] for p in pairs})]
    top = weight = 0.0
    for g in grouped(pairs, lambda p: (p["date"], p["b"])).values():
        one, zero = [p["y"] for p in g if p["m"]], [p["y"] for p in g if not p["m"]]
        if one and zero:
            w = len(one) * len(zero) / len(g)
            top, weight = top + w * (sum(one) / len(one) - sum(zero) / len(zero)), weight + w
    return {"E3b": beta, "p": (1 + hits) / 2001, "LODO sign": all(v * beta > 0 for v in left), "E3a": top / weight,
            "E4": slope([p for p in pairs if p["pace"] is not None], ("pace",))[0]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", required=True)
    data = Path(ap.parse_args().data).resolve()
    tool = module("t5294_try_faults", ROOT / "tools/try_faults.py")
    if hashlib.sha256(data.read_bytes()).hexdigest() != tool.SHA:
        sys.exit("This is not the pinned S19A table.")
    result = json.loads((HERE / "results.json").read_text(encoding="utf-8"))
    score = module("s19a_faults_repairs", HERE / "score.py")                      # only for the list of repairs
    table = tool.Table([str(data)])
    names = {"published": [], **score.repairs(tool.changes(table.rows))}
    bad, checked = [], 0

    def number(label, mine, theirs):
        nonlocal checked
        checked += 1
        if abs(mine - theirs) > 1e-9:
            bad.append(f"{label}: {mine} here, {theirs} in results.json")

    def side(label, mine, theirs):
        nonlocal checked
        checked += 1
        if mine != theirs:
            bad.append(f"{label}: {mine} here, {theirs} in results.json")

    for name, changes in names.items():
        with tempfile.TemporaryDirectory() as folder:
            swap = table.write(changes, folder)[0] if changes else {}
            loaded = read(swap.get(str(data), data), swap.get(os.path.realpath(PAIRS), PAIRS))
        study = {s: (v["published"] if name == "published" else v["repairs"][name]) for s, v in result["studies"].items()}
        five, four, six, three = (study[s] for s in ("T-5001", "T-4571", "T-4560", "T-4553"))
        c = convergence(*loaded)
        number(f"{name} T-5001 beta", c["primary"][0], five["headline"]["beta_conv"][0])
        number(f"{name} T-5001 LODO gain", c["lodo"], five["also"]["lodo_delta_mse"])
        side(f"{name} T-5001 p<.025", c["primary"][1] < .025, five["conditions"]["p<.025"])
        for k in ("drop both", "drop second tag"):
            side(f"{name} T-5001 {k} sign", c[k][0] > 0, five["conditions"][f"{k} beta>0"])
            side(f"{name} T-5001 {k} p<.05", c[k][1] < .05, five["conditions"][f"{k} p<.05"])
        for pred, (beta, p, keeps) in termination(*loaded).items():
            number(f"{name} T-4571 {pred}", beta, four["headline"][pred][0])
            side(f"{name} T-4571 {pred} p<.025", p < .025, four["conditions"][f"{pred} p<.025"])
            side(f"{name} T-4571 {pred} LODO sign", keeps, four["conditions"][f"{pred} LODO sign"])
        for est, (value, p, keeps) in overlap(*loaded).items():
            number(f"{name} T-4560 {est}", value, six["headline"][est][0])
            side(f"{name} T-4560 {est} p<.0167", p < .05 / 3, six["conditions"][f"{est[:2]} p<.0167"])
            side(f"{name} T-4560 {est} LODO sign", keeps, six["conditions"][f"{est[:2]} LODO sign"])
        x = latency(*loaded)
        for k, theirs in (("E3b", three["headline"]["E3b_adj"][0]), ("E3a", three["also"]["E3a"]), ("E4", three["also"]["E4"])):
            number(f"{name} T-4553 {k}", x[k], theirs)
        side(f"{name} T-4553 p<=.05", x["p"] <= .05, three["conditions"]["p<=.05"])
        side(f"{name} T-4553 LODO sign", x["LODO sign"], three["conditions"]["LODO sign"])
        print(name, "done", flush=True)
    print(f"{checked} comparisons, {len(bad)} differ")
    for line in bad:
        print(line)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
