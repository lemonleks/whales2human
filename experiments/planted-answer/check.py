"""Second reading of T-2806 by a separate agent: own readers of the printed outputs, own plant, own yardstick. Standard library only.
Imports nothing from rules.py, score.py, plant.py, after.py or aimed.py. Written from plan.md and from the plans of the 22 scored pages.

  python3 -I check.py WORK/out S19A.csv > check.txt

WORK/out holds the stored outputs of run.py (outside the repository), S19A.csv is the retagged table of the plan.
"""
import csv
import hashlib
import json
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

OUT, TABLE = Path(sys.argv[1]), Path(sys.argv[2])
F = r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?"


def fl(rx, t, k=0):
    """All numbers of the k-th line that matches rx."""
    line = [x for x in t.splitlines() if re.search(rx, x)][k]
    return [float(x) for x in re.findall(F, line[re.search(rx, line).end():])]


# ---------- the 22 scored pages: (yes by the plan of the page, yes by its main comparison alone)
def series21(t, _):
    """Plan of the 21 tests: gain > 0 on 5 of 7 dates, both controls p <= .05/21, slope of the expected sign (none for a table)."""
    dev = t[:t.index("Development rule on later dates")]
    gain, up, of = (float(x) for x in re.search(rf"equal-date gain ({F}); positive on (\d+)/(\d+)", dev).groups())
    p = [float(x) for x in re.findall(rf"; p = ({F})", dev)]
    s = re.search(r"expected sign ([-+]1)\): (\S+)", dev)
    slope = s is None or s[2] in ("+nan", "nan") or float(s[2]) * float(s[1]) > 0
    return gain > 0 and up >= 5 and max(p) <= .05 / 21 and slope, gain > 0 and max(p) <= .05


def turn_speed(t, _):
    m = t[t.index("MAIN"):t.index("rotated voices")]
    p, q = float(re.search(rf"p larger ({F}), p smaller", m)[1]), float(re.search(rf"flip p larger ({F})", m)[1])
    return p <= .025 and q <= .025, p <= .05


def other_count(t, files):
    m = json.loads(files["other-run/summary.json"])["main"]
    return t.split()[0] == "candidate", m["equal_date"]["gain"] > 0 and m["flips"]["fraction"] <= .05


def quiet(t, _):
    return "Verdict (development): SUPPORTED" in t, fl(r"Mean gain G =", t)[0] > 0 and float(re.search(rf"draws, p = ({F})", t)[1]) <= .05


def pace_turns(t, _):
    part = t[:t.index("\ntags ")]                                # all dates, forward, 10 s
    days = len(re.findall(r"(?m)^day ", part))
    raw, _, more = fl(r"closer pooled-difference", part)[:3]
    low, _, a, b = [float(x) for x in re.search(rf"(?m)^omit ({F}) ({F}) flips (\d+) (\d+)", part).groups()]
    return days >= 10 and raw > 0 and more > 0 and low > 0 and a / b <= .05, more > 0 and a / b <= .05


def type_switch(t, _):
    r = re.search(rf"(?m)^cue: n=(\d+) date-mean gain ({F}) .*positive (\d+)/\d+ .*sign-flip p ({F}); without largest date \d+ ({F})", t)
    n, g, up, p, rest = (float(x) for x in r.groups())
    fut, tail = fl(r"(?m)^future: n=\d+ date-mean gain", t)[0], float(re.search(rf"rotation tail ({F})", t)[1])
    return n >= 100 and g >= .005 and up >= 4 and p <= .1 and g > fut and tail <= .05 and rest > 0, g > 0 and tail <= .05


def rubato(t, _):
    d, p = (float(x) for x in re.search(rf"permutation \(tag blocks\) median\(overlap\)-median\(near\) = ({F})\s+p=({F})", t).groups())
    med = {k: float(re.search(rf"(?m)^  {k}\s+n=\s*\d+ median\|A-B\|=({F})", t)[1]) for k in ("overlap", "far")}
    return d <= -.010 and p < .01 and med["overlap"] < med["far"], d < 0 and p <= .05


