"""Retrospective T-380 replay: match to the preceding shape and time to a marked return.

S01 roles are local annotations; S05 labels encode overlap order only.
See match_latency_audit.py for the separate forward decision and checks.
"""
import argparse
import csv
import hashlib
import math
from collections import defaultdict
from pathlib import Path

DEV = dict(zip(
    "106a 114b 119b 061b 078a 085a 090b".split(),
    "20140416 20140424 20140429 20150302 20150319 20150326 20150331".split()))
ALT = {"106a": "106b", "114b": "114a", "119b": "119a", "078a": "078b", "090b": "090a"}
LATER = dict(zip(
    "091 097 100 115 133 134".split(),
    "20150401 20150407 20150410 20160424 20160512 20160513".split()))
TAG_DATE = {
    "106a": "20140416", "106b": "20140416",
    "114a": "20140424", "114b": "20140424",
    "119a": "20140429", "119b": "20140429",
    "061b": "20150302",
    "078a": "20150319", "078b": "20150319", "078c": "20150319",
    "085a": "20150326", "090a": "20150331", "090b": "20150331",
    "091a": "20150401", "091b": "20150401", "097a": "20150407",
    "100a": "20150410", "100b": "20150410", "115b": "20160424",
    "133a": "20160512", "133b": "20160512", "134a": "20160513",
}
SHA = {
    "S01/sperm-whale-dialogues.csv":
        "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "S05/Haifa_annotations.csv":
        "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7",
}
FEATURES = [
    "log_prev_interval", "pbb_missing",
    "log_elapsed_silence",
    "log_prev_reply", "prev_reply_missing",
    "b_codas_30", "all_codas_10",
    "a_clicks", "a_log_duration", "a_log_mean_ici",
    "share_type_A", "share_type_PB",
    "b_switch",
]
LAM = 1.0
MARGIN = 0.5
HORIZON = 10.0
MAX_AGE = 30.0
N_ROT = 999


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_s01(root):
    given = Path(root)
    path = given if given.is_file() else given / "S01/sperm-whale-dialogues.csv"
    if sha256(path) != SHA["S01/sperm-whale-dialogues.csv"]:
        raise SystemExit("S01 checksum mismatch")
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def read_s05(path):
    path = Path(path)
    if sha256(path) != SHA["S05/Haifa_annotations.csv"]:
        raise SystemExit("S05 checksum mismatch")
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


class Coda:
    __slots__ = ("row", "role", "start", "gaps", "n", "end", "ok")

    def __init__(self, row, role, start, gaps):
        self.row = row
        self.role = role
        self.start = start
        self.gaps = gaps
        self.n = len(gaps) + 1
        self.end = start + sum(gaps)
        self.ok = 3 <= self.n <= 12 and all(0.02 <= g <= 1.5 for g in gaps)


