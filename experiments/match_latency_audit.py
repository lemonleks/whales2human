"""T-380 review audit. See match-latency-audit.md for all decisions and splits."""
import argparse
import csv
import hashlib
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import birth_labels as birth  # #159, reconstruction without SegmentWhale
import match_latency as m

REGULAR = (5, "R")
RETAGGED = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def group(rows, key):
    out = defaultdict(list)
    for row in rows:
        out[key(row)].append(row)
    return out


def locations(rows):
    def summary(flag):
        times = [r["latency"] for r in rows if r["match"] == flag]
        return f"{len(times)}:{median(times):.6f}" if times else "0:-"
    return f"matched/unmatched n:median {summary(1)} {summary(0)}"


def compare(label, rows, *, table=False, details=False):
    dates = group(rows, lambda o: o["date"])
    if len(dates) < 2:
        print(label, len(rows), "cases: no date split")
        return {}
    pred = []
    folds = m.score_lodo(rows, predictions=pred)
    delta, gains = m.date_gain_summary(folds)
    matched = int(sum(o["match"] for o in rows))
    slope = m.fit(rows, "match")[0][-1]
    positives = sum(g > 0 for g in gains)
    verdict = ("inconclusive" if len(dates) < 5 or matched < 20 else
               "passed" if delta > 0 and slope < 0 and positives >= 5 else "failed")
    base, full = (mean(f[j] for f in folds.values()) for j in (0, 1))
    print(f"{label}: n={len(rows)} match={matched} MSE={base:.8f}/{full:.8f} "
          f"gain={delta:+.8f} positive={positives}/{len(folds)} slope={slope:+.6f} "
          f"sign tail={m.signflip_two_sided(gains):.6f} {verdict}")
    if table:
        constant = []
        for d, (b, f, gain, n) in folds.items():
            avg = mean(o["y"] for o in rows if o["date"] != d)
            constant.append(mean((avg - o["y"]) ** 2 for o in dates[d]))
            print(f"  {d} n={n} {locations(dates[d])} {b:.8f} {f:.8f} {gain:+.8f}")
        pooled = [sum(v[i] * v[3] for v in folds.values()) / len(rows) for i in (0, 1)]
        print(f"  constant={mean(constant):.8f} pooled held-out={pooled[0]:.8f}/{pooled[1]:.8f}",
              locations(rows))
        diffs = [(b - o['y'])**2 - (f - o['y'])**2 for o, b, f in pred]
        print("  improved/tie/worse", sum(g > 0 for g in diffs), diffs.count(0),
              sum(g < 0 for g in diffs))
        for gain, (o, b, f) in sorted(zip(diffs, pred), key=lambda z: z[0])[:None if details else 2]:
            print(f"  {o['date']} {o['rec']} rows={o['rows']} match={int(o['match'])} "
                  f"gap={o['latency']:.6f} log predictions={b:.6f}/{f:.6f} gain={gain:+.6f}")
    return folds


def type_flags(o):
    return [int(o[k] == REGULAR) for k in ("type_A", "type_PB")]


def with_types(o):
    return dict(o, features=o["features"] + type_flags(o))


def wrong_listener(rows):
    """Shift P within recordings, keeping each actual cue and history fixed."""
    cells = group(range(len(rows)), lambda i: (rows[i]["date"], rows[i]["rec"]))
    rng = random.Random(380)
    folds = m._prepare_folds(rows)
    obs = m._gain_from_folds(folds, [o["match"] for o in rows])
    gains = []
    for _ in range(999):
        vals = [None] * len(rows)
        for key in sorted(cells):
            ids = cells[key]
            shift = rng.randrange(1, len(ids)) if len(ids) > 1 else 0
            for j, i in enumerate(ids):
                other = ids[(j + shift) % len(ids)]
                vals[i] = float(rows[i]["type_A"] == rows[other]["type_PB"])
        gains.append(m._gain_from_folds(folds, vals))
    print("wrong listener: movable recordings", sum(len(v) > 1 for v in cells.values()),
          "variable P", sum(len({rows[i]['type_PB'] for i in v}) > 1 for v in cells.values()),
          "of", len(cells), f"median={median(gains):+.8f}",
          "at least observed", sum(g >= obs - 1e-15 for g in gains), "/999")


