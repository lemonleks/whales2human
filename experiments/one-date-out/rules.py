"""The pages of this test: what each one's own rule for a yes asks, read from the printed output of its program.

  python3 -I rules.py jobs            the commands as JSON for run.py
  python3 -I rules.py read WORK NAME  the reading of every page on one copy, for example plain

Each reader returns ({condition: met}, effect). The page says yes if every condition is met. Conditions have one of four kinds, given by the
first word of their name: "cases" (a smallest number of cases or dates), "size" (the effect has the direction and size asked for), "chance"
(a p or an interval), "omit" (it must survive leaving out one more date). The effect is the main number of the page, larger = more of what the
page claims, 0 = nothing. Where a page has no written rule, the source of the one used is given with it.
"""
import json
import re
import sys
from pathlib import Path

S1, S9 = "$D/S01/sperm-whale-dialogues.csv", "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
ROLES = "$D/S19A/roles.csv"
N = r"([-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?)"


def num(rx, t, n=0):
    """The numbers in the n-th place where rx is found. {} stands for a number."""
    m = list(re.finditer("(?m)" + rx.replace("{}", N), t))
    if len(m) <= n:
        raise ValueError("not found: " + rx)
    return [float(x) for x in m[n].groups()]


# ---- the discoveries

def closing(t, _):
    hits, n, due = num(r"matched {}/{} vs {} expected", t)
    dates = num(r"Equal weight per date \({} dates\)", t)[0]
    return {"cases": n >= 30 and dates >= 4, "size": hits - due >= 5 and (hits - due) / n >= .10}, (hits - due) / n


def gap_order(t, _):
    _, seen, due = num(r"^pooled: n={}; observed={}; rotation={}", t)
    a, b = num(r"^equal-date rates: observed {}%; rotation {}%", t)
    rest = re.search(r"(?m)^without \S+: n=(\d+); observed=(\d+); rotation=([\d.]+)", t)
    return {"size": seen > due and a > b, "omit": rest is None or float(rest[2]) > float(rest[3])}, a - b


def retagged_closing(t, _):
    hits, n, due = num(r"^Matched: {}/{} vs {} expected", t)
    rows = re.findall(r"(?m)^  \d{4}-\d\d-\d\d: \S+ vs \S+; difference=(\S+); leave-out=(\S+)", t)
    d = [float(a) for a, _ in rows]
    return {"cases": n >= 30 and len(rows) >= 4, "size": hits - due >= 5 and (hits - due) / n >= .10 and sum(x > 0 for x in d) > sum(x < 0 for x in d),
            "omit": all(float(b) > 0 for _, b in rows)}, (hits - due) / n


def retagged_fourth(t, _):
    hits, n, due = num(r"^Matched sharp: {}/{} vs {} expected", t)
    rows = [(float(a), float(b)) for a, b in re.findall(r"(?m)^  \d{4}-\d\d-\d\d: \S+ vs \S+; difference=(\S+); leave-out=(\S+)", t)]
    return {"cases": n >= 10 and len(rows) >= 4, "size": hits >= 2 * due and hits - due >= 3 and sum(a > 0 for a, _ in rows) > sum(a < 0 for a, _ in rows),
            "omit": max(rows)[1] > 0}, (hits - due) / n


def tails(t, _):
    from math import log
    full, rest = t.index("\nRESULT"), t.index("\nRESCORE")
    row = r"{}: S = {{}}; share of sets at or below: \{{'natural': {{}}, 'shuffled': {{}}"
    s, a, b = num(row.format("all dates"), t[full:rest])
    _, c, d = num(row.format(r"without \S+"), t[full:rest])
    middle = num(r"natural   1/5/50/95/99%: {} {} {}", t)[2]
    return {"chance": max(a, b) <= .01, "omit": max(c, d) <= .05}, log(middle / s)


def smooth(t, _):
    parts = [m.start() for m in re.finditer(r"(?m)^\{'eligible'", t)] + [len(t)]
    good, size, omit, effects = [], [], [], []
    for a, b in zip(parts, parts[1:]):
        x = t[a:b]
        row = r"^{} {{}} {{}} {{}} {{}} .*recovered {{}}"
        dates, _, chance, cut, share = num(row.format("equal dates"), x)
        good.append(dates >= 4)
        size.append(share >= .5)
        omit += [float(y) >= .5 for y in re.findall(r"(?m)^without .*recovered (\S+)", x)]
        effects.append(cut - chance)
    return {"cases": all(good), "size": all(size), "omit": all(omit)}, effects[0]


