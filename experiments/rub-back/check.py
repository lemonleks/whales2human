"""Second count for plan.md, written apart from rub.py: other reader, random shuffles instead of the exact sum.

  python3 -I check.py TOUCHES.xlsx
"""
import random
import sys
from zipfile import ZipFile
from xml.dom import minidom

z = ZipFile(sys.argv[1])
words = ["".join(t.firstChild.data if t.firstChild else "" for t in s.getElementsByTagName("t"))
         for s in minidom.parseString(z.read("xl/sharedStrings.xml")).getElementsByTagName("si")]
table = []
for row in minidom.parseString(z.read("xl/worksheets/sheet1.xml")).getElementsByTagName("row"):
    d = {}
    for c in row.getElementsByTagName("c"):
        v = c.getElementsByTagName("v")
        if v:
            x = v[0].firstChild.data
            d["".join(k for k in c.getAttribute("r") if k.isalpha())] = words[int(x)] if c.getAttribute("t") == "s" else x
    table.append({k: x.strip().upper() for k, x in d.items()})
name = lambda x: x[:2] == "SF" or x[:3] == "WSR"
events = {}
for d in table[1:]:
    g, r, a, b = (d.get(k, "") for k in "EKDJ")
    t = float(d["C"])
    t = round(t * 1440) if float(d["B"]) < 42736 else t          # 42736 = 1 January 2017
    if name(g) and name(r) and g != r:
        events.setdefault((d["A"], d["B"], min(g, r), max(g, r)), []).append((t, g))
    elif name(a) and name(b) and a != b:
        events.setdefault((d["A"], d["B"], min(a, b), max(a, b)), []).append((t, "?"))
runs = []
for key, ev in events.items():
    known = sorted((t, g) for t, g in ev if g != "?")
    gone = [t for t, g in ev if g == "?"]
    run = known[:1]
    for p, q in zip(known, known[1:]):
        if q[0] == p[0] or any(p[0] <= u <= q[0] for u in gone):
            runs.append(run)
            run = []
        run.append(q)
    runs.append(run)
runs = [r for r in runs if len(r) > 1]


def changes(givers):
    return sum(a != b and q[0] - p[0] <= 60 for r, gs in zip(runs, givers)
               for p, q, a, b in zip(r, r[1:], gs, gs[1:]))


real = [[g for _, g in r] for r in runs]
seen = changes(real)
rnd = random.Random(1)
sims = [changes([rnd.sample(g, len(g)) for g in real]) for _ in range(20000)]
steps = sum(q[0] - p[0] <= 60 for r in runs for p, q in zip(r, r[1:]))
print(f"runs {len(runs)}, scored steps {steps}, next touch is the other's {seen}")
print(f"20,000 shuffles: mean {sum(sims) / 2e4:.1f}, as many or more {sum(s >= seen for s in sims) / 2e4:.3f}, "
      f"as few or fewer {sum(s <= seen for s in sims) / 2e4:.3f}")