def both_views():
    data = (HERE.parent / "tools" / "coda-pairs.csv").read_bytes().replace(b"\r\n", b"\n")
    blob = f"blob {len(data)}\0".encode() + data
    if hashlib.sha1(blob).hexdigest() != "e53c56648399f475e24362a5442157bb6596e90f":
        raise SystemExit("#3074 pair list differs from the audit version")
    return {int(r[k]) for r in csv.DictReader(data.decode().splitlines())
            if r["table"] == "dialogues" for k in ("line", "other_line")}


def original(source, recs, paired, details):
    dup = m.duplicate_rows(source)
    ops, _ = m.make_opportunities(recs, True, dup)
    fits = compare("original", ops, table=True, details=details)
    print("Q unfinished at cue end", sum(o["late_q"] for o in ops))
    for d in fits:
        kept = [o for o in ops if o["date"] != d]
        print(f"omit {d} score only={mean(f[2] for k, f in fits.items() if k != d):+.8f}")
        compare(f"refit without {d}", kept)
    count, _ = m.make_opportunities(recs, False, dup)
    largest = max(fits, key=lambda d: fits[d][3])
    compare("count refit without largest", [o for o in count if o["date"] != largest])
    for variant in ("closed", "raw", "raw uncapped", "older Q", "switch zero"):
        changed, _ = m.make_opportunities(recs, True, dup, variant=variant)
        compare(variant, changed, table=variant == "raw uncapped")
    for label, flags in (("usable only", m.duplicate_rows(source, usable_only=True)),
                         ("#3074 both sides", paired)):
        filtered, _ = m.make_opportunities(recs, True, flags)
        print(label, "flagged rows", len(flags))
        compare(label, filtered)
    cells = group(ops, lambda o: tuple(type_flags(o)))
    for flags, rows in sorted(cells.items()):
        print("5R A,P", flags, "n", len(rows), "match", int(sum(o['match'] for o in rows)),
              f"mean ln={mean(o['y'] for o in rows):.6f}")
    compare("both 5R indicators", [with_types(o) for o in ops])
    by_rec = group(ops, lambda o: o["rec"])
    mixed = sum(len({o['match'] for o in rs}) == 2 for rs in by_rec.values())
    print("recordings", len(by_rec), "mixed", mixed)
    for rec, rows in sorted(by_rec.items()):
        if rows[0]['date'] == '20150319' or len(rows) == max(map(len, by_rec.values())):
            means = {int(k): round(mean(o['y'] for o in v), 6)
                     for k, v in group(rows, lambda o: o['match']).items()}
            print(rec, locations(rows), "mean ln by match", means)
    sizes = [len(rs) for rs in group(ops, lambda r: r['date']).values()
             if len({r['match'] for r in rs}) == 2]
    shifts = [tuple(j * n // 1000 for n in sizes) for j in range(1, 1000)]
    print('original varying dates: distinct offsets', len(set(shifts)),
          'unmoved', shifts.count((0,) * len(sizes)))
    wrong_listener(ops)
    return ops


def birth_check(path, train):
    """Regenerate the overlap-chain numbers before opening the label column."""
    reconstructed = birth.labels(birth.timings(path))
    source = m.read_s05(path)
    generated = [dict(r, SegmentWhale=str(reconstructed[i])) for i, r in enumerate(source, 2)]
    listed, _ = m.make_opportunities(m.haifa_groups(source), True)
    replay, _ = m.make_opportunities(m.haifa_groups(generated), True)
    equal = sum(r['SegmentWhale'] == s['SegmentWhale'] for r, s in zip(source, generated))
    if equal != len(source) or replay != listed:
        raise ValueError("S05 overlap numbers or resulting histories disagree")
    scores = m.transfer_gain(train, replay, "match", "rec")
    print(f"#159: {equal}/{len(source)} labels and {len(replay)} identical cases;",
          locations(replay), f"segment mean={mean(f[4] for f in scores):+.8f}")


def clean(recs):
    """Keep original times for retained marks; truncate the 106a recording."""
    counts = Counter()
    for key, calls in sorted(recs.items()):
        stop = 30625 if key[1] == '20140416' else math.inf
        kept = []
        for c in calls:
            if c.row in (52, 129, 3514):
                counts['known faults'] += 1
                continue
            if c.start > stop:
                counts['after tag cutoff'] += 1
                continue
            gaps, elapsed = [], 0
            for gap in c.gaps:
                elapsed += gap
                if elapsed >= .001:
                    gaps.append(elapsed)
                    elapsed = 0
            counts['removed marks'] += len(c.gaps) - len(gaps)
            new = m.Coda(c.row, c.role, c.start, gaps)
            if c.end > stop:
                new.ok, new.end = False, math.inf
            kept.append(new)
            counts['rows kept'] += 1
            counts['clicks kept'] += new.n
        if kept:
            yield key, sorted(kept, key=lambda c: (c.start, c.row)), stop
    print("cleanup", dict(counts))


def issue(calls, a, t, counts):
    """Return fixed histories keyed by role before looking for any return."""
    earlier = [c for c in calls if c.start < t]
    roles = group(earlier, lambda c: c.role)
    own = roles.pop(a.role)
    j = own.index(a)
    pa = own[j - 1] if j else None
    if not pa or pa.end > a.start or not pa.ok or a.start - pa.start > 30:
        counts['no earlier A'] += 1
        return {}
    counts['cues with history'] += 1
    offered = {}
    for role, past in roles.items():
        p = past[-1]
        if p.end >= a.start or not p.ok or t - p.start > 30:
            counts['ineligible P'] += 1
            continue
        q = past[-2] if len(past) > 1 else None
        ta, tp = m.ctype(a, True), m.ctype(p, True)
        offered[role] = with_types(dict(
            type_A=ta, type_PB=tp, match=int(ta == tp),
            features=m.history(earlier, a, p, q, True),
            rows=(q.row if q else None, p.row, pa.row, a.row)))
    return offered


def cutoff_check(calls, a, t, offered):
    # Leave starts of open rows, concealing their future length and shape.
    masked = [c if c.end < t else SimpleNamespace(start=c.start, role=c.role, row=c.row,
                                                  end=math.inf, ok=False)
              for c in calls if c.start < t]
    if issue(masked, a, t, Counter()) != offered:
        raise ValueError(f"Future marks affected row {a.row}")
    masked.extend(m.Coda(-1, r, t, [.25, .25]) for r in {c.role for c in masked} - {a.role})
    if issue(masked, a, t, Counter()) != offered:
        raise ValueError(f"Cutoff starts affected row {a.row}")


def next_mark(calls, role, u):
    return next((c for c in calls if c.role == role and u + .5 <= c.start <= u + 10), None)


def forward(recs, details=False):
    counts, issued, scored, keys = Counter(), Counter(), [], []
    for (_, date, rec), calls, stop in clean(recs):
        counts['recordings'] += 1
        for a in calls:
            t = a.end + .5
            if not a.ok or t > stop:
                counts['ineligible A'] += 1
                continue
            offered = issue(calls, a, t, counts)
            cutoff_check(calls, a, t, offered)
            counts['cutoffs checked'] += 1
            for role, o in offered.items():
                issued[date, o['match']] += 1
                x = next_mark(calls, role, a.end)
                keys.append((a.row, o['rows'][1], o['rows'][2], x.row if x else 0, o['match']))
                if details and not x:
                    print(f"  unresolved {date} {rec} rows={o['rows']} match={o['match']}")
                if x:
                    gap = x.start - a.end
                    scored.append(dict(o, date=date, rec=rec, t=t, rows=o['rows'] + (x.row,),
                                       latency=gap, y=math.log(gap)))
    encoded = ''.join('%d,%d,%d,%d,%d\n' % key for key in sorted(keys))
    digest = hashlib.sha256(encoded.encode('ascii')).hexdigest()
    print("forward keys", digest)
    if digest != 'ff448825d7f8a1becfbc53b8f15a1e0e86cfb145fd70f72e6dc5366585770bbb':
        raise ValueError('Forward ledger differs from the independent check')
    print("distinct A issued/scored", len({k[0] for k in keys}),
          len({k[0] for k in keys if k[3]}), "scored recordings", len({r['rec'] for r in scored}))
    print("screen", dict(counts))
    for day in m.DEV.values():
        print(day, "issued match/nonmatch", issued[day, 1], issued[day, 0])
    for flag in [1, 0]:
        n = sum(issued[day, flag] for day in m.DEV.values())
        print("match", flag, "issued", n, "unresolved", n - sum(o['match'] == flag for o in scored))
    return scored


def conversation_check(rows, source, path, paired):
    if m.sha256(path) != RETAGGED:
        raise SystemExit("S19A checksum mismatch")
    with path.open(encoding='utf-8-sig', newline='') as stream:
        tags = group(csv.DictReader(stream), lambda r: r['Tag'].lower())
    bout = {}
    for i, s in enumerate(source, 2):
        if s['REC'][2:6] not in m.DEV:
            continue
        hits = [r for r in tags[s['REC'][:6].lower()]
                if abs(float(r['TsTo']) - float(s['TsTo'])) <= .002
                and float(r['Whale']) == float(s['Whale'])]
        if len(hits) == 1 and hits[0]['Bout'].strip():
            bout[i] = hits[0]['Bout']
    kept, reasons = [], Counter()
    for o in rows:
        ids = o['rows'][1:]
        if paired.intersection(ids):
            reasons['paired', o['match']] += 1
        elif not all(i in bout for i in ids):
            reasons['no unique link', o['match']] += 1
        elif len({bout[i] for i in ids}) != 1:
            reasons['different bouts', o['match']] += 1
        else:
            kept.append(o)
    print("four-row attribution exclusions by match", dict(reasons))
    return kept


def synthetic():
    for effect in (0, .4):
        rows = [dict(date=d, features=[1.0], match=x, y=1 - effect*x)
                for d in range(4) for x in (0, 1)]
        delta = m.date_gain_summary(m.score_lodo(rows))[0]
        if (effect == 0 and delta != 0) or (effect and delta <= 0):
            raise ValueError("planted forecast failed")
        print("synthetic effect", effect, f"gain={delta:.8f}")
    for end, n in ((3, 1), (2.875, 0), (12.5, 1), (12.625, 0)):
        calls = [m.Coda(i, r, t, [.25, .25]) for i, (r, t) in
                 enumerate(zip('BAAB', [0, 1, 2, end]), 2)]
        if len(m.make_opportunities({('test', 'd', 'r'): calls}, True)[0]) != n:
            raise ValueError("endpoint check failed")
        if int(next_mark(calls, 'B', 2.5) is not None) != n:
            raise ValueError("forward endpoint check failed")
        for gaps, expected in (([.25, .25], 1), ([.25, .25, .25], 0)):
            calls[0] = m.Coda(2, 'B', 0, gaps)
            offered = issue(calls, calls[2], 3, Counter())
            cutoff_check(calls, calls[2], 3, offered)
            if ('B' in offered) != (end >= 3) or (offered and offered['B']['match'] != expected):
                raise ValueError("role or shape check failed")
    open_call = m.Coda(1, 'B', 0, [.4, 1.4])
    prev = m.Coda(2, 'B', .5, [.1, .1])
    cue = m.Coda(3, 'A', .8, [.1, .1])
    if m.history([open_call, prev, cue], cue, prev, open_call, True)[1] != 1:
        raise ValueError("unfinished Q entered the forecast")
    short = m.Coda(5, 'B', 4, [.2])
    calls = [m.Coda(4, 'C', 3, [.25, .25]), short, m.Coda(6, 'B', 5, [.25, .25])]
    if next_mark(calls, 'B', 2.5) is not short:
        raise ValueError("intervening role or short X changed first return")
    print("synthetic boundaries and matches OK")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('s01', 's19a', 's05'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    synthetic()
    source = m.read_s01(args.s01)
    recs = m.s01_groups(source, {tag: ('dev', d) for tag, d in m.DEV.items()})
    print('original development: recordings, rows, clicks', len(recs),
          sum(map(len, recs.values())), sum(c.n for cs in recs.values() for c in cs))
    paired = both_views()
    old = original(source, recs, paired, args.details)
    birth_check(args.s05, old)
    rows = forward(recs, args.details)
    folds = compare('forward', rows, table=True, details=args.details)
    largest = max(folds, key=lambda d: folds[d][3])
    compare('forward refit without largest', [o for o in rows if o['date'] != largest])
    targets = group(rows, lambda o: o['rows'][-1])
    print('distinct returns', len(targets), 'reused', sum(len(v) > 1 for v in targets.values()))
    first = [min(rs, key=lambda o: (o['t'], o['rows'][3])) for rs in targets.values()]
    compare('first issue per return', first)
    compare('same bout, no pairs', conversation_check(rows, source, args.s19a, paired), table=True)


if __name__ == '__main__':
    main()