def coda_1095(t, _):
    ok = []
    for panel in ("dev", "later"):
        n, days, w, p, zero, mid = fl(rf"^summary main {panel} conflict", t)[:6]
        omit = [min(fl(rf"^omit main {panel} conflict \S+", t, k)) for k in range(len(re.findall(rf"(?m)^omit main {panel} conflict", t)))]
        ok.append(n >= 10 and days >= 3 and w <= .95 * min(p, zero, mid) and min(omit, default=-1) > 0)
        if panel == "dev":
            loose = w < min(p, zero, mid)
    return all(ok), loose


def twin(t, _):
    if "summary main" not in t:                                   # no matched pair at all: the program ends without a score
        return None
    v = fl(r"^summary main", t)
    return v[0] >= 3 and v[1] >= .10, v[1] > 0


def tempo_news(t, _):
    low, high = (float(x) for x in re.search(rf"PLANNED .*heard {F} \[({F}), ({F})\]", t).groups())
    return "VERDICT FOLLOWING SUPPORTED" in t, low > 0


def abcd(t, _):
    v = re.search(r"(?i)criteria:? \(?a\)? (\w+)\s+\(?b\)? (\w+)\s+\(?c\)? (\w+)\s+\(?d\)? (\w+)", t).groups()
    return v == ("True",) * 4, v[0] == "True"


def recipient(t, _):
    r = re.search(rf"(?m)^primary: n=.*cue ({F})/({F})/({F}) gain=({F}) .*minSlope=({F})", t)
    rep, _, cue, gain, slope = (float(x) for x in r.groups())
    return gain >= 5 and cue < rep and slope > 0, gain >= 5


def quarter(t, _):
    g = fl(r"^primary", t)[-1]
    omit = [float(x) for x in re.findall(rf": ({F})", [x for x in t.splitlines() if x.startswith("omit date")][0])]
    a, b = fl(r"^sign tail", t)
    return g >= 2 and min(omit) > 0 and a / b <= .05, g > 0 and a / b <= .05


def elastic(t, _):
    j = json.loads(t)
    s = j["panels"]["S01"]["total"]
    return j["verdict"] != "RETIRE" and "CANDIDATE" in j["verdict"], s["F"] < s["H"] and j["sign_tail"][0] / j["sign_tail"][1] <= .05


def masked(t, _):
    dev, later = fl(r"^all \d+ \d+", t, 0)[0], fl(r"^all \d+ \d+", t, 1)[0]
    tail = float(t.split("plus-one tail ")[1].split()[2])
    return dev >= .01 and later >= .01 and tail <= .05, dev > 0


def masked_planted_only(t, _):
    """The same without the transfer set: two of its three dates (140, 143) are May 2018 sheets, where nothing was planted."""
    dev = fl(r"^all \d+ \d+", t, 0)[0]
    return dev >= .01 and float(t.split("plus-one tail ")[1].split()[2]) <= .05, dev > 0


def dialogue_part(t, k):
    v = [float(x) for x in re.search(rf"(?m)^{k} average (\S+) gain ({F})", t)[1].split(",")]
    gain = v[2] - v[4]                                            # latest minus ordered
    guard = [float(re.search(rf"(?m)^{k} {x} \d+ \d+ ({F})", t)[1]) for x in ("refit", "no_echo", "margin")]
    return gain >= .02 * v[2] and v[4] < min(v[0], v[1], v[2], v[3], v[5]) and min(guard) > 0, v


def dialogue(t, _):
    a, b = dialogue_part(t, "dev"), dialogue_part(t, "transfer")
    return a[0] and b[0], a[1][2] > a[1][4]


def half_second(t, _):
    own, _, new, gain = fl(r"^loss own context update, gain", t)
    wins = fl(r"^strict wins", t)[0]
    return gain >= .01 and new < own and wins / 999 >= .95, gain > 0 and wins / 999 >= .95


