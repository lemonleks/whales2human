"""Second program for T-2824, written by a reviewing agent from plan.md and from the plans of the pages. It shares no code with less.py,
rules.py, run.py or score.py. Standard library only.

  python3 -I check.py INPUTS WORK

INPUTS holds S01/ and S19A/. WORK is the work folder of run.py (only WORK/out is read).

Part 1  cuts both tables itself and counts.
Part 2  scores the slowdown near the end (discoveries/closing and closing-retagged) with its own code, on the full tables, without each day,
        and on 1,000 even cuts of its own.
Part 3  reads the printed outputs with its own readers and counts again, by the plan and in the other ways the page names.
"""
import csv
import json
import random
import re
import sys
from collections import Counter, defaultdict
from math import comb, isnan, log, sqrt
from pathlib import Path
from statistics import median

DAYS = ("061", "090", "085")
DEV = {"061", "078", "085", "090", "106", "114", "119"}             # the seven dates of the closing pages


def table(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------- part 2: the slowdown near the end

def view(row, tag):
    """day, tag, gaps in seconds, or None if a gap is missing or not positive"""
    n = int(float(row["nClicks"]))
    raw = [row.get(f"ICI{i}") for i in range(1, n)]
    if any(x in (None, "") for x in raw):
        return None
    return tag[2:5], tag, [float(x) for x in raw]


def pace(gaps):
    first = gaps[:8]
    if min(first) < .015 - 1e-8 or max(first[:2]) > .23 + 1e-7:
        return None
    a, b = first[:2]
    k = 0 if a >= b else 1
    m = median(first[k + 1:k + 7]) if first[k] >= .1 - 1e-10 else median(first[:6])
    return m if .03 <= m <= .06 else None


def closing(calls, positive):
    """matched hits, matched forecasts, expected hits, dates of the matched. positive: drop a call with a later gap that is not positive"""
    kept, seen = [], defaultdict(list)
    for day, tag, gaps in calls:
        if day not in DEV or len(gaps) < 8:
            continue
        if any(t != tag and max(abs(x - y) for x, y in zip(gaps, g)) < .002 for t, g in seen[day, len(gaps)]):
            continue
        seen[day, len(gaps)].append((tag, gaps))
        if positive and min(gaps) <= 0:
            continue
        gaps = [round(x, 7) for x in gaps]
        p = pace(gaps)
        if p is not None:
            cross = next((i for i in range(7, len(gaps)) if gaps[i] >= .1 - 1e-10), None)       # gap i ends at click i + 2
            kept.append((day, gaps, p, cross))
    hits = due = n = 0
    dates = set()
    for a in kept:
        day, gaps, p, k = a
        if k is None:
            continue
        t, peers = sum(gaps[:k + 1]), []
        for b in kept:
            if b is a or b[0] != day or len(b[1]) < k + 1 or (b[3] is not None and b[3] <= k):
                continue
            dt, dp = abs(sum(b[1][:k + 1]) - t), abs(b[2] - p)
            if dt <= .1 + 1e-9 and dp <= .01 + 1e-9:
                peers.append((dt + 4 * dp, len(b[1]) - (k + 1) <= 2))
        if peers:
            best = sorted(peers, key=lambda x: x[0])[:3]
            n, hits, due = n + 1, hits + (len(gaps) - (k + 1) <= 2), due + sum(x for _, x in best) / len(best)
            dates.add(day)
    return hits, n, due, len(dates)


def says(x):
    hits, n, due, dates = x
    return n >= 30 and dates >= 4 and hits - due >= 5 and (hits - due) / n >= .1


def even(rows, share, rng):
    """rows: (day, clock, call). The same share off each day, whole conversations (60 s of silence between) in random order."""
    out = []
    by = defaultdict(list)
    for r in rows:
        by[r[0]].append(r)
    for day, mine in by.items():
        mine.sort(key=lambda r: r[1])
        talks = [[mine[0]]]
        for r in mine[1:]:
            talks.append([r]) if r[1] - talks[-1][-1][1] > 60 else talks[-1].append(r)
        rng.shuffle(talks)
        left = round(share * len(mine))
        for talk in talks:
            cut = min(left, len(talk))
            left -= cut
            out += talk[:len(talk) - cut]
    return out


# ---------------------------------------------------------------- part 3: readers

class Gone(Exception):
    """a line that the rule needs is not printed"""


F = r"[-+]?\d*\.?\d+(?:e[-+]?\d+)?"


def line(text, start, n=0):
    found = [x for x in text.splitlines() if x.startswith(start)]
    if len(found) <= n:
        raise Gone(start)
    return found[n]


def floats(s):
    return [float(x) for x in re.findall(F, s)]


def after(s, word):
    if word not in s:
        raise Gone(word)
    return floats(s[s.index(word) + len(word):])[0]


def dated(text, start):
    return [x for x in text.splitlines() if re.match(start + r"\d{4}-\d\d-\d\d", x)]


def r_closing(t):
    x = line(t, "    matched") if "\n    matched" in t else line(t, "  matched")
    hits, n, due, *_ = floats(x)
    return n >= 30 and after(x, "per date (") >= 4 and hits - due >= 5 and (hits - due) / n >= .1, (hits - due) / n


def r_gap_order(t):
    p, e = line(t, "pooled:"), floats(line(t, "equal-date rates:").replace("equal-date", ""))
    w = [x for x in t.splitlines() if x.startswith("without")]
    return after(p, "observed=") > after(p, "rotation=") and e[0] > e[1] and all(after(x, "observed=") > after(x, "rotation=") for x in w), e[0] - e[1]


def r_closing_re(t):
    x = line(t, "Matched:")
    hits, n, due = floats(x)[:3]
    d = [(after(y, "difference="), after(y, "leave-out=")) for y in dated(t, "  ")]
    return ((n >= 30 and len(d) >= 4 and hits - due >= 5 and (hits - due) / n >= .1 and sum(a > 0 for a, _ in d) > sum(a < 0 for a, _ in d)
             and min(b for _, b in d) > 0), (hits - due) / n)


def r_smooth(t):
    ok, effect = True, []
    blocks = t.split("{'eligible'")[1:]
    for b in blocks:
        if "\nequal dates" not in b:
            raise Gone("equal dates")
        e = line(b, "equal dates")
        ok &= floats(e)[0] >= 4 and after(e, "recovered") >= .5 and all(after(x, "recovered") >= .5 for x in b.splitlines() if x.startswith("without"))
        v = floats(e)
        effect.append(v[3] - v[2])
    return ok, effect[0]


def r_fourth(t):
    hits, n, due = floats(line(t, "Matched sharp:"))[:3]
    d = [(after(y, "difference="), after(y, "leave-out=")) for y in dated(t, "  ")]
    return (n >= 10 and len(d) >= 4 and hits >= 2 * due and hits - due >= 3 and max(d)[1] > 0
            and sum(a > 0 for a, _ in d) > sum(a < 0 for a, _ in d)), (hits - due) / n


def r_tails(t):
    res = t[t.index("\nRESULT"):t.index("\nRESCORE")]
    x, y = [z for z in res.splitlines() if "S = " in z and "all dates" in z][0], [z for z in res.splitlines() if "S = " in z and "without" in z][0]
    share = lambda z: max(after(z, "'natural':"), after(z, "'shuffled':"))
    mid = floats(line(t, "  natural   1/5/50/95/99%:").split("%:")[1])[2]
    return share(x) <= .01 and share(y) <= .05, log(mid / after(x, "S = "))


def r_dive(t):
    trips, dates = floats(line(t, "4") if False else t.splitlines()[0])[:2]
    a, n = floats(line(t, "  fast:"))[:2]
    b, m = floats(line(t, "  slower:"))[:2]
    right = after(line(t, "Correct:"), "sound")
    a, n, b, m = map(int, (a, n, b, m))
    p = sum(comb(n, k) * comb(m, a + b - k) for k in range(a, min(n, a + b) + 1) if a + b - k <= m) / comb(n + m, a + b)
    return trips >= 10 and min(n, m) >= 3 and dates >= 3 and a / n - b / m >= .5 and right >= .8 * trips and p <= .05, a / n - b / m


def r_spectrum(t):
    hand, auto = t[:t.index("timing subset")], t[t.index("\nautomated"):]
    x = line(hand, "mean")
    gain, low = after(x, "gain"), after(x, "omit")
    rows = [y.split() for y in hand.splitlines() if re.match(r"\d+[a-z] \d+ \d+ ", y)]
    both = sum(0 < int(y[2]) < int(y[1]) for y in rows)
    return both >= 4 and gain >= .002 and after(x, "wins") >= 4 and low > 0 and after(line(auto, "mean"), "gain") > 0, gain


def r_depth(t):
    x = t[t.index("PRIMARY"):t.index("Vowel only")] if "Vowel only" in t else t[t.index("PRIMARY"):]
    if "rotation p" not in x:
        raise Gone("rotation p")
    each = floats(re.sub(r"sw\d+[a-z]", "", x[x.index("within-tag AUC") + 14:x.index("; mean")]))
    b = after(x, "balanced accuracy")
    return b >= .75 and min(each) > .5 and after(x, "rotation p") < .05, b - .5


def r_tempo(t):
    part = t.split("panel later median ")
    main, guard = part[1], part[2].split("panel ")[0]
    ok = after(line(main, "dates "), "dates") >= 10 and after(line(guard, "dates "), "dates") >= 5
    for w in ("date ", "recording ", "pair ", "comparison "):
        a, b = line(main, w).split(), line(guard, w).split()
        ok &= float(a[2]) >= .55 and float(a[a.index("omit") + 1]) > .5 and float(b[2]) > .5 and float(b[b.index("omit") + 1]) > .5
    return ok, float(line(main, "date ").split()[2]) - .5


def r_uneven(t):
    n, dates = after(t, "'scored':"), len(dated(t, ""))
    v = {k: floats(line(t, k + " ")) for k in ("history", "recent", "gain_history", "gain_recent")}
    return (n >= 30 and dates >= 4 and all(v["gain_" + k][0] >= .05 * v[k][0] and v["gain_" + k][1] > 0 for k in ("history", "recent"))), v["gain_history"][0] / v["history"][0]


def r_pulse(t):
    a, b = [floats(line(t, f"Leading Focal {k}").split("N", 1)[1]) for k in (0, 1)]
    g = floats(line(t, "gain "))
    return a[0] + b[0] >= 20 and len(dated(t, "")) >= 5 and min(a[0], b[0]) >= 5 and g[0] >= .1 and min(a[-1], b[-1]) > 0 and g[1] > 0, g[0]


def r_scale(t):
    x = line(t, "  episode over day:")
    a, low = floats(x)[:2]
    return "VERDICT MOSTLY SETTING" in t and low > 0, a


def r_marks(t):
    return line(t, "VERDICT").startswith("VERDICT: stands"), log(after(line(t, "repaired, every"), "both codas"))


def r_voices(t):
    x = t[t.index("All measured"):t.index("Common, full")]
    g = [floats(line(x, f"Gain vs {k}").split(k)[1]) for k in ("AABB", "ABBA")]
    return len(dated(x, "")) >= 3 and min(a[0] for a in g) > 0 and min(a[1] for a in g) > 0, min(a[0] for a in g)


def r_setting(t):
    return "MOSTLY THE STAGE" in t, after(t, "same stage over another")


def r_companion(t):
    x = line(t, "H8  within-tag")
    return after(x, "level:") >= .2 and after(x, "p =") < .05, after(x, "level:")


def r_grid(t):
    x = line(t, "observed {")
    loo = floats(re.sub(r"\d{4}-\d\d-\d\d", "", re.search(r"loo \{(.*?)\}", t[t.index("observed {"):])[1]))
    d = after(x, "difference")
    return len(loo) >= 2 and d > 0 and after(x, "} mean") > after(x, "null95") and min(loo) > 0, d


def r_idle(t):
    ok = True
    for k, need in (("H2", 0), ("H4", .6)):
        dates, n, a, b = [float(v) for v in line(t, f"all {k} ").split()[2:6]]
        ok &= n >= 25 and dates >= 4 and a >= need and a > b and (k != "H2" or a - b >= .1)
        ok &= all(float(x.split()[3]) > float(x.split()[4]) for x in t.splitlines() if x.startswith(f"omit {k} "))
        first = a - b if k == "H2" else first
    return ok, first


def r_next(t):
    x = [y for y in t[t.index("leave:"):t.index("turn:")].splitlines() if y.startswith("   sound")][0]
    return after(x, "adds") > 0 and after(x, " p ") <= .025, after(x, "adds")


def r_role_len(t):
    d, n, a, b, c = [float(v) for v in line(t, "summary S01 matched").split()[3:8]]
    low = [float(line(t, "omit S01", k).split()[3]) for k in (0, 1)]
    return n >= 10 and d >= 3 and a > max(b, c) and min(low) > 0, a - max(b, c)


def r_state(t, t2):
    x = line(t, "MAIN:")
    return ("READING: FOUND" in t and after(x, "p =") <= .05 and "READING: CONFIRMED" in t2), after(x, "MAIN:") - after(x, "chance")


def r_alias(t):
    L = t.splitlines()
    k = next(i for i, x in enumerate(L) if x.startswith("S19A None shift False span groups False"))
    dates = floats(L[k].split("grid")[1])[1]
    v = floats(L[k + 1].split("difference")[1])
    return dates >= 5 and v[2] >= .005 and v[5] > 0, v[2]


def r_arrival(t):
    x = t[t.index("Decision rule"):].splitlines()
    if not any("G at least 0.20" in y for y in x):
        raise Gone("G at least 0.20")
    need = ("20 pairs of each kind", "G at least 0.20", "p below 0.01", "two dates with 10", "G positive on each")
    return all(next(y for y in x if n in y).split()[0] == "yes" for n in need), after(line(t, "  all dates:"), " G ")


def r_hush(t):
    v = floats(t.splitlines()[0].replace("2 min", "min"))
    a, b = floats(line(t, "  dates leaning"))[:2]
    return a > b and after(t, "one-sided p") <= .05, (v[3] - v[4]) / v[0]


def r_pause(t):
    x = t[t.index("primary "):t.index("linked predecessors")]
    rows = [y.split() for y in dated(x, "")]
    e = line(x, "equal dates").split()
    k = e.index("omit")
    return (after(x, "primary") >= 50 and len(rows) >= 3 and sum(int(y[3]) for y in rows) >= 20 and sum(int(y[3]) > 0 for y in rows) >= 2
            and float(e[k - 1]) >= 5 and min(map(float, e[k + 1:])) > 0), float(e[k - 1])


def r_pair(t):
    x = t[t.index("day pairs"):t.index("pooled")]
    pairs = [int(y.split()[1]) for y in dated(x, "")]
    v = [float(z) for z in line(t, "all ").split()[1:6]]
    omit = [[float(z) for z in y.split()[1:6]] for y in dated(t[t.index("omit pairs"):], "") if len(y.split()) >= 6]
    gain = lambda w: w[2] - max(w[3], w[4])
    return sum(pairs) >= 60 and sum(p >= 5 for p in pairs) >= 6 and gain(v) >= .1 and min(map(gain, omit)) > 0, gain(v)


def r_overlap(t):
    raw, beta = [floats(line(t, w).split(":", 1)[1].replace("95%", " ")) for w in ("raw log odds ratio", "beta, beyond the clocks")]
    return raw[2] < 0 and beta[2] < 0, -beta[0]


def r_still(t):
    ok, first = True, None
    for part in ("\nfresh:", "\nrest:"):
        x = line(t[t.index(part):], "  outranked at 2-4 s") if "\n  outranked" in t else line(t[t.index(part):], "outranked")
        s, p, p2, p3 = after(x, "2-4 s"), *[float(v) for v in re.findall(r"p=([\d.]+)", x)][:3]
        ok &= s < .5 and p <= .025 and p2 <= .025 and p3 <= .05
        first = .5 - s if first is None else first
    return ok, first


def r_way(t):
    x = line(t, "same depth, 60 to 250 m")
    y = t[t.index("share on the way down, 5R1 less 1+1+3"):]
    if "exact two-sided p" not in y:
        raise Gone("exact p")
    more = after(y, "mean")
    return after(x, "5R1") > after(x[x.index("; up"):], "5R1") and more > 0 and after(y, "exact two-sided p") <= .05, more


def r_dep(t):
    x = t[t.index("PRIMARY: everything else"):]
    return "READING: structure beyond" in t, after(x, "mean score")


READ = {"discoveries/closing": r_closing, "discoveries/closing-gap-order": r_gap_order, "discoveries/closing-retagged": r_closing_re,
        "discoveries/smooth-cut": r_smooth, "discoveries/fourth-click-dominica": r_fourth, "discoveries/fourth-click-tails": r_tails,
        "discoveries/dive": r_dive, "current/spectrum-depth": r_spectrum, "current/caller-depth": r_depth, "current/tempo-weights": r_tempo,
        "current/uneven-return": r_uneven, "current/pulse-direction": r_pulse, "current/agreement-scale": r_scale, "current/double-marks": r_marks,
        "current/alternating-voices": r_voices, "current/setting-dive": r_setting, "current/companion-regular": r_companion,
        "current/pre-pair-onset-grid": r_grid, "current/idle-roles": r_idle, "current/next-move": r_next, "current/coda-1389": r_role_len,
        "current/exchange-state": r_state, "current/tempoalias": r_alias, "current/role-arrival": r_arrival, "current/hush-then-call": r_hush,
        "current/pause-across-tags": r_pause, "current/opening-pulse-pair": r_pair, "current/after-overlap": r_overlap,
        "current/stillness": r_still, "current/way-down": r_way, "current/voice-dependence": r_dep}
NO_RULE = {"discoveries/closing", "discoveries/closing-gap-order", "discoveries/dive", "current/way-down"}      # rule supplied by the audit
# the page itself says that its yes no longer holds, or is open, on repaired records, without spent dates or against alike moments
DOUBT = {"current/next-move", "current/stillness", "current/hush-then-call"}


def wilson(k, n):
    z, p = 1.96, k / n
    mid, half = p + z * z / (2 * n), z * sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (mid - half) / (1 + z * z / n), (mid + half) / (1 + z * z / n)


def word(k, n):
    lo, hi = wilson(k, n)
    return f"{k:g} of {n:g} = {k / n:.1%} ({lo:.1%} to {hi:.1%}) " + ("LEANS" if lo > .2 else "does not lean" if hi < 1 / 3 else "undecided")


def main(inputs, work):
    s01, s19 = table(inputs / "S01/sperm-whale-dialogues.csv"), table(inputs / "S19A/dswp-2014-2016-retagged-maor-2025.csv")
    print("PART 1. Codas by day, S01 and S19A")
    a, b = Counter(r["REC"][2:5] for r in s01), Counter(r["Tag"][2:5] for r in s19)
    for d in sorted(b, key=lambda d: -b[d]):
        print(f"  {d}  {a[d]:5d} {b[d]:5d}")
    print(f"  all  {sum(a.values())} on {len(a)} days, {sum(b.values())} on {len(b)} days")

    print("\nPART 2. The slowdown near the end, own code: hits / matched forecasts, expected, dates, yes by the rule of T-78")
    on = {}
    for r in s19:
        if r["TagOnTime"]:
            h, m, s = r["TagOnTime"].split(":")
            on.setdefault(r["Tag"], int(h) * 3600 + int(m) * 60 + float(s))
    for name, rows, tag, positive in (("S01", s01, lambda r: r["REC"][:6], False), ("S19A", s19, lambda r: r["Tag"], True)):
        calls = [(tag(r)[2:5], on.get(tag(r), 0) + float(r["TsTo"]), view(r, tag(r))) for r in rows]
        run = lambda x: closing([c for _, _, c in x if c], positive)
        order = {id(c): i for i, c in enumerate(calls)}
        for what, x in [("all", calls)] + [("without " + d, [c for c in calls if c[0] != d]) for d in DAYS]:
            v = run(x)
            print(f"  {name:4s} {what:12s} {v[0]}/{v[1]}  {v[2]:.2f}  {v[3]}  {says(v)}")
        rng = random.Random(2824)
        n = Counter(c[0] for c in calls)
        for d in DAYS:
            got = []
            for _ in range(1000):
                x = sorted(even(calls, n[d] / len(calls), rng), key=lambda c: order[id(c)])
                got.append(run(x))
            m = sorted(g[1] for g in got)
            print(f"  {name:4s} 1,000 own even cuts as large as {d}: yes in {sum(map(says, got)) / 10:.1f}%, matched forecasts {m[25]} to {m[975]}, median {m[500]}")

    print("\nPART 3. The printed outputs, own readers")

    def got(page, name):
        f = work / "out" / page.replace("/", "_") / f"{name}.json"
        if not f.exists():
            return None
        out = [r["out"] for r in json.loads(f.read_text())]
        try:
            ok, effect = READ[page](*out)
            return bool(ok), effect, out
        except Gone:
            return None if not out[0] else ("missing", float("nan"), out)
        except (IndexError, ValueError, StopIteration, KeyError, UnboundLocalError) as e:
            return ("missing", float("nan"), out)

    plain = {p: got(p, "plain") for p in READ}
    bad = [p for p, v in plain.items() if v is None or v[0] is not True]
    print(f"  yes on the full tables: {len(READ) - len(bad)} of {len(READ)}", bad or "")
    lost_any = set()
    for d in DAYS:
        day = {p: got(p, f"day-{d}") for p in READ}
        cuts = {p: [got(p, f"even-{d}-{k}") for k in range(1, 7)] for p in READ}
        used = [p for p in READ if day[p][2] != plain[p][2]]
        frozen = [p for p in used if all(x[0] != "missing" for x in [day[p], *cuts[p]])]
        rests = lambda p: day[p][0] is not True and sum(x[0] is True for x in cuts[p]) >= 5
        lost = [p for p in used if day[p][0] is not True]
        lost_any |= set(lost)
        print(f"\n  without {d}: untouched {sorted(set(READ) - set(used))}")
        print(f"    not read by the plan: {sorted(set(used) - set(frozen))}")
        print("    lost:", ", ".join(f"{p.split('/')[1]} ({sum(x[0] is True for x in cuts[p])}/6, effect {day[p][1] / plain[p][1]:.3f})" for p in lost))
        print("    plan                                   ", word(sum(map(rests, frozen)), len(frozen)))
        print("    a missing line counts as no            ", word(sum(map(rests, used)), len(used)))
        once = [p for p in used if p != "discoveries/closing-retagged"]
        print("      and the slowdown once, not twice     ", word(sum(map(rests, once)), len(once)))
        onep = [p for p in frozen if p != "discoveries/closing-retagged"]
        print("    plan, the slowdown once                ", word(sum(map(rests, onep)), len(onep)))
        ruled = [p for p in frozen if p not in NO_RULE]
        print("    plan, only pages with a rule of their own", word(sum(map(rests, ruled)), len(ruled)))
        sure = [p for p in frozen if p not in DOUBT]
        print("    plan, without pages that doubt their yes ", word(sum(map(rests, sure)), len(sure)))
        more = {p: [got(p, f"even-{d}-{k}") for k in range(1, 27)] for p in lost if rests(p)}
        if more and all(None not in v for v in more.values()):
            k = [p for p, v in more.items() if sum(x[0] is True for x in v) >= 5 / 6 * 26]
            print("    rests judged on all 26 even cuts       ", word(len(k), len(used)), [p.split("/")[1] for p in k],
                  {p.split("/")[1]: sum(x[0] is True for x in v) for p, v in more.items()})
        no = [sum(cuts[p][k][0] is not True for p in used) for k in range(6)]
        print(f"    verdicts lost: the day {len(lost)} of {len(used)}, the even cuts {no}, mean {sum(no) / 6:.1f}")
        same = [sum(cuts[p][k][0] is not True for p in lost) for k in range(6)]
        print(f"      of the {len(lost)} lost without the day, each even cut loses {same}; other findings it loses {[x - y for x, y in zip(no, same)]}")
        size = [(day[p][1] / plain[p][1], [x[1] / plain[p][1] for x in cuts[p]]) for p in used]
        size = [(x, y) for x, y in size if not isnan(x) and not any(map(isnan, y))]
        under = sum(x < min(y) for x, y in size)
        one = lambda k: sum(comb(len(size), i) * 6 ** (len(size) - i) for i in range(k, len(size) + 1)) / 7 ** len(size)
        print(f"    effect smaller than after every one of the six even cuts: {under} of {len(size)}, {len(size) / 7:.1f} by luck, p {one(under):.3f} if findings were independent; "
              f"below the median even cut {sum(x < median(y) for x, y in size)} of {len(size)}")
        as_day = [sum(cuts_k < min([y for j, y in enumerate(v) if j != k]) for x, v in size for cuts_k in [v[k]]) for k in range(6)]
        print(f"      the same count when each even cut plays the day against the other five: {as_day}, {len(size) / 6:.1f} by luck")
    print(f"\n  keep it (or do not use the day) without each of the three days: {len(READ) - len(lost_any)}")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