def dive(t, _):
    from math import comb
    trips, dates = num(r"^{} trips on {} dates", t)
    a, n = map(int, num(r"  fast: {}/{} away", t))
    b, m = map(int, num(r"  slower: {}/{} away", t))
    right = num(r"^Correct: sound {}", t)[0]
    p = sum(comb(a + b, k) * comb(n + m - a - b, n - k) for k in range(a, min(n, a + b) + 1)) / comb(n + m, n)
    return {"cases": trips >= 10 and min(n, m) >= 3 and dates >= 3, "size": a / n - b / m >= .5 and right >= .8 * trips, "chance": p <= .05}, a / n - b / m


# ---- the pages in theories/current

def coda_order(t, _):
    row = r"^{} \d+ {{}} {{}} {{}} "
    _, new, total = num(row.format("observed"), t)
    _, new0, total0 = num(row.format("shuffle"), t)
    return {"size": new > new0 and total > total0}, total - total0


def spectrum_depth(t, _):
    hand, auto = t[t.index("manual "):t.index("timing subset")], t[t.index("automated "):]
    row = r"^mean \S+ \S+ gain {} wins {} .* omit {} {}"
    gain, wins, low, _ = num(row, hand)
    both = sum(0 < int(b) < int(a) for a, b in re.findall(r"(?m)^\d+[a-z] (\d+) (\d+) .*gain", hand))
    return {"cases": both >= 4, "size": gain >= .002 and wins >= 4 and num(row, auto)[0] > 0, "omit": low > 0}, gain


def caller_depth(t, _):
    x = t[t.index("PRIMARY"):t.index("Vowel only")]
    balanced, p = num(r"balanced accuracy {}\n", x)[0], num(r"exact rotation p {}", x)[0]
    each = [float(v) for v in re.findall(r"sw\w+ (\d\.\d+)", x[x.index("AUC"):x.index("mean")])]
    return {"size": balanced >= .75 and min(each) > .5, "chance": p < .05}, balanced - .5


def tempo_weights(t, _):
    main, guard = t[t.index("panel later median 0"):t.index("panel later median 1")], t[t.index("panel later median 1"):t.index("panel later mean 0")]
    ok = {"cases": num(r"^dates {} pairs", main)[0] >= 10 and num(r"^dates {} pairs", guard)[0] >= 5}
    size, omit = [], []
    for k in ("date", "recording", "pair", "comparison"):
        row = rf"^{k} \d+ {{}} effective \S+ omit {{}}"
        (a, b), (c, d) = num(row, main), num(row, guard)
        size += [a >= .55, c > .5]
        omit += [b > .5, d > .5]
    return ok | {"size": all(size), "omit": all(omit)}, num(r"^date \d+ {}", main)[0] - .5


def uneven_return(t, _):
    n, dates = num(r"'scored': {}", t)[0], len(re.findall(r"(?m)^20\d\d-", t))
    base, recent = num(r"^history {}", t)[0], num(r"^recent {}", t)[0]
    (a, low), (b, low2) = num(r"^gain_history {} omit {}", t), num(r"^gain_recent {} omit {}", t)
    return {"cases": n >= 30 and dates >= 4, "size": a >= .05 * base and b >= .05 * recent, "omit": min(low, low2) > 0}, a / base


def pulse_direction(t, _):
    ways = [num(rf"^Leading Focal {k} N {{}} total \S+ \S+ {{}}", t) for k in (0, 1)]
    dates, (gain, low) = len(re.findall(r"(?m)^20\d\d-", t)), num(r"^gain {} omit {}", t)
    return {"cases": sum(n for n, _ in ways) >= 20 and dates >= 5 and min(n for n, _ in ways) >= 5, "size": gain >= .10 and min(d for _, d in ways) > 0,
            "omit": low > 0}, gain


def agreement(t, _):
    gain, low, _ = num(r"episode over day: {} \[{}, {}\]", t)
    return {"chance": "VERDICT MOSTLY SETTING" in t and low > 0}, gain


def double_marks(t, _):
    from math import log
    return {"chance": "VERDICT: stands" in t}, log(num(r"^repaired, every double mark deleted from both codas {}", t)[0])