def context_parts(t):
    b = t[t.index("Sample B\n", t.index("Sample A")):]
    g, lo, _, up, days = fl(r"partner added", b)[:5]
    return g >= .05 and lo > 0 and up >= .7 * days, lo > 0, fl(r"partner vs unheard future", b)[1] > 0


def coda_context(t, _):
    three, loose, fourth = context_parts(t)
    return three and fourth, loose


PAGES = {"failed/turn-speed": ("time", turn_speed), "current/quiet-recruit": ("time", quiet), "current/twin-start": ("time", twin),
         "failed/pace-following": ("time", abcd), "failed/reverse-pace": ("time", abcd), "current/half-second": ("time", half_second),
         "failed/other-count": ("type", other_count), "failed/pace-turns": ("type", pace_turns), "failed/type-switch": ("type", type_switch),
         "failed/rubato-overlap": ("type", rubato), "current/coda-1095": ("type", coda_1095), "failed/tempo-news": ("type", tempo_news),
         "failed/change-following": ("type", series21), "failed/recipient-pace": ("type", recipient), "failed/quarter-step": ("type", quarter),
         "failed/elastic-return": ("type", elastic), "failed/masked": ("type", masked), "failed/dialogue-history": ("type", dialogue),
         "failed/regularity-following": ("type", series21), "failed/cross-transition": ("type", series21),
         "failed/coda-context": ("type", coda_context), "failed/count-direction": ("type", series21)}


def stored(page, name):
    f = OUT / page.replace("/", "_") / f"{name}.json"
    return json.loads(f.read_text())[0] if f.exists() else None


def answer(page, name, rule=None):
    r = stored(page, name)
    if r is None or r["code"] not in (0, 1) or "Traceback" in r["err"]:
        return None
    return (rule or PAGES[page][1])(r["out"], r["files"])


def row(page, share, rule=None):
    kind = PAGES[page][0]
    return [[answer(page, f"{kind}-{share}-{s}{end}", rule) for s in range(1, 6)] for end in ("", "-sham")]


def word(p, q):
    if None in p or None in q:
        return "stops"
    return ("fooled" if sum(q) > 1 else "sees") if sum(p) >= 4 else "misses"


def main_table():
    print("1. MAIN COUNT, second reading of the 22 pages (plants with a yes / shams with a yes, of 5)")
    total, noticed = {}, defaultdict(lambda: defaultdict(set))
    for page in PAGES:
        plain, line = answer(page, "plain"), []
        for share in ("0.3", "1"):
            x, y = row(page, share)
            for i, way in enumerate(("strict", "loose")):
                p, q = [None if r is None else bool(r[i]) for r in x], [None if r is None else bool(r[i]) for r in y]
                w = "already yes" if plain[i] else word(p, q)
                total.setdefault((share, way), []).append(w)
                line.append(f"{way} {share}: {w} {sum(map(bool, p))}/{sum(map(bool, q))}")
                if not plain[i]:
                    for s in range(5):
                        if p[s]:
                            noticed[share, way, PAGES[page][0]][s + 1].add(page.split("/")[1])
        print(f"   {page:28} real {'yes' if plain[0] else 'no':3} | " + " | ".join(line))
    for k, v in total.items():
        n = sum(w in ("sees", "misses", "fooled") for w in v)
        print("  ", *k, "sees", v.count("sees"), "of", n, {w: v.count(w) for w in sorted(set(v))})
    print("2. DID ANY OF THE 22 SAY YES? Full rule, by planted table (pages with a yes)")
    for share in ("0.3", "1"):
        for kind in ("time", "type"):
            print("  ", share, kind, {s: sorted(noticed[share, "strict", kind][s]) for s in range(1, 6)})


