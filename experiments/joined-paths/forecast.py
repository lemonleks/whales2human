"""Start-history forecasts conditional on frozen openings. No end times on a test view."""
import importlib.util
import math
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from events import EXP, DATES, parent, raw, write

ORDER = "106 114 119 061 078 085 090 091 097 100 103 115 134".split()
BLOCKS = (("119",), ("078",), ("090", "091"))
EPS = 1e-12


def module():
    spec = importlib.util.spec_from_file_location("duration", EXP / "after-overlap/duration-risk.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def training(folder):
    mod = module()
    score = mod.score
    original = score.checked
    score.checked = lambda target, name: original(folder / "retag.csv", name)
    codas, _ = score.read_s19a(folder)
    score.mark_disputed(codas)
    keep = mod.deduplicate([c for c in codas if c.tag in mod.VIEWS])
    groups = defaultdict(list)
    for c in keep:
        groups[c.date, c.tag, c.rec].append(c)
    anchors = []
    for _, group in sorted(groups.items()):
        rec = score.Recording(group)
        anchors += score.anchors(rec, Counter())
    return score, keep, anchors


def fit(train, codes):
    score, keep, anchors = train
    calls = [c for c in keep if c.date in codes]
    cases = [k for k in anchors if k.date in codes]
    counts = [sum(c.focal == f and c.clean and not c.disputed for c in calls) for f in (1, 0)]
    plain = [k for k in cases if k.cue == 0]
    risk = sum(k.wait for k in plain)
    clock = None
    if risk and all(any(c.focal == f and c.clean and not c.disputed and c.prev is not None
                        and c.prev <= 15 for c in calls) for f in (1, 0)):
        clock = score.Clocks(calls, cases)
    return clock, dict(training=" ".join(codes), clean_W=counts[0], clean_C=counts[1],
                       plain=len(plain), exposure=f"{risk:.6f}", fitted=int(clock is not None))


def readings(folder):
    stream = defaultdict(list)
    for line, row in enumerate(raw(folder / "retag.csv"), 2):
        t, f = parent.number(row["TsTo"]), parent.number(row["Focal"])
        if t is not None and f in (0, 1):
            voice = "W" if f else "C" + str(row["Whale"]).strip()
            stream[row["Tag"].strip(), row["REC"].strip()].append((t, line, int(1 - f), voice))
    return {i: (t, sorted_group) for g in stream.values() for sorted_group in [sorted(g)]
            for t, i, _, _ in g}


def history(stream, now, opener, joiner):
    prefix = [r for r in stream if r[0] <= now]
    by_line = {i: c for t, i, c, _ in prefix}
    if opener not in by_line or joiner not in by_line or by_line[opener] == by_line[joiner]:
        return None
    voices = defaultdict(list)
    for t, _, cls, name in prefix:
        voices[cls, name].append(t)
    runners = []
    for (cls, _), ts in voices.items():
        age = float(now - ts[-1])
        if age <= 30:
            gap = float(ts[-1] - ts[-2]) if len(ts) >= 2 else None
            runners.append((cls, age, gap, None))
    return sorted(runners, key=lambda a: a[:2]), by_line[joiner], prefix[-1][2]


def predict(clock, inputs):
    runners, joining, recent = inputs
    try:
        p = clock.race(runners)
    except ZeroDivisionError:
        p = .5
    p = max(.01, min(.99, p))
    def shift(c):
        return p / (2 - p) if c else 2 * p / (1 + p)
    return (p, shift(joining), shift(recent), joining, recent)


def issue(folder, opening_ids):
    parent.inputs(folder)
    train, inputs = training(folder), readings(folder)
    fits, predictions = [], {}
    for kind in ("other", "earlier"):
        for block in BLOCKS:
            codes = [d for d in ORDER if d not in block] if kind == "other" else ORDER[:ORDER.index(block[0])]
            clock, meta = fit(train, codes)
            fold = dict(fit=kind, test=" ".join(block), **meta)
            selected = [(op, j, code) for op, j, code in opening_ids if code in block]
            issued = 0
            for op, j, day in selected:
                t, stream = inputs[op]
                before = history(stream, t + 1, op, j)
                if clock is None or before is None:
                    continue
                cut = [v for v in stream if v[0] <= t + 1]
                changed = cut + [(t + D("1.000001"), -1, 1, "X"), (t + D(2), -2, 0, "W")]
                value = predict(clock, before)
                assert all(value == predict(clock, history(v, t + 1, op, j)) for v in (cut, changed))
                predictions[kind, op] = (day, value)
                issued += 1
            fits.append(dict(**fold, panel=len(selected), issued=issued, abstained=len(selected)-issued))
    return predictions, fits


def labels(row, choice, decoy):
    if choice == "reference":
        return row["ref_class"]
    if choice == "no_decoy":
        return row["local" if int(row["opener"]) in decoy else "joiner"]
    return row[choice]


def lost(p, y):
    return -math.log2(p if y else 1 - p)


def robust(qs, y):
    # q and y have already been weighted across dates or openings.
    def gain(b):
        return -b*y - sum(w*math.log1p(q*math.expm1(-b)) for w, q in qs)
    slope = sum(w*q for w, q in qs) - y
    if slope <= EPS:
        return slope, "none"
    if gain(60) > 0:
        return slope, ">60"
    a, b = 0., 60.
    for _ in range(80):
        m = (a + b) / 2
        if gain(m) > 0:
            a = m
        else:
            b = m
    return slope, f"{(a+b)/2:.10f}"


def scores(rows, pooled):
    counts = Counter(d for d, pred, credit in rows)
    sums = defaultdict(float)
    qs, y_max = [], 0.
    unknown = changed = 0
    for d, (p, q, r, joining, recent), credit in rows:
        w = 1 / (len(rows) if pooled else len(counts)*counts[d])
        ys = [int(x == "C") for x in credit]
        qs.append((w, p if joining else 1 - p))
        y_max += w * int(joining in ys)
        changed += int(joining != recent)
        unknown += len(ys) == 2
        for key, base, candidate in (("saved", p, q), ("over_recent", r, q)):
            values = [lost(base, a) - lost(candidate, a) for a in ys]
            sums[key + "_low"] += w*min(values)
            sums[key + "_high"] += w*max(values)
        for key, pred in (("clock", p), ("order", q), ("last", r)):
            sums[key] += w*lost(pred, ys[0])
    slope, crossing = robust(qs, y_max)
    return dict(n=len(rows), dates=len(counts), unknown=unknown, different=changed,
                **{k: f"{v:.10f}" if k not in ("clock", "order", "last") or not unknown else ""
                   for k, v in sums.items()}, derivative=f"{slope:.10f}", zero_b=crossing)


def scopes(rows):
    for name in ("dates", "pooled", "mutual"):
        yield name, [r for r in rows if name != "mutual" or r["mutual"] == "1"]
    for date in DATES:
        yield "only_" + date, [r for r in rows if r["day"] == DATES[date]]
        yield "omit_" + date, [r for r in rows if r["day"] != DATES[date]]
    yield "omit_090_091", [r for r in rows if r["day"] not in (DATES["090"], DATES["091"])]


def main(folder, dest):
    cases = raw(dest / "endpoints.csv")
    dates = {date: code for code, date in DATES.items()}
    keys = [(int(r["opener"]), int(r["ref_join"]), dates[r["day"]]) for r in cases]
    predictions, fits = issue(folder, keys)
    write(dest / "fits.csv", fits)
    printed = [dict(fit=k, opener=i, day=d, clock=f"{p:.16f}", order=f"{o:.16f}", last=f"{l:.16f}",
                    joiner="WC"[j], recent="WC"[c])
               for (k, i), (d, (p, o, l, j, c)) in sorted(predictions.items())]
    write(dest / "issued.csv", printed)
    failed = {int(r["opener"]) for r in raw(dest / "identity.csv") if r["no_decoy"] == "0"}
    out = []
    for fit_name in ("other", "earlier"):
        for field in ("reference", "joiner", "local", "strict", "no_decoy"):
            for name, group in scopes(cases):
                data = [(*predictions[fit_name, int(r["opener"])], labels(r, field, failed))
                        for r in group if (fit_name, int(r["opener"])) in predictions]
                if not data:
                    continue
                result = scores(data, name == "pooled")
                out.append(dict(fit=fit_name, endpoint=field, scope=name, **result))
                if name == "dates":
                    print(fit_name, field, result["n"], result["different"], result["saved_low"],
                          result["saved_high"], result["over_recent_low"], result["derivative"], result["zero_b"])
    write(dest / "forecast.csv", out)
    print("Predictions", len(printed), "summaries", len(out))


if __name__ == "__main__":
    main(*(Path(x) for x in sys.argv[1:]))
