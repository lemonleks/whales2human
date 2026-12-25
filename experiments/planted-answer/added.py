"""Four of the five pages of the draw that ask for the planted answer and were left out of the second stage by mistake (found in review, after the score).

  python3 -I added.py                  the commands, for run.py
  python3 -I added.py WORK             what each page says on the real tables, on five plants and five shams of size 0.3 and 1

The rules were written from the plans of the pages on 25 December 2026, before these programs met a planted table. All get the plant in
kind. The fifth page, tempo-window, is not run: its program insists on the published number of cases. strict: the main conditions of the plan. loose: the main comparison alone. A program that leaves no case says no.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rules import S1, num  # noqa: E402
from score import state  # noqa: E402


def reversal(t):
    """In both panels: gain .005 in Brier score, above zero without each date, and better than A's openings turned within the recording."""
    parts = [m.start() for m in re.finditer(r"(?m)^main ", t)] + [len(t)]
    strict = []
    for a, b in zip(parts, parts[1:]):
        part = t[a:b][:t[a:b].index("\nhistory cue")]
        gain, turned = num(r"(?m)^main \d+ \d+ \d+ {} {} {} {} {}", part)[3:]
        omit = [float(x) for x in re.findall(r"(?m)^omit-\S+ \d+ \d+ \d+ \S+ \S+ \S+ (\S+)", part)]
        strict.append(gain >= .005 and turned > 0 and min(omit) > 0)
    gain, rank = num(r"(?m)^main \d+ \d+ \d+ \S+ \S+ \S+ {}", t)[0], num(r"mixed rows, rotation rank, .*? \d+ {}", t)[0]
    return len(strict) == 2 and all(strict), gain > 0 and rank <= .05, gain


def reply_tempo(t):
    """30 cases on 5 dates, 1 ms better than history, above zero without each date, and better than both controls."""
    cases = [int(x) for x in re.findall(r"(?m)^sw\w+ (\d+)", t)]
    m = re.search(r"(?m)^equal dates (\S+) (\S+) (\S+) (\S+)", t)
    if not m:
        return False, False, 0.
    history, follow, repeat, back = map(float, m.groups())
    o = re.search(r"gain and omissions (.*)", t)
    omit = [float(x) for x in o[1].split()[1:]] if o else [-1]
    return sum(cases) >= 30 and sum(c > 0 for c in cases) >= 5 and history - follow >= 1 and min(omit) > 0 and follow < min(repeat, back), history > follow, history - follow


def even_opening(t):
    """Span or position: 30 cases on 4 dates, 15 moves, 2% better than both rivals, on most dates, without each date, on separate cases, for role 1, and above 97.5% of turned openings."""
    dev, out = t[:t.index("extra distinct")], []
    for key in ("span", "position"):
        part = dev[dev.index("\n" + key + " "):]
        part = part[:part.index("rotations >=") + 60]
        n, moves = num(key + r" {} moves wins losses {} ", part)
        gains = [float(x) for x in re.findall(r"(?m)^sw\S+ .* (\S+)$|^\d\S* .* (\S+)$", part) for x in x if x]
        repeat, half, rule = num(r"repeat half rule \[\s*{}\s+{}\s+{}\s*\]", part)
        omit = [float(x) for x in re.search(r"omit \[([^\]]*)\]", part)[1].split()]
        apart, role = num(r"disjoint \d+ {}", part)[0], num(r"role1 \d+ {}", part)[0]
        turned = num(r"rotations >= {}", part)[0]
        ok = n >= 30 and len(gains) >= 4 and moves >= 15 and rule <= .98 * min(repeat, half) and sum(g > 0 for g in gains) > len(gains) / 2
        out.append((ok and min(omit + [apart, role]) > 0 and turned <= .025 * 999, rule < repeat and (1 + turned) / 1000 <= .05, repeat - rule))
    return out[0][0] or out[1][0], out[0][1] or out[1][1], out[1][2]


def opening_memory(t):
    """20 cases on 3 dates, .1 click better than the latest length, better than the mean and the turned openings, above zero without each date."""
    days = []
    for n, rest in re.findall(r"(?m)^SUM \S+ (\d+) Counter\((.*)\)$", t):
        v = {k: float(x) for k, x in re.findall(r"'(\w+)': ([\d.]+)", rest)}
        if int(n):
            days.append([int(n), *(v.get(k, 0.) for k in ("cue", "last", "mean", "rotated"))])
    n, cue, last, mean, turned = map(sum, zip(*days))
    omit = [last - cue - (d[2] - d[1]) for d in days]
    return n >= 20 and len(days) >= 3 and (last - cue) / n >= .1 and cue < min(mean, turned) and min(omit) > 0, cue < last, (last - cue) / n


ADDED = {
    "failed/reversal": (reversal, [["experiments/reversal.py", "$D", "--later"]]),
    "current/reply-tempo": (reply_tempo, [["experiments/reply-tempo/score.py", S1]]),
    "failed/even-opening": (even_opening, [["experiments/response/dialogue.py", "$D"]]),
    "failed/opening-memory": (opening_memory, [["experiments/opening_memory.py", S1]]),
}


def main(work):
    for page, (rule, _) in ADDED.items():
        def got(name):
            r = json.loads((work / "out" / page.replace("/", "_") / f"{name}.json").read_text())[0]
            return rule(r["out"]) if r["code"] == 0 else None
        print(page, "| real table: full rule %s, main comparison %s, main number %.5g" % got("plain"))
        for share in ("0.3", "1"):
            both = [[got(f"type-{share}-{s}{end}") for s in range(1, 6)] for end in ("", "-sham")]
            for i, way in enumerate(("full rule", "main comparison")):
                p, q = ([r and r[i] for r in x] for x in both)
                print(f"   size {share}, {way}: {state(p, q, 'this')} {sum(map(bool, p))}/{sum(map(bool, q))}, stopped {(p + q).count(None)}")
            print("      main number, plants", *(f"{r[2]:.4g}" for r in both[0] if r), "| shams", *(f"{r[2]:.4g}" for r in both[1] if r))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        main(Path(sys.argv[1]))
    else:
        print(json.dumps({p: v[1] for p, v in ADDED.items()}))