def guards():
    print("3. RULES THAT ASK FOR A YES WHERE NOTHING WAS PLANTED, OR THAT THE PAGE HAS WITHDRAWN")
    for share in ("0.3", "0.6", "1"):
        x, y = row("failed/masked", share, masked_planted_only)
        print(f"   masked without the transfer set (2 of its 3 dates are S04), size {share}: plants {sum(r[0] for r in x)}, shams {sum(r[0] for r in y)} of 5")
    for share in ("0.1", "0.3", "0.6", "1"):
        x, y = row("failed/coda-context", share, lambda t, _: context_parts(t))
        print(f"   coda-context, the three parts that T-1111 keeps, size {share}: plants {sum(r[0] for r in x)}, shams {sum(r[0] for r in y)} of 5."
              f" Withdrawn fourth part: plants {sum(r[2] for r in x)}, shams {sum(r[2] for r in y)}")
    t = stored("failed/coda-context", "plain")["out"]
    print("   T-1111 on the real table, its own planted copies that carry on:", " | ".join(x.strip() for x in t.splitlines() if re.match(r"  (both|one)", x)))
    print("4. DIALOGUE-HISTORY: mean error with own past only / plus the latest coda of the other whale (its BASELINE) / plus two older ones (its question)")
    for name in ("plain", "type-0.3-{}", "type-0.3-{}-sham", "type-1-{}", "type-1-{}-sham"):
        v = [dialogue_part(stored("failed/dialogue-history", name.format(s))["out"], "dev")[1] for s in (range(1, 6) if "{" in name else [1])]
        print(f"   {name:18} " + " / ".join(f"{sum(x[i] for x in v) / len(v):.3f}" for i in (1, 2, 4)),
              f"| latest better than own past in {sum(x[2] < x[1] for x in v)} of {len(v)}")
    print("5. TEMPO-NEWS leaves out pairs in which B repeats A within 5 ms per gap ('copy')")
    for name in ("plain", "type-0.3-{}", "type-0.3-{}-sham", "type-1-{}"):
        v = [sum(int(x) for x in re.findall(r"'copy \w+': (\d+)", stored("failed/tempo-news", name.format(s))["out"].splitlines()[0]))
             for s in (range(1, 6) if "{" in name else [1])]
        print(f"   {name:18} pairs left out as copies: {v}")


# ---------- own plant and yardstick from the text of the plan
ICI = [f"ICI{k}" for k in range(1, 29)]


def load():
    raw = TABLE.read_bytes()
    print("   table", hashlib.sha256(raw).hexdigest()[:16])
    recs = defaultdict(list)
    for r in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
        g = [float(r[k] or 0) for k in ICI]
        n, d = int(float(r["nClicks"])), float(r["Duration"])
        whole = 2 <= n <= 29 and min(g[:n - 1]) >= .001 and not any(g[n - 1:]) and abs(sum(g) - d) < .001
        recs[r["REC"]].append(dict(t=float(r["TsTo"]), d=d, w=r["Whale"], k=r["guy_coda_type"], g=g[0], whole=whole))
    for v in recs.values():
        v.sort(key=lambda c: c["t"])
    return recs


def after(v, i):
    return next((b for b in v[i + 1:] if b["w"] != v[i]["w"] and b["t"] > v[i]["t"]), None)


def plant_in(v, share, rng):
    """Moves codas inside one recording and returns how many."""
    done, moved = set(), 0
    while True:
        hit = next(((a, b) for i, a in enumerate(v) if id(a) not in done and (b := after(v, i)) and 4 < b["t"] - a["t"] <= 60), None)
        if not hit:
            return moved
        a, b = hit
        done.add(id(a))
        if b["moved"] or rng.random() >= share:
            continue
        t = a["t"] + rng.uniform(2, 4)
        if all(c["t"] + c["d"] + .3 <= t for c in v if c["w"] == b["w"] and c is not b and c["t"] < b["t"]):
            b["t"], b["moved"] = t, True
            moved += 1
            v.sort(key=lambda c: c["t"])


