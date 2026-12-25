"""Checks chosen AFTER the score of rub.py. No vote.

  python3 -I after.py TOUCHES.xlsx RUB.PY [JULY.csv]
"""
import collections as C
import csv
import importlib.util
import sys

import numpy as np

sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("rub", sys.argv[2])
rub = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rub)
rows = rub.read(sys.argv[1])
runs, _ = rub.runs_of(rows)


def line(name, x):
    print(f"{name} | {x['seen']} of {x['steps']} | {x['exp']:.1f} | {x['up']:.3f} | {x['dn']:.3f}")


print("reading | next touch is the other's | expected | p more | p fewer")
line("planned", rub.test(runs))
for cap in (5, 15, 30, 120):
    line(f"steps up to {cap} s", rub.test(runs, 0, cap))
line("steps 2 s apart or less left out", rub.test(runs, 2, 60))
line("every step, any gap", rub.test(runs, 0, 1e9))
known = [r for r in rows if rub.named(r[rub.INI]) and rub.named(r[rub.REC])]
line("unknown givers do not end a run", rub.test(rub.runs_of(known)[0]))
rub_only = [r for r in rows if r[18].upper() == "R" or not (rub.named(r[rub.INI]) and rub.named(r[rub.REC]))]
line("rubs only (static touches dropped)", rub.test(rub.runs_of(rub_only)[0]))
keep = rub.named
rub.named = lambda x: keep(x) or x.upper() in ("C2", "C3", "C4", "C5")
line("calves and others known by age only are let in", rub.test(rub.runs_of(rows)[0]))
rub.named = keep

print("\nwho gives, by run")
one = [r for r in runs if len(set(r["g"])) == 1]
print(f"  one giver only: {len(one)} of {len(runs)} runs; of runs with three or more touches "
      f"{sum(len(r['g']) > 2 for r in one)} of {sum(len(r['g']) > 2 for r in runs)}")
third = n = 0
clip = C.defaultdict(list)
for r in known:
    clip[rub.day(r), r[rub.CLIP]].append((rub.seconds(r), {r[rub.INI].upper(), r[rub.REC].upper()}))
for r in runs:
    for a, b in zip(r["t"], r["t"][1:]):
        if b - a <= 60:
            n += 1
            third += any(a <= t <= b and p != set(r["pair"]) and p & set(r["pair"]) for t, p in clip[r["date"], r["clip"]])
print(f"  scored steps with a touch between one of the two and a third dolphin in between: {third} of {n}")

print("\nplain share of changes and excess, dates drawn again 10,000 times (95% range)")
a = rub.test(runs)
by = C.defaultdict(lambda: np.zeros(3))
for r, e in zip(runs, a["ex"]):
    gap = np.diff(r["t"]) <= 60
    s = int(((r["g"][1:] != r["g"][:-1]) & gap).sum())
    by[r["date"]] += [s, s - e, gap.sum()]
m = np.array(list(by.values()))
rng = np.random.default_rng(4)
z = m[rng.integers(0, len(m), (10000, len(m)))].sum(1)
q = lambda x: "{:.2f} to {:.2f}".format(*np.percentile(x, [2.5, 97.5]))
print(f"  share {m[:, 0].sum() / m[:, 2].sum():.2f} ({q(z[:, 0] / z[:, 2])}), "
      f"seen / expected {m[:, 0].sum() / m[:, 1].sum():.2f} ({q(z[:, 0] / z[:, 1])}), "
      f"dates more / fewer / equal {(m[:, 0] - m[:, 1] > 1e-9).sum()} / {(m[:, 0] - m[:, 1] < -1e-9).sum()} / "
      f"{(abs(m[:, 0] - m[:, 1]) < 1e-9).sum()}")

print("\nwhich answering is excluded? share of 1,000 made-up worlds with an excess as low as ours, mean excess in points")
size = (a["seen"] - a["exp"]) / a["steps"]
for word, kw in (("habits nearly even (spread 4)", dict(spread=4.)), ("habits of every kind (1, as planned)", {}),
                 ("one-sided habits (0.5)", dict(spread=.5)), ("very one-sided (0.3)", dict(spread=.3)),
                 ("every kind, answers within 10 s only", dict(within=10))):
    out = []
    for ans in (.1, .2, .3, .4, .5):
        rng, w = np.random.default_rng(9), []
        for _ in range(1000):
            x = rub.test(rub.makeup(runs, rng, answer=ans, **kw), 0, kw.get("within", 60))
            w.append((x["seen"] - x["exp"]) / x["steps"])
        ref = size
        if "within" in kw:
            near = rub.test(runs, 0, 10)
            ref = (near["seen"] - near["exp"]) / near["steps"]
        out.append(f"{ans:.0%}: {np.mean(np.array(w) <= ref):.3f} ({100 * np.mean(w):+.0f})")
    print(f"  {word} | " + " | ".join(out))

if len(sys.argv) > 3:
    july = list(csv.reader(open(sys.argv[3], encoding="utf-8-sig")))[1:]
    f = lambda r: tuple(r[i].strip().upper() for i in (0, 1, 4, 10))
    jk = [r for r in july if rub.named(r[4]) and rub.named(r[10]) and r[4].strip().upper() != r[10].strip().upper()]
    feb = C.Counter(f(r) for r in known)
    print(f"\nJuly file: {len(jk)} touches with both named, {len({f(r) for r in jk})} different clip+giver+receiver, "
          f"{sum(f(r) in feb for r in jk)} of them also in February; February has {len(feb)} different ones")
    pair = C.defaultdict(list)
    for r in jk:
        pair[r[0], r[1], frozenset(f(r)[2:])].append((float(r[2]), f(r)[2]))
    two = [sorted(x) for x in pair.values() if len(x) == 2]
    print(f"  pairs with two touches in a clip {len(two)}, next touch is the other's in {sum(x[0][1] != x[1][1] for x in two)}")
print("\nkind of touch, both named:", dict(C.Counter(r[18].upper() or "blank" for r in known)),
      "| in scored runs:", dict(C.Counter(x[18].upper() or "blank" for r in runs for x in r["rows"])))
print("friendly / hostile / both / neither:", [sum(bool(r[16]) == p and bool(r[17]) == q for r in known)
                                               for p, q in ((1, 0), (0, 1), (1, 1), (0, 0))])
print("\nhow much more film? same runs taken 1 to 4 times as separate dates, the planned rule says 'rubs back' (500 worlds)")
for ans in (.3, .4):
    out = []
    for k in (1, 2, 3, 4):
        big = [dict(r, date=f"{r['date']}#{i}") for i in range(k) for r in runs]
        rng = np.random.default_rng(9)
        out.append(f"x{k}: {np.mean([rub.rule(rub.makeup(big, rng, answer=ans))[0] == 'RUBS BACK' for _ in range(500)]):.2f}")
    print(f"  answers {ans:.0%} | " + " | ".join(out))