def ctype(c, secondary):
    if not secondary:
        return c.n
    g = sorted(c.gaps)
    med = g[len(g) // 2] if len(g) % 2 else (g[len(g) // 2 - 1] + g[len(g) // 2]) / 2
    big = max(c.gaps)
    return (c.n, "R" if big <= 1.5 * med else c.gaps.index(big) + 1)


def duplicate_rows(rows, *, usable_only=False):
    """Rows on different tags of the same day with equal length and gaps within 2 ms."""
    by_day = defaultdict(list)
    for i, r in enumerate(rows):
        tag = r["REC"][2:6]
        day = TAG_DATE.get(tag)
        n = int(r["nClicks"])
        if day is None or n < 2:
            continue
        gaps = [float(r[f"ICI{k}"]) for k in range(1, n)]
        if usable_only and not Coda(i + 2, r["Whale"], 0, gaps).ok:
            continue
        by_day[day].append((tag, i + 2, n, gaps))
    dup = set()
    for entries in by_day.values():
        for i in range(len(entries)):
            t1, r1, n1, g1 = entries[i]
            for j in range(i + 1, len(entries)):
                t2, r2, n2, g2 = entries[j]
                if t1 != t2 and n1 == n2 and all(abs(a - b) <= 0.002 for a, b in zip(g1, g2)):
                    dup.add(r1)
                    dup.add(r2)
    return dup


def s01_groups(rows, tags):
    """tags: {tag: (group, date)}. Returns {(group, date, rec): [Coda]}."""
    recs = defaultdict(list)
    for i, r in enumerate(rows):
        tag = r["REC"][2:6]
        if tag not in tags:
            continue
        n = int(r["nClicks"])
        gaps = [float(r[f"ICI{k}"]) for k in range(1, n)]
        recs[tags[tag] + (r["REC"],)].append(
            Coda(i + 2, r["Whale"], float(r["TsTo"]), gaps))
    return recs


def later_tags(rows):
    counts = defaultdict(int)
    for r in rows:
        counts[r["REC"][2:6]] += 1
    out = {}
    for day, date in LATER.items():
        cand = [(counts[t], t) for t in counts if t[:3] == day]
        if not cand:
            continue
        best = max(cand)[1]
        out[best] = ("later", date)
    return out


def haifa_groups(rows):
    recs = defaultdict(list)
    for i, r in enumerate(rows):
        gaps = [float(r[f"ICI{k}"]) for k in range(1, 40) if float(r[f"ICI{k}"]) > 0]
        recs[("haifa", "20230708", r["Recording"])].append(
            Coda(i + 2, r["SegmentWhale"], float(r["TfS"]), gaps))
    return recs


def previous_other(codas, role, t_end):
    cand = [c for c in codas if c.role != role and c.end <= t_end]
    return max(cand, key=lambda c: (c.end, c.row)) if cand else None


def history(codas, ca, pb, pbb, shape, variant="closed"):
    """Baseline inputs for a fixed cue and role. No outcome argument.

    The original replay did not check that the older row Q had ended.
    The forward forecast always uses 'closed' and drops unfinished Q.
    """
    u = ca.end
    if variant == "closed" and pbb is not None and pbb.end > u:
        pbb = None
    usable = (pbb is not None and pbb.ok and pb.start > pbb.start and
              (variant == "older Q" or pb.start - pbb.start <= MAX_AGE))
    switch = (float(ctype(pbb, shape) != ctype(pb, shape)) if usable
              else (0.0 if variant == "switch zero" else 0.5))
    prev = previous_other(codas, pb.role, pb.start)
    missing = prev is None or (variant != "raw uncapped" and pb.start - prev.end > HORIZON)
    delay = HORIZON if missing else pb.start - prev.end
    recent = [c for c in codas if u - 120 <= c.end <= u]
    types = [ctype(c, shape) for c in recent if c.ok]

    def share(c):
        return (types.count(ctype(c, shape)) + 0.5) / (len(types) + 1)

    return [
        math.log(pb.start - pbb.start if usable else MAX_AGE), float(not usable),
        math.log(max(1e-3, u - pb.end)),
        delay if variant in ("raw", "raw uncapped") else math.log(max(1e-3, delay)),
        float(missing),
        math.log1p(sum(c.role == pb.role and c.end >= u - 30 for c in recent)),
        math.log1p(sum(c.end >= u - 10 for c in recent)), float(ca.n),
        math.log(max(1e-3, u - ca.start)),
        math.log(max(1e-3, sum(ca.gaps) / len(ca.gaps))),
        share(ca), share(pb), switch,
    ]


def make_opportunities(recs, secondary, dup=frozenset(), *, variant="original"):
    out, abst = [], defaultdict(int)
    for key, codas in sorted(recs.items()):
        codas = sorted(codas, key=lambda c: (c.start, c.row))
        by_role = defaultdict(list)
        for c in codas:
            by_role[c.role].append(c)

        for x in codas:
            if not x.ok:
                abst["X ineligible"] += 1
                continue
            mine = by_role[x.role]
            k = mine.index(x)
            if k == 0:
                abst["first coda of role"] += 1
                continue
            pb = mine[k - 1]
            if not pb.ok or x.start - pb.start > MAX_AGE:
                abst["no P_B"] += 1
                continue
            prior = [c for c in codas if c.role != x.role and c.end <= x.start - MARGIN]
            if not prior:
                abst["no cue"] += 1
                continue
            ca = max(prior, key=lambda c: (c.end, c.row))
            if not ca.ok or ca.start <= pb.end or x.start - ca.end > HORIZON:
                abst["cue timing"] += 1
                continue
            if any(c is not x and x.start - MARGIN <= c.start < x.start for c in codas):
                abst["start inside margin"] += 1
                continue
            mine_a = by_role[ca.role]
            j = mine_a.index(ca)
            pa = mine_a[j - 1] if j else None
            if pa is None or not pa.ok or pa.end > ca.start or ca.start - pa.start > MAX_AGE:
                abst["no P_A"] += 1
                continue
            if any(c.row in dup for c in (pb, ca, x, pa)):
                abst["duplicate view"] += 1
                continue
            pbb = mine[k - 2] if k >= 2 else None
            ta, tp = ctype(ca, secondary), ctype(pb, secondary)
            latency = x.start - ca.end
            out.append({
                "date": key[1], "rec": key[2], "group": key[0],
                "rows": (pbb.row if pbb is not None else None, pb.row, pa.row, ca.row, x.row),
                "latency": latency, "y": math.log(latency),
                "match": float(ta == tp), "type_A": ta, "type_PB": tp,
                "features": history(codas, ca, pb, pbb, secondary, variant),
                "late_q": pbb is not None and pbb.end > ca.end,
            })
    return out, abst


# Linear ridge. Only the standardization and penalty follow type_switch.py.

def solve(a, b):
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(m[r][i]))
        m[i], m[p] = m[p], m[i]
        if abs(m[i][i]) < 1e-14:
            m[i][i] = 1e-14
        for r in range(n):
            if r != i:
                q = m[r][i] / m[i][i]
                m[r] = [u - q * v for u, v in zip(m[r], m[i])]
    return [m[i][n] / m[i][i] for i in range(n)]