def alternating(t, _):
    x = t[t.index("All measured"):t.index("Common, full")]
    dates = len(re.findall(r"(?m)^20\d\d-", x))
    g = [num(rf"^Gain vs {k} {{}} delete one {{}}", x) for k in ("AABB", "ABBA")]
    return {"cases": dates >= 3, "size": min(a for a, _ in g) > 0, "omit": min(b for _, b in g) > 0}, min(a for a, _ in g)


def setting_dive(t, _):
    return {"chance": "MOSTLY THE STAGE" in t}, num(r"same stage over another {}", t)[0]


def companion_regular(t, _):
    gain, _, p = num(r"^H8  within-tag regular share, descent minus level: {} over {} tags, p = {}", t)
    return {"size": gain >= .2, "chance": p < .05}, gain


def onset_grid(t, _):
    x = t[:t.index("null95", t.index("null95") + 6)] if t.count("null95") > 1 else t
    line = x[x.index("observed {"):]
    seen, _, more, edge = num(r"mean {} pseudo_mean {} difference {} null95 {}", line)
    loo = [float(v) for v in re.findall(r"': ([-\d.e]+)", re.search(r"loo (\{.*?\})", t[t.index("observed {"):])[1])]
    return {"cases": len(loo) >= 2, "size": more > 0, "chance": seen > edge, "omit": min(loo) > 0}, more


def idle_roles(t, _):
    def one(k, need, over):
        dates, cases, a, b = num(rf"^all {k} {{}} {{}} {{}} {{}}", t)
        omit = [(float(x), float(y)) for x, y in re.findall(rf"(?m)^omit {k} \S+ (\S+) (\S+)", t)]
        return cases >= 25 and dates >= 4, a - b >= over and a >= need, all(x > y for x, y in omit), a - b
    a, b = one("H2", 0, .10), one("H4", .60, 0)
    return {"cases": a[0] and b[0], "size": a[1] and b[1], "omit": a[2] and b[2]}, a[3]


def next_move(t, _):
    gain, p = num(r"\n   sound: a coda in the last minute .*? adds {} bits per event, .*?, p {} ->", t[t.index("leave:"):t.index("turn:")])
    return {"size": gain > 0, "chance": p <= .025}, gain


def longer_role(t, _):
    dates, n, a, b, c = num(r"^summary S01 matched {} {} {} {} {}", t)
    low = [num(r"^omit S01 \d {}", t, k)[0] for k in (0, 1)]
    return {"cases": n >= 10 and dates >= 3, "size": a > max(b, c), "omit": min(low) > 0}, a - max(b, c)


def exchange_state(t, t2):
    seen, chance, p = num(r"^MAIN: {}% of pairs ranked right, chance {}% .*?p = {}", t)
    p2 = num(r"^HELD OUT: .*?p = {}", t2)[0]
    return {"chance": "READING: FOUND" in t and p <= .05, "chance held out": "READING: CONFIRMED" in t2 and p2 <= .05}, seen - chance


def tempo_alias(t, _):
    x = t[t.index("S19A None shift False span groups False"):]
    dates = num(r"grid \d+ {} \d+ \d+ \d+", x)[0]
    e, d = num(r"near, null, E, far, far excess, D, raw difference \S+ \S+ {} \S+ \S+ {}", x)
    return {"cases": dates >= 5, "size": e >= .005 and d > 0}, e


def role_arrival(t, _):
    checks = re.findall(r"(?m)^  (yes|no ) (.*)", t[t.index("Decision rule"):t.index("Planned checks")])
    ok = {name.strip(): word == "yes" for word, name in checks}
    kind = {"20 pairs of each kind": "cases pairs", "track: G at least 0.20": "size", "track: p below 0.01": "chance",
            "track: two dates with 10 pairs of each kind": "cases dates", "track: G positive on each such date": "omit"}
    return {kind[k]: ok[k] for k in kind}, num(r"^  all dates: .*? G {} ", t)[0]


def hush(t, _):
    dives, _, _, after, before, p = num(r"^{} dives, .* before {}, in the 2 min after {}; only after {}, only before {}, one-sided p {}", t)
    a, b = num(r"dates leaning to after {}, to before {}", t)
    return {"size": a > b, "chance": p <= .05}, (after - before) / dives


