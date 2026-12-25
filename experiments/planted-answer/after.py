"""Checks chosen after the plan. Reads the stored runs only.

  python3 -I after.py WORK

1. False alarms of "sees": the shams of one size against the shams of another.
2. A recount of "sees" that does not use score.py.
3. Does the main number of a page move with the plant, even where its rule says no?
"""
import json
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rules  # noqa: E402

work = Path(sys.argv[1])
runs = {}
for f in (work / "out").glob("*/*.json"):
    page = f.parent.name.replace("_", "/", 1)
    if page in rules.PAGES and rules.PAGES[page][2]:
        runs[page, f.stem] = rules.read(page, json.loads(f.read_text()))


def draws(page, share, sham):
    kind, ask = rules.PAGES[page][:2]
    return [runs.get((page, f"{kind}-{share}-{s}" + "-sham" * sham)) for s in range(1, 6 if ask == "this" else 4)]


pages = [p for p, v in rules.PAGES.items() if isinstance(runs.get((p, "plain")), tuple)]
print("1. shams as if they were plants (size 0.3 against 1, and 1 against 0.3)")
for way in (0, 1):
    n = wrong = 0
    for p in pages:
        if runs[p, "plain"][way]:
            continue
        for a, b in (("0.3", "1"), ("1", "0.3")):
            x, y = draws(p, a, True), draws(p, b, True)
            if all(isinstance(r, tuple) for r in x + y):
                n += 1
                full = 4 if len(x) == 5 else 3
                wrong += sum(r[way] for r in x) >= full and sum(r[way] for r in y) <= (len(x) == 5)
    print("  ", ("strict", "loose")[way], wrong, "false sees of", n)
    print("  ", ("strict", "loose")[way], "yes on single shams:", {s: "%d of %d" % (sum(r[way] for p in pages if not runs[p, "plain"][way] for r in draws(p, s, True) if isinstance(r, tuple)),
          sum(isinstance(r, tuple) for p in pages if not runs[p, "plain"][way] for r in draws(p, s, True))) for s in ("1", "0.3")})

print("2. recount: pages with yes on plants / on shams, asks 'this', no on the real tables")
for way in (0, 1):
    for share in ("1", "0.3"):
        good = tot = 0
        for p in pages:
            x, y = draws(p, share, False), draws(p, share, True)
            if rules.PAGES[p][1] == "this" and not runs[p, "plain"][way] and all(isinstance(r, tuple) for r in x + y):
                tot += 1
                good += [r[way] for r in x].count(True) > 3 and [r[way] for r in y].count(True) < 2
        print("  ", ("strict", "loose")[way], share, good, "of", tot)

print("3. main number: real table | plants 0.3 (mean, lowest, highest) | shams 0.3 | plants 1 | shams 1 | all plants on one side of all shams?")
for p in pages:
    row, apart = [], []
    for share in ("0.3", "1"):
        x, y = ([r[2] for r in draws(p, share, s) if isinstance(r, tuple)] for s in (False, True))
        if len(x) < 3 or len(y) < 3:
            row.append("stops")
            continue
        row += [f"{st.mean(v):.4g} ({min(v):.4g} {max(v):.4g})" for v in (x, y)]
        apart.append("higher" if min(x) > max(y) else "lower" if max(x) < min(y) else "-")
    print("  ", p, rules.PAGES[p][1], f"{runs[p, 'plain'][2]:.4g} |", " | ".join(row), "|", *apart)

print("4. two other answers, on the pages that ask 'this': plants with a yes, of 5, strict / loose")
print("   soon: 0.3 to 1.5 s after a coda. heard: a copy only by a whale that starts after the coda has ended")
for p in pages:
    kind, ask = rules.PAGES[p][:2]
    if ask != "this" or runs[p, "plain"][0]:
        continue
    row = []
    for name in ("soon-1", "soon-0.3", "soon-0.2") if kind == "time" else ("heard-1", "heard-0.6"):
        v = [r for r in (runs.get((p, f"{name}-{s}")) for s in range(1, 6)) if isinstance(r, tuple)]
        w = [r for r in (runs.get((p, f"{name}-{s}-sham")) for s in range(1, 6)) if isinstance(r, tuple)]
        row.append(f"{name} {sum(r[0] for r in v)} / {sum(r[1] for r in v)} of {len(v)}" + f", shams {sum(r[0] for r in w)} / {sum(r[1] for r in w)} of {len(w)}" * bool(w))
    print("  ", p, "(loose: already yes)" if runs[p, "plain"][1] else "", " | ".join(row))