def fit(rows, cue=None):
    """Fit on raw feature rows plus any cue, standardizing on these rows only."""
    raw = [o["features"] + ([o[cue]] if cue else []) for o in rows]
    y = [o["y"] for o in rows]
    k = len(raw[0])
    mu = [sum(r[j] for r in raw) / len(raw) for j in range(k)]
    sd = [math.sqrt(sum((r[j] - mu[j]) ** 2 for r in raw) / len(raw)) or 1.0
          for j in range(k)]
    z = [[1.0] + [(r[j] - mu[j]) / sd[j] for j in range(k)] for r in raw]
    d = k + 1
    g = [[sum(z[i][a] * z[i][b] for i in range(len(z))) + (LAM if a == b and a else 0.0)
          for b in range(d)] for a in range(d)]
    rhs = [sum(z[i][a] * y[i] for i in range(len(z))) for a in range(d)]
    w = solve(g, rhs)
    return w, mu, sd


def predict(model, rows, cue=None):
    w, mu, sd = model
    out = []
    for o in rows:
        raw = o["features"] + ([o[cue]] if cue else [])
        z = [1.0] + [(raw[j] - mu[j]) / sd[j] for j in range(len(raw))]
        out.append(sum(a * b for a, b in zip(w, z)))
    return out


def mse(pred, rows):
    return sum((p - o["y"]) ** 2 for p, o in zip(pred, rows)) / len(rows)


def score_lodo(ops, cue="match", predictions=None):
    """Leave-one-date-out scores, optionally collecting out-of-fold predictions."""
    per_date = {}
    for d in sorted({o["date"] for o in ops}):
        train = [o for o in ops if o["date"] != d]
        test = [o for o in ops if o["date"] == d]
        base = predict(fit(train), test)
        full = predict(fit(train, cue), test, cue)
        if predictions is not None:
            predictions.extend(zip(test, base, full))
        eb, ef = mse(base, test), mse(full, test)
        per_date[d] = (eb, ef, eb - ef, len(test))
    return per_date