def pause_tags(t, _):
    x = t[t.index("primary "):t.index("linked predecessors")]
    n, rows = num(r"^primary {} targets", x)[0], re.findall(r"(?m)^20\d\d-\S+ (\d+) \d+ (\d+) ", x)
    gain = float(re.search(r"(?m)^equal dates (.*?) omit", x)[1].split()[-1])
    omit = [float(v) for v in re.search(r"omit (.*)", x)[1].split()]
    told = [int(b) for _, b in rows]
    return {"cases": n >= 50 and len(rows) >= 3 and sum(told) >= 20 and sum(b > 0 for b in told) >= 2, "size": gain >= 5, "omit": min(omit) > 0}, gain


def pulse_pair(t, _):
    days = [int(a) for a in re.findall(r"(?m)^20\d\d-\S+ (\d+) \d+\.0 |^20\d\d-\S+ (\d+) \d+\.5 ", t) for a in a if a]
    n, _, a, b, c = num(r"^all {} {} {} {} {}", t)
    omit = [list(map(float, x.split()[2:])) for x in re.findall(r"(?m)^20\d\d-\S+ (\d+ \d+ 0\.\d+ 0\.\d+ 0\.\d+) ", t)]
    return {"cases": n >= 60 and sum(d >= 5 for d in days) >= 6, "size": a - max(b, c, .5) >= .10, "omit": min(x[0] - max(x[1:]) for x in omit) > 0}, a - max(b, c, .5)


def after_overlap(t, _):
    raw = num(r"^raw log odds ratio: {}  95% {} to {}", t)
    beta = num(r"^beta, beyond the clocks: {}  95% {} to {}", t)
    return {"chance raw": raw[2] < 0, "chance": beta[2] < 0}, -beta[0]


def stillness(t, _):
    size, chance, omit, effects = [], [], [], []
    for a, b in (("\nfresh:", "time zero moved"), ("\nrest:", "zzz")):
        x = t[t.index(a):]
        s, p, _, q, r = num(r"outranked at 2-4 s {} p={}, without \S+ {} p={}, linked dates p={}", x)
        size.append(s < .5)
        chance.append(p <= .025)
        omit += [q <= .025, r <= .05]
        effects.append(.5 - s)
    return {"size": all(size), "chance": all(chance), "omit": all(omit)}, effects[0]


def way_down(t, _):
    a, b = num(r"same depth, .*? by the way: down \d+ calls, 5R1 {}%.*?up \d+ calls, 5R1 {}%", t)
    more, p = num(r"mean {} points.*?exact two-sided p {}", t)
    return {"size": a > b and more > 0, "chance": p <= .05}, more


def voices(t, _):
    r = re.search(r"READING: (.*)", t)[1]
    x = t[:t.index("feature by feature")]
    rows = re.findall(r"(?m)^  20\d\d-\S+  exchanges +(\d+)  mean score (\S+)", x[x.rindex("twins)"):])
    return {"chance": r.startswith("structure beyond")}, sum(int(n) * float(v) for n, v in rows) / sum(int(n) for n, _ in rows)


def e(*steps):
    return [["experiments/" + s[0], *s[1:]] for s in steps]