def time_plant(recs, share, rng):
    return sum(plant_in([dict(c, moved=False) for c in v], share, rng) for v in recs.values())


def kind_plant(recs, share, rng):
    """How many copies, how many of them by a whale that starts before the model has ended, or before its second click."""
    n = early = deaf = 0
    for v in recs.values():
        done = set()
        for i, a in enumerate(v):
            b = after(v, i)
            if not b or b["t"] - a["t"] > 60 or a["k"] == b["k"] or not (a["whole"] and b["whole"]) or id(a) in done or id(b) in done or rng.random() >= share:
                continue
            own = [c["t"] for c in v if c["w"] == b["w"] and c["t"] > b["t"]]
            if own and b["t"] + a["d"] + .05 > min(own):
                continue
            done |= {id(a), id(b)}
            n, early, deaf = n + 1, early + (b["t"] < a["t"] + a["d"]), deaf + (b["t"] < a["t"] + a["g"])
    return n, early, deaf


def soon(v):
    return sum(1 for i in range(len(v)) if (b := after(v, i)) and 2 <= b["t"] - v[i]["t"] <= 4)


def yardstick(recs, share, seed, turns=99):
    """Next start of another whale 2 to 4 s after a coda: count, mean and p when each whale is turned round its recording."""
    rng = random.Random(f"check yard {share} {seed}")
    use = [[dict(c, moved=False) for c in v] for v in recs.values() if len({c["w"] for c in v}) > 1]
    if share:
        for v in use:
            plant_in(v, share, rng)
    real, null = sum(map(soon, use)), []
    for _ in range(turns):
        n = 0
        for v in use:
            low, long = v[0]["t"], v[-1]["t"] + 2 - v[0]["t"]
            d = {w: rng.uniform(0, long) for w in sorted({c["w"] for c in v})}
            n += soon(sorted((dict(c, t=low + (c["t"] - low + d[c["w"]]) % long) for c in v), key=lambda c: c["t"]))
        null.append(n)
    return real, round(sum(null) / turns), (1 + sum(n >= real for n in null)) / (turns + 1)


def lags(recs):
    """Start of B after start of A, for all pairs that the plant in kind can copy."""
    x = sorted(b["t"] - a["t"] for v in recs.values() for i, a in enumerate(v) if (b := after(v, i)) and b["t"] - a["t"] <= 60
               and a["k"] != b["k"] and a["whole"] and b["whole"])
    return f"{len(x)} pairs, median {x[len(x) // 2]:.1f} s, {100 * sum(2 <= t <= 4 for t in x) / len(x):.0f}% at 2 to 4 s, {100 * sum(t < 2 for t in x) / len(x):.0f}% under 2 s"


def plant_counts():
    print("6. THE PLANT, written again from the plan (S19A only, recordings as S19A cuts them)")
    recs = load()
    print("   codas in recordings with two or more whales:", sum(len(v) for v in recs.values() if len({c["w"] for c in v}) > 1))
    for share in (.3, 1):
        m = [time_plant(recs, share, random.Random(f"check time {share} {s}")) for s in range(5)]
        k = [kind_plant(recs, share, random.Random(f"check kind {share} {s}")) for s in range(5)]
        print(f"   share {share}: moved in time {m}, copied {[x[0] for x in k]}")
        print(f"      of the copies, B starts before A has ended: {100 * sum(x[1] for x in k) / sum(x[0] for x in k):.0f}%, before A's second click: "
              f"{100 * sum(x[2] for x in k) / sum(x[0] for x in k):.0f}%")


    print("   pairs open to a copy, start of A to start of B:", lags(recs))
    print("7. YARDSTICK in time, written again: next start of another whale after 2 to 4 s, count / mean when turned / p, 99 turns")
    print("   real table", yardstick(recs, 0, 0))
    for share in (.1, .3):
        print(f"   own plant, share {share}:", *[yardstick(recs, share, s) for s in range(5)])


if __name__ == "__main__":
    main_table()
    guards()
    plant_counts()