def date_gain_summary(per_date):
    gains = [v[2] for v in per_date.values()]
    mean_gain = sum(gains) / len(gains) if gains else float("nan")
    return mean_gain, gains


def signflip_two_sided(gains):
    n = len(gains)
    obs = abs(sum(gains))
    hits = 0
    for signs in _signs(n):
        if abs(sum(s * g for s, g in zip(signs, gains))) >= obs - 1e-15:
            hits += 1
    return hits / (2 ** n)


def _signs(n):
    if n == 0:
        yield ()
        return
    for s in _signs(n - 1):
        yield s + (1,)
        yield s + (-1,)


def _prepare_folds(ops):
    """Precompute baseline-standardized designs and errors for each held-out date."""
    dates = sorted({o["date"] for o in ops})
    by_date = {d: [i for i, o in enumerate(ops) if o["date"] == d] for d in dates}
    folds = []
    for d in dates:
        tr = [i for i, o in enumerate(ops) if o["date"] != d]
        te = by_date[d]
        raw = [ops[i]["features"] for i in tr]
        ytr = [ops[i]["y"] for i in tr]
        yte = [ops[i]["y"] for i in te]
        k = len(raw[0])
        mu = [sum(r[j] for r in raw) / len(raw) for j in range(k)]
        sd = [math.sqrt(sum((r[j] - mu[j]) ** 2 for r in raw) / len(raw)) or 1.0
              for j in range(k)]
        ztr = [[1.0] + [(r[j] - mu[j]) / sd[j] for j in range(k)] for r in raw]
        zte_raw = [[ops[i]["features"][j] for j in range(k)] for i in te]
        zte = [[1.0] + [(r[j] - mu[j]) / sd[j] for j in range(k)] for r in zte_raw]
        d0 = k + 1
        g0 = [[sum(ztr[i][a] * ztr[i][b] for i in range(len(ztr))) +
               (LAM if a == b and a else 0.0) for b in range(d0)] for a in range(d0)]
        b0 = [sum(ztr[i][a] * ytr[i] for i in range(len(ztr))) for a in range(d0)]
        wb = solve(g0, b0)
        base_mse = sum((sum(a * b for a, b in zip(zte[i], wb)) - yte[i]) ** 2
                       for i in range(len(te))) / len(te)
        folds.append({"date": d, "tr": tr, "te": te, "ztr": ztr, "zte": zte,
                      "ytr": ytr, "yte": yte, "g0": g0, "b0": b0, "k": d0,
                      "base_mse": base_mse})
    return folds


def _fold_full_mse(fold, vals, lam=LAM):
    tr, te, ztr, zte, ytr, yte = (fold[k] for k in ("tr", "te", "ztr", "zte", "ytr", "yte"))
    mtr = [vals[i] for i in tr]
    mu = sum(mtr) / len(mtr)
    sd = math.sqrt(sum((v - mu) ** 2 for v in mtr) / len(mtr)) or 1.0
    zt = [(v - mu) / sd for v in mtr]
    zs = [(vals[i] - mu) / sd for i in te]
    d0 = fold["k"]
    c = [sum(ztr[i][a] * zt[i] for i in range(len(tr))) for a in range(d0)]
    s = sum(v * v for v in zt) + lam
    g = [fold["g0"][a][:] + [c[a]] for a in range(d0)] + [c + [s]]
    rhs = fold["b0"] + [sum(zt[i] * ytr[i] for i in range(len(tr)))]
    w = solve(g, rhs)
    mse_val = 0.0
    for i in range(len(te)):
        pred = sum(a * b for a, b in zip(zte[i], w[:d0])) + zs[i] * w[d0]
        mse_val += (pred - yte[i]) ** 2
    return mse_val / len(te)


def _gain_from_folds(folds, vals):
    return sum(f["base_mse"] - _fold_full_mse(f, vals) for f in folds) / len(folds)