PAGES = {
    "discoveries/closing": (closing, e(["closing.py", "--dominica", S1])),
    "discoveries/closing-gap-order": (gap_order, e(["w01_gap_order.py", "--repo", ".", "dominica", S1])),
    "discoveries/closing-retagged": (retagged_closing, e(["retagged_closing.py", S9, "--csv", "$O/closing.csv"])),
    "discoveries/smooth-cut": (smooth, e(["smooth_cut.py", S1])),
    "discoveries/fourth-click-dominica": (retagged_fourth, e(["retagged_w04.py", S9, "--csv", "$O/w04.csv"])),
    "discoveries/fourth-click-tails": (tails, e(["w04_tail_repeat.py", S1])),
    "discoveries/dive": (dive, e(["dive.py"])),
    "current/coda-order": (coda_order, e(["coda_order.py", "$D/Results.xlsx", S1])),
    "current/spectrum-depth": (spectrum_depth, e(["spectrum_depth.py", "$D", "--details"])),
    "current/caller-depth": (caller_depth, e(["caller-depth/score.py", "--timing", S9, "--vowels", "$D/codamd.csv"])),
    "current/tempo-weights": (tempo_weights, e(["tempo-weights/run.py", "$D"])),
    "current/uneven-return": (uneven_return, e(["uneven-return/run.py", S1])),
    "current/pulse-direction": (pulse_direction, e(["pulse-direction/run.py", ROLES])),
    "current/agreement-scale": (agreement, e(["agreement_scale.py", "--dialogues", S1])),
    "current/double-marks": (double_marks, e(["double-marks/double_marks.py", "$D", "score"])),
    "current/alternating-voices": (alternating, e(["alternating_voices.py", S1, S9])),
    "current/setting-dive": (setting_dive, e(["setting-dive/setting.py", "$D/retag.csv", "$D/S06", "--score"])),
    "current/companion-regular": (companion_regular, e(["w02_companions.py", "--dialogues", S1, "--tags", "$D/S06"])),
    "current/pre-pair-onset-grid": (onset_grid, e(["w03_onset_grid.py", "--s01", S1])),
    "current/idle-roles": (idle_roles, e(["idle_roles.py", ROLES])),
    "current/next-move": (next_move, e(["next-move/next_move.py", "$D/S06", S9])),
    "current/coda-1389": (longer_role, e(["coda_1389.py", S1, "$D/S04"])),
    "current/exchange-state": (exchange_state, e(["exchange-state/score.py", "$D", "--open"], ["exchange-state/score.py", "$D", "--held"])),
    "current/tempoalias": (tempo_alias, e(["tempoalias.py", "$D", "$D"])),
    "current/role-arrival": (role_arrival, e(["role_arrival.py", S1])),
    "current/hush-then-call": (hush, e(["hush-then-call/hush.py", "$D/clall.txt", "$D/retag.csv"])),
    "current/pause-across-tags": (pause_tags, e(["pause_across_tags.py", ROLES])),
    "current/opening-pulse-pair": (pulse_pair, e(["opening-pulse-pair/run.py", "$D"])),
    "current/after-overlap": (after_overlap, e(["after-overlap/score.py", "$D"])),
    "current/stillness": (stillness, e(["stillness.py", "$D"])),
    "current/way-down": (way_down, e(["way-down/score.py", "$D/S19A.csv", "$D/S06", "$D/none"])),
    "current/voice-dependence": (voices, e(["voice_dependence.py", "--dialogues", S1])),
}


def read(page, runs):
    """({condition: met}, effect), or a word why there is none. A program that stops after it has printed all that the rule needs is read."""
    if any(r["code"] == "time" for r in runs):
        return "too slow"
    error = [([x for x in r["err"].strip().splitlines() if x.strip()] or ["?"])[-1].strip()[:140] for r in runs if r["code"] != 0]
    try:
        ok, effect = PAGES[page][0](runs[0]["out"], runs[1]["out"] if len(runs) > 1 else "")
    except (ValueError, TypeError, KeyError, IndexError, AttributeError, ZeroDivisionError) as x:
        return "stops: " + error[0] if error else f"not readable: {type(x).__name__} {x}"[:140]
    return {k: bool(v) for k, v in ok.items()}, float(effect)


def mended(page, runs):
    """Added after the score. On some smaller tables a program does not print a part of its rule, because too few cases are left to work it
    out. The first reader called that "not read". Here it is a condition that is not met, as each program itself says or shows."""
    r, t, none = read(page, runs), runs[0]["out"], float("nan")
    if isinstance(r, tuple) or not t:
        return r
    if page == "discoveries/smooth-cut" and any(int(n) < 4 for n in re.findall(r"(?m)^\{'eligible'.* dates (\d+)", t)):
        return {"cases": False}, none
    if page == "current/role-arrival" and "Decision rule: inconclusive" in t and "no  20 pairs of each kind" in t:
        return {"cases": False}, none
    if page == "current/way-down" and re.search(r"(?m)^\{'\w+': np.float64", t):              # the whales no longer all agree, so it gives no p
        d = [float(x) for x in re.findall(r"np\.float64\((\S+?)\)", t)]
        return {"chance": False}, 100 * sum(d) / len(d)
    if page == "current/caller-depth" and "ZeroDivisionError" in runs[0]["err"]:              # no whale with codas both deep and shallow is left
        return {"chance": False}, num(r"balanced accuracy {}\n", t)[0] - .5
    return r


MEND = False


def got(work, page, name):
    f = Path(work) / "out" / page.replace("/", "_") / f"{name}.json"
    return (mended if MEND else read)(page, json.loads(f.read_text())) if f.exists() else None


if __name__ == "__main__":
    if sys.argv[1] == "jobs":
        print(json.dumps({p: v[1] for p, v in PAGES.items()}, indent=0))
    else:
        for p in PAGES:
            print(p, got(sys.argv[2], p, sys.argv[3]))
