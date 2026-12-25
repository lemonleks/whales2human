"""Extra runs by a reviewing agent (T-2824), read with the readers of check.py.

  python3 -I check_extra.py WORK

WORK/out holds runs of run.py with three more job files:
  {"current/next-move-gap": [["experiments/next-move/gap.py", "next_move", "$D/S06", "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"]]}
      on plain day-061 day-090 even-061-{1..6} even-090-{1..6}. gap.py is the correction that the page next-move.md itself publishes.
  the jobs of uneven-return, setting-dive and role-arrival on even-090-{7..26}, and of hush-then-call on even-085-{7..26}:
      the findings that the study calls thin with 3 or 4 yes of 6. It gave twenty more cuts only to those that it calls "rests".
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check  # noqa: E402

out = Path(sys.argv[1]) / "out"
text = lambda p, n: [r["out"] for r in json.loads((out / p.replace("/", "_") / f"{n}.json").read_text())]


def yes(p, n):
    try:
        return bool(check.READ[p](*text(p, n))[0])
    except check.Gone:
        return False


print("After a coda few deep dives start, with the page's own correction (gap.py): bits, share of the full gain, p, yes at p <= .025")
full = check.r_next(*text("current/next-move-gap", "plain"))[1]
for n in ("plain", "day-061", *[f"even-061-{k}" for k in range(1, 7)], "day-090", *[f"even-090-{k}" for k in range(1, 7)]):
    t = text("current/next-move-gap", n)
    ok, gain = check.r_next(*t)
    print(f"  {n:11s} {gain:+.4f}  {gain / full:4.0%}  {re.search(r'sound:.*? p ([.0-9]+)', t[0])[1]}  {'yes' if ok else 'no'}")
print("Findings called thin with 3 or 4 of 6: even cuts that keep the yes, of the first 6 and of 26 ('rests' needs 21.7)")
for p, d in (("current/uneven-return", "090"), ("current/setting-dive", "090"), ("current/role-arrival", "090"), ("current/hush-then-call", "085")):
    y = [yes(p, f"even-{d}-{k}") for k in range(1, 27)]
    print(f"  {p}, {d}: {sum(y[:6])}, {sum(y)}")
for k, n in ((4, 26), (2, 28), (4, 30), (2, 30), (1, 30)):
    print("  the rule of the plan for", check.word(k, n))