def rotation_p(ops, cue="match", n_rot=N_ROT):
    """Within-date cyclic shifts of cue; returns observed mean gain and permutation tail."""
    folds = _prepare_folds(ops)
    vals = [o[cue] for o in ops]
    observed = _gain_from_folds(folds, vals)
    cells = {d: [i for i, o in enumerate(ops) if o["date"] == d]
             for d in sorted({o["date"] for o in ops})}
    hits = 0
    for j in range(1, n_rot + 1):
        rot = list(vals)
        for idxs in cells.values():
            n = len(idxs)
            shift = (j * n) // (n_rot + 1)
            for i, idx in enumerate(idxs):
                rot[idx] = vals[idxs[(i + shift) % n]]
        if _gain_from_folds(folds, rot) >= observed - 1e-15:
            hits += 1
    return observed, hits / n_rot


def transfer_gain(dev, target_ops, cue, group_key=None):
    """Fit on all development rows; score once on target groups (date or rec)."""
    model_b = fit(dev)
    model_f = fit(dev, cue)
    if group_key is None:
        group_key = "date"
    groups = sorted({o[group_key] for o in target_ops})
    rows = []
    for g in groups:
        cell = [o for o in target_ops if o[group_key] == g]
        eb = mse(predict(model_b, cell), cell)
        ef = mse(predict(model_f, cell, cue), cell)
        rows.append((g, len(cell), eb, ef, eb - ef))
    return rows


def median(xs):
    xs = sorted(xs)
    if not xs:
        return float("nan")
    n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def describe_ops(ops, cue, label):
    n = len(ops)
    m = sum(o[cue] for o in ops)
    print(f"[{label}] opportunities {n}; matched {int(m)} / unmatched {n - int(m)}; "
          f"dates {len({o['date'] for o in ops})}")
    for flag, name in ((1.0, "matched"), (0.0, "unmatched")):
        vals = [o["latency"] for o in ops if o[cue] == flag]
        if vals:
            print(f"[{label}] latency {name} s: median {median(vals):.4f}, "
                  f"IQR {sorted(vals)[len(vals)//4]:.4f}-{sorted(vals)[3*len(vals)//4]:.4f}, n={len(vals)}")
    for d in sorted({o["date"] for o in ops}):
        cell = [o for o in ops if o["date"] == d]
        mm = sum(o[cue] for o in cell)
        print(f"  {label} {d} n={len(cell)} matched={int(mm)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("s01_root", help="S01 CSV or directory containing S01/sperm-whale-dialogues.csv")
    ap.add_argument("--birth", metavar="CSV", help="S05 Haifa_annotations.csv, timing labels only")
    ap.add_argument("--secondary", action="store_true",
                    help="sensitivity: use click-count type definition instead of rhythm shape")
    ap.add_argument("--alt", action="store_true", help="alternate tag on five development dates")
    ap.add_argument("--no-transfer", action="store_true")
    ap.add_argument("--details", action="store_true", help="show development row IDs and both held-out log predictions")
    ap.add_argument("--rotations", type=int, default=N_ROT)
    ap.add_argument("--no-screen", action="store_true",
                    help="post hoc sensitivity: do not exclude cross-view duplicate rows")
    args = ap.parse_args()

    s01_rows = read_s01(args.s01_root)
    dup = set() if args.no_screen else duplicate_rows(s01_rows)
    print(f"S01 rows {len(s01_rows)}; cross-view duplicate rows flagged {len(dup)}")

    tags = {(ALT.get(t, t) if args.alt else t): ("dev", d) for t, d in DEV.items()}
    dev_recs = s01_groups(s01_rows, tags)
    secondary = not args.secondary
    dev_ops, abst = make_opportunities(dev_recs, secondary, dup)
    print(f"type definition: {'click count' if not secondary else 'rhythm shape'}")
    print(f"development opportunities {len(dev_ops)}; abstentions {dict(sorted(abst.items()))}")
    if not dev_ops:
        raise SystemExit("no opportunities")
    cue = "match"
    describe_ops(dev_ops, cue, "development")

    predictions = []
    per_date = score_lodo(dev_ops, cue, predictions)
    mean_gain, gains = date_gain_summary(per_date)
    print(f"LODO date-mean MSE gain {mean_gain:+.8f} (n={len(dev_ops)}); "
          f"per-date gains: " + ", ".join(f"{d}={per_date[d][2]:+.8f} (n={per_date[d][3]})"
                                          for d in sorted(per_date)))
    print(f"positive dates {sum(1 for g in gains if g > 0)}/{len(gains)}; "
          f"two-sided sign-flip p={signflip_two_sided(gains):.4f}")
    big = max(per_date, key=lambda d: per_date[d][3])
    rest = [per_date[d][2] for d in per_date if d != big]
    print(f"omit score only, no refit: {big} (n={per_date[big][3]}): mean gain of remaining "
          f"{sum(rest) / len(rest):+.8f} over {len(rest)} dates")
    model = fit(dev_ops, cue)
    ci = len(FEATURES) + 1  # cue coefficient index (after intercept + baseline features)
    print(f"full-model standardized match coefficient {model[0][ci]:+.6f}")
    # baseline and full pooled errors
    pb = predict(fit(dev_ops), dev_ops)
    pf = predict(model, dev_ops, cue)
    print(f"pooled in-sample MSE baseline {mse(pb, dev_ops):.8f} full {mse(pf, dev_ops):.8f}")

    if args.rotations:
        obs, p = rotation_p(dev_ops, cue, args.rotations)
        print(f"synchronized shifts: observed {obs:+.8f}; descriptive tail={p:.3f} over {args.rotations} within-date shifts")

    if args.details:
        for o, base, full in predictions:
            print("op", o["date"], o["rec"], *o["rows"],
                  f"lat={o['latency']:.4f}", f"match={int(o['match'])}",
                  f"types={o['type_A']}/{o['type_PB']}",
                  f"log predictions={base:.6f}/{full:.6f}",
                  f"gain={(base-o['y'])**2 - (full-o['y'])**2:+.6f}")

    if not args.no_transfer:
        later = later_tags(s01_rows)
        later_recs = s01_groups(s01_rows, later)
        later_ops, ab = make_opportunities(later_recs, secondary, dup)
        print(f"\n[sensitivity] later S01 tags: {later} | opportunities {len(later_ops)}; abstentions {dict(sorted(ab.items()))}")
        if later_ops:
            describe_ops(later_ops, cue, "later")
            tg = transfer_gain(dev_ops, later_ops, cue, "date")
            for g, n, eb, ef, gain in tg:
                print(f"  later {g} n={n} MSE base {eb:.6f} full {ef:.6f} gain {gain:+.6f}")
            print(f"  later summary: mean date gain {sum(x[4] for x in tg) / len(tg):+.8f}; "
                  f"positive dates {sum(1 for x in tg if x[4] > 0)}/{len(tg)}")
        if args.birth:
            birth_rows = read_s05(args.birth)
            birth_recs = haifa_groups(birth_rows)
            birth_ops, ab2 = make_opportunities(birth_recs, secondary, frozenset())
            print(f"\n[timing labels only, #159] S05 birth: opportunities {len(birth_ops)}; abstentions {dict(sorted(ab2.items()))}")
            if birth_ops:
                describe_ops(birth_ops, cue, "timing labels")
                tg = transfer_gain(dev_ops, birth_ops, cue, "rec")
                for g, n, eb, ef, gain in tg:
                    print(f"  birth {g} n={n} MSE base {eb:.6f} full {ef:.6f} gain {gain:+.6f}")
                print(f"  birth summary: mean recording gain {sum(x[4] for x in tg) / len(tg):+.8f}; "
                      f"positive recordings {sum(1 for x in tg if x[4] > 0)}/{len(tg)}")

    # Secondary click-count definition is handled by a separate invocation with --secondary.


if __name__ == "__main__":
    main()
